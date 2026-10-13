import unittest

from capstone.flow import parse_boundary_layer, parse_surface_exports, summarize_surface


class FlowTests(unittest.TestCase):
    def test_pressure_node_count_prevents_wake_rows_becoming_surface_nodes(self):
        bl = "# s x y Ue/Vinf Dstar Theta Cf H\n0 1 .01 1 1 1 1 2\n1 0 0 0 1 1 1 2\n2 1 -.01 -1 1 1 1 2\n3 2 0 -1 1 1 0 2"
        cp = "NACA 0012\nAlfa = 0\n# x y Cp\n1 .01 0\n0 0 1\n1 -.01 0\n"
        self.assertEqual(len(parse_surface_exports(bl, cp, 3)), 3)
        with self.assertRaises(ValueError):
            parse_surface_exports(bl, cp, 4)
        with self.assertRaises(ValueError):
            parse_surface_exports(bl, cp.replace('1 -.01', '1 -.02'), 3)

    def test_surface_order_sign_and_wake_exclusion(self):
        text = "# s x y Ue/Vinf Dstar Theta Cf H\n" + "\n".join([
            "0 1 .01 1 .004 .002 .001 2",
            "1 .5 .02 1.2 .008 .002 -.001 4",
            "2 .5 -.02 -1.3 .006 .002 -.002 3",
            "3 1 -.01 -1 .004 .002 .001 2",
            "4 2 0 -999 1 1 0 999"])
        surface = parse_boundary_layer(text, 4)
        info = summarize_surface(surface)
        self.assertEqual(len(surface), 4)
        self.assertEqual(info["upper"]["max_hk_drop"], 2)
        self.assertEqual(info["lower"]["max_hk_drop"], 1)
        self.assertAlmostEqual(info["upper"]["max_velocity_step"], .2)
        self.assertAlmostEqual(info["lower"]["max_velocity_step"], .3)
        self.assertEqual(info["upper"]["negative_cf_nodes"], 1)
        extended = text.splitlines()[0] + " CD CT\n" + "\n".join(line + " 0 0" for line in text.splitlines()[1:])
        self.assertEqual(parse_boundary_layer(extended, 4), surface)

    def test_bad_or_missing_surface_data_is_not_a_zero_error(self):
        for text in ["", "# wrong header\n0 0 0 0 0 0 0 0", "# s x y Ue/Vinf Dstar Theta Cf H\n0 0 0 nan 0 0 0 0\n1 1 1 1 1 1 1 1"]:
            with self.assertRaises(ValueError):
                parse_boundary_layer(text, 2)
        self.assertIsNone(summarize_surface([])["upper"]["max_hk_drop"])
