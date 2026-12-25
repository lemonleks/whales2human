"""Synthetic checks for paired_within.py."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
import unittest

import numpy as np

p = runpy.run_path(str(Path(__file__).with_name('paired_within.py')))
Case, D, Mark = p['Case'], p['D'], p['q']['swing']['Mark']


def link(i, start, other=None):
    return tuple(Mark(i+j, D(s), None, (D('.1'),)*4, role, '')
                 for j, s, role in [(0, start, 'A'), (1, other or start, 'B')])


class Within(unittest.TestCase):
    def setUp(self):
        self.out = StringIO()
        self.enterContext(redirect_stdout(self.out))

    def test_timing(self):
        near = p['proximity']
        first = link(1, 20)
        self.assertEqual(near(first, link(3, 20.4, 30), 10), 'local')
        self.assertEqual(near(first, link(3, 30.01, 30), 10), 'distant')
        self.assertEqual(near(first, link(3, 21, 20.39), 10), 'overlap')
        links = [link(7, 31), link(5, 30.2), first, link(3, 30)]
        data = np.arange(500, dtype=float)
        cases = list(p['cohort']('B', links, data))
        self.assertEqual(cases, [Case(4, 314, False, False, 40, 40, 40),
                                 Case(8, 324, False, False, 40, 40, 40)])
        # The overlapping middle link blocks an otherwise local predecessor.
        blocked = [first, link(3, 24), link(5, 24.2)]
        self.assertEqual(len(list(p["cohort"]("B", blocked, data))), 1)
        data[364] = np.nan
        self.assertEqual(list(p['cohort']('B', links, data)), [])

    def test_ranks(self):
        x = Case(1, 150, True, False, 1, -2, 1)
        y = Case(2, 100, False, True, -1, -1.5, -1.5)
        self.assertEqual((x.loss, x.earlier, x.forecasts[-1]), (3, 3, -3))
        pairs = p['comparisons']
        self.assertEqual(dict(pairs('B', [y, x], match=True)),
                         {('B', 1, 2): (1, 0, 1, 0, 1, 3)})
        for z in (x._replace(t=149), x._replace(previous=False),
                  x._replace(c=2), x._replace(c=-2.01)):
            self.assertFalse(list(pairs('B', [z, y], match=True)))
        self.assertEqual(p['accuracy'](0, 1), .5)
        self.assertEqual(p['accuracy'](-1, 0), .5)

    def test_dates(self):
        rows = {('090a', 1, 2): (1,), ('090b', 3, 4): (1,), ('091a', 5, 6): (0,)}
        overall, dates = p['report'](rows)
        self.assertEqual(overall, (.5,))
        self.assertEqual(len(dates), 2)
        self.assertIn('date_flips_at_least_observed 3 of 4', self.out.getvalue())

    def test_verdict(self):
        rows = [(tag, i, j) for tag in ('090a', '091a') for i in range(2) for j in range(2, 7)]
        dates = {'090': (.6,), '091': (.6,)}
        def decide(values=(p["Fraction"](3, 5), .5, .5, .5, .5, 0), keys=rows, check=dates):
            return p['verdict'](keys, values, dates, [((.6,), check)])
        self.assertEqual(decide(), 'candidate')
        self.assertEqual(decide(keys=rows[:-1]), 'insufficient')
        self.assertEqual(decide(keys=[(t, 1, j) for t, i, j in rows]), 'insufficient')
        self.assertEqual(decide((.6, .5, .5, .6, .5, 0)), 'retire')
        self.assertEqual(decide((.6, .5, .5, .5, .6, 0)), 'inconclusive')
        self.assertEqual(decide(check={'090': (.7,)}), 'inconclusive')


if __name__ == '__main__':
    unittest.main()
