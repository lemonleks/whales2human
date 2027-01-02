"""Synthetic identity, reassignment and cancellation checks."""

from pathlib import Path
import sys
from types import SimpleNamespace
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trace_marks as t


def trace(ticks, wide, narrow, clipped=()):
    return t.trace(SimpleNamespace(boxes=[(v, v, i) for i, v in enumerate(ticks)],
                                   picks=(wide, narrow), clipped=set(clipped)))


class Timing(unittest.TestCase):
    def test_inclusive_boundaries(self):
        r = trace([1000, 11000, 21000], [904, 11096, 21000], [760, 11240, 21241])
        self.assertEqual((t.net(r, "return"), t.net(r, "new")), (2, 0))
        self.assertEqual((r["narrow", "early_unique"], r["narrow", "late_unique"]), (1, 1))
        self.assertEqual(r["narrow", "no_candidate"], 1)

    def test_reassignment_does_not_gain(self):
        r = trace([800, 1000], [1000], [1230])
        self.assertEqual(r["wide", "switch"], 1)
        self.assertEqual(t.net(r, "return"), 1)
        self.assertEqual(r["narrow", "retained_return"], 0)
        self.assertEqual(r["matrix", 1, 2], 1)
        self.assertEqual(r["locked", 1, 0], 1)
        self.assertEqual(r["wide", "gain"], 0)

    def test_two_candidate_gain(self):
        r = trace([1120, 1200], [1290], [1000])
        self.assertEqual((r["narrow", "new"], r["narrow", "return"]), (1, 0))
        self.assertEqual((r["narrow", "low"], r["narrow", "high"]), (0, 1))
        self.assertEqual(r["narrow", "assigned_elsewhere"], 1)

    def test_reverse_return_and_clipping(self):
        r = trace([500, 10500], [300, 10500], [500, 10700], clipped=[1])
        self.assertEqual((t.net(r, "gain"), t.net(r, "return")), (0, 0))
        self.assertEqual(t.net(r, "unclipped_return"), -1)

    def test_same_margin_different_mechanism(self):
        a = trace([1000, 15000], [1000], [1200])
        b = trace([1000, 15000], [1000], [15200])
        self.assertEqual(t.net(a, "gain"), t.net(b, "gain"))
        self.assertEqual((t.net(a, "return"), t.net(b, "return")), (1, 0))
        self.assertEqual(t.assess(a + b, [a, b]), "failed")
        self.assertEqual(t.assess(a + a, [a, a]), "supported here")
        self.assertEqual(t.assess(a, [a]), "unresolved")

    def test_ambiguity_blocks_support(self):
        a = trace([1120, 1200], [1100], [1000])
        self.assertEqual(t.net(a, "return"), 1)
        self.assertEqual(t.assess(a + a, [a, a]), "unresolved")

    def test_alignment_rejects_competing_picks(self):
        with self.assertRaises(ValueError):
            trace([1000], [900, 1100], [])


if __name__ == "__main__":
    unittest.main()
