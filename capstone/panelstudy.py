"""Fixed panel-placement diagnostic; sensitivity is not an error bound."""

import csv
import hashlib
import json
import platform
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from .diagnostics import CASES
from .flow import parse_surface_exports, summarize_surface
from .pilot import write_csv
from .solver import run_case
from .study import compare_attempts, summarize_comparison


def run_panel_study(executable: Path, output_dir: Path) -> dict:
    executable = Path(executable).resolve(strict=True)
    if not executable.is_file():
        raise ValueError("XFOIL executable must be a file.")
    output_dir = Path(output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=False)
    profiles = {"default": None, "front005": (0.0, .05), "front015": (0.0, .15)}
    plan = {"protocol_version": 1, "cases": CASES, "panels": [160, 240], "profiles": profiles,
            "iterations": 200, "points_per_side": 81, "timeout_s": 15, "initialization": "cold",
            "mach": 0.0, "ncrit": 9.0, "xtr_top": 1.0, "xtr_bottom": 1.0,
            "refined_area_density_ratio": .2, "dump_flow": True, "target_attempts": 78,
            "profile_interpretation": "Front-region density redistribution; not uniformly denser nose spacing",
            "selection": "Same 13 cases as initialization-001; no case selection from new results",
            "purpose": "Panel density redistribution and global surface-gradient diagnostic; no training release",
            "interpretation": "Global gradients are neither post-transition pass tests nor error bounds"}
    (output_dir / "study_plan.json").write_text(json.dumps(plan, indent=2), encoding="utf-8")
    source = output_dir / "source_snapshot"
    source.mkdir()
    code_hashes = {}
    for path in sorted(Path(__file__).parent.glob("*.py")):
        content = path.read_bytes()
        (source / path.name).write_bytes(content)
        code_hashes[path.name] = hashlib.sha256(content).hexdigest()
    manifest = {"started_utc": datetime.now(timezone.utc).isoformat(), "python": sys.version,
                "platform": platform.platform(), "solver_path": str(executable),
                "solver_sha256": hashlib.sha256(executable.read_bytes()).hexdigest(),
                "plan_sha256": hashlib.sha256((output_dir / "study_plan.json").read_bytes()).hexdigest(),
                "code_sha256": code_hashes, "source_snapshot": "source_snapshot"}
    (output_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    batches, all_results, diagnostic_states = {}, [], Counter()
    for profile, refinement in profiles.items():
        for panels in (160, 240):
            name = f"{profile}-{panels}"
            batch = output_dir / name
            batch.mkdir()
            results, states = [], Counter()
            with (batch / "attempts.csv").open("w", newline="", encoding="utf-8") as stream:
                writer = None
                for index, (code, reynolds, alpha) in enumerate(CASES, 1):
                    case_dir = batch / f"case_{index:04d}"
                    result = run_case(executable, code, reynolds, alpha, case_dir, panels=panels,
                                      iterations=200, points_per_side=81, timeout_s=15,
                                      continuation=False, panel_refinement=refinement, dump_flow=True)
                    flow = {"diagnostic_state": "unconverged", "reason": result["run_state"], "summary": None}
                    if result["accepted"]:
                        paths = [case_dir / "boundary_layer.txt", case_dir / "pressure.txt"]
                        if not all(path.is_file() for path in paths):
                            flow.update(diagnostic_state="missing", reason="A required surface export is missing.")
                        else:
                            try:
                                rows = parse_surface_exports(*(p.read_text(encoding="utf-8") for p in paths), panels)
                                flow.update(diagnostic_state="valid", reason="Global surface gradients only.",
                                            summary=summarize_surface(rows))
                            except (OSError, ValueError, UnicodeError) as error:
                                flow.update(diagnostic_state="invalid", reason=str(error))
                    (case_dir / "flow.json").write_text(json.dumps(flow, indent=2, allow_nan=False), encoding="utf-8")
                    states[flow["diagnostic_state"]] += 1
                    results.append(result)
                    if writer is None:
                        writer = csv.DictWriter(stream, fieldnames=list(result))
                        writer.writeheader()
                    writer.writerow(result)
                    stream.flush()
            write_csv(batch / "labels.csv", [r for r in results if r["accepted"]], list(results[0]))
            all_results.extend(results)
            diagnostic_states.update(states)
            batches[name] = {"attempted": len(results), "accepted": sum(r["accepted"] for r in results),
                             "flow_diagnostic_states": dict(states)}
            print(f"{name}: {batches[name]['accepted']}/{len(results)} accepted", flush=True)
    comparisons, comparison_rows = {}, []
    specifications = [(f"default-to-{p}-{n}", f"default-{n}", f"{p}-{n}")
                      for p in ("front005", "front015") for n in (160, 240)]
    specifications += [(f"{p}-panels-160-to-240", f"{p}-160", f"{p}-240") for p in profiles]
    for name, base, variant in specifications:
        pairs = compare_attempts(output_dir / base / "attempts.csv", output_dir / variant / "attempts.csv", name)
        info = summarize_comparison(pairs)
        if name.startswith("default-to-"):
            info["recovered"] = sum(p["baseline_state"] != "success" and p["variant_state"] == "success" for p in pairs)
            info["lost"] = sum(p["baseline_state"] == "success" and p["variant_state"] != "success" for p in pairs)
        comparisons[name] = info
        comparison_rows.extend(pairs)
    write_csv(output_dir / "comparisons.csv", comparison_rows, list(comparison_rows[0]))
    summary = {"batches": batches, "comparisons": comparisons, "target_attempts": len(all_results),
               "accepted": sum(r["accepted"] for r in all_results),
               "flow_diagnostic_states": dict(diagnostic_states)}
    summary["failed"] = summary["target_attempts"] - summary["accepted"]
    (output_dir / "study_summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False), encoding="utf-8")
    return summary
