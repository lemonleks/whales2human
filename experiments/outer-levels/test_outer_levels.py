"""Synthetic checks for direction, ties, reuse and equal-weight comparisons."""

from contextlib import redirect_stdout
from fractions import Fraction
from io import StringIO
from pathlib import Path
from types import SimpleNamespace
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from outer_levels import block, bounds, gap, paired_rates, pairs, summary, verdict


class OuterTests(unittest.TestCase):
    def test_orientation(self):
        links = SimpleNamespace(before={1: {0}}, after={1: {2}})
        db = np.array([[1]*4, [3]*4, [4]*4])
        np.testing.assert_array_equal(gap(links, db, 1, 0), [2]*4)
        np.testing.assert_array_equal(gap(links, db, 1, 3), [-1]*4)

    def test_tie_and_one_buoy_disagreement(self):
        values = {0: [2, 2, 2, 0], 1: [1, -1, -1, -1], 2: [3, 3, 3, 3]}
        text = StringIO()
        with redirect_stdout(text):
            self.assertEqual(summary("three", values, 3), (1, 3))
        row = list(map(int, text.getvalue().split()[1:]))
        self.assertEqual(row[1:6], [0, 1, 0, 1, 1])
        self.assertEqual(row[-3:], [1, 1, 1])

    def test_block_boundary(self):
        self.assertEqual([block((t,)) for t in (499999, 500000, 3399999, 3400000)],
                         [-24, 5, 5, 34])

    def test_orientation_block_and_mark_overlap(self):
        a, b, c, d, e = [(v,) for v in (500000, 600000, 700000, 800000, 3400000)]
        selected = {a: (0, 0)}
        controls = {b: (1, 0), c: (2, 0), d: (3, 3), e: (4, 0)}
        marks = {a: {1}, b: {1, 2}, c: {3}, d: {4}, e: {5}}
        self.assertEqual(pairs(selected, controls, marks), {a: [c]})

    def test_matched_target_weight_and_reuse(self):
        values = {i: np.array([1, 1, 1, i % 2]) for i in range(6)}
        rates = paired_rates({0: [3], 1: [3, 4], 2: []}, values)
        self.assertEqual(rates, (2, 1, 2, 3, 2, Fraction(1, 2), Fraction(3, 4)))
        self.assertEqual(paired_rates({1: []}, values)[-2:], (None, None))

    def test_unknowns_and_collision(self):
        rows = {0: np.ones(4), 1: np.zeros(4)}
        self.assertEqual(bounds(rows, 2, {0}), (0, 3, 4))
        self.assertEqual(bounds(rows, 2, {1}), (1, 4, 4))

    def test_stability(self):
        self.assertEqual(verdict([(5, 7), (4, 6)]), "stable")
        self.assertEqual(verdict([(5, 7), (2, 4)]), "not stable")
        self.assertEqual(verdict([(5, 7), (0, 0)]), "open")


if __name__ == "__main__":
    unittest.main()
