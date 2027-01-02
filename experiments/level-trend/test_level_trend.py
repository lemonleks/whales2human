"""Small tests for the two contributions and the edge extrapolation trap."""

from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from level_trend import components, decompose, majority


class LevelTests(unittest.TestCase):
    def test_line_on_uneven_ticks(self):
        ticks = np.array([[0, 6, 14, 25], [3, 5, 8, 10]])
        db = ticks * np.array([[0.6], [-1.2]]) - 17
        drop, trend, residual, scale = decompose(ticks, db)
        np.testing.assert_allclose(trend, drop, atol=1e-12)
        np.testing.assert_allclose(residual, 0, atol=1e-12)
        self.assertGreater(drop[0, 0], 3.01)
        self.assertGreater(drop[1, 3], 3.01)
        shifted = decompose(ticks * 10 + 132514030, db)
        np.testing.assert_allclose(shifted, (drop, trend, residual, scale), atol=1e-12)

    def test_leave_each_position_out(self):
        drop, trend, residual, scale = decompose(np.tile(np.arange(4), (4, 1)), -6*np.eye(4))
        np.testing.assert_allclose(np.diag(trend), 0)
        np.testing.assert_allclose(np.diag(residual), 6)
        np.testing.assert_allclose(scale[0]**2, [2/5, 14/15, 14/15, 2/5])
        np.testing.assert_allclose(drop, trend + residual, atol=1e-12)

    def test_false_second_dip(self):
        db = np.array([-9, 0, 0, 0])
        drop, _, residual, scale = decompose(np.arange(4), db)
        self.assertLess(drop[3], 0)
        self.assertAlmostEqual(residual[3], 6)
        self.assertGreater(scale[3]*residual[3], 10*np.log10(2))
        self.assertFalse(db[3] < db[2])

    def test_bad_input(self):
        with self.assertRaises(ValueError):
            decompose(np.array([1, 2, 2, 3]), np.zeros(4))
        with self.assertRaises(ValueError):
            decompose(np.arange(4), np.array([1, np.nan, 2, 3]))

    def test_unanimous_only_and_no_votes_on_misses(self):
        drop = np.full((1, 4, 4), 4)
        trend = np.array([[[5, -1, 3, 3]] * 3 + [[5, -1, 1, 2]]])
        hits = np.ones((1, 4), dtype=bool)
        votes = components(hits, drop, trend, drop - trend)
        self.assertEqual(votes[0].astype(int).tolist(), [[1, 0, 0], [0, 1, 0], [0, 0, 1], [0, 0, 1]])
        self.assertFalse(components(~hits, drop, trend, drop - trend).any())

    def test_majority_must_survive_every_subset(self):
        self.assertEqual(majority([[3, 1, 1], [2, 1, 0]]), "trend")
        self.assertEqual(majority([[1, 3, 0], [1, 2, 0]]), "residual")
        for subset in ([0, 0, 0], [2, 1, 1], [1, 2, 0]):
            self.assertEqual(majority([[4, 0, 0], subset]), "unresolved")


if __name__ == "__main__":
    unittest.main()
