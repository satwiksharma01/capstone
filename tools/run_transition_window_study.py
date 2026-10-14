"""Exploratory transition-window mesh diagnostic; accuracy and training remain gated."""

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

from capstone.solver import run_case


def run_study(executable: Path, output_dir: Path) -> dict:
    executable = Path(executable).resolve(strict=True)
    if not executable.is_file():
        raise ValueError("XFOIL executable must be a file.")
    panels, density_ratios = [320, 400, 480], [1.0, 4.0]
    targets = list(itertools.product(panels, density_ratios))
    assert len(targets) == len(set(targets)) == 6, "Expected 6 unique targets."
    refinement = (.006, .014)
    output_dir = Path(output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=False)
    plan = {"protocol_version": 1, "case": ["0008", 1_000_000, 10],
            "case_fields": ["designation", "reynolds", "alpha_deg"], "target_attempts": 6,
            "panels": panels, "density_ratios": density_ratios,
            "panel_refinement_upper": refinement, "panel_refinement_lower": refinement,
            "iterations": 200, "points_per_side": 81, "timeout_s": 30, "initialization": "cold",
            "mach": 0.0, "ncrit": 9.0, "xtr_top": 1.0, "xtr_bottom": 1.0, "dump_flow": True,
            "training_gate": "blocked", "acceptance_criteria_changed": False,
            "selection": "Exploratory interval from audited NACA 0008 N=480 transition x=0.0088 and recovery around x=0.011 to 0.014",
            "purpose": "Measure response to a narrower local window; no numerical error-bound claim or training release",
            "interpretation_limit": "The window changes both sides and can redistribute or degrade other regions; this study supports no upper-only causal claim",
            "wake_interpretation": "All three panel levels belong to the source 36-node wake-capped family",
            "mesh_interpretation": "Measure actual local spacing and flow indicators; window or density settings alone establish no accuracy"}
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
        for index, (panel_count, density_ratio) in enumerate(targets, 1):
            result = run_case(executable, "0008", 1_000_000, 10, output_dir / f"case_{index:04d}",
                              panels=panel_count, iterations=200, points_per_side=81, timeout_s=30,
                              continuation=False, panel_refinement=refinement, dump_flow=True,
                              refined_area_density_ratio=density_ratio)
            assert result["attempt_id"] not in attempt_ids, "Duplicate solver attempt identity."
            attempt_ids.add(result["attempt_id"])
            row = result | {"panels": panel_count, "density_ratio": density_ratio}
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
