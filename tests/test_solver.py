import json
import hashlib
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from capstone.solver import parse_polar, run_case


POLAR = """XFOIL Version 6.99
 Calculated polar for: NACA 2412
 1 1 Reynolds number fixed          Mach number fixed
 xtrf =   1.000 (top)        1.000 (bottom)
 Mach =   0.000     Re =     1.000 e 6     Ncrit =   9.000
 alpha CL CD CDp CM Top_Xtr Bot_Xtr
 ----- ------ ------- ------- ------ ------ ------
 4.000 0.7168 0.00700 0.00234 -0.0566 0.3858 0.9999
"""


class PolarTests(unittest.TestCase):
    def test_returns_only_the_requested_converged_polar_point(self):
        result = parse_polar(POLAR, 4.0)
        self.assertEqual(result, {"returned_alpha_deg": 4.0, "CL": 0.7168, "CD": 0.007})
        self.assertIsNone(parse_polar(POLAR, 3.0))

    def test_empty_polar_means_no_converged_point(self):
        self.assertIsNone(parse_polar(POLAR.rsplit("\n", 2)[0] + "\n", 4.0))

    def test_iteration_output_is_not_a_polar(self):
        with self.assertRaises(ValueError):
            parse_polar("a = 4.000 CL = 0.7168 CD = 0.00700", 4.0)

    def test_invalid_or_ambiguous_rows_are_rejected(self):
        for text in [POLAR.replace("0.00700", "nan"),
                     POLAR.replace("0.00700", "-0.001"),
                     POLAR + POLAR.splitlines()[-1] + "\n",
                     POLAR.replace("0.7168", "********")]:
            with self.subTest(text=text), self.assertRaises(ValueError):
                parse_polar(text, 4.0)


