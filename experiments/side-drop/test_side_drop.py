"""Tests for position changes, endpoint matching and shared marks."""

from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from side_drop import Stats, average, decision, effects, overlaps, sequences, touches


class DropTests(unittest.TestCase):
    def test_baseline_and_last_gap(self):
        y = np.zeros((2, 4, 2))
        y[0, :, 0] = [8, 8, 8, 4]
        y[1, :, 0] = [10, 10, 10, 10]
        y[0, 3, 1] = -2
        self.assertEqual(effects(y), Stats(4, 0, 4, 2, 6, 2, 4, 4))

    def test_change_in_controls_only(self):
        y = np.zeros((2, 4, 2))
        y[1, 3, 0] = 5
        stats = effects(y)
        self.assertEqual(stats.excess, 5)
        self.assertEqual(stats.dx, 0)
        self.assertEqual(decision(stats, []), "unresolved")

    def test_steady_fall_is_not_an_acceleration(self):
        y = np.zeros((2, 4, 2))
        y[0, :, 0] = [9, 6, 3, 0]
        stats = effects(y)
        self.assertEqual(stats.dx, 6)
        self.assertEqual(stats.step_x, 0)
        self.assertEqual(decision(stats, []), "unresolved")

    def test_reuse_at_different_positions(self):
        a = [(b, t) for b in "BCDA" for t in (0, 8000, 16000, 24000)]
        b = [(k, t+24000) for k, t in a]
        paths, owners = sequences({0: a, 1: b})
        x, f, shared = ("B", 24000), ("B", 48000), ("B", 24000)
        self.assertEqual(owners[f], 1)
        self.assertTrue(touches((x, f), shared, paths))
        self.assertTrue(overlaps((x, f), paths))
        with self.assertRaises(ValueError):
            sequences({0: a, 1: a})

    def test_neighbouring_windows(self):
        paths = {1: [("D", 0)], 2: [("D", 7999)], 3: [("D", 8000)]}
        self.assertTrue(overlaps((1, 2), paths))
        self.assertFalse(overlaps((1, 3), paths))
        self.assertTrue(touches((1, 2), ("D", 7999), paths))
        self.assertFalse(touches((1, 3), ("D", 7999), paths))

    def test_weights_change_after_omission(self):
        values = {i: np.full((4, 2), i) for i in range(10)}
        cells = {0: ("B", 5), 1: ("B", 5), 2: ("C", 5), 3: ("B", 34)}
        pairs = [(0, 4), (0, 6), (1, 7), (2, 8), (3, 9)]
        self.assertEqual(average(pairs, values, cells.get)[1, 0, 0], 8)
        self.assertEqual(average(pairs[:-1], values, cells.get)[1, 0, 0], 7)
        self.assertIsNone(average([], values, cells.get))

    def test_decision_requires_stability(self):
        row = Stats(5, 1, 4, 1, 5, 3, 4, 3)
        self.assertEqual(decision(row, [row]), "supported here")
        self.assertEqual(decision(row, [row._replace(ratio=0)]), "unresolved")
        self.assertEqual(decision(row, [None]), "unresolved")


if __name__ == "__main__":
    unittest.main()
