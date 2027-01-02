"""Small diagnostic cases. The full audit is verify.py."""

from fractions import Fraction as F
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from angles import Arc, ENDS, P, envelope, fixed, inverse
from cartesian import excluded
from degree import decision
from inventory import FLOOR, L, observations
from ranges import extent


class Checks(unittest.TestCase):
    def test_rounding_convention(self):
        for s in (-1, 1):
            for h in range(1, 7):
                m = (0, s-h, -h, s)
                span = extent(m)
                self.assertFalse(span.strict)
                self.assertEqual(span.near, span.far)
                self.assertTrue(extent(m, 36).strict)

    def test_no_single_ray(self):
        self.assertIsNone(extent((0, -1, 0, -1)))

    def test_endfire_signs(self):
        for s in (-1, 1):
            for q in (FLOOR**2, None):
                self.assertEqual(inverse(0, L, s*L, q), (s*P, s*P))

    def test_delay_zero(self):
        # Equal travel times require a source on the perpendicular bisector.
        self.assertEqual(inverse(0, L, 0, FLOOR**2), (-P//20, -P//20))
        self.assertEqual(inverse(0, L, 0, None), (0, 0))

    def test_forced_range(self):
        m = (0, -2, -1, -1)
        self.assertTrue(excluded(F(FLOOR**2), observations(m), 30))
        self.assertFalse(excluded(extent(m).near, observations(m), 30))

    def test_unbounded(self):
        s = extent((0, 0, 0, 0))
        self.assertIsNone(s.far)
        self.assertGreater(s.near, FLOOR**2)
        self.assertEqual(envelope((0, 0, 0, 0), 30, s).side(), 0)

    def test_endpoints_lose_information(self):
        m = (0, -163, -487, -648)
        self.assertTrue(decision(envelope(m, 30, extent(m))))
        self.assertFalse(decision(envelope(m, 30, extent(m, 30, ENDS), ENDS)))

    def test_variable_range(self):
        m = (0, -161, -485, -647)
        self.assertTrue(decision(fixed(m, 30, FLOOR**2)))
        self.assertFalse(decision(envelope(m, 30, extent(m))))

    def test_closed_upper_rounding(self):
        self.assertTrue(decision(Arc((P, P), (P, P))))
        self.assertFalse(decision(Arc((-P, -P), (P, P))))


if __name__ == "__main__":
    unittest.main()
