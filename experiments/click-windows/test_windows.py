"""Synthetic boundary checks. No workbook or recordings needed."""
from decimal import Decimal as D
from fractions import Fraction as F
from pathlib import Path
import random
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import inverse
import rescue
import windows
import xml_check


class BoundaryTests(unittest.TestCase):
    def test_half_open(self):
        t = [D(x) for x in (5, 10, 15, 18, 25)]
        self.assertEqual(list(xml_check.interior(t, 10)), t[:-1])
        ticks = [int(x*windows.UNIT) for x in t]
        self.assertEqual(windows.whole(ticks), ticks[:-1])
        self.assertEqual(windows.whole(ticks[1:-1]), [])

    def test_strict_radius(self):
        for width in (10, 25, 42, 50):
            radius = width * windows.MS
            times = [windows.PERIOD + side*(radius+error)
                     for side in (-1, 1) for error in (-1, 0, 1)]
            actual, ties = windows.phases(times, width)
            self.assertEqual((actual[0], ties), (2, 2))
            if width == 50:
                self.assertEqual(sum(actual), 4)

    def test_all_phases_against_brute_force(self):
        rng = random.Random(20261231)
        t = [D(rng.randrange(30001))/1000 for _ in range(400)] + [D("9.95"), D(0)]
        ticks = [int(x*windows.UNIT) for x in t]
        for w in (10, 25, 42, 50):
            r = D(w)/1000
            expected = [sum(abs((x+15-D(i)/10) % 10-5) < r for x in t) for i in range(100)]
            self.assertEqual(expected, windows.phases(ticks, w)[0])
            self.assertEqual(expected, xml_check.shifted(t, r))

    def test_closed_endpoints(self):
        self.assertEqual(rescue.peak(np.array([0, 2, 2]), np.array([2, 2, 8])), 3)
        w = F(1, 20)
        # With a 10 s shift, 60 ms still touches the 50 ms edge at ±10 ms.
        t = [F(".06"), F(".060001")]
        self.assertEqual(rescue.constrained(t, w, 0, 0, F(10), F(10)), 1)
        self.assertEqual(rescue.phase_bound([F("0.01"), F("9.99"), F(4)], w), 2)

    def test_inverse_union_and_touch(self):
        at = inverse.ticks
        r = inverse.PPM
        # Two observed points are close enough to support one mark.
        self.assertEqual(inverse.upper([at(1)], [at(5), at("5.001")], r, r, None), 1)
        # Contact at the 20 ms span is allowed, one extra tick is not.
        for extra in (0, 1):
            gap = [at(-1), at("-.98")+extra]
            self.assertEqual(inverse.upper(gap, [at(2)], r, r, None), 2-extra)

    def test_relaxed_bounds_cover_explicit_clock(self):
        w = F(".05")
        z = [F(-10), F(-5), F(0), F(10), F(15)]
        boat = [D("15"), D("35")]
        # At shift 20 and unit scale, two direct hits plus three edge rescues.
        cap = rescue.phase_bound(z, w)
        self.assertEqual(cap, 3)
        direct, coarse, fine = rescue.joint(z, boat, cap)
        self.assertGreaterEqual(direct, 2)
        self.assertGreaterEqual(coarse, fine)
        self.assertGreaterEqual(fine, 5)
        exact = inverse.upper([int(v*inverse.SEC) for v in z],
                              [inverse.ticks(v) for v in boat],
                              inverse.PPM, inverse.PPM, inverse.SEC//20)
        self.assertEqual(exact, 5)


if __name__ == "__main__":
    unittest.main()
