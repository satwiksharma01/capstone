"""Isolated single-point XFOIL runs. Only saved polar rows become labels."""

import hashlib
import json
import math
import re
import subprocess
import time
import uuid
from pathlib import Path

from .geometry import canonical_code, dat_text


def validate_polar_settings(text: str, code: str, reynolds: float) -> None:
    title = re.search(r"Calculated polar for:\s*(NACA [0-9]{4})\s*$", text, re.M)
    fixed = re.search(r"^\s*1\s+1\s+Reynolds number fixed\s+Mach number fixed\s*$", text, re.M)
    transition = re.search(r"xtrf\s*=\s*([\d.]+)\s*\(top\)\s*([\d.]+)\s*\(bottom\)", text)
    conditions = re.search(r"Mach\s*=\s*([\d.]+)\s+Re\s*=\s*([\d.]+)\s*e\s*([+-]?\d+)\s+Ncrit\s*=\s*([\d.]+)", text)
    if not (title and fixed and transition and conditions) or title[1] != f"NACA {code}":
        raise ValueError("Missing or mismatched airfoil/operating-mode metadata in saved polar.")
    mach, mantissa, exponent, ncrit = map(float, conditions.groups())
    # XFOIL prints the Reynolds mantissa to three decimals; allow only that rounding.
    if (mach != 0 or ncrit != 9 or tuple(map(float, transition.groups())) != (1.0, 1.0)
            or abs(mantissa * 10**exponent - reynolds) > 0.00051 * 10**exponent):
        raise ValueError("Saved polar does not match requested Reynolds/Mach/transition settings.")


def parse_polar(text: str, alpha_deg: float) -> dict | None:
    lines = text.splitlines()
    header = next((i for i, line in enumerate(lines)
                   if line.split()[:3] == ["alpha", "CL", "CD"]), None)
    if header is None:
        raise ValueError("No recognizable XFOIL polar header.")
    matches = []
    for line in lines[header + 1:]:
        fields = line.split()
        if not fields or set(fields[0]) == {"-"}:
            continue
        if len(fields) != 7:
            raise ValueError("Malformed XFOIL polar row.")
        values = [float(value.replace("D", "E")) for value in fields]
        if not all(math.isfinite(value) for value in values) or values[2] <= 0:
            raise ValueError("Nonfinite coefficients or nonpositive viscous drag.")
        if abs(values[0] - alpha_deg) <= 0.00051:
            matches.append({"returned_alpha_deg": values[0], "CL": values[1], "CD": values[2]})
    if len(matches) > 1:
        raise ValueError("Multiple polar rows match the requested angle.")
    return matches[0] if matches else None


def validate_case(code: str, reynolds: float, alpha_deg: float, *, panels: int = 160,
                  iterations: int = 200, timeout_s: float = 30, points_per_side: int = 81,
                  continuation: bool = False, panel_refinement: tuple | None = None,
                  dump_flow: bool = False, refined_area_density_ratio: float = .2) -> str:
    code = canonical_code(code)
    for value, low, high, name in [(reynolds, 500_000, 2_000_000, "Reynolds number"),
                                    (alpha_deg, -4, 10, "angle of attack"),
                                    (timeout_s, 1, 120, "timeout")]:
        if type(value) not in (int, float) or not math.isfinite(value) or not low <= value <= high:
            raise ValueError(f"{name} must be finite and between {low} and {high}.")
    # Official 6.99 binary verified at 494; viscous wake/BL limits still need separate checks.
    if type(panels) is not int or not 80 <= panels <= 494:
        raise ValueError("panels must be an integer between 80 and 494.")
    if type(iterations) is not int or not 1 <= iterations <= 1000:
        raise ValueError("iterations must be an integer between 1 and 1000.")
    if type(points_per_side) is not int or not 3 <= points_per_side <= 201:
        raise ValueError("points_per_side must be an integer between 3 and 201.")
    if type(continuation) is not bool:
        raise ValueError("continuation must be a boolean.")
    if type(dump_flow) is not bool:
        raise ValueError("dump_flow must be a boolean.")
    if (type(refined_area_density_ratio) not in (int, float)
            or not math.isfinite(refined_area_density_ratio) or not 0 < refined_area_density_ratio <= 4):
        raise ValueError("refined_area_density_ratio must be finite and in (0, 4].")
    if panel_refinement is None and refined_area_density_ratio != .2:
        raise ValueError("A nondefault density ratio requires a panel_refinement interval.")
    if panel_refinement is not None:
        if (not isinstance(panel_refinement, tuple) or len(panel_refinement) != 2
                or any(type(v) not in (int, float) or not math.isfinite(v) for v in panel_refinement)
                or not 0 <= panel_refinement[0] < panel_refinement[1] <= 1):
            raise ValueError("panel_refinement must be a finite (start, end) tuple with 0 <= start < end <= 1.")
    return code


