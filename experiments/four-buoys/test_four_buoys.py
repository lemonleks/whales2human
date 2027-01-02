"""Small exact checks for four-buoy comparisons."""

from collections import Counter
from contextlib import redirect_stdout
from fractions import Fraction
from io import StringIO
from itertools import product
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from four_buoys import bounds, combine, decision, evaluate, reference, stats


class FourBuoyTests(unittest.TestCase):
    def test_all_relative_offsets(self):
        rows = [(1, 0, 1, 1), (1, 1, 0, 1), (0, 1, 1, 0), (1, 1, 0, 0)]
        n = len(rows)
        for common in (False, True):
            expected = Counter()
            for shifts in product(range(n), repeat=3):
                if common and len(set(shifts)) != 1:
                    continue
                offsets = (0, *shifts)
                count = sum(all(rows[(i+s) % n][j] for j, s in enumerate(offsets)) for i in range(n))
                expected[count] += 1
            self.assertEqual(reference(rows, common), expected)

    def test_constant_cell_cannot_supply_evidence(self):
        self.assertEqual(reference([(1, 1, 1, 1)]), Counter({1: 1}))
        self.assertEqual(reference([(1, 0, 1, 1)]*3), Counter({0: 27}))
        self.assertEqual(stats(Counter({2: 8}), 2), (0, 1))

    def test_total_mass_and_inclusive_tail(self):
        joint = combine([Counter({0: 1, 1: 1}), Counter({0: 2, 1: 1})])
        self.assertEqual(joint, Counter({0: 2, 1: 3, 2: 1}))
        self.assertEqual(stats(joint, 1), (Fraction(1, 6), Fraction(2, 3)))

    def test_partial_coverage(self):
        falls = [(1, 1, 1, 1), (0, 1, 1, 1), (0, 0, 0, 0), (1, 1, 0, 1)]
        masks = [(1, 1, 1, 1), (0, 1, 1, 1), (0, 0, 0, 0), (0, 0, 1, 0)]
        self.assertEqual(bounds(falls, masks), [1, 1, 0, 1, 1, 1, 3, 1])

    def test_rotations_do_not_mix_groups_or_blocks(self):
        rows = [(1, 1, 1, 1), (0, 0, 0, 0), (0, 0, 0, 0)]
        with redirect_stdout(StringIO()):
            result, omissions = evaluate("primary", rows, "XFX", [5, 5, 34], range(3))
        self.assertEqual(result, (0, 1))
        self.assertEqual(omissions, [0, 0])

    def test_decision(self):
        self.assertEqual(decision(Fraction(1, 20), [1, 2], 1), "enriched here")
        self.assertEqual(decision(Fraction(1, 19), [1, 2], 1), "unresolved")
        self.assertEqual(decision(0, [1, 0], 1), "unresolved")
        self.assertEqual(decision(0, [1, 2], 0), "unresolved")


if __name__ == "__main__":
    unittest.main()
