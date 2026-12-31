"""Small admissible examples. No real data."""
import sys
import unittest
from pathlib import Path
from dataclasses import replace

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pool import End, Record, compatible, original
from solve import solve, totals
from score import average, days


def event(line, role, t, r=0., z=25., b=0., tag='x', day='d'):
    return End(tag, day, line, role, t, z, b, r, True, True, (None,)*3)


class Tests(unittest.TestCase):
    def test_exchange(self):
        a, b, c = event(2, 0, 100), event(3, 1, 170, -1), event(4, 1, 160, 1)
        for guard in (True, False):
            for high, expect in ((False, -1), (True, 1)):
                pairs = solve([a, b, c], [(a, b)], 'R', high, guard)
                self.assertEqual(average(days(pairs).values())[0], expect)
            self.assertEqual(average(days(solve([a, b, c], [(a, b)], 'H', False, guard)).values())[1], 1)

    def test_forced(self):
        a, b = event(2, 0, 100, 2), event(3, 1, 160, 2)
        for x in (event(4, 1, 159, 0), event(5, 1, 160, 0, z=46)):
            for high in (False, True):
                v = solve([a, b, x], [(a, b)], 'R', high)
                self.assertEqual(average(days(v).values()), (0, 0, 0, 0))

    def test_tight_limits(self):
        a, b = event(2, 0, 100), event(3, 1, 160, -1)
        c = event(4, 1, 160, 1)
        for x in (replace(c, t=161), replace(c, z=26), replace(c, b=.5)):
            self.assertEqual(solve([a, b, x], [(a, b)], 'R'), [(a, b)])
            self.assertEqual(solve([a, b, x], [(a, b)], 'R', guarded=False), [(a, x)])
        self.assertEqual(totals([(a, replace(c, b=1, z=26))]), (1000000, 1000000, 60000))

    def test_disjoint(self):
        a, b = event(2, 0, 100), event(3, 1, 160)
        c, d = event(4, 0, 220), event(5, 1, 280)
        bad = event(6, 0, 150, -12)
        self.assertTrue(compatible(a, replace(b, z=45)))
        for guard in (True, False):
            chosen = solve([a, b, c, bad, d], [(a, b), (c, d)], 'R', guarded=guard)
            self.assertNotIn(bad, [e for pair in chosen for e in pair])
        self.assertEqual(len(original([a, bad, b, c, d])), 2)

    def test_unit(self):
        a, b = event(2, 0, 100, 2), event(3, 1, 160)
        p = [(a, b), (replace(a, r=-2, t=220), replace(b, t=280)),
             (replace(a, tag='y', r=4), replace(b, tag='y')),
             (replace(a, day='e', r=6), replace(b, day='e'))]
        self.assertEqual(average(days(p).values())[0], 4)

    def test_coverage(self):
        s = Record.__new__(Record)
        s.tag, s.fs, s.bad, s.on, s.off = 'sw15_091a', 10., [], 10., 7000.
        s.p = np.full(70001, 12.)
        self.assertEqual(s.screen(40), 'still')
        self.assertFalse(s.good(9.9999, 40))
        self.assertFalse(s.good(6970, 7000))
        self.assertFalse(s.good(6402, 6432))
        s.p[399] = 14.01
        self.assertEqual(s.screen(40.99), 'still')  # 39.9 is not on the sampling grid.
        s.p[409] = 14.01
        self.assertEqual(s.screen(40.99), 'moving')
        s.bad.append((400, 410))
        self.assertEqual(s.screen(40), 'coverage')


if __name__ == '__main__':
    unittest.main()
