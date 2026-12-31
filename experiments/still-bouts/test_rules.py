"""Synthetic edge cases for the forecast and schedule checks."""
import itertools
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as s
import challenge


def track():
    z = object.__new__(s.Track)
    z.on, z.off, z.tag, z.bad, z.fs = 0, 17000, 'sw15_091a', [], 12.5
    z.z = np.full(220000, 20.)
    return z


def case(t, role=0, y=0, depth=20):
    return s.Case('2015', 'test', s.Mark(t, t-1, t, role), depth, 0, y, True, True)


class TestForecast(unittest.TestCase):
    def test_skip(self):
        z = track()
        self.assertFalse(z.covered(6432, 6433))
        self.assertTrue(z.covered(6433, 6440))
        z.tag = 'sw15_078c'
        self.assertFalse(z.covered(16400, 16401))

    def test_window(self):
        z = track()
        z.on, z.off = 1, 150
        self.assertFalse(z.covered(0, 30))
        self.assertFalse(z.covered(120, 150))
        z.bad = [(51, 53)]
        self.assertFalse(z.covered(4, 5))
        self.assertTrue(z.covered(5, 6))

    def test_last_sample_and_future(self):
        z = track()
        t = 31.01
        z.z[387] = 22.
        self.assertEqual(z.at(t), 22.)
        self.assertEqual(z.history(t), 'still')
        z.z[388:] = 900.
        self.assertEqual(z.history(t), 'still')
        self.assertTrue(z.covered(t, t+30))
        z.z[387] = 22.01
        self.assertEqual(z.history(t), 'moving')

    def test_spacing(self):
        self.assertEqual([x.t for x in s.spaced(case(t).mark for t in (0,59,60,61))], [0,60])

    def test_disjoint_pairs(self):
        p = list(s.pair([case(0), case(60), case(59,1), case(120,1), case(180,1)]))
        self.assertEqual([(a.mark.t,b.mark.t) for a,b in p], [(0,120), (60,180)])

    def test_depth_caliper(self):
        self.assertEqual(len(list(s.pair([case(0),case(60,1,depth=40)]))), 1)
        self.assertFalse(list(s.pair([case(0),case(60,1,depth=40.01)])))

    def test_oracle(self):
        records = [case(t, y=y) for t,y in [(0,0),(1,3),(60,-1),(61,1),(121,2)]]
        for k in (1,2,3):
            values = [sum(x.gain for x in group)/k for group in itertools.combinations(records,k)
                      if all(b.mark.t-a.mark.t >= 60 for a,b in zip(group,group[1:]))]
            self.assertEqual(challenge.optimum(records,k,lambda x: x.gain)[0], max(values))


if __name__ == '__main__':
    unittest.main()
