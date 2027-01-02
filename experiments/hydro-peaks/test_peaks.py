"""Offline checks for peak selection, agreement, controls and the decision."""

from fractions import Fraction
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score


class TestPeaks(unittest.TestCase):
    def test_tie_and_circular_gap(self):
        power = np.array([8., 4, 0, 0, 8, 0, 0, 7])
        self.assertEqual(score.select(power, 2, 4, 0, radius=0).tolist(), [0, 4])
        self.assertEqual(score.select(power, 2, 3, 1, radius=0).tolist(), [4, 1])
        with self.assertRaises(ValueError):
            score.select(power, 3, 4, 0, radius=0)

    def test_roundoff_cannot_move_a_tie_or_force_one(self):
        x = np.ones(50)
        scores = np.zeros(50)
        scores[24:26] = [1, np.nextafter(1., 2.)]
        self.assertEqual(score.best_center(scores, x, 24), 24)
        x[-1] = np.nextafter(1., 2.)
        self.assertEqual(score.best_center(scores, x, 24), 25)

    def test_known_tones(self):
        block = np.zeros(35 * score.F)
        for sec in range(3, 32):
            x = np.arange(960) / score.F
            for delay, hz, amplitude in [(0, 8000, 1), (4800, 500, 3 if sec % 2 else 0)]:
                start = sec * score.F + 4800 + delay
                block[start:start + len(x)] = amplitude * np.hanning(len(x)) * np.sin(2 * np.pi * hz * x)
        band, broad = score.picks(block, 0)
        self.assertEqual((len(band), len(broad)), (29, 29))
        self.assertTrue(np.all(band % score.F < 7200))
        self.assertEqual(int(np.sum(broad % score.F > 7200)), 15)

    def test_lag_sign(self):
        x = np.random.default_rng(5476).normal(size=20 * score.F)
        for ms in (-304, 5):
            self.assertEqual(score.local_clock(x, np.roll(x, ms * 48)), ms)

    def test_inclusive_tolerance(self):
        a = np.array([[500, 2000], [900, 1800]])
        b = np.array([[356, 2144], [755, 1945]])
        self.assertEqual(score.matches(a, b).tolist(), [2, 0])

    def test_every_phase(self):
        n, tol = 41, 2
        a, b = np.array([0, 9, 22]), np.array([1, 11, 29])
        direct = [sum(min((x-y-s) % n, (y+s-x) % n) <= tol for x in a for y in b)
                  for s in range(n)]
        np.testing.assert_array_equal(score.rotations(a, b, n, tol), direct)

    def test_deployment_weights(self):
        zero = np.zeros((3, 2), dtype=int)
        rows = [(5, zero + 29)] * 4 + [(6, zero)] * 8
        self.assertEqual(score.rates(rows)[0, 0], Fraction(1, 2))
        self.assertEqual(score.rates(rows[:-1])[0, 0], Fraction(1, 2))

    def test_decision(self):
        high, low, tie = (4, 2), (2, 1), (1, 1)
        limit = [score.N // 20] * 2
        self.assertEqual(score.decision(high, high, low, [1], limit), "supported here")
        self.assertEqual(score.decision(tie, high, low, [1], limit), "failed")
        for args in [(tie, low, [1], limit), (high, low, [0], limit), (high, high, [1], limit),
                     (high, low, [1], [0, limit[0] + 1]), (high, low, [1], [limit[0] + 1, 0])]:
            self.assertEqual(score.decision(high, *args), "unresolved")


if __name__ == "__main__":
    unittest.main()
