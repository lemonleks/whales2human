"""Exact checks. Pass the pinned reference experiments directory as the argument."""

from collections import Counter
from contextlib import redirect_stdout
from fractions import Fraction
from io import StringIO
from itertools import product
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from four_positions import decisions, dips, evaluate, load_four, reference


class PositionTests(unittest.TestCase):
    def test_all_positions_and_exact_threshold(self):
        db = -np.eye(4)[None, :, :] * four.LIMIT
        np.testing.assert_array_equal(dips(db, four.LIMIT), db < 0)
        self.assertFalse(dips(np.zeros_like(db), four.LIMIT).any())

    def test_two_hits_can_share_a_history(self):
        db = np.array([[[0, -6, 0, -6]] * 4])
        self.assertEqual(dips(db, four.LIMIT).all(axis=1).tolist(), [[False, True, False, True]])

    def test_coupled_offsets_including_negative_differences(self):
        rows = np.array([[[i != 0, i == b % 3, i == 2, i == 0]
                          for b in range(4)] for i in range(3)], dtype=bool)
        for common in (False, True):
            counts = [Counter() for _ in range(8)]
            for x, y, z in product(range(3), repeat=3):
                if common and not x == y == z:
                    continue
                moved = [np.roll(rows[:, b], s, axis=0) for b, s in enumerate((0, x, y, z))]
                a, b, c, d = np.all(moved, axis=0).sum(axis=0).tolist()
                for h, val in zip(counts, [a, b, c, d, d-a, d-b, d-c, 3*d-a-b-c], strict=True):
                    h[val] += 1
            self.assertLess(min(counts[4]), 0)
            self.assertEqual(reference(rows, common, four), counts)

    def test_blocks_and_groups_stay_separate(self):
        rows = np.zeros((3, 4, 4), dtype=bool)
        rows[0, :, 0] = True
        with redirect_stdout(StringIO()):
            full, omissions = evaluate("sample", rows, "FXF", np.array([5, 5, 34]), four, omit=True)
        self.assertEqual(full[4], (-1, 0, 1))
        self.assertEqual([r[4] for r in omissions], [(0, 0, 1), (-1, 0, 1)])

    def test_exact_boundaries_and_raw_tie(self):
        primary = [(2, 1, Fraction(1, 80))]*4 + [(1, 1, Fraction(1, 20))]*3 + [(0, 0, 1)]
        check = [(1, 1, 1)]*8
        self.assertEqual(decisions(primary, [check]), ([True]*4, True))
        check[4] = (0, Fraction(1, 2), 1)
        self.assertFalse(decisions(primary, [check])[1])

    def test_no_rescue_by_the_average(self):
        primary = [(1, 1, 0)]*8
        primary[6] = (1, 1, Fraction(1, 19))
        check = [(1, 1, 1)]*8
        check[2] = (1, 0, 1)
        self.assertEqual(decisions(primary, [check]), ([True, True, False, True], False))


if __name__ == "__main__":
    four = load_four(Path(sys.argv.pop(1)))
    unittest.main()
