"""Synthetic checks for the information removed and the splits retained."""
import itertools
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rows import Case, Track, masked, match, prepare, verify
from score import folds, gains, predict


class Checks(unittest.TestCase):
    def test_pins(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            (path / "data").write_text("altered")
            (path / "pins").write_text("0"*64 + "  data\n")
            with self.assertRaises(ValueError):
                verify(path, path / "pins")

    def test_window_spacing_and_direction(self):
        lags = np.array([720, 721, 5399, 5400, 10080, 5401, 10079, 721, 721, 721])
        gaps = np.array([0, .099, .301, .31, .31, 0., .31, .1-1e-15, .3+1e-15, .01])
        turn = np.array([0, 350, 55, 0, 0, 10, 0, 9, 9, 11])
        a, b, rest = match(lags, gaps, turn)
        np.testing.assert_equal(np.flatnonzero(a), [1])
        np.testing.assert_equal(np.flatnonzero(b), [2])
        np.testing.assert_equal(np.flatnonzero(rest), [2, 7, 8, 9])
        a, b, _ = match(lags, gaps, turn, 4680)
        np.testing.assert_equal(np.flatnonzero(a), [5])
        np.testing.assert_equal(np.flatnonzero(b), [6])

    def test_mean_over_every_assignment(self):
        t = np.array([1,1,1,1,2,2,3])
        x = np.array([1,2,7,999,9,13,777])
        marked = np.array([True, True, False, False, False, True, False])
        pool = np.array([True, True, True, False, True, True, True])
        expected = np.mean([np.mean((*p, q)) for p in itertools.combinations(x[:3], 2)
                            for q in x[4:6]])
        m, switch = masked(t, x, marked, pool)
        self.assertAlmostEqual(m, expected)
        self.assertTrue(switch)
        self.assertEqual(masked(t, x, marked, marked), (x[marked].mean(), False))

    def test_target_pace_and_later_tracks_do_not_define_the_cue(self):
        def t(i, when, pace, p):
            return Track(i, when, pace, p, 9, 25, 4, True, False, True, True)

        past = [t(0, 0, 1, 4), t(1, 0, 2, 5), t(2, 0, 6, 4.2)]
        for outcome in [0, 7]:
            x = past + [t(3, 900, outcome, 4), t(4, 1200, -9, 4.8)]
            row = prepare({"X": x})[0][0]
            self.assertEqual((row.own, row.far, row.mask, row.switch), (1, 2, 4, True))

    def test_entire_dates_and_adjacent_weeks_out(self):
        w = np.array([0,1,2,2,3,4])
        for train, test in folds(w, w, False):
            self.assertEqual(len(set(w[test])), 1)
            self.assertTrue((abs(w[train] - w[test][0]) >= 2).all())

    def test_unchangeable_selection(self):
        cases = [Case("a", j, j*14, j**2, j, j%3, j%3, False, 0.) for j in range(9)]
        e = predict(cases)
        np.testing.assert_allclose(gains(e), 0., atol=1e-8)
        np.testing.assert_array_equal(e[:, 3], e[:, 5])


if __name__ == "__main__":
    unittest.main()
