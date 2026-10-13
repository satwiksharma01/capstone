import csv
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from capstone.panelstudy import run_panel_study


class PanelStudyTests(unittest.TestCase):
    def test_fixed_study_preserves_failures_and_keeps_export_diagnostics_separate(self):
        calls = []

        def case(executable, code, reynolds, alpha, output, **settings):
            study = output.parent.parent
            self.assertTrue((study / "study_plan.json").is_file())
            manifest = json.loads((study / "manifest.json").read_text())
            for name, expected in manifest["code_sha256"].items():
                self.assertEqual(hashlib.sha256((study / "source_snapshot" / name).read_bytes()).hexdigest(), expected)
            self.assertEqual(settings["iterations"], 200)
            self.assertEqual(settings["points_per_side"], 81)
            self.assertEqual(settings["timeout_s"], 15)
            self.assertFalse(settings["continuation"])
            self.assertTrue(settings["dump_flow"])
            calls.append((code, reynolds, alpha, settings["panels"], settings["panel_refinement"]))
            output.mkdir()
            failed = ((code == "6208" and settings["panel_refinement"] is None)
                      or (code == "0012" and alpha == -4 and settings["panel_refinement"] == (0.0, .15)))
            if alpha == -4 and code == "0012":
                pass  # A saved polar can exist even when the diagnostic export is missing.
            elif alpha == 4 and code == "0012" and reynolds == 500_000:
                (output / "boundary_layer.txt").write_text("malformed export")
                (output / "pressure.txt").write_text("malformed export")
            else:
                panels = settings["panels"]
                rows = [f"{i*.01:.2f} {i/(panels-1):.6f} .1 {1 if i < panels//2 else -1} .001 .0001 .001 1.4"
                        for i in range(panels)]
                (output / "boundary_layer.txt").write_text("# s x y Ue/Vinf Dstar Theta Cf H\n" + "\n".join(rows))
                (output / "pressure.txt").write_text("# x y Cp\n" + "\n".join(f"{i/(panels-1):.6f} .1 -.1" for i in range(panels)))
            return {"designation": code, "reynolds": reynolds, "alpha_deg": alpha,
                    "run_state": "nonconverged" if failed else "success", "accepted": not failed,
                    "CL": None if failed else .5, "CD": None if failed else .01}

        with tempfile.TemporaryDirectory() as folder, patch("capstone.panelstudy.run_case", case):
            output = Path(folder) / "study"
            summary = run_panel_study(Path(sys.executable), output)
            self.assertEqual(summary["target_attempts"], 78)
            self.assertEqual(summary["accepted"], 68)
            self.assertEqual(summary["failed"], 10)
            self.assertEqual(len(set(calls)), 78)
            self.assertEqual(len(summary["batches"]), 6)
            self.assertEqual(len(summary["comparisons"]), 7)
            self.assertEqual(summary["comparisons"]["default-to-front005-160"]["recovered"], 4)
            self.assertEqual(summary["comparisons"]["default-to-front005-160"]["lost"], 0)
            self.assertEqual(summary["comparisons"]["default-to-front015-240"]["lost"], 1)
            self.assertEqual(summary["flow_diagnostic_states"], {"missing": 4, "invalid": 6, "valid": 58, "unconverged": 10})
            plan = json.loads((output / "study_plan.json").read_text())
            self.assertEqual(plan["target_attempts"], 78)
            self.assertEqual(plan["profiles"], {"default": None, "front005": [0, .05], "front015": [0, .15]})
            with (output / "default-160" / "attempts.csv").open(newline="") as stream:
                attempts = list(csv.DictReader(stream))
            with (output / "default-160" / "labels.csv").open(newline="") as stream:
                labels = list(csv.DictReader(stream))
            self.assertEqual(len(attempts), 13)
            self.assertEqual(len(labels), 9)
            self.assertEqual(next(r for r in attempts if r["accepted"] == "False")["CD"], "")
            self.assertEqual(labels[0]["accepted"], "True")
            missing = json.loads((output / "default-160" / "case_0001" / "flow.json").read_text())
            invalid = json.loads((output / "default-160" / "case_0002" / "flow.json").read_text())
            failed = json.loads((output / "default-160" / "case_0006" / "flow.json").read_text())
            for result in (missing, invalid, failed):
                self.assertIsNone(result["summary"])
            self.assertTrue(invalid["reason"])
            with self.assertRaises(FileExistsError):
                run_panel_study(Path(sys.executable), output)

    def test_cli_routes_panel_study_without_a_configuration_file(self):
        from capstone.__main__ import main
        with patch("sys.argv", ["capstone", "panel-study", "--output", "new-study"]), \
                patch("capstone.__main__.run_panel_study", return_value={"target_attempts": 78}) as runner:
            self.assertEqual(main(), 0)
            runner.assert_called_once_with(Path("tools/xfoil/xfoil.exe"), Path("new-study"))
