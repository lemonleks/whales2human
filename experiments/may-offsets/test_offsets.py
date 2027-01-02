"""Synthetic checks without audio, annotations or third-party packages."""

from fractions import Fraction
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import offsets as o


def block(points, wide, narrow, clipped=()):
    b = SimpleNamespace(boxes=[(t, t, i) for i, t in enumerate(points)],
                        picks=(wide, narrow), clipped=set(clipped))
    return o.pairs(b)


class Offsets(unittest.TestCase):
    def test_limits_and_sign(self):
        groups, counts = block([1000, 11000], [904, 11096], [1096, 10904], [0])
        self.assertEqual(counts, (2, 0, 0, 0))
        self.assertEqual(groups["unclipped"], {(11096, 10904)})
        self.assertEqual(o.offsets({"a": [(groups, counts)]}, "unclipped"), [-192])

    def test_earliest_mark_and_shift(self):
        groups, counts = block([1000, 1100], [1050], [1100])
        self.assertEqual(counts, (0, 1, 1, 0))
        self.assertEqual(groups["outside"], {(1050, 1100)})
        self.assertEqual(groups["plus"], {(1050, 1100)})

    def test_direct_bound(self):
        groups, _ = block([], [1000, 11000], [1192, 11193])
        self.assertEqual(groups["outside"], {(1000, 1192)})

    def test_turnover_is_block_local(self):
        files = {"a": [block([1000], [1070], [1070]), block([1100], [1070], [1070])]}
        self.assertEqual(o.turnover(files, "minus"), (1, 1, 0))

    def test_ties_count_in_denominator(self):
        values = [-2, -1, 0, 1, 2, 3]
        self.assertEqual(o.share(values), Fraction(1, 2))
        self.assertEqual(o.signs(values, 1), (1, 3, 2))
        self.assertEqual(o.share(values, 1), Fraction(1, 3))

    def test_equal_files_and_empty_files(self):
        a = block([1000], [999], [1001])
        b = block([1000], [1000], [999])
        files = {"a": [a, a], "b": [b], "empty": []}
        self.assertEqual(o.sensitivity(files), (Fraction(1, 2), [0, 1]))
        self.assertEqual(o.share(o.offsets(files)), Fraction(2, 3))

    def test_decision(self):
        self.assertEqual(o.decision([1, Fraction(1, 2)], [1]), "failed")
        self.assertEqual(o.decision([1, 1], [1, None]), "unresolved")
        self.assertEqual(o.decision([1, 1], [0, 1]), "unresolved")
        self.assertEqual(o.decision([1, 1], [1, 1]), "supported here")


if __name__ == "__main__":
    unittest.main()
