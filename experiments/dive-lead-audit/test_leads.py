"""Synthetic edge cases for both readers. No source inputs needed."""
from fractions import Fraction
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import admission
import benchmark
import contrast
import direction
import influence
import panel
import pressure
import recount
import votes


class Checks(unittest.TestCase):
    def setUp(self):
        self.p = np.full(15500, 25.0)
        self.a = panel.Anchor(1, 'sw061b', '2015-03-02')
        self.c = pressure.Opening(self.a, True, 665, 680)

    def test_exact_half_and_role(self):
        row = dict(TsTo='5.125', REC='sw061b', Whale='1', nClicks='5',
                   ICI1='.125', ICI2='.125', ICI3='.125', ICI4='.125')
        opening = pressure.decode(self.a, row)
        self.assertEqual((opening.fast, opening.end, opening.fifth), (False, 41, 56))
        with self.assertRaises(ValueError):
            pressure.decode(self.a, dict(row, Whale='2'))

    def test_trailing_median(self):
        self.p[54:57] = 29.5
        self.assertEqual(pressure.changes(self.p, 56, 0), 4.5)
        self.p[57:] = -100
        self.assertEqual(pressure.changes(self.p, 56, 0), 4.5)

    def test_pressure_returns(self):
        i = 600
        for start, n, expected in [(11999, 50, False), (12000, 50, True), (7, 49, True)]:
            p = self.p.copy()
            p[i + start - 2:i + start - 2 + n] = 10
            self.assertEqual(benchmark.target(p, i), expected)
            self.assertEqual(recount.crossing(p, i), expected)

    def test_guard_edges(self):
        # The complete raw history starts exactly at 11, and ends at 12729.
        def reason(start=11, stop=12730, faults=()):
            return admission.screen(self.c, self.p, 0, {self.a.stem: (start, stop)},
                                    {self.a.stem: faults})
        self.assertFalse(reason())
        self.assertEqual(reason(start=12), 'coverage')
        self.assertEqual(reason(stop=12729), 'coverage')
        self.assertEqual(reason(faults=[(4, 11)]), 'pressure fault')
        self.assertEqual(reason(faults=[(12729, 13000)]), 'pressure fault')
        self.assertFalse(reason(faults=[(12730, 13000)]))
        self.p[12] = np.nan
        self.assertEqual(reason(), 'nonfinite')

    def test_first_failure(self):
        self.assertEqual(votes.streak([True, False, True], True), 0)
        self.assertEqual(votes.streak([True, True], True), 1)
        self.assertEqual(votes.streak([False, True], True), -1)
        self.assertEqual(direction.transitions([True, False, False, True], True), [1, 3])

    def test_zero_effects(self):
        self.assertEqual(influence.flip([1, 0, 0, 0]), (8, 16))
        self.assertEqual(influence.flip([0, 0]), (4, 4))
        self.assertEqual(influence.flip([1, -1]), (3, 4))

    def test_equal_day_contrast(self):
        earlier_wrong = votes.PathVotes(self.a, True, True, (True,) * 30 + (False,), ())
        neutral = votes.PathVotes(self.a, True, True, (True,) * 31, ())
        b = panel.Anchor(2, 'sw106a', '2014-04-16')
        current_wrong = votes.PathVotes(b, False, False, (True,) * 30 + (False,), ())
        rows = [earlier_wrong, neutral, current_wrong]
        self.assertEqual(contrast.paired(rows), {self.a.date: Fraction(1, 2), b.date: -1})
        self.assertEqual(influence.evaluate(rows), 'insufficient')


if __name__ == '__main__':
    unittest.main()
