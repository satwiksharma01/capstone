"""Fixed source-build experiment; saved solver points do not establish accuracy."""

import argparse
import hashlib
import json
import platform
import re
import subprocess
import sys
import time
import uuid
from collections import Counter
from pathlib import Path

from capstone.geometry import dat_text
from capstone.solver import parse_polar, validate_polar_settings


BUILDS = {"official": "tools/xfoil/xfoil.exe",
          "baseline_sp": "tools/xfoil/source-builds/baseline-sp-001/xfoil.exe",
          "baseline_dp": "tools/xfoil/source-builds/baseline-dp-001/xfoil.exe",
          "controlled_dp": "tools/xfoil/source-builds/controlled-dp-a-003/xfoil.exe"}


def digest(content):
    return hashlib.sha256(content).hexdigest()


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8", newline="\n")


def input_script(case):
    start, end = case["refinement"]
    commands = ["PLOP", "G", "", "LOAD airfoil.dat", "PPAR", f'N {case["panels"]}', "R 1",
                f"XT {start} {end}", f"XB {start} {end}", "", "", "OPER", "TYPE 1",
                f'VISC {case["reynolds"]}', "MACH 0", "ITER 200", "VPAR", "N 9", "XTR 1 1", ""]
    if case["purpose"] == "wake_reinitialization":
        commands += ["WN 36", "PACC", "polar_first.txt", "", f'ALFA {case["alpha_deg"]}',
                     "DUMP boundary_layer_first.txt", "CPWR pressure_first.txt", "PACC"]
    if case["wake_token"] is not None:
        commands.append("WN " + case["wake_token"])
    commands += ["PACC", "polar.txt", "", f'ALFA {case["alpha_deg"]}', "DUMP boundary_layer.txt",
                 "CPWR pressure.txt", "PACC", "", "QUIT", ""]
    return "\n".join(commands)


def verification_plan(controlled_only=False):
    cases = []

    def add(purpose, build="controlled_dp", code="2412", reynolds=1_000_000, alpha=4,
            panels=240, wake="128", refinement=(.005, .02)):
        case = {"purpose": purpose, "build": build, "designation": code, "reynolds": reynolds,
                "alpha_deg": alpha, "panels": panels, "wake_token": wake, "refinement": refinement}
        case["input_script"] = input_script(case)
        case["target_id"] = digest(json.dumps(case, sort_keys=True).encode())
        cases.append(case)

    matched = [("0008", 1_000_000, 10, 240), ("0008", 1_000_000, 10, 480),
               ("2412", 1_000_000, 4, 240), ("2412", 1_000_000, 4, 480), ("6208", 500_000, -4, 240)]
    for code, reynolds, alpha, panels in matched:
        for build in BUILDS:
            wake = str(32 if panels == 240 else 36) if build == "controlled_dp" else None
            add("matched_build_comparison", build, code, reynolds, alpha, panels, wake)
    for wake in ("0", "3", "512"):
        add("wake_boundary", wake=wake)
    add("wake_fresh")
    add("wake_reinitialization")
    for panels in (800, 1200, 1600):
        add("higher_surface_resolution", code="0008", alpha=10, panels=panels, refinement=(.006, .014))
    add("joint_capacity", panels=1600, wake="512")
    add("unsupported_command", build="baseline_dp")
    for wake in ("", "2", "513", "-1", "/", "1,2", "2*64", "64.5", "64 65", "+", "64.0", "2147483648"):
        add("invalid_wake_command", wake=wake)
    assert len(cases) == len({case["target_id"] for case in cases}) == 42
    return [case for case in cases if case["build"] == "controlled_dp"] if controlled_only else cases


