import csv
import json
import hashlib
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from capstone.pilot import run_pilot, validate_config


CONFIG = {"naca_codes": ["0012", "2412"], "reynolds": [1_000_000],
          "alpha_deg": [4], "panels": 160, "iterations": 200, "timeout_s": 30}


class PilotTests(unittest.TestCase):
    def test_optional_coordinate_resolution_and_invalid_counts(self):
        self.assertEqual(validate_config(CONFIG)["points_per_side"], 81)
        self.assertEqual(validate_config(CONFIG | {"points_per_side": 161})["points_per_side"], 161)
        for count in [2, 202, 81.5, True]:
            with self.subTest(count=count), self.assertRaises(ValueError):
                validate_config(CONFIG | {"points_per_side": count})

    def test_rejects_bad_configuration_before_any_solver_work(self):
        for change in [{"naca_codes": ["0012", "0312"]}, {"alpha_deg": [float("nan")]},
                       {"reynolds": []}, {"iterations": True}, {"extra": 1}]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                validate_config(CONFIG | change)

    def test_batch_preserves_failures_and_only_exports_accepted_labels(self):
        calls = 0

        def solver(*args, **kwargs):
            nonlocal calls
            calls += 1
            if calls == 1:
                (kwargs["cwd"] / "polar.txt").write_text(
                    "Calculated polar for: NACA 0012\n"
                    "1 1 Reynolds number fixed Mach number fixed\n"
                    "xtrf = 1.000 (top) 1.000 (bottom)\n"
                    "Mach = 0.000 Re = 1.000 e 6 Ncrit = 9.000\n"
                    "alpha CL CD CDp CM Top_Xtr Bot_Xtr\n"
                    "----- ------ ------- ------- ------ ------ ------\n"
                    "4.000 0.7168 0.00700 0.00234 -0.0566 0.3858 0.9999\n")
            return subprocess.CompletedProcess(args[0], 0)

        with tempfile.TemporaryDirectory() as folder, patch("capstone.solver.subprocess.run", solver):
            path = Path(folder) / "pilot"
            summary = run_pilot(CONFIG, Path(sys.executable), path)
            self.assertEqual((summary["attempted"], summary["accepted"], summary["failed"]), (2, 1, 1))
            with (path / "attempts.csv").open(newline="") as stream:
                attempts = list(csv.DictReader(stream))
            with (path / "labels.csv").open(newline="") as stream:
                labels = list(csv.DictReader(stream))
            self.assertEqual(len(attempts), 2)
            self.assertEqual(len(labels), 1)
            self.assertEqual(attempts[1]["CL"], "")
            self.assertEqual(len({row["geometry_group_id"] for row in attempts}), 2)
            self.assertTrue(json.loads((path / "manifest.json").read_text())["code_sha256"])
            with (path / "geometry.csv").open(newline="") as stream:
                for row in csv.DictReader(stream):
                    geometry_file = path / "geometry" / (row["designation"] + ".dat")
                    self.assertEqual(row["geometry_id"], hashlib.sha256(geometry_file.read_bytes()).hexdigest())
            with self.assertRaises(FileExistsError):
                run_pilot(CONFIG, Path(sys.executable), path)


if __name__ == "__main__":
    unittest.main()
