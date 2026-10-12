import csv
import tempfile
import unittest
from pathlib import Path

from capstone.pilot import write_csv
from capstone.study import compare_attempts, summarize_comparison


class StudyTests(unittest.TestCase):
    def test_pairs_by_design_and_condition_and_preserves_failed_comparisons(self):
        rows = [{"designation": "2412", "reynolds": 1e6, "alpha_deg": a,
                 "accepted": True, "run_state": "success", "CL": .7, "CD": .007} for a in [0, 4]]
        changed = [rows[1] | {"accepted": False, "run_state": "nonconverged", "CL": None, "CD": None},
                   rows[0] | {"CL": .701, "CD": .00702}]
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            write_csv(root / "base.csv", rows, list(rows[0]))
            write_csv(root / "changed.csv", changed, list(rows[0]))
            pairs = compare_attempts(root / "base.csv", root / "changed.csv", "panels")
            self.assertFalse(pairs[0]["both_accepted"])
            self.assertIsNone(pairs[0]["delta_CD"])
            self.assertEqual(pairs[0]["variant_state"], "nonconverged")
            summary = summarize_comparison(pairs)
            self.assertEqual((summary["compared"], summary["both_accepted"]), (2, 1))
            self.assertAlmostEqual(summary["max_abs_delta_CD"], .00002)

    def test_unmatched_conditions_and_missing_uncertainty_do_not_become_zero(self):
        row = {"designation": "2412", "reynolds": 1e6, "alpha_deg": 4,
               "accepted": False, "run_state": "timeout", "CL": None, "CD": None}
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            write_csv(root / "base.csv", [row], list(row))
            write_csv(root / "changed.csv", [row | {"alpha_deg": 5}], list(row))
            with self.assertRaises(ValueError):
                compare_attempts(root / "base.csv", root / "changed.csv", "panels")
            write_csv(root / "changed.csv", [row], list(row))
            summary = summarize_comparison(compare_attempts(root / "base.csv", root / "changed.csv", "panels"))
            self.assertIsNone(summary["max_abs_delta_CL"])
            self.assertIsNone(summary["max_abs_delta_CD"])


if __name__ == "__main__":
    unittest.main()
