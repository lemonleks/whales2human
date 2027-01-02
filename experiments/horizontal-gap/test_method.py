"""Synthetic checks. No data files required."""

from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run


class Plots(unittest.TestCase):
    def test_frame_and_inclusive_color_edges(self):
        pixels = np.zeros((10, 15, 3), dtype=np.uint8)
        pixels[2:6, 5:10] = (100, 20, 20)
        pixels[0, 0] = (255, 0, 0)  # outside
        pixels[6, 6:9] = [(99, 0, 0), (255, 21, 0), (255, 0, 21)]
        frame = (1, 2, 12, 1, 9, 10, 20, 16, 0)
        count, box = run.rectangle(pixels, frame, 100, 20, 1)
        self.assertEqual(count, 20)
        np.testing.assert_allclose(box * 1000 / run.SCALE, [[12, 6], [18, 16]])
        pixels[2, 5] = 0
        with self.assertRaises(ValueError):
            run.rectangle(pixels, frame, 100, 20, 1)

    def test_separated_boxes(self):
        a = np.array([[0, 0], [2, 2]])
        b = np.array([[5, 6], [7, 8]])
        expected = [5, np.hypot(5, 6), np.hypot(7, 8)]
        np.testing.assert_allclose(run.distances(a, b), expected)
        np.testing.assert_allclose(run.distances(b, a), expected)

    def test_shared_axis_and_touching_corner(self):
        a = np.array([[0, 0], [2, 2]])
        self.assertEqual(run.distances(a, a + [5, 1])[0], 3)
        self.assertEqual(run.distances(a, a + 2)[0], 0)

    def test_error_applies_four_times_to_spread(self):
        low = np.array([0, 7, 18])
        high = np.array([6, 15, 20])
        self.assertEqual(run.spread(low, high), 12)
        self.assertEqual(run.spread(low - 6, high + 6), 0)
        self.assertEqual(run.spread(low - 8, high + 8), 0)


class Dives(unittest.TestCase):
    def test_motion_budget_for_staggered_times(self):
        a = np.array([[0, 0, 0], [5, 0, 0]])
        b = np.array([[5, 30, 40]])
        low, high = run.constraints(a, b, speed=3, error=2)
        np.testing.assert_array_equal(low[:, 0], [31, 46])
        np.testing.assert_array_equal(high[:, 0], [69, 54])

    def test_within_tag_conflict_and_exact_limit(self):
        a = np.array([[0, 0, 0], [2, 6, 8]])
        self.assertTrue(run.constraints(a, a, 3, 1)[0].any())
        self.assertFalse(run.constraints(a, a, 3, 2)[0].any())

    def test_interpolate_short_brackets_and_keep_exact_hits(self):
        minutes = np.array([[0, 0, 0], [61, 122, 0], [123, 0, 0]])
        dives = np.array([[-1, 0, 0], [1, 2, 1], [62, 0, 0], [123, 3, 4], [124, 0, 0]])
        np.testing.assert_allclose(run.crosscheck(dives, minutes), [1, 5])
        self.assertEqual(run.crosscheck(dives, minutes[:0]).size, 0)

    def test_invalid_midpoint(self):
        data = {"Deploy": np.array(["A"]), "mid_time": np.array([6.0]),
                "Startcue_UTC": np.array([0.0]), "Endcue_UTC": np.array([10.0]),
                "Lon": np.zeros(1), "Lat": np.zeros(1)}
        with self.assertRaisesRegex(ValueError, "midpoint"):
            run.track(data, "A", "mid_time")


if __name__ == "__main__":
    unittest.main()