def run_attempt(case, executable, output, *, iterations=200, timeout_s=60):
    if type(iterations) is not int or not 1 <= iterations <= 1000:
        raise ValueError("iterations must be an integer in 1..1000.")
    if type(timeout_s) not in (int, float) or not 1 <= timeout_s <= 120:
        raise ValueError("timeout_s must be in 1..120 seconds.")
    script = case["input_script"]
    if re.findall(r"(?im)^ITER\s+(\d+)\s*$", script) != [str(iterations)]:
        raise ValueError("Script ITER must match the requested iterations exactly.")
    output.mkdir(parents=True, exist_ok=False)
    geometry = dat_text(case["designation"], 81).encode("ascii")
    settings = {key: value for key, value in case.items() if key != "input_script"}
    settings.update(protocol_version=1, solver_sha256=digest(executable.read_bytes()), mach=0.0,
                    ncrit=9.0, xtr_top=1.0, xtr_bottom=1.0, reynolds_type=1, mach_type=1,
                    iterations=iterations, timeout_s=timeout_s, points_per_side=81,
                    initialization="same-process wake reinitialization" if case["purpose"] == "wake_reinitialization" else "cold",
                    refined_area_density_ratio=1.0, wake_length="unchanged default 1 chord",
                    geometry_sha256=digest(geometry), input_sha256=digest(script.encode("ascii")),
                    training_gate="blocked")
    (output / "airfoil.dat").write_bytes(geometry)
    (output / "input.in").write_text(script, encoding="ascii", newline="\n")
    write_json(output / "settings.json", settings)
    settings_hash = digest((output / "settings.json").read_bytes())
    result = {"attempt_id": uuid.uuid4().hex, "target_id": case["target_id"], "purpose": case["purpose"],
              "build": case["build"], "designation": case["designation"], "reynolds": case["reynolds"],
              "alpha_deg": case["alpha_deg"], "panels": case["panels"], "wake_token": case["wake_token"],
              "geometry_id": digest(geometry), "solver_sha256": settings["solver_sha256"],
              "settings_sha256": settings_hash, "case_id": digest((settings_hash + digest(geometry)).encode()),
              "command": [str(executable)], "return_code": None, "run_state": "nonconverged", "accepted": False,
              "diagnostic_outcome": "unresolved", "failure_reason": "No saved target point.",
              "CL": None, "CD": None, "returned_alpha_deg": None, "observed_point": None,
              "first_observed_point": None, "first_parse_error": None, "warnings": [], "output_path": str(output)}
    started = time.perf_counter()
    with (output / "solver.log").open("w", encoding="utf-8", newline="\n") as log:
        try:
            process = subprocess.run([str(executable)], input=script, text=True, stdout=log,
                                     stderr=subprocess.STDOUT, cwd=output, timeout=timeout_s,
                                     creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            result["return_code"] = process.returncode
            if process.returncode:
                result.update(run_state="process_error", failure_reason=f"Solver exited with {process.returncode}.")
        except subprocess.TimeoutExpired:
            result.update(run_state="timeout", failure_reason=f"Solver exceeded {timeout_s:g} seconds.")
        except OSError as error:
            result.update(run_state="process_error", failure_reason=str(error))
    result["elapsed_s"] = time.perf_counter() - started
    transcript = (output / "solver.log").read_text(encoding="utf-8", errors="replace")
    warning_pattern = r"not recognized|warning|overflow|bounds|headless XFOIL|runtime error|paneling convergence failed|no convergence|^\s*STOP\b"
    result["warnings"] = [line for line in transcript.splitlines() if re.search(warning_pattern, line, re.I)]
    if result["return_code"] == 0 and (output / "polar.txt").is_file():
        try:
            text = (output / "polar.txt").read_text(encoding="utf-8")
            validate_polar_settings(text, case["designation"], case["reynolds"])
            result["observed_point"] = parse_polar(text, case["alpha_deg"])
        except (ValueError, UnicodeError) as error:
            result.update(run_state="parse_error", failure_reason=str(error))
    if (output / "polar_first.txt").is_file():
        try:
            text = (output / "polar_first.txt").read_text(encoding="utf-8")
            validate_polar_settings(text, case["designation"], case["reynolds"])
            result["first_observed_point"] = parse_polar(text, case["alpha_deg"])
        except (ValueError, UnicodeError) as error:
            result["first_parse_error"] = str(error)
    fatal = bool(re.search(r"runtime error|bounds|overflow|headless XFOIL", transcript, re.I))
    unsupported = result["return_code"] == 0 and not fatal and bool(re.search(r"\bWN\s+command not recognized", transcript, re.I))
    rejected = (result["return_code"] == 1 and not fatal and not (output / "polar.txt").exists()
                and bool(re.search(r"WN: (?:Expected one integer wake|Count must be)", transcript)))
    if case["purpose"] == "invalid_wake_command":
        result["diagnostic_outcome"] = "expected_rejection" if rejected else "unexpected_outcome"
    elif case["purpose"] == "unsupported_command":
        result["diagnostic_outcome"] = "expected_unsupported" if unsupported else "unexpected_outcome"
        if unsupported:
            result.update(run_state="unsupported_command", failure_reason="Baseline explicitly rejected WN command.")
    elif result["observed_point"] is not None and result["run_state"] != "parse_error":
        if re.search(r"not recognized|runtime error|bounds|overflow|headless XFOIL", transcript, re.I):
            result.update(run_state="invalid_transcript", failure_reason="Saved row accompanied by an unsupported command or runtime/storage failure.")
        else:
            result.update(result["observed_point"], run_state="success", accepted=True,
                          diagnostic_outcome="saved_target", failure_reason="")
    result["artifact_sha256"] = {path.name: digest(path.read_bytes()) for path in sorted(output.iterdir()) if path.is_file()}
    write_json(output / "result.json", result)
    return result


def run_verification(output, project_root=None, controlled_only=False):
    output = Path(output).resolve()
    if output.exists():
        raise FileExistsError(f"Experiment output must be a fresh directory: {output}")
    source_root = Path(__file__).resolve().parents[1]
    project_root = Path(project_root).resolve() if project_root is not None else source_root
    executables = {name: (project_root / relative).resolve(strict=True) for name, relative in BUILDS.items()}
    for path in executables.values():
        if not path.is_file():
            raise ValueError(f"Solver executable is not a file: {path}")
    output.mkdir(parents=True, exist_ok=False)
    targets = verification_plan(controlled_only)
    write_json(output / "study_plan.json", {"protocol_version": 1, "target_attempts": len(targets), "targets": targets,
               "controlled_only": controlled_only,
               "purpose": "Build portability, precision, storage and independent resolution controls; no training release",
               "training_gate": "blocked", "numerical_accuracy_gate": "unresolved"})
    hashes = {}
    sources = [*source_root.joinpath("capstone").glob("*.py"), Path(__file__),
               source_root / "tools/build_xfoil.py", source_root / "tools/patch_resolution.py"]
    for path in sorted(sources):
        relative = path.relative_to(source_root)
        content = path.read_bytes()
        target = output / "source_snapshot" / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
        hashes[relative.as_posix()] = digest(content)
    builds = {}
    for name, path in executables.items():
        build_manifest = path.with_name("manifest.json")
        builds[name] = {"path": str(path), "sha256": digest(path.read_bytes()),
                        "build_manifest_sha256": digest(build_manifest.read_bytes()) if build_manifest.is_file() else None}
    write_json(output / "manifest.json", {"python": sys.version, "platform": platform.platform(), "builds": builds,
               "plan_sha256": digest((output / "study_plan.json").read_bytes()), "source_sha256": hashes})
    results = []
    with (output / "attempts.jsonl").open("w", encoding="utf-8", newline="\n") as stream:
        for index, case in enumerate(targets, 1):
            result = run_attempt(case, executables[case["build"]], output / f"case_{index:04d}")
            results.append(result)
            stream.write(json.dumps(result, allow_nan=False) + "\n")
            stream.flush()
            print(f'{index}/{len(targets)} {case["purpose"]} {case["build"]}: {result["run_state"]}', flush=True)
    summary = {"target_attempts": len(results), "saved_targets_accepted": sum(row["accepted"] for row in results),
               "run_states": dict(Counter(row["run_state"] for row in results)),
               "diagnostic_outcomes": dict(Counter(row["diagnostic_outcome"] for row in results)),
               "training_gate": "blocked", "numerical_accuracy_gate": "unresolved",
               "interpretation": "Parser acceptance and expected command rejection do not demonstrate numerical accuracy."}
    write_json(output / "study_summary.json", summary)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--controlled-only", action="store_true", help="Reuse unchanged baseline evidence and run only controlled targets")
    args = parser.parse_args()
    print(json.dumps(run_verification(args.output, controlled_only=args.controlled_only), indent=2))


if __name__ == "__main__":
    main()
