"""Bounded high-resolution sensitivity and initialization checks; training stays blocked."""

import argparse
import csv
import hashlib
import json
import platform
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from capstone.solver import run_case


def run_study(executable: Path, output_dir: Path) -> dict:
    executable = Path(executable).resolve(strict=True)
    if not executable.is_file():
        raise ValueError("XFOIL executable must be a file.")
    cases = [("0008", 1_000_000, 10, 480), ("2412", 1_000_000, 4, 480),
             ("6208", 500_000, -4, 400), ("6208", 1_000_000, -4, 400)]
    targets = ([(case[:3], case[3], iterations, points, False, kind)
                for case in cases for iterations, points, kind in ((400, 81, "iterations"), (200, 161, "coordinates"))]
               + [(case[:3], 480, 200, 81, True, "initialization") for case in cases[2:]])
    assert len(targets) == len({target[:5] for target in targets}) == 10, "Expected 10 unique targets."
    refinement, density_ratio = (.005, .02), 1.0
    output_dir = Path(output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=False)
    plan = {"protocol_version": 1, "targets": targets,
            "target_fields": ["case", "panels", "iterations", "points_per_side", "continuation", "study_kind"],
            "case_fields": ["designation", "reynolds", "alpha_deg"], "target_attempts": 10,
            "panel_refinement_upper": refinement, "panel_refinement_lower": refinement,
            "refined_area_density_ratio": density_ratio, "timeout_s": 30, "base_timeout_s": 15,
            "mach": 0.0, "ncrit": 9.0, "xtr_top": 1.0, "xtr_bottom": 1.0, "dump_flow": True,
            "training_gate": "blocked", "acceptance_criteria_changed": False,
            "selection": "NACA 0008 and NACA 2412 highest tested panel level 480; NACA 6208 highest converged base level 400",
            "purpose": "Iteration, coordinate and initialization diagnostics; no training release or numerical error-bound claim",
            "comparison_limit": "All followup targets use a 30-second timeout instead of the base 15 seconds. Iteration and coordinate comparisons therefore also change timeout and have distinct configuration identities.",
            "continuation_limit": "Warm 480-panel NACA 6208 attempts test initialization after cold failures; preserve all seed evidence and base failures. Recovered convergence would not establish accuracy.",
            "mesh_interpretation": "All targets are in the source 36-node wake-capped family; measure actual surface resolution",
            "transfer_limit": "The selected NACA 0008 interval remains an unverified transfer to NACA 6208"}
    plan_path = output_dir / "study_plan.json"
    plan_path.write_text(json.dumps(plan, indent=2), encoding="utf-8")
    root = Path(__file__).resolve().parents[1]
    source = output_dir / "source_snapshot"
    hashes = {}
    for path in sorted([*root.joinpath("capstone").glob("*.py"), Path(__file__).resolve()]):
        relative = path.relative_to(root)
        snapshot = source / relative
        snapshot.parent.mkdir(parents=True, exist_ok=True)
        content = path.read_bytes()
        snapshot.write_bytes(content)
        hashes[relative.as_posix()] = hashlib.sha256(content).hexdigest()
    manifest = {"started_utc": datetime.now(timezone.utc).isoformat(), "python": sys.version,
                "platform": platform.platform(), "solver_path": str(executable),
                "solver_sha256": hashlib.sha256(executable.read_bytes()).hexdigest(),
                "plan_sha256": hashlib.sha256(plan_path.read_bytes()).hexdigest(),
                "code_sha256": hashes, "source_snapshot": "source_snapshot"}
    (output_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    results, attempt_ids = [], set()
    with (output_dir / "attempts.csv").open("w", newline="", encoding="utf-8") as stream, \
            (output_dir / "labels.csv").open("w", newline="", encoding="utf-8") as labels:
        writer = None
        for index, ((code, reynolds, alpha), panels, iterations, points, continuation, kind) in enumerate(targets, 1):
            result = run_case(executable, code, reynolds, alpha, output_dir / f"case_{index:04d}",
                              panels=panels, iterations=iterations, points_per_side=points, timeout_s=30,
                              continuation=continuation, panel_refinement=refinement, dump_flow=True,
                              refined_area_density_ratio=density_ratio)
            assert result["attempt_id"] not in attempt_ids, "Duplicate solver attempt identity."
            attempt_ids.add(result["attempt_id"])
            row = result | {"study_kind": kind, "panels": panels, "iterations": iterations,
                            "points_per_side": points, "continuation": continuation, "density_ratio": density_ratio}
            results.append(row)
            if writer is None:
                writer = csv.DictWriter(stream, fieldnames=list(row))
                label_writer = csv.DictWriter(labels, fieldnames=list(row))
                writer.writeheader()
                label_writer.writeheader()
            writer.writerow(row)
            if row["accepted"]:
                label_writer.writerow(row)
            stream.flush()
            labels.flush()
    summary = {"target_attempts": len(results), "accepted": sum(r["accepted"] for r in results),
               "run_states": dict(Counter(r["run_state"] for r in results)), "training_gate": "blocked"}
    summary["failed"] = summary["target_attempts"] - summary["accepted"]
    (output_dir / "study_summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False), encoding="utf-8")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--xfoil", type=Path, default=Path("tools/xfoil/xfoil.exe"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(run_study(args.xfoil, args.output), indent=2))


if __name__ == "__main__":
    main()
