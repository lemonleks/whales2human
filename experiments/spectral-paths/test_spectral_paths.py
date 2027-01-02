"""Check denominators, interval decisions and repeated timestamps without data."""

from fractions import Fraction
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import spectral_paths as study


def event(tick):
    return tuple(tuple(tick + x + 10 * k for x in range(4)) for k in range(4))


class Paths(unittest.TestCase):
    def test_unknown_counts_both_ways(self):
        rows = [excluded, unknown, feasible, unknown, feasible]
        self.assertEqual(study.contrast(set(range(5)), {3, 4}, rows),
                         (Fraction(-1, 6), Fraction(2, 3)))

    def test_block_weights_and_single_group(self):
        rows = [excluded, feasible, feasible, feasible, excluded, excluded, unknown]
        deltas = study.mixed(set(range(7)), {1, 3, 4, 5}, [0, 0, 1, 1, 1, 1, 2], rows)
        self.assertEqual(deltas, {0: (1, 1), 1: (Fraction(-2, 3), Fraction(-2, 3))})
        self.assertEqual(study.average(list(deltas.values())), (Fraction(1, 6),) * 2)
        self.assertIsNone(study.average([]))

    def test_donor_weights(self):
        rows = [study.incompatible([feasible]), study.incompatible([excluded] * 4)]
        self.assertEqual(study.average(rows), (Fraction(1, 2),) * 2)

    def test_early_walk_wins_before_group_labels(self):
        self.assertEqual(study.greedy([event(3), event(0), event(5)]), {1, 2})

    def test_endpoint_reuse_is_buoy_specific(self):
        old = event(100)
        changed = ((1, 2, 3, old[0][-1]), *event(150)[1:])
        reordered = (*old[1:], old[0])
        shared, count = study.reuse([old], [old, changed, reordered])
        self.assertEqual(count, 1)
        self.assertEqual(shared, [(True,) * 4, (True, False, False, False), (False,) * 4])

    def test_one_block_can_change_decision(self):
        rows = {0: (1, 1), 1: (0, 0), 2: (0, 0)}
        self.assertEqual(study.decision(rows, (1, 1), [{1: rows[1], 2: rows[2]}]), "unresolved")
        self.assertEqual(study.decision(rows, (1, 1), [{0: rows[0]}]), "unresolved")

    def test_decision_boundaries(self):
        clear = dict.fromkeys(range(3), (Fraction(1, 3), Fraction(1, 2)))
        self.assertEqual(study.decision(clear, (1, 1), [clear]), "supported here")
        self.assertEqual(study.decision(clear, (0, 1), [clear]), "unresolved")
        null = dict.fromkeys(range(3), (-1, 0))
        self.assertEqual(study.decision(null, (-1, 0), []), "failed")
        del null[2]
        self.assertEqual(study.decision(null, (-1, 0), []), "unresolved")


if __name__ == "__main__":
    _, geo = study.load(Path(sys.argv.pop(1)))
    feasible = geo.Case(1, True, False, False)
    excluded = geo.Case(0, False, False, True)
    unknown = geo.Case(0, False, False, False)
    unittest.main()
