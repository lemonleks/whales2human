"""Small checks on the fractional bound, angles and resampling units."""
from datetime import date
from itertools import permutations
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score


class OrderTests(unittest.TestCase):
    def test_bound(self):
        # Split into equal units here and try every assignment, including ties.
        for copies in ([1], [1, 1, 1], [3, 1, 2], [1, 2, 1, 1]):
            x = [-1, 4, 4, 2][:len(copies)]
            r = [7, 0, -3, 2][:len(copies)]
            expanded = np.repeat(x, copies)
            targets = np.repeat(r, copies)
            losses = [np.mean((targets - p)**2) for p in permutations(expanded)]
            w = np.array(copies) / sum(copies)
            self.assertAlmostEqual(score.worst(x, r, w), max(losses))
            self.assertAlmostEqual(w @ (np.array(r)[:, None]-x)**2 @ w, np.mean(losses))

    def test_wrap(self):
        track = {i: {"bearing": v} for i, v in enumerate([179, -177])}
        self.assertFalse(score.apart(score.middle(track), 178))
        self.assertTrue(score.apart(-179, 166))
        self.assertFalse(score.apart(-179, 166.01))

    def test_midnight(self):
        days = {date(2020, 7, d): np.array([d]) for d in (6, 3, 4)}
        np.testing.assert_array_equal(score.block_totals(days), [[7], [6]])


if __name__ == "__main__":
    unittest.main()
