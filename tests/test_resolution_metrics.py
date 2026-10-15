import math
import tempfile
import unittest
from pathlib import Path

from tools.resolution_metrics import measure_exports


HEADER = "# s x y Ue/Vinf Dstar Theta Cf H"
SURFACE = [
    [0, .9, .1, 1, .002, .001, .001, 2],
    [1, .6, .5, 1.2, .002, .001, -.001, 4],
    [2, 0, .5, 0, .002, .001, .001, 2],
    [3, 0, -.3, -1.3, .002, .001, -.002, 3],
    [4, .6, .5, -1, .002, .001, .001, 2],
]
WAKE = [
    [4.0001, 1, 0, 900, .002, .001, 0, 900],
    [4.0501, 1.03, .04, 900, .002, .001, 0, 900],
    [5.0001, 1.09, .12, 900, .002, .001, 0, 900],
]


class ResolutionMetricsTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.case = Path(self.temporary.name)

    def exports(self, surface=None, wake=None, extended=False):
        surface = SURFACE if surface is None else surface
        wake = WAKE if wake is None else wake
        suffix = " CD CT" if extended else ""
        records = [" ".join(map(str, row)) + (" 0 0" if extended else "")
                   for row in surface + wake]
        (self.case / "boundary_layer.txt").write_text(HEADER + suffix + "\n" + "\n".join(records))
        (self.case / "pressure.txt").write_text("# x y Cp\n" + "\n".join(
            f"{row[1]} {row[2]} 0" for row in surface))
        (self.case / "surface.txt").write_text("\n".join(
            f"{row[1]:.6f} {row[2]:.6f}" for row in surface))

    def measure(self, point=None, surface_nodes=5, wake_nodes=3):
        return measure_exports(self.case, surface_nodes, wake_nodes, {} if point is None else point)

    def test_known_euclidean_lengths_and_wake_arclength_are_separate(self):
        # Surface segment lengths are .5, .6, .8, 1 by 3-4-5 triangles.
        # Wake XY segments are .05 and .1; the saved s span is exactly 1.
        self.exports()
        result = self.measure()
        self.assertEqual(result["surface"]["nodes"], 5)
        self.assertAlmostEqual(result["surface"]["spacing_xy_min"], .5)
        self.assertAlmostEqual(result["surface"]["spacing_xy_max"], 1)
        self.assertAlmostEqual(result["surface"]["terminal_panel_xy_mean"], .75)
        self.assertEqual(result["wake"]["nodes"], 3)
        self.assertAlmostEqual(result["wake"]["first_spacing_xy"], .05)
        self.assertAlmostEqual(result["wake"]["spacing_xy_min"], .05)
        self.assertAlmostEqual(result["wake"]["spacing_xy_max"], .1)
        self.assertAlmostEqual(result["wake"]["first_spacing_s"], .05)
        self.assertAlmostEqual(result["wake"]["length_s"], 1)
        self.assertEqual(result["wake"]["endpoint"], {"s": 5.0001, "x": 1.09, "y": .12})
        self.assertEqual(result["wake"]["nominal_length_chords"], 1)
        # Wake Ue/Hk of 900 cannot contaminate the surface flow summary.
        self.assertAlmostEqual(result["flow"]["upper"]["max_velocity_step"], .2)
        self.assertEqual(result["flow"]["upper"]["max_hk_drop"], 2)
        self.assertAlmostEqual(result["flow"]["lower"]["max_velocity_step"], .3)

    def test_surface_spacing_uses_psav_precision(self):
        self.exports()
        (self.case / "surface.txt").write_text(".900004 .100003\n.6 .5\n0 .5\n0 -.3\n.6 .5\n")
        result = self.measure()
        self.assertAlmostEqual(result["surface"]["spacing_xy_min"], math.hypot(.300004, .399997))
        self.assertNotEqual(result["surface"]["spacing_xy_min"], .5)

    def test_historical_loaded_chord_does_not_become_operative_wake_target(self):
        self.exports()
        (self.case / "solver.log").write_text("LE x,y = 0 0 | Chord = 1.10000\nTE x,y = 1 0\nLE x,y = 0 0 | Chord = 1.25000\n")
        wake = self.measure()["wake"]
        self.assertEqual(wake["loaded_chord_printed"], 1.25)
        self.assertIsNone(wake["target_length_s"])
        self.assertIsNone(wake["length_residual_s"])
        self.assertIn("not exported", wake["length_target_reason"])

    def test_missing_saved_chord_does_not_assume_unit_actual_length(self):
        self.exports()
        wake = self.measure()["wake"]
        self.assertIsNone(wake["target_length_s"])
        self.assertIsNone(wake["length_residual_s"])
        self.assertIsNone(wake["loaded_chord_printed"])

    def test_first_wake_arclength_may_equal_surface_end(self):
        first = WAKE[0][:]
        first[0] = SURFACE[-1][0]
        self.exports(wake=[first] + WAKE[1:])
        self.assertEqual(self.measure()["wake"]["start_s"], 4)

    def test_transition_raw_x_proxy_uses_each_side_flow_order(self):
        # Upper contour runs from TE to LE; physical flow runs in reverse.
        # Values outside [.2,.23] upper / [.4,.43] lower dwarf those inside.
        surface = [
            [0, .24, .01, 20, .002, .001, .001, 20],
            [1, .23, .01, 1.5, .002, .001, .001, 2],
            [2, .21, .01, 1.2, .002, .001, .001, 4],
            [3, .2, .01, 1, .002, .001, .001, 5],
            [4, .19, .01, 20, .002, .001, .001, 20],
            [5, .39, -.01, -20, .002, .001, .001, 20],
            [6, .4, -.01, -1, .002, .001, .001, 5],
            [7, .41, -.01, -1.4, .002, .001, -.001, 4.5],
            [8, .43, -.01, -1.5, .002, .001, .001, 2],
            [9, .44, -.01, -20, .002, .001, .001, 20],
        ]
        wake = [[10, 1, 0, 1, .002, .001, 0, 2],
                [10.05, 1.05, 0, 1, .002, .001, 0, 2],
                [11, 2, 0, 1, .002, .001, 0, 2]]
        self.exports(surface, wake)
        result = self.measure({"Top_Xtr": .2, "Bot_Xtr": .4}, surface_nodes=10)
        upper = result["transition_window_proxy"]["upper"]
        lower = result["transition_window_proxy"]["lower"]
        self.assertEqual(upper["surface_nodes"], 3)
        self.assertAlmostEqual(upper["max_velocity_step"], .3)
        self.assertEqual(upper["velocity_step_x"], [.21, .23])
        self.assertEqual(upper["max_hk_drop"], 2)
        self.assertEqual(upper["hk_drop_x"], [.21, .23])
        self.assertEqual(lower["surface_nodes"], 3)
        self.assertAlmostEqual(lower["max_velocity_step"], .4)
        self.assertEqual(lower["velocity_step_x"], [.4, .41])
        self.assertEqual(lower["max_hk_drop"], 2.5)
        self.assertEqual(lower["hk_drop_x"], [.41, .43])
        self.assertEqual(lower["negative_cf_nodes"], 1)

    def test_missing_transition_is_null_and_single_node_has_no_step(self):
        self.exports()
        result = self.measure({"Top_Xtr": .9})
        self.assertIsNone(result["transition_window_proxy"]["lower"]["transition_x_over_chord"])
        self.assertIsNone(result["transition_window_proxy"]["lower"]["surface_nodes"])
        self.assertEqual(result["transition_window_proxy"]["upper"]["surface_nodes"], 1)
        self.assertIsNone(result["transition_window_proxy"]["upper"]["max_velocity_step"])
        self.assertIsNone(result["transition_window_proxy"]["upper"]["max_hk_drop"])

    def test_transition_coordinate_transform_is_explicitly_unresolved(self):
        self.exports()
        result = self.measure({"Top_Xtr": .2})
        proxy = result["transition_window_proxy"]
        self.assertEqual(proxy["coordinate_state"], "unresolved_fitted_chord_transform")
        self.assertEqual(proxy["width_raw_x"], .03)
        self.assertEqual(proxy["upper"]["transition_x_over_chord"], .2)
        self.assertEqual(proxy["upper"]["raw_x_proxy_range"], [.2, .23])
        self.assertNotIn("transition_window", result)
        self.assertNotIn("width_chords", proxy)
        self.assertNotIn("transition_x", proxy["upper"])
        self.assertNotIn("x_range", proxy["upper"])

    def test_proxy_steps_do_not_bridge_nodes_outside_raw_x_window(self):
        # Physical flow order is reverse contour order for this upper side.
        # The four selected nodes form three blocks; only Ue 3.2 -> 3.4 is
        # an original adjacent pair, with Ue step .2 and Hk drop 1.
        surface = [
            [0, .00916, .01, 5.7, .002, .001, .001, 1],
            [1, .05, .01, 3.5, .002, .001, .001, 4],
            [2, .01, .01, 3.4, .002, .001, .001, 6],
            [3, .00916, .01, 3.2, .002, .001, .001, 7],
            [4, .05, .01, 1.1, .002, .001, .001, 8],
            [5, .00916, .01, 1, .002, .001, .001, 10],
        ]
        wake = [[5, 1, 0, 1, .002, .001, 0, 2],
                [5.05, 1.05, 0, 1, .002, .001, 0, 2],
                [6, 2, 0, 1, .002, .001, 0, 2]]
        self.exports(surface, wake)
        upper = self.measure({"Top_Xtr": .00916}, surface_nodes=6)["transition_window_proxy"]["upper"]
        self.assertEqual(upper["surface_nodes"], 4)
        self.assertAlmostEqual(upper["max_velocity_step"], .2)
        self.assertEqual(upper["velocity_step_x"], [.00916, .01])
        self.assertEqual(upper["max_hk_drop"], 1)
        self.assertEqual(upper["hk_drop_x"], [.00916, .01])

    def test_disjoint_proxy_nodes_have_count_but_no_adjacent_step(self):
        surface = [
            [0, .00916, .01, 5.7, .002, .001, .001, 1],
            [1, .05, .01, 3.5, .002, .001, .001, 4],
            [2, .00916, .01, 3.2, .002, .001, .001, 7],
            [3, .05, .01, 1.1, .002, .001, .001, 8],
            [4, .00916, .01, 1, .002, .001, .001, 10],
        ]
        self.exports(surface)
        upper = self.measure({"Top_Xtr": .00916})["transition_window_proxy"]["upper"]
        self.assertEqual(upper["surface_nodes"], 3)
        self.assertIsNone(upper["max_velocity_step"])
        self.assertIsNone(upper["velocity_step_x"])
        self.assertIsNone(upper["max_hk_drop"])
        self.assertIsNone(upper["hk_drop_x"])

    def test_all_ten_dump_columns_are_checked(self):
        self.exports(extended=True)
        self.assertEqual(self.measure()["wake"]["nodes"], 3)
        path = self.case / "boundary_layer.txt"
        lines = path.read_text().splitlines()
        lines[-1] = lines[-1].rsplit(" ", 1)[0] + " nan"
        path.write_text("\n".join(lines))
        with self.assertRaises(ValueError):
            self.measure()

    def test_missing_extra_and_wrong_wake_counts_fail(self):
        for wake in (WAKE[:-1], [], WAKE + [[6, 2, 0, 1, .002, .001, 0, 2]]):
            with self.subTest(wake_nodes=len(wake)):
                self.exports(wake=wake)
                with self.assertRaises(ValueError):
                    self.measure()
        self.exports()
        with self.assertRaises(ValueError):
            self.measure(wake_nodes=4)
        with self.assertRaises(ValueError):
            self.measure(surface_nodes=4, wake_nodes=4)

    def test_nonfinite_or_malformed_wake_rows_fail(self):
        variants = [WAKE[0][:-1], WAKE[0] + [0], WAKE[0][:]]
        variants[-1][7] = float("inf")
        for first in variants:
            with self.subTest(first=first):
                self.exports(wake=[first] + WAKE[1:])
                with self.assertRaises(ValueError):
                    self.measure()

    def test_wake_cf_and_arclength_order_are_validated(self):
        for index, value in ((0, 4.0501), (6, .001)):
            first = WAKE[0][:]
            first[index] = value
            self.exports(wake=[first] + WAKE[1:])
            with self.assertRaises(ValueError):
                self.measure()

    def test_malformed_headers_pressure_mismatch_and_psav_fail(self):
        replacements = [
            ("boundary_layer.txt", "# s x y wrong\n"),
            ("pressure.txt", "# x y Cp\n.8 .1 0\n.6 .5 0\n0 .5 0\n0 -.3 0\n.6 .5 0\n"),
            ("surface.txt", "NACA header\n.9 .1\n.6 .5\n0 .5\n0 -.3\n.6 .5\n"),
            ("surface.txt", ".9 .1\n.6 .5\n0 .5\n0 -.3\n"),
            ("surface.txt", ".9 .1\n.6 .5\n0 .5\n0 -.3\n.6 .5\n1 0\n"),
            ("surface.txt", ".9 .1\n.6 .5\n0 .5\n0 -.3\nnan .5\n"),
            ("surface.txt", ".9 .1\n.6 .5\n0 .5\n0 -.3\n.61 .5\n"),
        ]
        for name, text in replacements:
            with self.subTest(name=name, text=text):
                self.exports()
                (self.case / name).write_text(text)
                with self.assertRaises(ValueError):
                    self.measure()

    def test_report_records_saved_output_rounding_without_accuracy_label(self):
        self.exports()
        result = self.measure()
        rounding = result["export_rounding"]
        self.assertEqual(rounding["psav_xy_decimal_places"], 6)
        self.assertEqual(rounding["dump_s_xy_ue_decimal_places"], 5)
        self.assertEqual(rounding["dump_hk_decimal_places"], 3)
        self.assertEqual(rounding["polar_CL_decimal_places"], 4)
        self.assertEqual(rounding["polar_CD_decimal_places"], 5)
        self.assertEqual(rounding["dump_s_difference_radius"], .00001)
        self.assertEqual(rounding["dump_ue_difference_radius"], .00001)
        self.assertEqual(rounding["dump_hk_difference_radius"], .001)
        self.assertAlmostEqual(rounding["dump_xy_distance_radius"], math.sqrt(2) * .00001)
        self.assertAlmostEqual(rounding["psav_xy_distance_radius"], math.sqrt(2) * .000001)
        self.assertNotIn("accepted", result)
        self.assertNotIn("accuracy", result)


if __name__ == "__main__":
    unittest.main()
