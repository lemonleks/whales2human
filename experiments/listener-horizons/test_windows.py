"""Small constructed cases, independent of any lookup or recording."""
import unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from archive import dates, week
from panels import Case, starts
from windows import full, trace, profile
from weeks import frontier, pass_at, totals
from bands import wide
from recount import ranks


def make(t=60, d=125, counts='0'*12+'B'*13):
    return Case('unit', 'AMAR.20240102T235959Z', t, d, '10.0', counts)


class Clocks(unittest.TestCase):
    def test_midnight(self):
        self.assertEqual(len(dates(make().file, 2)), 2)
        self.assertEqual(len(dates(make().file, 1)), 1)
        self.assertEqual(week('AMAR.19700108T000000Z'), 1)

    def test_previous_not_just_previous_kept(self):
        self.assertEqual(list(starts([151, 60, 110, 241, 332], 392)), [60, 332])
        self.assertEqual(list(starts([5, 65], 125)), [])

    def test_ties_even(self):
        self.assertFalse(any(trace(make(62.5))[0]))
        self.assertEqual(sum(trace(make(67.5, 130, '0'*12+'B'*14))[0]), 2)

    def test_coverage(self):
        self.assertFalse(full(make(61, 121)))
        self.assertTrue(full(make(65)))
        with self.assertRaises(ValueError):
            trace(make(counts='1'*23))

    def test_threshold(self):
        case = make(counts='1'*12 + '2'*12)
        a, b, d = profile([case])
        self.assertEqual((a[0, 11], b[0, 11], d[0, 11]), (0, 12, 12))
        self.assertEqual(profile([case], erase=True)[2][0, 11], 9)
        self.assertTrue((profile([make(counts='Z'*24)])[2] == 0).all())


class Bounds(unittest.TestCase):
    def test_screen(self):
        self.assertFalse(pass_at([-4, 2], 300, 12))
        self.assertTrue(pass_at([-3.99, 2], 300, 12))
        self.assertFalse(pass_at([-3, 2], 299, 12))
        self.assertFalse(pass_at([-3, 2], 300, 11))
        self.assertEqual(frontier([True]*5 + [False] + [True]*6), 35)
        self.assertIsNone(frontier([True]*11 + [False]))

    def test_denominator(self):
        groups, net, n = totals([2, 1, 1], np.tile([[-1], [1], [1]], (1, 12)))
        self.assertEqual((net.sum(0)[0], n.sum()), (1, 3))
        self.assertEqual(groups.tolist(), [1, 2])

    def test_percentile(self):
        self.assertEqual(ranks(range(4000)), [99.975, 3899.025])
        with self.assertRaises(ValueError):
            wide(np.zeros(12), np.zeros((4, 12)))


if __name__ == '__main__':
    unittest.main()
