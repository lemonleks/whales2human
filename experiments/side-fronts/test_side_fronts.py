"""Deterministic checks independent of the Norway recording."""

from fractions import Fraction
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import side_fronts as study


def inject(frame, offset, delay):
    t = study.windows.HALF + offset
    wave = np.hanning(51) * np.sin(np.arange(51) * .7)
    for x, lag in zip(frame, [0, delay, delay, delay], strict=True):
        x[t + lag - 25:t + lag + 26] += wave


def example():
    return np.random.default_rng(87).normal(0, .001, (4, 35400))


class Marks(unittest.TestCase):
    def test_sign_and_missing_top(self):
        for lag in (-21, 21):
            frame = example()
            inject(frame, 0, lag)
            m = study.measure(frame, 0)
            self.assertTrue(m.side)
            self.assertEqual(m.lags, (lag,) * 3)
            self.assertEqual(m.sign, -lag // 21)
            frame[0] = np.nan
            self.assertEqual(study.measure(frame, 0), study.Mark(True, None))
            frame[2] = 0
            self.assertEqual(study.measure(frame, 0), study.Mark(False, None))

    def test_thresholds(self):
        levels = [3] * 4
        pairs = {edge: (.55, 21 if edge[0] == 0 else 0) for edge in study.angle.EDGES}
        pairs[1, 3] = (.55, 2)
        self.assertEqual(study.qualify(levels, pairs).sign, -1)
        pairs[1, 3] = (.55, 3)
        self.assertFalse(study.qualify(levels, pairs).side)
        pairs[1, 3] = (.549, 0)
        self.assertFalse(study.qualify(levels, pairs).side)
        self.assertEqual(study.Mark(True, (10, -12, 11)).sign, -1)
        self.assertEqual(study.Mark(True, (10, -12, 10)).sign, 0)

    def test_earlier_front(self):
        for lag in (-21, 21):
            x = example()
            inject(x, 0, 21)
            m = study.measure(x, 0)
            step, flip, same = study.prediction(m, 10.2)
            self.assertEqual(step, round(20.4 * 21 / study.ALTITUDE - 31.5))
            np.testing.assert_allclose(flip, -same)
            inject(x, -step, lag)
            hits = study.earlier(x, m, 10.2)
            self.assertEqual(hits[0], (lag < 0, lag > 0))
            self.assertFalse(any(any(row) for row in hits[1:]))
        self.assertIsNone(study.prediction(m, 1))
        self.assertIsNone(study.prediction(study.Mark(True, (-21,) * 3), 10.2))

    def test_groups(self):
        above = study.Mark(True, (21,) * 3)
        below = study.Mark(True, (-21,) * 3)
        missing = study.Mark(False, None)
        e = study.Event("excluded", 5, (above, below, missing, missing))
        self.assertTrue(e.mixed)
        self.assertFalse(e.strict or e.complete)
        self.assertEqual(e.signed, 2)
        other = study.Event("feasible", 5, (below,) * 4)
        rows = [e, other, other, e._replace(group="open"), other._replace(block=34),
                other._replace(block=92, group="excluded"), e._replace(group="feasible", block=92)]
        self.assertEqual(study.contrast(rows), {5: 1, 92: -1})
        self.assertEqual(study.contrast(rows, "strict"), {5: 0, 92: 0})

    def test_decision(self):
        main = dict.fromkeys(range(5), Fraction(1, 5))
        self.assertEqual(study.decision([20, 19, 0], main, [0, 0]), "supported here")
        self.assertEqual(study.decision([20, 20, 0], main, [0, 0]), "withheld")
        self.assertEqual(study.decision([19, 0, 0], main, [0, 0]), "withheld")
        self.assertEqual(study.decision([20, 0, 0], main, [0, Fraction(1, 5)]), "unresolved")
        self.assertEqual(study.decision([20, 0, 0], {5: 1, 34: 0}, [0, 0]), "unresolved")
        self.assertEqual(study.decision([20, 0, 0], {5: 1, 34: -1}, [-1, -1]), "failed")


if __name__ == "__main__":
    unittest.main()
