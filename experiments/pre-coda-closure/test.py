"""Synthetic tests on strict issues, inverse cells, temporal support and stability."""
from decimal import Decimal as D
from fractions import Fraction as F
import math
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import panel
import forecast
import inverse
import clocks


def track(name, value):
    p = np.full(3600, float(value))
    return panel.Track(name, p, 0, len(p), np.zeros(len(p)+1, dtype=int), [])


class TestPreceding(unittest.TestCase):
    def test_strict_onset_and_tie_even(self):
        c, r = track('a', 100), track('b', 110)
        ev = (panel.Mark(20000, D('1900'), D('1902.5'), (D('.25'),)), c, r, 1)
        self.assertEqual(panel.screen(ev, 0), (1899, 1902, 1899, 1902))
        self.assertEqual(panel.screen(ev, 1), (1899, 1902, 1900, 1904))
        self.assertEqual(panel.screen(ev, D('.01')), (1899, 1902, 1900, 1903))

    def test_label_only_changes_when_future_pressure_changes(self):
        c, r = track('a', 70), track('b', 115)
        c.p[400:1900] = np.linspace(20, 70, 1500)
        state = (1899, 1904, 1899, 1904)
        one = forecast.forecast(c, r, state)
        c.p[1900:], r.p[1900:] = 10., 50.
        c.p[2504] = 50.
        two = forecast.forecast(c, r, state)
        self.assertNotEqual(one['y'], two['y'])
        for key in ('both', 'caller', 'other', 'hold', 'valid'):
            np.testing.assert_array_equal(one[key], two[key])

    def test_advance_extrapolates_both_endpoints(self):
        c = track('a', 0)
        c.p = np.arange(len(c.p), dtype=float) / 10
        ok, _, path, _ = forecast.project(c, 1900, 1930)
        self.assertTrue(ok.all())
        for data, truth in zip(path, (193., 253.)):
            np.testing.assert_allclose(data, truth)

    def test_support(self):
        c = track('a', 10)
        c.repairs = [(1800, 1810)]
        j = np.array([599, 600, 1800, 1810, 1811, 2400])
        ok, leaks = c.history(j)
        np.testing.assert_array_equal(ok, [False, True, False, False, True, True])
        np.testing.assert_array_equal(leaks, [False, False, True, True, False, False])
        c.off = 2500
        self.assertFalse(c.covers(D(1900)))
        self.assertTrue(c.covers(D('1899.9')))

    def test_crossing_and_floor(self):
        self.assertEqual(forecast.close([100, 145], [125, 130]), 10)
        c = track('a', 5)
        c.p[1300] = 27
        _, _, trend, _ = forecast.project(c, 1900, 1910)
        self.assertEqual(trend[1][0], 0.)

    def test_inverse_grid(self):
        w = inverse.Span(F('249.5'), F('255.5'))
        for duration in map(F, ['2.5', '.107', '2', '1.9999', '4.50001']):
            cells = list(inverse.tick_cells(w, duration))
            points = {x for _, _, c in cells for x in c[:2]}
            points |= {F(i, 100) for i in range(24950, 25551)}
            for end in points:
                indices = [(j, k) for j, k, cell in cells if cell.includes(end)]
                self.assertEqual(indices, [(math.ceil(end-duration)-1, round(end))])

    def test_knots_cover_changes(self):
        a, b = track('a', 100), track('b', 120)
        ev = (panel.Mark(9999, D('1800.07'), D('1802.33'), (D('.226'),)), a, b, -1)
        pts = clocks.knots(ev, 10, 4)
        for left, right in zip(pts, pts[1:]):
            states = [panel.screen(ev, left+(right-left)*k/20) for k in range(1, 20)]
            self.assertEqual(len(set(states)), 1)

    def test_unbroken_lead(self):
        self.assertEqual(forecast.runs(np.array([True, False, True])), ('0.0', '0.2', 2))
        self.assertEqual(forecast.runs(np.array([False, True])), ('none', '0.1', 1))

    def test_shared_last_sample(self):
        def row(j, k):
            return dict(j=j, k=k, result=dict(valid=np.ones(301, dtype=bool)), day=1)
        x = [row((1200, 1000), (1210, 1010)), row((2711, 2510), (2721, 2520)),
             row((2711, 2511), (2721, 2521))]
        self.assertEqual(forecast.disjoint(x), [x[0], x[2]])


if __name__ == '__main__':
    unittest.main()
