"""Analytic fixtures, separate from both rosters. MIT."""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from detector import history, read
from groups import draws, estimate, paired
from peaks import directional
from render import pair
from scenes import Group, region


def fixture():
    # A true return at the first possible lag. No background noise.
    return Group(0, 1, 160, 96, np.array([0]), np.array([384]),
                 np.array([16]), np.zeros((1, 2, 4096), dtype=int))


class Tests(unittest.TestCase):
    def test_isolated_energy(self):
        g = fixture()
        soft, loud = pair(g, "direct")
        for wave, a in ((soft, 24), (loud, 160)):
            np.testing.assert_array_equal(wave[0, 0, 2048:2050], [a, -a])
            np.testing.assert_array_equal(wave[0, 1, 2052:2054], [a, -a])
            self.assertEqual((wave*wave).sum(), 4*(24**2+a**2+16**2))
            self.assertEqual(history(wave, *region("direct"))["mean"][0, 0], 4*a*a)

    def test_differ_and_agree(self):
        # 16^2 times 2048 lies between 25 times the two cue energies.
        for w, expected in (("direct", [2432, -1]), ("late", [3456, 3456])):
            scans = [read(x, *region(w)) for x in pair(fixture(), w)]
            self.assertEqual([r["mean"][0] for r in scans], expected)
            self.assertEqual(scans[0]["fixed"][0], scans[1]["fixed"][0])
            self.assertEqual(scans[0]["median"][0], scans[1]["median"][0])

    def test_strict_power(self):
        z = np.zeros((2, 2, 1152), int)
        z[:, 1, 1024] = z[:, 0, 1028] = [15, 16]
        self.assertEqual(read(z, 1024, 1088)["fixed"].tolist(), [-1, 1024])

    def test_odd_direction_and_echo(self):
        g = fixture()
        for x in pair(g, "reverse"):
            self.assertFalse(directional(x, *region("reverse")).any())
        for x in pair(g, "null"):
            peaks = np.flatnonzero(directional(x, *region("null")))+2176
            self.assertEqual(peaks.tolist(), [2432, 2528])
            self.assertEqual(read(x, *region("null"))["median"].item(), 2432)

    def test_crossed_thresholds(self):
        x = np.zeros((1, 2, 1280), int)
        x[:, :, :512] = 4
        x[:, :, 512:1024] = 6
        x[:, :, 1024:] = 100
        h = history(x, 1024, 1152)
        self.assertEqual(h["median"][0, 0], 26*2048)
        self.assertEqual(h["median"][0, 1], 36*2048)

    def test_unique_and_tied_partners(self):
        x = np.zeros((1, 2, 1280), int)
        x[:, 1, 1030:1032] = 30
        x[:, 0, 1034] = 30
        self.assertEqual(np.count_nonzero(directional(x, 1024, 1088)), 1)
        x[:, 0, 1026] = 30
        self.assertFalse(directional(x, 1024, 1088).any())

    def test_groups_and_arms(self):
        x = np.array([[[1, 0]], [[0, 1]], [[0, 0]]], dtype=bool)
        self.assertEqual(paired(x), (0, 1, 1, 1))
        est = estimate(x, draws(3))
        self.assertEqual((est.value, est.without_min, est.without_max), (0, -.5, .5))


if __name__ == "__main__":
    unittest.main()
