"""Synthetic checks for component swaps and matching."""

from collections import Counter
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from side_level import compare, decision, nearest


def mark(p, n):
    return np.broadcast_to(p, (3,)), np.broadcast_to(n, (3, 3))


class LevelTests(unittest.TestCase):
    def test_substitutions(self):
        w = mark(2., 1.)
        for p, n, category in [(3., 1., "centre"), (2., .5, "background"),
                               (3., .5, "either"), (2.8, .8, "neither")]:
            result = compare(w, mark(p, n))
            self.assertEqual(result.outcome, category)
            self.assertTrue(result.control_ok)
            self.assertAlmostEqual(result.centre, 20 * np.log10(p / 2))
            self.assertAlmostEqual(result.background, -20 * np.log10(n))

    def test_limiting_channel_changes(self):
        w = mark([2., 8., 8.], 1.)
        c = mark([8., 4., 8.], [1., 2., 1.])
        row = compare(w, c)
        self.assertTrue(row.changed)
        self.assertAlmostEqual(row.centre, 10 * np.log10(2))
        self.assertAlmostEqual(row.background, -row.centre)
        self.assertAlmostEqual(row.fixed_diff, 20 * np.log10(4))

    def test_split_background_keeps_case(self):
        w = mark(4., [[2.], [1.], [3.]])
        c = mark(6., 1.)
        self.assertEqual(compare(w, c, 1).outcome, "already")
        self.assertEqual(compare(w, c, 2).outcome, "background")

    def test_match_boundaries(self):
        case = ("C", 510000)
        options = [("B", 502000), ("C", 502001), ("C", 499999), ("C", 517999)]
        self.assertIsNone(nearest(case, options, "primary"))
        options.extend([("C", 518000), ("C", 502000)])
        self.assertEqual(nearest(case, options, "primary"), ("C", 502000))
        self.assertEqual(nearest(case, options, "later"), ("C", 518000))
        self.assertEqual(nearest(case, options, "earlier"), ("C", 502000))

    def test_majority_and_stability(self):
        self.assertEqual(decision(Counter(centre=6), [1]), "unresolved")
        self.assertEqual(decision(Counter(centre=7), [1, 0]), "unresolved")
        self.assertEqual(decision(Counter(centre=7), [1, None]), "unresolved")
        self.assertEqual(decision(Counter(centre=7), [1, 2]), "centre")
        self.assertEqual(decision(Counter(background=7), [-1, -2]), "background")


if __name__ == "__main__":
    unittest.main()
