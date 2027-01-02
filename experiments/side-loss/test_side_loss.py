"""Small checks for the side-loss audit. No source recordings required."""

from contextlib import redirect_stdout
from fractions import Fraction
from io import StringIO
from itertools import combinations, product
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from side_loss import Mark, classify, control, distribution, placement


class LossTests(unittest.TestCase):
    def setUp(self):
        self.lags = np.arange(-45, 46)
        self.rows = np.zeros((3, len(self.lags)))

    def test_inclusive_boundaries(self):
        for row, lag in zip(self.rows, (28, 26, 0)):
            row[45 + lag] = .55
        self.assertEqual(classify(3, self.rows, self.lags).flags, "")
        self.rows[0, 0] = .55  # tie breaks to -45, breaking closure too
        m = classify(3, self.rows, self.lags)
        self.assertEqual(m.flags, "DT")
        self.assertTrue(m.edge and m.strong)

    def test_overlapping_flags_and_weak_rival(self):
        self.rows[:, 45] = .50
        self.rows[0, 15] = .53
        m = classify(2, self.rows, self.lags)
        self.assertEqual(m.flags, "LCDT")
        self.assertTrue(m.rival)
        self.assertFalse(m.strong)
        self.rows[2] = -np.inf
        self.assertEqual(classify(4, self.rows, self.lags).flags, "V")

    def test_peak_separation(self):
        self.rows[:, 45] = .8
        self.rows[0, 40] = .79
        self.assertFalse(classify(3, self.rows, self.lags).rival)
        self.rows[0, 39] = .79
        m = classify(3, self.rows, self.lags)
        self.assertTrue(m.strong)
        self.assertEqual(m.flags, "")

    def test_controls(self):
        key = ("B", 500010)
        marks = {key: Mark("L", 2), ("B", 499999): Mark("", 3), ("C", 500010): Mark("", 3)}
        self.assertIsNone(control(key, marks, False))
        marks.update({("B", 500030): Mark("", 4), ("B", 500020): Mark("", 6),
                      ("B", 500000): Mark("", 5)})
        self.assertEqual(control(key, marks, False), ("B", 500000))
        self.assertEqual(control(key, marks, True), ("B", 500030))
        marks[key] = Mark("L", 1)
        self.assertIsNone(control(key, marks, True))

    def test_placement_against_enumeration(self):
        a, b, c, d, e = [("B", t) for t in (499997, 499998, 499999, 500000, 500001)]
        fixed = ("C", 499999)
        rows = [{a, b}, {a, c}, {b, d}, {e}, {fixed}]
        for split in (False, True):
            # a and b occur twice, c once. d and e start a new block.
            draws = list(product([a, b] if split else [a, b, c], [d, e]))
            hits = [sum(r.isdisjoint(draw) for r in rows) <= 2 for draw in draws]
            with redirect_stdout(StringIO()):
                tail = placement({"excluded": rows}, {a, d}, split)
            self.assertEqual(tail, Fraction(sum(hits), len(draws)))
            self.assertEqual(tail, Fraction(3, 4) if split else Fraction(1, 2))

    def test_shared_marks(self):
        rows = [{0, 1}, {0, 2}, {2, 3}]
        draws = list(combinations(range(5), 2))

        def survive(keys):
            return Fraction(sum(keys.isdisjoint(d) for d in draws), len(draws))

        hits = [sum(r.isdisjoint(d) for r in rows) for d in draws]
        self.assertEqual(distribution(rows, survive),
                         [Fraction(hits.count(i), len(draws)) for i in range(4)])


if __name__ == "__main__":
    unittest.main()
