"""Synthetic checks for the coverage gate and the paired comparison."""

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from inward_matches import compare, distance, initial, solve


class MatchingTests(unittest.TestCase):
    def setUp(self):
        self.d = {(k, k+10): 1.0 for k in range(5)}
        self.side = [0, 0, 0, 0, 3]
        self.block = [0, 0, 1, 1, 2]

    def test_inward_direction_at_both_ends(self):
        row = [0, 1, 2, 3]
        levels = np.array([[1]*4, [3]*4, [5]*4, [4]*4])
        np.testing.assert_array_equal(initial(row, 0, levels), [2]*4)
        np.testing.assert_array_equal(initial(row, 3, levels), [1]*4)
        with self.assertRaises(ValueError):
            initial(row, 0, -levels)

    def test_cancellation(self):
        a, b = np.array([5, 1, 5, 1]), np.array([1, 5, 1, 5])
        self.assertEqual(a.mean(), b.mean())
        self.assertEqual(distance(a, b), 4)

    def test_boundary_and_composition(self):
        result = solve(self.d, self.side, self.block, 1)
        self.assertEqual(result, (5, 5, 1, tuple(self.d)))
        self.assertEqual(solve(self.d, self.side, self.block, 0.99), (5, 0, 1, ()))
        self.assertEqual(solve(self.d, [0]*5, self.block, 1), (5, 5, None, ()))
        self.assertEqual(solve(self.d, self.side, [0, 0, 1, 1, 1], 1), (5, 5, None, ()))

    def test_no_control_reuse_and_no_shared_marks(self):
        d = self.d.copy()
        d[4, 10] = d.pop((4, 14))
        self.assertEqual(solve(d, self.side, self.block, 1), (4, 4, None, ()))
        used = {i: {i} for i in range(15)}
        used[14].add(0)
        self.assertEqual(solve(self.d, self.side, self.block, 1, used), (4, 4, None, ()))

    def test_size_then_distance_then_order(self):
        d = self.d | {(0, 11): 0.1, (0, 15): 0.5, (0, 16): 0.5}
        chosen = solve(d, self.side, self.block, 1)[3]
        self.assertEqual(len(chosen), 5)
        self.assertEqual(chosen[0], (0, 15))

    def test_outcomes_unreachable_without_coverage(self):
        with redirect_stdout(StringIO()) as text:
            compare((), lambda k: self.fail("unexpected outside comparison"), {}, set())
        self.assertIn("Insufficient coverage", text.getvalue())

    def test_no_rematching_and_empty_check(self):
        chosen = tuple(self.d)
        with redirect_stdout(StringIO()) as text:
            compare(chosen, lambda k: k < 5, self.block, {10, 11, 12, 13, 14})
        self.assertIn("all 0 5 0 0 1.0", text.getvalue())
        self.assertIn("unflagged 0 0 0 0 NA", text.getvalue())
        self.assertIn("Stable target advantage open", text.getvalue())


if __name__ == "__main__":
    unittest.main()
