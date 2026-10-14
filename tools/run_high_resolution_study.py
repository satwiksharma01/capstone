"""Bounded high-resolution diagnostic; numerical accuracy and training remain gated."""

import argparse
import csv
import hashlib
import itertools
import json
import platform
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from capstone.pilot import write_csv
from capstone.solver import run_case


def run_study(executable: Path, output_dir: Path) -> dict:
    executable = Path(executable).resolve(strict=True)
    if not executable.is_file():
        raise ValueError("XFOIL executable must be a file.")
    cases = [("0008", 1_000_000, 10), ("6208", 500_000, -4),
             ("6208", 1_000_000, -4), ("2412", 1_000_000, 4)]
    panels = [240, 272, 320, 400, 480]
    refinement = (.005, .02)
    targets = list(itertools.product(cases, panels))
    assert len(targets) == len(set(targets)) == 20, "Fixed study must contain 20 unique targets."
    output_dir = Path(output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=False)
    plan = {"protocol_version": 1, "cases": cases, "panels": panels, "density_ratio": 1.0,
            "panel_refinement_upper": refinement, "panel_refinement_lower": refinement,
            "iterations": 200, "points_per_side": 81, "timeout_s": 15, "initialization": "cold",
            "mach": 0.0, "ncrit": 9.0, "xtr_top": 1.0, "xtr_bottom": 1.0,
            "dump_flow": True, "target_attempts": 20, "training_gate": "blocked",
            "selection": "NACA 0008 transition-sensitive case, unstable NACA 6208 cases and NACA 2412 control",
            "purpose": "Diagnostic resolution study; no training release or numerical accuracy bound",
            "mesh_interpretation": "Measure actual local spacing and exported node counts; requested density does not establish refinement",
            "wake_capped_panels": [320, 400, 480],
            "wake_interpretation": "The source wake count reaches its 36-node cap at N >= 280; 272 to 320 is not pure surface refinement. Treat 320, 400 and 480 as a separate wake-capped family.",
            "transfer_limit": "The selected NACA 0008 interval is an unverified transfer to NACA 6208, not an established mesh prescription"}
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
    with (output_dir / "attempts.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = None
        for index, ((code, reynolds, alpha), panel_count) in enumerate(targets, 1):
            result = run_case(executable, code, reynolds, alpha, output_dir / f"case_{index:04d}",
                              panels=panel_count, iterations=200, points_per_side=81, timeout_s=15,
                              continuation=False, panel_refinement=refinement, dump_flow=True,
                              refined_area_density_ratio=1.0)
            assert result["attempt_id"] not in attempt_ids, "Duplicate solver attempt identity."
            attempt_ids.add(result["attempt_id"])
            row = result | {"panels": panel_count, "density_ratio": 1.0}
            results.append(row)
            if writer is None:
                writer = csv.DictWriter(stream, fieldnames=list(row))
                writer.writeheader()
            writer.writerow(row)
            stream.flush()
    write_csv(output_dir / "labels.csv", [r for r in results if r["accepted"]], list(results[0]))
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
