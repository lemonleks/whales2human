"""Synthetic checks, no release files required."""
from fractions import Fraction as F
from pathlib import Path
import struct
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import align
import blind
import edges


def row(time="1", duration="0.000025"):
    return {"TsTo": time, "Duration": duration, "REC": "example_1"}


def samples(start, size):
    return b"".join(struct.pack("<hh", i, -i-1) for i in range(start, start+size))


class Alignment(unittest.TestCase):
    def test_exact_strict_boundary(self):
        self.assertEqual(align.expected(row()), 120003)
        self.assertEqual(align.start_frame(row(), 120003), 60000)
        self.assertEqual(align.start_frame(row(duration="0.0000249"), 120003), 59999)
        self.assertEqual(align.start_frame(row(duration="0.0000251"), 120003), 60000)
        with self.assertRaises(ValueError):
            align.nominal(row(time="1.0000001"))

    def test_rounding_choices(self):
        self.assertEqual(edges.boundaries(row(), "decimal", F(1, 2), round), (60000, 120004, 120003))
        self.assertEqual(edges.boundaries(row(), "decimal", F(1, 2), edges.half_up),
                         (60001, 120003, 120003))

    def test_orientation_and_overlap(self):
        a, b = samples(0, 300), samples(119, 250)
        self.assertEqual(align.locate({2: row(), 1: row("1.001")}, {2: a, 1: b}), {(2, 1): -1})
        self.assertEqual(blind.shared({2: a, 1: b}), {(1, 2): -119})
        self.assertEqual(blind.intersection(b, a, -119), b[:181*4])
        self.assertTrue(align.same(b, a, -119))
        for d in (118, 120):
            self.assertFalse(align.same(a, b, d))
        self.assertFalse(align.same(a, blind.exchange(b), 119))
        self.assertFalse(align.same(a, b, 301))

    def test_intersection_limits(self):
        a = samples(0, 300)
        self.assertEqual(blind.shared({1: a, 2: samples(18, 120)}), {(1, 2): 18})
        self.assertEqual(blind.shared({1: a, 2: samples(18, 119)}), {})
        self.assertEqual(blind.shared({1: a, 2: a[:500] + bytes(4)}), {})
        self.assertEqual(blind.shared({1: bytes(600), 2: bytes(520)}), {})
        with self.assertRaises(ValueError):
            blind.shared({1: a + a, 2: a})
        with self.assertRaises(ValueError):
            align.locate({1: row(), 2: row("1.001")}, {1: bytes(1200), 2: bytes(1000)})

    def test_component_origins(self):
        c = blind.components({1: 0, 2: -1, 3: 0, 4: 0, 5: -1}, {(1, 2): -1, (3, 4): 0})
        self.assertEqual((c["fixed nodes"], c["ambiguous nodes"], c["isolated"]), (2, 2, 1))
        self.assertEqual((c["fixed shifted"], c["isolated shifted"]), (1, 1))
        with self.assertRaises(AssertionError):
            blind.components({1: 0, 2: -1, 3: 0}, {(1, 2): -1, (2, 3): 1, (1, 3): 1})


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    unittest.main()
