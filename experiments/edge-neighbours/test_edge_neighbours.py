"""Synthetic checks for joins, ambiguous links and incomplete coverage."""

from collections import Counter
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from edge_neighbours import Links, bounds


def key(t):
    return t, t+5, t+10, t+15


class NeighbourTests(unittest.TestCase):
    def setUp(self):
        self.row = tuple(map(key, range(0, 60, 10)))
        self.db = {k: np.full(4, 1.0) for k in self.row}

    def test_both_orientations_and_a_tie_on_one_buoy(self):
        links = Links([self.row[:4], self.row[1:5]])
        for i, edge in [(1, (1, 0)), (3, (0, 3))]:
            k = self.row[i]
            self.db[k][:] = 0
            self.assertEqual(links.classify(k, [edge], self.db), "low")
            self.db[k][2] = 1
            self.assertEqual(links.classify(k, [edge], self.db), "inside_fail")

    def test_one_tick_on_a_breaks_the_join(self):
        a, b, c, d, e, _ = self.row
        changed = (*b[:3], b[3]+1)
        links = Links([(a, b, c, d), (changed, c, d, e)])
        self.assertEqual(links.b_only[0, 3], {1})
        self.assertFalse(links.exact[0, 3])
        self.assertEqual(links.collisions, {b, changed})
        self.db[d][:] = 0
        self.assertEqual(links.classify(d, [(0, 3)], self.db), "missing")
        self.assertEqual(links.classify(d, [(0, 3)], self.db, relaxed=True), "low")

    def test_duplicate_continuation_does_not_add_a_vote(self):
        links = Links([self.row[:4], self.row[1:5], self.row[1:5]])
        k = self.row[1]
        self.db[k][:] = 0
        pooled = links.pool([(1, 0), (2, 0)])
        self.assertEqual(len(pooled), 1)
        self.assertEqual(links.classify(k, pooled[k], self.db), "low")

    def test_conflicting_continuation_is_unknown(self):
        a, b, c, d, e, f = self.row
        links = Links([(a, b, c, d), (b, c, d, e), (b, c, d, f)])
        self.assertEqual(links.classify(d, [(0, 3)], self.db), "ambiguous")

    def test_inside_failure_without_extension(self):
        links = Links([self.row[:4]])
        self.assertEqual(links.classify(self.row[0], [(0, 0)], self.db), "known_fail")

    def test_outside_failure_and_partial_collision(self):
        a, b, c, d, e, f = self.row
        other = (*e[:3], e[3]+1)
        links = Links([(a, b, c, d), (b, c, d, e), (other, f, key(60), key(70))])
        self.db[d][:] = 0
        self.db[e][1] = -1
        self.assertEqual(links.classify(d, [(0, 3)], self.db), "outside_fail")
        self.assertEqual(links.classify(d, [(0, 3)], self.db, mask=True), "masked")

    def test_disjoint_counts_shared_neighbour_marks(self):
        a, b, c, d, e, f = self.row
        rows = [(a, b, c, d), (b, c, d, e), (e, f, key(60), key(70))]
        links = Links(rows)
        self.assertEqual(set(links.disjoint(links.pool([(2, 3), (0, 3)]))), {d})

    def test_coverage_bounds_and_strict_majority(self):
        self.assertEqual(bounds(Counter()), (0, 0, "open"))
        self.assertEqual(bounds(Counter(low=2, missing=1)), (2, 3, "majority"))
        self.assertEqual(bounds(Counter(low=1, outside_fail=2, missing=1)), (1, 2, "no_majority"))
        self.assertEqual(bounds(Counter(low=1, masked=1, ambiguous=1)), (1, 3, "open"))


if __name__ == "__main__":
    unittest.main()
