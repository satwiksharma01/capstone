import math
import csv
import unittest
from pathlib import Path

from capstone.geometry import canonical_code, coordinates, parameters


class GeometryTests(unittest.TestCase):
    def test_matches_independent_published_coordinate_table(self):
        self.check_reference("pdas_naca4_reference.csv", 0.00000051)

    def test_matches_separate_high_precision_arithmetic(self):
        self.check_reference("naca4_decimal_reference.csv", 2e-14)

    def check_reference(self, name, tolerance):
        with (Path(__file__).parent / "fixtures" / name).open(newline="") as stream:
            for row in csv.DictReader(stream):
                points = coordinates(row["designation"], 7)
                i = {0.0: 0, 0.25: 2, 0.5: 3, 0.75: 4, 1.0: 6}[float(row["x_station"])]
                actual = (*points[6 - i], *points[6 + i])
                expected = tuple(float(row[key]) for key in ("xu", "yu", "xl", "yl"))
                with self.subTest(code=row["designation"], station=row["x_station"]):
                    for measured, reference in zip(actual, expected):
                        self.assertAlmostEqual(measured, reference, delta=tolerance)

    def test_symmetric_shapes_share_a_canonical_identity(self):
        self.assertEqual(canonical_code("0312"), "0012")
        self.assertEqual(coordinates("0312"), coordinates("0012"))

    def test_parameters_use_chord_fractions(self):
        self.assertEqual(parameters("2412"), (0.02, 0.4, 0.12))

    def test_symmetric_geometry_has_one_leading_edge_and_finite_trailing_edge(self):
        points = coordinates("0012", 101)
        self.assertEqual(len(points), 201)
        self.assertEqual(points[100], (0.0, 0.0))
        self.assertAlmostEqual(points[0][0], 1.0)
        self.assertAlmostEqual(points[0][1], 0.00126)
        for upper, lower in zip(points[:100], reversed(points[101:])):
            self.assertAlmostEqual(upper[0], lower[0])
            self.assertAlmostEqual(upper[1], -lower[1])
        self.assertAlmostEqual(2 * max(y for _, y in points), 0.12, delta=0.0001)

    def test_cambered_section_has_nonzero_camber(self):
        points = coordinates("2412", 101)
        self.assertGreater(max(y for _, y in points) + min(y for _, y in points), 0.02)
        self.assertTrue(all(math.isfinite(value) for point in points for value in point))

    def test_invalid_or_outside_study_geometries_are_rejected(self):
        for code in ["241", "24a2", "0000", "9912", "2012", "2419", "２４１２"]:
            with self.subTest(code=code), self.assertRaises(ValueError):
                coordinates(code)
        for count in [2, 81.5, True]:
            with self.subTest(count=count), self.assertRaises(ValueError):
                coordinates("0012", count)


if __name__ == "__main__":
    unittest.main()
