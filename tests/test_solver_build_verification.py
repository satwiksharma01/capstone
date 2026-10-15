"""Compiler-boundary selfcheck for the fixed 42-attempt build experiment."""

import json
import io
from contextlib import redirect_stdout
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.run_solver_build_verification import BUILDS, run_verification, verification_plan


POLAR = """XFOIL Version 6.99
 Calculated polar for: NACA 2412
 1 1 Reynolds number fixed          Mach number fixed
 xtrf =   1.000 (top)        1.000 (bottom)
 Mach =   0.000     Re =     1.000 e 6     Ncrit =   9.000
 alpha CL CD CDp CM Top_Xtr Bot_Xtr
 ----- ------ ------- ------- ------ ------ ------
 4.000 0.7168 0.00700 0.00234 -0.0566 0.3858 0.9999
"""


class VerificationBoundaryTests(unittest.TestCase):
    def test_controlled_targets_use_the_repaired_build(self):
        self.assertEqual(BUILDS["controlled_dp"], "tools/xfoil/source-builds/controlled-dp-a-003/xfoil.exe")

    def test_controlled_followup_excludes_unchanged_baseline_checks(self):
        cases = verification_plan(controlled_only=True)
        self.assertEqual(len(cases), 26)
        self.assertEqual({case["build"] for case in cases}, {"controlled_dp"})
        self.assertEqual(sum(case["purpose"] == "invalid_wake_command" for case in cases), 12)

    def test_fixed_plan_has_exact_groups_and_preserves_verbatim_wake_commands(self):
        plan = verification_plan()
        self.assertEqual(len(plan), 42)
        self.assertEqual(len({row["target_id"] for row in plan}), 42)
        self.assertEqual(sum(row["purpose"] == "matched_build_comparison" for row in plan), 20)
        invalid = [row for row in plan if row["purpose"] == "invalid_wake_command"]
        self.assertEqual([row["wake_token"] for row in invalid],
                         ["", "2", "513", "-1", "/", "1,2", "2*64", "64.5", "64 65", "+", "64.0", "2147483648"])
        for row in invalid:
            self.assertIn("\nWN " + row["wake_token"] + "\n", row["input_script"])
        switch = next(row for row in plan if row["purpose"] == "wake_reinitialization")
        self.assertIn("WN 36\nPACC\npolar_first.txt\n\nALFA 4", switch["input_script"])
        self.assertIn("PACC\nWN 128\nPACC\npolar.txt\n\nALFA 4", switch["input_script"])
        self.assertNotIn("WAK ", switch["input_script"])
        self.assertIn("PLOP\nG\n\n", switch["input_script"])

    def test_frozen_evidence_precedes_solver_and_failures_never_become_zero_labels(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for path in BUILDS.values():
                executable = root / path
                executable.parent.mkdir(parents=True, exist_ok=True)
                executable.write_bytes(path.encode())
            output = root / "experiment"
            calls = []

            def solver(command, **kwargs):
                self.assertTrue((output / "study_plan.json").is_file())
                self.assertTrue((output / "manifest.json").is_file())
                self.assertTrue((output / "source_snapshot/tools/run_solver_build_verification.py").is_file())
                settings = json.loads((kwargs["cwd"] / "settings.json").read_text())
                calls.append(settings["target_id"])
                if len(calls) == 1:
                    raise subprocess.TimeoutExpired(command, kwargs["timeout"])
                purpose = settings["purpose"]
                if purpose == "invalid_wake_command":
                    kwargs["stdout"].write("WN: Expected one integer wake-node count.\nSTOP 1\n")
                    return subprocess.CompletedProcess(command, 1)
                if purpose == "unsupported_command":
                    kwargs["stdout"].write(' WN   command not recognized.  Type a "?" for list\n')
                text = POLAR.replace("NACA 2412", "NACA " + settings["designation"])
                reynolds = settings["reynolds"] / 1_000_000
                text = text.replace("1.000 e 6", f"{reynolds:.3f} e 6")
                text = text.replace("4.000 0.7168", f'{settings["alpha_deg"]:.3f} 0.7168')
                (kwargs["cwd"] / "polar.txt").write_text(text)
                if purpose == "wake_reinitialization":
                    (kwargs["cwd"] / "polar_first.txt").write_text(text)
                return subprocess.CompletedProcess(command, 0)

            with patch("tools.run_solver_build_verification.subprocess.run", solver), redirect_stdout(io.StringIO()):
                summary = run_verification(output, root)
            self.assertEqual(len(calls), 42)
            rows = [json.loads(line) for line in (output / "attempts.jsonl").read_text().splitlines()]
            self.assertEqual(rows[0]["run_state"], "timeout")
            self.assertIsNone(rows[0]["CL"])
            self.assertIsNone(rows[0]["CD"])
            unsupported = next(row for row in rows if row["purpose"] == "unsupported_command")
            self.assertFalse(unsupported["accepted"])
            self.assertIsNone(unsupported["CL"])
            self.assertIsNotNone(unsupported["observed_point"])
            self.assertEqual(unsupported["diagnostic_outcome"], "expected_unsupported")
            self.assertEqual(sum(row["diagnostic_outcome"] == "expected_rejection" for row in rows), 12)
            self.assertEqual(summary["training_gate"], "blocked")
            self.assertEqual(summary["numerical_accuracy_gate"], "unresolved")
            self.assertFalse((output / "labels.csv").exists())
            with self.assertRaises(FileExistsError):
                run_verification(output, root)
            self.assertEqual(len(calls), 42)


if __name__ == "__main__":
    unittest.main()