class RunnerTests(unittest.TestCase):
    def test_high_panel_counts_are_explicit_and_bounded_by_verified_capacity(self):
        def solver(*args, **kwargs):
            (kwargs["cwd"] / "polar.txt").write_text(POLAR)
            return subprocess.CompletedProcess(args[0], 0)
        with tempfile.TemporaryDirectory() as folder, patch("capstone.solver.subprocess.run", solver):
            root = Path(folder)
            low = run_case(Path(sys.executable), "2412", 1e6, 4, root / "low", panels=240)
            for count in (272, 320, 400, 480, 494):
                path = root / str(count)
                result = run_case(Path(sys.executable), "2412", 1e6, 4, path, panels=count)
                self.assertTrue(result["accepted"])
                self.assertIn(f"N {count}\n\n\nOPER", (path / "input.in").read_text())
                self.assertEqual(json.loads((path / "settings.json").read_text())["panels"], count)
                self.assertEqual(result["geometry_id"], low["geometry_id"])
                self.assertNotEqual(result["solver_config_id"], low["solver_config_id"])
            for count in (79, 495, 500, True, 320.0):
                with self.assertRaises(ValueError):
                    run_case(Path(sys.executable), "2412", 1e6, 4, root / "invalid", panels=count)
            self.assertFalse((root / "invalid").exists())

    def test_local_density_ratio_changes_commands_and_identity_and_is_validated(self):
        def solver(*args, **kwargs):
            (kwargs["cwd"] / "polar.txt").write_text(POLAR)
            return subprocess.CompletedProcess(args[0], 0)
        with tempfile.TemporaryDirectory() as folder, patch("capstone.solver.subprocess.run", solver):
            root = Path(folder)
            base = run_case(Path(sys.executable), "2412", 1e6, 4, root / "base", panel_refinement=(.005, .02))
            dense = run_case(Path(sys.executable), "2412", 1e6, 4, root / "dense", panel_refinement=(.005, .02), refined_area_density_ratio=1.0)
            stronger = run_case(Path(sys.executable), "2412", 1e6, 4, root / "stronger", panel_refinement=(.005, .02), refined_area_density_ratio=4.0)
            self.assertTrue(dense["accepted"])
            self.assertIn("R 1.0\nXT 0.005 0.02\nXB 0.005 0.02", (root / "dense" / "input.in").read_text())
            self.assertEqual(json.loads((root / "dense" / "settings.json").read_text())["refined_area_density_ratio"], 1.0)
            self.assertEqual(base["geometry_id"], dense["geometry_id"])
            self.assertNotEqual(base["solver_config_id"], dense["solver_config_id"])
            self.assertIn("R 4.0\n", (root / "stronger" / "input.in").read_text())
            self.assertTrue(stronger["accepted"])
            self.assertNotEqual(stronger["solver_config_id"], dense["solver_config_id"])
            for ratio in [0, -1, 4.1, True, "1", float('nan'), float('inf')]:
                with self.assertRaises(ValueError):
                    run_case(Path(sys.executable), "2412", 1e6, 4, root / "invalid", panel_refinement=(.005, .02), refined_area_density_ratio=ratio)
            with self.assertRaises(ValueError):
                run_case(Path(sys.executable), "2412", 1e6, 4, root / "invalid", refined_area_density_ratio=1.0)
            self.assertFalse((root / "invalid").exists())

    def test_local_panel_refinement_and_flow_exports_are_explicit(self):
        def solver(*args, **kwargs):
            script = kwargs["input"]
            self.assertIn("R 0.2\nXT 0.0 0.05\nXB 0.0 0.05\n\n\nOPER", script)
            self.assertIn("ALFA 4\nDUMP boundary_layer.txt\nCPWR pressure.txt", script)
            (kwargs["cwd"] / "polar.txt").write_text(POLAR)
            return subprocess.CompletedProcess(args[0], 0)
        with tempfile.TemporaryDirectory() as folder, patch("capstone.solver.subprocess.run", solver):
            root = Path(folder)
            result = run_case(Path(sys.executable), "2412", 1e6, 4, root / "refined", panel_refinement=(0.0, .05), dump_flow=True)
            self.assertTrue(result["accepted"])
            settings = json.loads((root / "refined" / "settings.json").read_text())
            self.assertEqual(settings["panel_refinement"], [0, .05])
            self.assertTrue(settings["dump_flow"])
            for invalid in [(0, 0), (-.1, .2), (0, 2), (0, float('nan')), (True, .5), (0,), "0 .1"]:
                with self.assertRaises(ValueError):
                    run_case(Path(sys.executable), "2412", 1e6, 4, root / "invalid", panel_refinement=invalid)
            with self.assertRaises(ValueError):
                run_case(Path(sys.executable), "2412", 1e6, 4, root / "invalid", dump_flow=1)
            self.assertFalse((root / "invalid").exists())

    def test_continuation_records_seed_coverage_and_only_accepts_the_target(self):
        def solver(*args, **kwargs):
            header = "\n".join(POLAR.splitlines()[:-1]) + "\n"
            row = POLAR.splitlines()[-1]
            (kwargs["cwd"] / "polar.txt").write_text(header + row.replace("4.000", "0.000") + "\n" + row + "\n")
            return subprocess.CompletedProcess(args[0], 0)
        with tempfile.TemporaryDirectory() as folder, patch("capstone.solver.subprocess.run", solver):
            root = Path(folder)
            warm = run_case(Path(sys.executable), "2412", 1e6, 4, root / "warm", continuation=True)
            cold = run_case(Path(sys.executable), "2412", 1e6, 4, root / "cold")
            missing = run_case(Path(sys.executable), "2412", 1e6, 6, root / "missing", continuation=True)
            self.assertTrue(warm["accepted"])
            self.assertEqual(warm["returned_alpha_deg"], 4)
            self.assertEqual(warm["initialization_angles_deg"], [0, 1, 2, 3])
            self.assertEqual(warm["initialization_converged_angles_deg"], [0])
            self.assertFalse(warm["initialization_complete"])
            self.assertIsNone(cold["initialization_complete"])
            self.assertNotEqual(warm["case_id"], cold["case_id"])
            self.assertFalse(missing["accepted"])
            self.assertIsNone(missing["CL"])

    def test_fractional_negative_continuation_and_zero_angle_control(self):
        def solver(*args, **kwargs):
            angles = [float(line.split()[1]) for line in kwargs["input"].splitlines() if line.startswith("ALFA ")]
            expected = [0, -2.5 / 3, -5 / 3, -2.5] if angles[-1] == -2.5 else [0]
            self.assertEqual(angles, expected)
            header = "\n".join(POLAR.splitlines()[:-1]) + "\n"
            row = POLAR.splitlines()[-1]
            (kwargs["cwd"] / "polar.txt").write_text(header + "\n".join(row.replace("4.000", f"{angle:.3f}") for angle in angles) + "\n")
            return subprocess.CompletedProcess(args[0], 0)
        with tempfile.TemporaryDirectory() as folder, patch("capstone.solver.subprocess.run", solver):
            root = Path(folder)
            negative = run_case(Path(sys.executable), "2412", 1e6, -2.5, root / "negative", continuation=True)
            zero = run_case(Path(sys.executable), "2412", 1e6, 0, root / "zero", continuation=True)
            self.assertTrue(negative["initialization_complete"])
            self.assertTrue(negative["accepted"])
            self.assertEqual(zero["initialization_angles_deg"], [])
            self.assertIsNone(zero["initialization_complete"])
            for invalid in [1, "yes", None]:
                with self.assertRaises(ValueError):
                    run_case(Path(sys.executable), "2412", 1e6, 4, root / "invalid", continuation=invalid)
            self.assertFalse((root / "invalid").exists())

    def test_continuation_avoids_seed_aliasing_at_saved_angle_precision(self):
        def solver(*args, **kwargs):
            angles = [float(line.split()[1]) for line in kwargs["input"].splitlines() if line.startswith("ALFA ")]
            header = "\n".join(POLAR.splitlines()[:-1]) + "\n"
            row = POLAR.splitlines()[-1]
            (kwargs["cwd"] / "polar.txt").write_text(header + "\n".join(row.replace("4.000", f"{angle:.3f}") for angle in angles) + "\n")
            return subprocess.CompletedProcess(args[0], 0)
        with tempfile.TemporaryDirectory() as folder, patch("capstone.solver.subprocess.run", solver):
            for alpha in [1.0001, -1.0001, .0001]:
                result = run_case(Path(sys.executable), "2412", 1e6, alpha, Path(folder) / str(alpha), continuation=True)
                self.assertTrue(result["accepted"])
                path = result["initialization_angles_deg"] + [alpha]
                self.assertTrue(all(abs(b-a) <= 1 for a, b in zip(path, path[1:])))

    def test_coordinate_resolution_is_recorded_and_changes_geometry_identity(self):
        def solver(*args, **kwargs):
            (kwargs["cwd"] / "polar.txt").write_text(POLAR)
            return subprocess.CompletedProcess(args[0], 0)
        with tempfile.TemporaryDirectory() as folder, patch("capstone.solver.subprocess.run", solver):
            root = Path(folder)
            coarse = run_case(Path(sys.executable), "2412", 1e6, 4, root / "coarse")
            fine = run_case(Path(sys.executable), "2412", 1e6, 4, root / "fine", points_per_side=161)
            self.assertNotEqual(coarse["geometry_id"], fine["geometry_id"])
            self.assertEqual(len((root / "fine" / "airfoil.dat").read_text().splitlines()), 322)
            self.assertEqual(json.loads((root / "fine" / "settings.json").read_text())["points_per_side"], 161)
            with self.assertRaises(ValueError):
                run_case(Path(sys.executable), "2412", 1e6, 4, root / "invalid", points_per_side=True)
            self.assertFalse((root / "invalid").exists())

    def test_mismatched_polar_conditions_are_rejected(self):
        for before, after in [("NACA 2412", "NACA 0012"), ("1.000 e 6", "0.500 e 6"),
                              ("Mach =   0.000", "Mach =   0.100"), ("Ncrit =   9.000", "Ncrit =   5.000"),
                              ("1.000 (top)", "0.100 (top)"), ("1 1 Reynolds", "2 1 Reynolds")]:
            def solver(*args, **kwargs):
                (kwargs["cwd"] / "polar.txt").write_text(POLAR.replace(before, after))
                return subprocess.CompletedProcess(args[0], 0)
            with self.subTest(after=after), tempfile.TemporaryDirectory() as folder:
                with patch("capstone.solver.subprocess.run", solver):
                    result = run_case(Path(sys.executable), "2412", 1e6, 4, Path(folder) / "case")
                self.assertFalse(result["accepted"])
                self.assertEqual(result["run_state"], "parse_error")

    def test_success_preserves_inputs_and_accepts_only_the_saved_polar(self):
        def solver(*args, **kwargs):
            (kwargs["cwd"] / "polar.txt").write_text(POLAR)
            return subprocess.CompletedProcess(args[0], 0)

        with tempfile.TemporaryDirectory() as folder, patch("capstone.solver.subprocess.run", solver):
            path = Path(folder) / "attempt"
            result = run_case(Path(sys.executable), "2412", 1_000_000, 4.0, path)
            self.assertTrue(result["accepted"])
            self.assertEqual(result["CL"], 0.7168)
            self.assertEqual(json.loads((path / "result.json").read_text()), result)
            self.assertTrue((path / "airfoil.dat").is_file())
            self.assertEqual(result["geometry_id"], hashlib.sha256((path / "airfoil.dat").read_bytes()).hexdigest())
            self.assertTrue((path / "input.in").is_file())
            with self.assertRaises(FileExistsError):
                run_case(Path(sys.executable), "2412", 1_000_000, 4.0, path)

    def test_no_polar_is_nonconverged_and_never_a_zero_label(self):
        with tempfile.TemporaryDirectory() as folder, patch("capstone.solver.subprocess.run") as solver:
            solver.return_value.returncode = 0
            result = run_case(Path(sys.executable), "0012", 1_000_000, 4, Path(folder) / "run")
            self.assertEqual(result["run_state"], "nonconverged")
            self.assertFalse(result["accepted"])
            self.assertIsNone(result["CL"])

    def test_timeout_and_execution_errors_are_preserved(self):
        for error, state in [(subprocess.TimeoutExpired("xfoil", 1), "timeout"),
                             (OSError("cannot start"), "process_error")]:
            with self.subTest(state=state), tempfile.TemporaryDirectory() as folder:
                with patch("capstone.solver.subprocess.run", side_effect=error):
                    path = Path(folder) / "run"
                    result = run_case(Path(sys.executable), "0012", 1_000_000, 4, path)
                self.assertEqual(result["run_state"], state)
                self.assertFalse(result["accepted"])
                self.assertTrue((path / "solver.log").is_file())

    def test_nonzero_exit_and_bad_polar_are_not_accepted(self):
        def solver(*args, **kwargs):
            (kwargs["cwd"] / "polar.txt").write_text(POLAR.replace("0.00700", "nan"))
            return subprocess.CompletedProcess(args[0], 0)

        with tempfile.TemporaryDirectory() as folder, patch("capstone.solver.subprocess.run", solver):
            result = run_case(Path(sys.executable), "0012", 1_000_000, 4, Path(folder) / "bad")
            self.assertEqual(result["run_state"], "parse_error")
        with tempfile.TemporaryDirectory() as folder, patch("capstone.solver.subprocess.run") as failed:
            failed.return_value.returncode = 1
            result = run_case(Path(sys.executable), "0012", 1_000_000, 4, Path(folder) / "failed")
            self.assertEqual(result["run_state"], "process_error")

    def test_invalid_operating_conditions_fail_before_writing(self):
        with tempfile.TemporaryDirectory() as folder:
            for reynolds, alpha in [(float("nan"), 0), (1e6, float("inf")), (1e6, 15), (0, 4)]:
                path = Path(folder) / "not_created"
                with self.assertRaises(ValueError):
                    run_case(Path(sys.executable), "0012", reynolds, alpha, path)
                self.assertFalse(path.exists())


if __name__ == "__main__":
    unittest.main()
