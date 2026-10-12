import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from capstone.diagnostics import run_initialization_study


class InitializationStudyTests(unittest.TestCase):
    def test_fixed_study_preserves_targets_seeds_and_failures_separately(self):
        def case(executable, code, reynolds, alpha, output, **settings):
            output.mkdir(parents=True)
            warm = settings["continuation"]
            failed = code == "6208" and not warm
            seeds = list(range(int(abs(alpha)))) if warm else []
            return {"designation": code, "reynolds": reynolds, "alpha_deg": alpha,
                    "run_state": "nonconverged" if failed else "success", "accepted": not failed,
                    "CL": None if failed else .5, "CD": None if failed else .01,
                    "initialization_angles_deg": seeds,
                    "initialization_converged_angles_deg": seeds,
                    "initialization_complete": True if seeds else None}
        with tempfile.TemporaryDirectory() as folder, patch("capstone.diagnostics.run_case", case):
            output = Path(folder) / "study"
            summary = run_initialization_study(Path(sys.executable), output)
            self.assertEqual(summary["target_attempts"], 52)
            self.assertEqual(summary["seed_commands"], 112)
            self.assertEqual(summary["failed"], 8)
            self.assertEqual(summary["comparisons"]["cold-to-continuation-160"]["recovered"], 4)
            self.assertEqual(summary["comparisons"]["cold-to-continuation-160"]["recovered_with_complete_path"], 3)
            with (output / "cold-160" / "attempts.csv").open(newline="") as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual(len(rows), 13)
            self.assertEqual(next(row for row in rows if row["accepted"] == "False")["CD"], "")
            self.assertEqual(json.loads((output / "study_plan.json").read_text())["target_attempts"], 52)
            self.assertTrue(json.loads((output / "manifest.json").read_text())["code_sha256"])
            with self.assertRaises(FileExistsError):
                run_initialization_study(Path(sys.executable), output)