def run_case(executable: Path, code: str, reynolds: float, alpha_deg: float,
             output_dir: Path, *, panels: int = 160, iterations: int = 200,
             timeout_s: float = 30, points_per_side: int = 81, continuation: bool = False,
             panel_refinement: tuple | None = None, dump_flow: bool = False,
             refined_area_density_ratio: float = .2) -> dict:
    code = validate_case(code, reynolds, alpha_deg, panels=panels,
                         iterations=iterations, timeout_s=timeout_s, points_per_side=points_per_side,
                         continuation=continuation, panel_refinement=panel_refinement, dump_flow=dump_flow,
                         refined_area_density_ratio=refined_area_density_ratio)
    refined_area_density_ratio = float(refined_area_density_ratio)
    executable = Path(executable).resolve(strict=True)
    if not executable.is_file():
        raise ValueError("XFOIL executable must be a file.")
    output_dir = Path(output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=False)
    geometry = dat_text(code, points_per_side)
    settings = {"solver_sha256": hashlib.sha256(executable.read_bytes()).hexdigest(),
                "panels": panels, "iterations": iterations, "timeout_s": timeout_s,
                "mach": 0.0, "ncrit": 9.0, "xtr_top": 1.0, "xtr_bottom": 1.0,
                "points_per_side": points_per_side, "trailing_edge": "finite", "protocol_version": 8,
                "panel_refinement": panel_refinement, "refined_area_density_ratio": refined_area_density_ratio if panel_refinement else None,
                "dump_flow": dump_flow,
                "initialization": "alpha-continuation" if continuation else "cold",
                "continuation_max_step_deg": 1.0 if continuation else None,
                "coordinate_newline": "LF", "coordinate_decimal_places": 10}
    config_id = hashlib.sha256(json.dumps(settings, sort_keys=True).encode()).hexdigest()
    geometry_hash = hashlib.sha256(geometry.encode("ascii")).hexdigest()
    inputs = {"geometry_hash": geometry_hash, "reynolds": float(reynolds),
              "alpha_deg": float(alpha_deg), "solver_config_id": config_id}
    case_id = hashlib.sha256(json.dumps(inputs, sort_keys=True).encode()).hexdigest()
    # Keep seeds distinguishable from the target at saved-alpha precision (0.001 deg).
    steps = math.ceil(abs(alpha_deg))
    seed_angles = [float(alpha_deg) * i / steps for i in range(steps)] if continuation and abs(alpha_deg) > .00102 else []
    # PPAR needs two blank lines: apply changed paneling, then leave its menu.
    refinement_commands = ([f"R {refined_area_density_ratio}", f"XT {panel_refinement[0]} {panel_refinement[1]}",
                            f"XB {panel_refinement[0]} {panel_refinement[1]}"] if panel_refinement else [])
    flow_commands = ["DUMP boundary_layer.txt", "CPWR pressure.txt"] if dump_flow else []
    script = "\n".join(["PLOP", "G", "", "LOAD airfoil.dat", "PPAR", f"N {panels}", *refinement_commands, "", "",
                        "OPER", "TYPE 1", f"VISC {reynolds}", "MACH 0", f"ITER {iterations}",
                        "VPAR", "N 9", "XTR 1 1", "", "PACC", "polar.txt", "",
                        *[f"ALFA {angle}" for angle in seed_angles],
                        f"ALFA {alpha_deg}", *flow_commands, "PACC", "", "QUIT", ""])
    (output_dir / "airfoil.dat").write_text(geometry, encoding="ascii", newline="\n")
    (output_dir / "input.in").write_text(script, encoding="ascii", newline="\n")
    (output_dir / "settings.json").write_text(json.dumps(settings, indent=2), encoding="utf-8")
    result = {"attempt_id": uuid.uuid4().hex, "case_id": case_id, "designation": code,
              "geometry_id": geometry_hash, "geometry_group_id": geometry_hash,
              "reynolds": float(reynolds), "alpha_deg": float(alpha_deg), "mach": 0.0,
              "solver_config_id": config_id, "attempt_number": 1, "return_code": None,
              "run_state": "nonconverged", "failure_reason": "No saved converged point at requested alpha.",
              "raw_output_path": str(output_dir / "solver.log"), "accepted": False,
              "acceptance_reason": "", "returned_alpha_deg": None, "CL": None, "CD": None,
              "initialization_angles_deg": seed_angles, "initialization_converged_angles_deg": [],
              "initialization_complete": None}
    started = time.perf_counter()
    with (output_dir / "solver.log").open("w", encoding="utf-8") as log:
        try:
            process = subprocess.run([str(executable)], input=script, text=True, stdout=log,
                                     stderr=subprocess.STDOUT, cwd=output_dir, timeout=timeout_s,
                                     creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            result["return_code"] = process.returncode
            if process.returncode:
                result.update(run_state="process_error", failure_reason=f"Solver exited with {process.returncode}.")
            elif (output_dir / "polar.txt").is_file():
                polar_text = (output_dir / "polar.txt").read_text(encoding="utf-8")
                validate_polar_settings(polar_text, code, reynolds)
                point = parse_polar(polar_text, alpha_deg)
                saved_seeds = [angle for angle in seed_angles if parse_polar(polar_text, angle) is not None]
                result["initialization_converged_angles_deg"] = saved_seeds
                result["initialization_complete"] = len(saved_seeds) == len(seed_angles) if seed_angles else None
                if point:
                    result.update(point, run_state="success", accepted=True, failure_reason="",
                                  acceptance_reason="Saved polar matches requested geometry/settings; unique finite point with positive viscous drag.")
        except subprocess.TimeoutExpired:
            result.update(run_state="timeout", failure_reason=f"Solver exceeded {timeout_s} seconds.")
        except OSError as error:
            result.update(run_state="process_error", failure_reason=str(error))
        except (ValueError, UnicodeError) as error:
            result.update(run_state="parse_error", failure_reason=str(error))
    result["elapsed_s"] = time.perf_counter() - started
    (output_dir / "result.json").write_text(json.dumps(result, indent=2, allow_nan=False), encoding="utf-8")
    return result
