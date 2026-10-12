"""Fixed numerical-verification study. Observed sensitivity is not an error bound."""

import csv
import json
from pathlib import Path

from .pilot import run_pilot, validate_config, write_csv


def compare_attempts(baseline: Path, variant: Path, name: str) -> list[dict]:
    def key(row):
        return row["designation"], float(row["reynolds"]), float(row["alpha_deg"])

    with baseline.open(newline="", encoding="utf-8") as stream:
        baseline_rows = {key(row): row for row in csv.DictReader(stream)}
    with variant.open(newline="", encoding="utf-8") as stream:
        variants = list(csv.DictReader(stream))
    pairs = []
    for row in variants:
        if key(row) not in baseline_rows:
            raise ValueError("A variant case has no matching baseline design/condition.")
        base = baseline_rows[key(row)]
        accepted = base["accepted"] == row["accepted"] == "True"
        pairs.append({"comparison": name, "designation": row["designation"],
                      "reynolds": float(row["reynolds"]), "alpha_deg": float(row["alpha_deg"]),
                      "baseline_state": base["run_state"], "variant_state": row["run_state"],
                      "both_accepted": accepted,
                      "delta_CL": float(row["CL"]) - float(base["CL"]) if accepted else None,
                      "delta_CD": float(row["CD"]) - float(base["CD"]) if accepted else None})
    return pairs


def summarize_comparison(pairs: list[dict]) -> dict:
    accepted = [row for row in pairs if row["both_accepted"]]
    return {"compared": len(pairs), "both_accepted": len(accepted),
            "max_abs_delta_CL": max((abs(row["delta_CL"]) for row in accepted), default=None),
            "max_abs_delta_CD": max((abs(row["delta_CD"]) for row in accepted), default=None)}


def run_study(config: dict, executable: Path, output_dir: Path) -> dict:
    config = validate_config(config)
    if (config["panels"], config["iterations"], config["points_per_side"]) != (160, 200, 81):
        raise ValueError("Study protocol requires baseline panels=160, iterations=200, points_per_side=81.")
    executable = Path(executable).resolve(strict=True)
    if not executable.is_file():
        raise ValueError("XFOIL executable must be a file.")
    output_dir = Path(output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=False)
    corners = config | {"reynolds": sorted({min(config["reynolds"]), max(config["reynolds"])}),
                        "alpha_deg": sorted({min(config["alpha_deg"]), max(config["alpha_deg"])}), "panels": 240}
    batches = {f"panels-{panels:03d}": config | {"panels": panels} for panels in (80, 160, 240)}
    batches |= {"coordinates-161": corners | {"points_per_side": 161},
                "iterations-400": corners | {"iterations": 400}}
    (output_dir / "study_plan.json").write_text(json.dumps({"protocol_version": 1, "batches": batches,
        "purpose": "Numerical and domain diagnostic only; not a training-data release or physical validation",
        "precision": {"saved_CL_step": .0001, "saved_CD_step": .00001, "coordinate_step": 1e-10},
        "acceptance_thresholds": "Not frozen; sensitivity differences are not certified error bounds"}, indent=2), encoding="utf-8")
    summaries = {}
    for name, batch in batches.items():
        summaries[name] = run_pilot(batch, executable, output_dir / name)
        print(f"{name}: {summaries[name]['accepted']}/{summaries[name]['attempted']} accepted", flush=True)
    comparisons = {}
    rows = []
    for name, baseline, variant in [("panels-80-to-160", "panels-080", "panels-160"),
                                     ("panels-160-to-240", "panels-160", "panels-240"),
                                     ("coordinates-81-to-161", "panels-240", "coordinates-161"),
                                     ("iterations-200-to-400", "panels-240", "iterations-400")]:
        pairs = compare_attempts(output_dir / baseline / "attempts.csv", output_dir / variant / "attempts.csv", name)
        comparisons[name] = summarize_comparison(pairs)
        rows.extend(pairs)
    write_csv(output_dir / "comparisons.csv", rows, list(rows[0]))
    summary = {"batches": summaries, "comparisons": comparisons,
               "attempted": sum(value["attempted"] for value in summaries.values()),
               "accepted": sum(value["accepted"] for value in summaries.values())}
    summary["failed"] = summary["attempted"] - summary["accepted"]
    (output_dir / "study_summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False), encoding="utf-8")
    return summary
