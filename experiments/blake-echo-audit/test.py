"""Deterministic synthetic pair screens. No audio download."""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit


class Pairs(unittest.TestCase):
    def setUp(self):
        # Two later arrivals 100 ms behind lower partners. The withheld
        # partner at 1400 ms should predict the higher pulse at 1500 ms.
        self.t = np.array([900, 1000, 1400, 1900, 2000]) * 16
        self.az = np.array([179., -179., 177., 178., -178.])
        self.el = np.array([5., 11., 5., 6., 11.])

    def screen(self):
        return audit.flag(self.t, self.az, self.el, 1, 4, 4)

    def counts(self, peak=1500, direction=(-177., 11.)):
        return audit.match(self.t, self.az, self.el, 1, 4, (0, 3), peak*16, direction, 4)[1]

    def test_wrap_and_shift(self):
        self.assertEqual(self.screen(), ("unique", (0, 3)))
        self.assertEqual(self.counts()[1], (1, 0, 0))
        self.assertEqual(self.counts(1520)[1], (0, 1, 0))
        self.assertEqual(self.counts(1480)[1], (0, 0, 1))
        self.assertEqual(self.counts(1600)[1], (0, 0, 0))

    def test_multiple_partners(self):
        self.t[2] = 1896*16
        self.assertEqual(self.screen(), ("multiple", None))

    def test_incomplete(self):
        self.t -= 500*16
        self.assertEqual(self.screen(), ("unknown", None))

    def test_missing_direction(self):
        self.el[0] = np.nan
        self.assertEqual(self.screen(), ("unknown", None))
        self.assertEqual(self.counts(direction=None), ((1, 0, 0), (0, 0, 0)))

    def test_wrong_height_and_reuse(self):
        self.assertEqual(self.counts(direction=(179., 9.))[1], (0, 0, 0))
        self.assertEqual(self.counts(1000)[0], (0, 0, 0))
        self.el[3] += 0.01
        self.assertEqual(self.screen(), ("none", None))

    def test_boundary(self):
        self.assertEqual(self.counts(1504)[1], (1, 0, 0))
        self.assertEqual(self.counts(1505)[1], (0, 0, 0))
        self.t[3] += 64
        self.assertEqual(self.screen()[0], "unique")
        self.t[3] += 1
        self.assertEqual(self.screen()[0], "none")


if __name__ == "__main__":
    unittest.main()
