"""Tests of the local edits, signed displacements and paired contrasts."""

from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import compare as c


class ShiftTests(unittest.TestCase):
    def setUp(self):
        self.noise = np.random.default_rng(123).standard_normal((120, 3))
        self.times = np.array([[2.01, 2.32, 2.63, 3.04]])

    def plant(self, times, rate):
        return c.base.plant(self.noise, (times, np.empty(0)), rate)

    def test_against_replanting_each_read(self):
        # At +/-4 a second neighbor can be present too. Leave it in place.
        for rate, step in c.SETTINGS:
            raw = self.plant(self.times, rate)
            saved = raw.copy()
            for sign in (-1, 1):
                k = sign * step
                u, x = c.samples(raw, self.times, rate, k, self.noise)
                for m, t in enumerate(self.times[0]):
                    for arm, omit in enumerate(([], [m], [m + sign], [m, m + sign])):
                        keep = [j for j in range(4) if j not in omit]
                        signal = self.plant(self.times[:, keep], rate)
                        i = int(rate * t) + k
                        np.testing.assert_array_equal(x[arm, 0, m], signal[i-3:i+5])
                for op in c.OPS:
                    c.check_edge(c.interpolate(u, x, op), u, k, op)
            np.testing.assert_array_equal(raw, saved)

    def test_one_edge_in_the_expected_coordinate(self):
        times = np.array([[2.025]])  # sample 20, fraction 1/4 at 10 Hz
        noise = np.zeros_like(self.noise)
        raw = c.base.plant(noise, (times, np.empty(0)), 10)
        for k, index in ((4, 0), (-4, 4)):
            u, x = c.samples(raw, times, 10, k, noise)
            expected = np.zeros((4, 1, 1, 5, 3))
            expected[::2, 0, 0, index, 0] = .09375
            np.testing.assert_array_equal(c.interpolate(u, x, "D2"), expected)
            self.assertFalse(c.interpolate(u, x, "raw").any())

    def test_moving_four_or_five_samples_is_the_same_time(self):
        for rate, k in c.SETTINGS[:2]:
            self.assertEqual(k / rate, .4)
            for step in (-k, k):
                u, values = c.samples(self.noise, self.times, rate, step)
                v, _ = c.samples(self.noise, self.times, rate, 0)
                np.testing.assert_array_equal(u, v)
                center = np.floor(rate * self.times).astype(int)
                np.testing.assert_array_equal(values[0, ..., 3, :], self.noise[center + step])

    def test_invalid_read(self):
        with self.assertRaises(ValueError):
            c.samples(self.noise, np.array([[0.]]), 10, -4)
        with self.assertRaises(ValueError):
            c.means(np.full((1, 5, 3), np.nan))

    def test_interaction_is_the_difference_of_both_differences(self):
        credits = np.array([[70, 68, 60, 54, 50, 50], [30, 30, 32, 32, 50, 50]])
        np.testing.assert_array_equal(c.benefits(credits),
                                      [[10, 14, 2, 6, -4], [-2, -2, 0, 0, 0]])

    def test_decision_boundaries_and_control_precedence(self):
        neutral = np.array([45., 55.])
        self.assertEqual(c.decision((6, 5, 7), neutral), "material")
        self.assertEqual(c.decision((-6, -7, -5), neutral), "material")
        self.assertEqual(c.decision((-4, -5, -3), neutral), "unresolved")
        self.assertEqual(c.decision((0, -4.9, 4.9), neutral), "smaller than five")
        self.assertEqual(c.decision((6, 5, 7), np.array([50, 56])), "abstain")


if __name__ == "__main__":
    unittest.main()
