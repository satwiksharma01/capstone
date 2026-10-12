"""Small reproducible pilot batches, including an audit trail for rejected cases."""

import csv
import hashlib
import itertools
import json
import os
import platform
import statistics
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from .geometry import canonical_code, dat_text, parameters
from .solver import run_case, validate_case


def validate_config(config: dict) -> dict:
    keys = {"naca_codes", "reynolds", "alpha_deg", "panels", "iterations", "timeout_s"}
    if not isinstance(config, dict) or not keys <= set(config) <= keys | {"points_per_side"}:
        raise ValueError(f"Configuration requires {', '.join(sorted(keys))}; optional: points_per_side.")
    for key in ("naca_codes", "reynolds", "alpha_deg"):
        if not isinstance(config[key], list) or not config[key]:
            raise ValueError(f"{key} must be a nonempty list.")
    codes = [canonical_code(code) for code in config["naca_codes"]]
    options = {key: config[key] for key in ("panels", "iterations", "timeout_s")}
    options["points_per_side"] = config.get("points_per_side", 81)
    for code, reynolds, alpha in itertools.product(codes, config["reynolds"], config["alpha_deg"]):
        validate_case(code, reynolds, alpha, **options)
    normalized = config | {"naca_codes": codes, "points_per_side": options["points_per_side"]}
    for key in ("naca_codes", "reynolds", "alpha_deg"):
        if len(set(normalized[key])) != len(normalized[key]):
            raise ValueError(f"{key} contains duplicate cases or equivalent geometries.")
    return normalized


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def run_pilot(config: dict, executable: Path, output_dir: Path) -> dict:
    config = validate_config(config)
    executable = Path(executable).resolve(strict=True)
    if not executable.is_file():
        raise ValueError("XFOIL executable must be a file.")
    output_dir = Path(output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=False)
    manifest = {"started_utc": datetime.now(timezone.utc).isoformat(), "config": config,
                "config_sha256": hashlib.sha256(json.dumps(config, sort_keys=True).encode()).hexdigest(),
                "solver_path": str(executable),
                "solver_sha256": hashlib.sha256(executable.read_bytes()).hexdigest(),
                "python": sys.version, "platform": platform.platform(), "cpu_threads": os.cpu_count(),
                "timing_boundary": "solver process start through polar parsing; excludes geometry and file preparation",
                "code_sha256": {file.name: hashlib.sha256(file.read_bytes()).hexdigest()
                                for file in sorted(Path(__file__).parent.glob("*.py"))}}
    (output_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    geometry_dir = output_dir / "geometry"
    geometry_dir.mkdir()
    catalog = []
    for code in config["naca_codes"]:
        geometry = dat_text(code, config["points_per_side"])
        geometry_id = hashlib.sha256(geometry.encode("ascii")).hexdigest()
        m, p, t = parameters(code)
        (geometry_dir / f"{code}.dat").write_text(geometry, encoding="ascii", newline="\n")
        catalog.append({"designation": code, "geometry_id": geometry_id, "geometry_group_id": geometry_id,
                        "m": m, "p": p, "t": t, "points_per_side": config["points_per_side"], "trailing_edge": "finite",
                        "generator_sha256": manifest["code_sha256"]["geometry.py"]})
    write_csv(output_dir / "geometry.csv", catalog, list(catalog[0]))
    results = []
    options = {key: config[key] for key in ("panels", "iterations", "timeout_s", "points_per_side")}
    with (output_dir / "attempts.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = None
        for index, (code, reynolds, alpha) in enumerate(itertools.product(
                config["naca_codes"], config["reynolds"], config["alpha_deg"]), start=1):
            result = run_case(executable, code, reynolds, alpha,
                              output_dir / f"case_{index:04d}", **options)
            results.append(result)
            if writer is None:
                writer = csv.DictWriter(stream, fieldnames=list(result))
                writer.writeheader()
            writer.writerow(result)
            stream.flush()
    write_csv(output_dir / "labels.csv", [result for result in results if result["accepted"]], list(results[0]))
    accepted = sum(result["accepted"] for result in results)
    summary = {"attempted": len(results), "accepted": accepted, "failed": len(results) - accepted,
               "run_states": dict(Counter(result["run_state"] for result in results)),
               "median_case_elapsed_s": statistics.median(result["elapsed_s"] for result in results),
               "output_dir": str(output_dir), "completed_utc": datetime.now(timezone.utc).isoformat()}
    (output_dir / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary
