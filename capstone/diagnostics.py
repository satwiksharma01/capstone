"""Fixed cold/continuation diagnostic; results do not authorize training labels."""

import csv
import hashlib
import json
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path

from .pilot import write_csv
from .solver import run_case
from .study import compare_attempts, summarize_comparison


CASES = [
    ("0012", 500_000, -4), ("0012", 500_000, 4), ("4415", 1_000_000, -4),
    ("0008", 500_000, 10), ("2618", 1_000_000, 0), ("6208", 500_000, -4),
    ("6208", 500_000, 0), ("6208", 1_000_000, -4), ("6208", 2_000_000, -4),
    ("6618", 500_000, -4), ("0008", 1_000_000, 10),
    ("0012", 1_000_000, 4), ("2412", 1_000_000, 4),
]


def run_initialization_study(executable: Path, output_dir: Path) -> dict:
    executable = Path(executable).resolve(strict=True)
    if not executable.is_file():
        raise ValueError("XFOIL executable must be a file.")
    output_dir = Path(output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=False)
    plan = {"protocol_version": 1, "cases": CASES, "panels": [160, 240],
            "iterations": 200, "points_per_side": 81, "timeout_s": 15,
            "initialization": ["cold", "alpha-continuation"], "continuation_max_step_deg": 1,
            "target_attempts": 52, "seed_commands": 112,
            "selection": "Nine verification-001 240-panel failures, two largest panel differences, two controls",
            "purpose": "Initialization sensitivity diagnostic; no automatic retry or training release"}
    (output_dir / "study_plan.json").write_text(json.dumps(plan, indent=2), encoding="utf-8")
    manifest = {"started_utc": datetime.now(timezone.utc).isoformat(), "python": sys.version,
                "platform": platform.platform(), "solver_sha256": hashlib.sha256(executable.read_bytes()).hexdigest(),
                "plan_sha256": hashlib.sha256((output_dir / "study_plan.json").read_bytes()).hexdigest(),
                "code_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                                for p in sorted(Path(__file__).parent.glob("*.py"))}}
    (output_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    batches, batch_results, all_results = {}, {}, []
    for panels in (160, 240):
        for continuation in (False, True):
            name = f"{'continuation' if continuation else 'cold'}-{panels}"
            batch = output_dir / name
            batch.mkdir()
            results = []
            with (batch / "attempts.csv").open("w", newline="", encoding="utf-8") as stream:
                writer = None
                for index, (code, reynolds, alpha) in enumerate(CASES, 1):
                    result = run_case(executable, code, reynolds, alpha, batch / f"case_{index:04d}",
                                      panels=panels, iterations=200, points_per_side=81,
                                      timeout_s=15, continuation=continuation)
                    results.append(result)
                    if writer is None:
                        writer = csv.DictWriter(stream, fieldnames=list(result))
                        writer.writeheader()
                    writer.writerow(result)
                    stream.flush()
            write_csv(batch / "labels.csv", [r for r in results if r["accepted"]], list(results[0]))
            all_results.extend(results)
            batch_results[name] = results
            batches[name] = {"attempted": len(results), "accepted": sum(r["accepted"] for r in results),
                             "complete_paths": sum(r["initialization_complete"] is True for r in results)}
            print(f"{name}: {batches[name]['accepted']}/{len(results)} accepted", flush=True)
    comparisons, comparison_rows = {}, []
    for name, base, variant in [
        ("cold-to-continuation-160", "cold-160", "continuation-160"),
        ("cold-to-continuation-240", "cold-240", "continuation-240"),
        ("cold-panels-160-to-240", "cold-160", "cold-240"),
        ("continuation-panels-160-to-240", "continuation-160", "continuation-240"),
    ]:
        pairs = compare_attempts(output_dir / base / "attempts.csv", output_dir / variant / "attempts.csv", name)
        info = summarize_comparison(pairs)
        if name.startswith("cold-to-continuation"):
            warm = {(r["designation"], r["reynolds"], r["alpha_deg"]): r for r in batch_results[variant]}
            recovered = [p for p in pairs if p["baseline_state"] != "success" and p["variant_state"] == "success"]
            info["recovered"] = len(recovered)
            info["recovered_with_complete_path"] = sum(warm[(p["designation"], p["reynolds"], p["alpha_deg"])]["initialization_complete"] is True for p in recovered)
            info["lost"] = sum(p["baseline_state"] == "success" and p["variant_state"] != "success" for p in pairs)
        comparisons[name] = info
        comparison_rows.extend(pairs)
    write_csv(output_dir / "comparisons.csv", comparison_rows, list(comparison_rows[0]))
    summary = {"batches": batches, "comparisons": comparisons, "target_attempts": len(all_results),
               "accepted": sum(r["accepted"] for r in all_results),
               "seed_commands": sum(len(r["initialization_angles_deg"]) for r in all_results),
               "saved_seed_points": sum(len(r["initialization_converged_angles_deg"]) for r in all_results)}
    summary["failed"] = summary["target_attempts"] - summary["accepted"]
    (output_dir / "study_summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False), encoding="utf-8")
    return summary
