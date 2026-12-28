# Tests of the LineReach core: each test gives a function a case worked out by hand
# and checks the answer. The core needs no QGIS, so the tests need no QGIS either.
# Run from the tool folder:  <Python of QGIS> -m unittest discover -s tests -v

import sys
import unittest
from pathlib import Path

tool_folder = Path(__file__).resolve().parents[1]      # tests/ -> the tool folder
sys.path.insert(0, str(tool_folder))

import linereach_core as core

bands = core.read_bands(tool_folder / "config" / "distance_bands.csv")
urgency = core.read_urgency(tool_folder / "config" / "urgency_matrix.csv")


class TestDistanceBands(unittest.TestCase):

    def test_bands_file(self):
        self.assertEqual(len(bands), 5)
        self.assertEqual(bands[0].from_m, 0)
        self.assertIsNone(bands[-1].to_m)

    def test_band_boundaries(self):
        distances = [4.2, 10.0, 24.9, 25.0, 99.99, 100.0, 250.0]
        expected = [1, 2, 2, 3, 4, 5, 5]         # a band includes its lower boundary only
        self.assertEqual([core.band_for_distance(d, bands) for d in distances], expected)

    def test_negative_distance_has_no_band(self):
        self.assertIsNone(core.band_for_distance(-1.0, bands))

    def test_count_by_band(self):
        self.assertEqual(core.count_by_band([1, 1, 2, None]), {1: 2, 2: 1, None: 1})


class TestVoltage(unittest.TestCase):

    def test_two_circuits_take_the_highest(self):
        self.assertEqual(core.parse_voltage("30000;12000"), 30.0)

    def test_tag_that_is_not_a_number(self):
        with self.assertRaises(ValueError):
            core.parse_voltage("30 kV")

    def test_voltage_classes(self):
        voltages = [30, 132, 220, 400, 300]
        expected = ["01", "02", "03", "04", None]
        self.assertEqual([core.voltage_class(v) for v in voltages], expected)

    def test_class_of_tag(self):
        tags = [None, "", "30 kV", "300000", "132000", "30000;12000"]
        expected = ["no tag", "no tag", "unreadable", "other", "02", "01"]
        self.assertEqual([core.class_of_tag(t) for t in tags], expected)


class TestTableAndTime(unittest.TestCase):

    def test_one_small_cell_in_a_two_by_two_table(self):
        cells = {("A", "x"): [3, 5], ("A", "y"): [10, 20], ("B", "x"): [8, 16], ("B", "y"): [12, 30]}
        hidden = core.cells_to_hide(cells, ["A", "B"], ["x", "y"])
        self.assertEqual(sorted(hidden), [("A", "x"), ("A", "y"), ("B", "x"), ("B", "y")])

    def test_speeds_file(self):
        speeds = core.read_speeds(tool_folder / "config" / "road_speeds.csv")
        self.assertEqual(len(speeds), 17)
        self.assertEqual(speeds["residential"], 50)
        self.assertEqual(speeds["pedestrian"], 10)

    def test_road_speed(self):
        speeds = {"primary": 80, "residential": 50}
        tags = [("residential", None), ("primary", "60"), ("residential", "70"), ("primary", "ES:urban"), ("footway", "30")]
        expected = [50, 60, 50, 80, None]
        self.assertEqual([core.road_speed(c, m, speeds) for c, m in tags], expected)

    def test_segment_minutes(self):
        self.assertAlmostEqual(core.segment_minutes(2.4, 80), 1.8)
        self.assertIsNone(core.segment_minutes(2.4, None))


class TestUrgency(unittest.TestCase):

    def test_urgency_file(self):
        self.assertEqual(sorted(urgency), [1, 2, 3, 4, 5])
        self.assertEqual(urgency[1], [(0, 10, 3), (10, 20, 2), (20, 30, 1), (30, None, 1)])

    def test_urgency_class(self):
        cases = [(1, 5.0), (1, 10.0), (1, 45.0), (2, 9.99), (4, 25.0), (5, 60.0), (1, None), (6, 5.0)]
        expected = [3, 2, 1, 4, 4, 5, 1, None]   # a time band includes its lower boundary only; no road: the slowest band
        self.assertEqual([core.urgency_class(b, m, urgency) for b, m in cases], expected)


class TestGrid(unittest.TestCase):

    def test_grid_cell(self):
        self.assertEqual(core.grid_cell(2913250.0, 2385999.9), (2913000, 2385000))
        self.assertEqual(core.grid_cell(2913000.0, 2386000.0), (2913000, 2386000))   # on the corner: this cell, not the one before
        self.assertEqual(core.grid_cell(2913250.0, 2385999.9, 100), (2913200, 2385900))

    def test_cell_code(self):
        self.assertEqual(core.cell_code(4695000, 2599000), "1kmN2599E4695")           # the example of the INSPIRE specification


if __name__ == "__main__":
    unittest.main()
