"""Regression examples independent of the Norwegian observations."""
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from cohort import M, Track, covers, rows, select, state
from identify import interval
from scores import predict


def track(marks=()):
    return Track(np.arange(7) * M, np.arange(7.) * 10, np.ones(7, bool), np.array(marks))


class Checks(unittest.TestCase):
    def test_partial_and_unknown_coverage(self):
        a = track()
        a.valid[2] = False
        times = np.array([M, M+1, 2*M, 3*M-1, 3*M, 6*M, 6*M+1])
        self.assertEqual(list(covers(a, times)), [True, False, False, False, True, True, False])

    def test_left_closed_windows(self):
        a = track([2*M, 3*M-1])
        self.assertEqual(list(a.buzz(np.arange(4)*M)), [False, False, True, False])

    def test_future_and_prior(self):
        baseline, _ = rows(track(), track())
        changed, _ = rows(track([3*M]), track([M]))
        self.assertEqual(changed.lead[0], 1)
        self.assertEqual(changed.past[0], 0)
        self.assertEqual(changed.prior[0], baseline.prior[0])
        self.assertNotEqual(changed.written[0], baseline.written[0])
        self.assertEqual(changed.rise[0], -10)

    def test_ties(self):
        self.assertEqual(list(state(np.array([100, 500, 90]), np.array([90, 510, 90]),
                                   np.array([1, 0, 0]))), [11, 12, 2])

    def test_backoff_and_isolation(self):
        t = np.arange(10)
        before = predict(t*0, (t < 4)*1, (t < 5)*1, t < 5, t < 9, t == 9)
        self.assertEqual(list(before[1][0]), [False, True])
        after = predict(t*0, (t < 4)*1, (t < 5)*1, (t < 5) | (t == 9), t < 9, t == 9)
        self.assertTrue(np.array_equal(before[0], after[0]))
        with self.assertRaises(AssertionError):
            predict(t*0, t*0, t*0, t < 5, t < 9, t == 8)

    def test_single_pair_only(self):
        import pandas as pd
        d = pd.DataFrame([(i, j, 0, str(j), i) for i in range(7) for j in (0, 1)],
                         columns=['block', 'direction', 'choice', 'recipient', 't'])
        self.assertEqual(len(select(d)), 14)
        with self.assertRaises(AssertionError):
            select(pd.concat([d, d]))

    def test_unrestricted_mean(self):
        cells = tuple(np.array([x]) for x in (1., .3, .6, .2))
        np.testing.assert_allclose(interval(cells, 0), [.4, .4])
        l, h = interval(cells, 1)
        self.assertAlmostEqual(h-l, 1)
        self.assertTrue(l <= 0 <= h)


if __name__ == '__main__':
    unittest.main()
