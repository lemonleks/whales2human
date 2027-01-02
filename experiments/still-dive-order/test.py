"""Constructed contrasts and small exhaustive comparisons. No field data."""
from itertools import combinations, product
from pathlib import Path
from random import Random
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check
import score


def end(line, t, role, r=0, z=20):
    return score.pool.End("tag", "day", line, role, t, z, 0, r, True, True, ())


class Test(unittest.TestCase):
    def test_bridge(self):
        rec = object.__new__(score.pool.Record)
        rec.fs, rec.on, rec.off, rec.tag, rec.bad = 10, 0, 200, "tag", []
        rec.p = np.full(2000, 10.)
        a, b = end(1, 40, 0), end(2, 100, 1, z=40)
        self.assertTrue(score.pool.compatible(a, b))
        rec.p[1300] = 9
        self.assertEqual(score.bridge(rec, b, a), "same")
        self.assertEqual(score.bridge(rec, a, b, 30), "shallow")
        rec.p[657] = 9.99  # between integer seconds
        self.assertEqual(score.bridge(rec, a, b), "shallow")
        rec.bad = [(657, 657)]
        self.assertEqual(score.bridge(rec, a, b), "gap")

    def test_order(self):
        # In both orders the earlier reading has a larger residual.
        p = end(1, 0, 0, 2), end(2, 60, 1)
        q = end(3, 180, 0), end(4, 120, 1, 2)
        self.assertEqual(len(score.choose([p, q], True)), 2)
        self.assertEqual(score.grouped([p, q]), {"day": 0})
        self.assertEqual(sum(score.effect(x, "order") for x in (p, q)), 4_000_000)
        overlap = end(5, 180, 0), end(6, 119.99, 1)
        self.assertEqual(score.choose([p, overlap], True), [])
        self.assertEqual(score.choose([], True), [])
        self.assertEqual(score.effect(p, "R"), score.effect(p, "order"))
        self.assertEqual(score.effect(q, "R"), -score.effect(q, "order"))

    def test_brute_force(self):
        rng = Random(5532)
        for _ in range(20):
            rows = [end(i, rng.randrange(400), i % 2, rng.randint(-5, 5)) for i in range(8)]
            edges = [(a, b) for a, b in product(rows, repeat=2) if score.pool.compatible(a, b)]
            sets = check.enumerate_sets(edges)
            exact = {}
            for k in range(5):
                for group in combinations(edges, k):
                    ts = sorted(x.t for pair in group for x in pair)
                    if any(t-s < 60 for s, t in zip(ts, ts[1:])):
                        continue
                    count = sum(a.t < b.t for a, b in group)
                    exact.setdefault((count, k-count), []).append(group)
            self.assertEqual({k: v[0] for k, v in sets.items()}, {k: len(v) for k, v in exact.items()})
            for key, groups in exact.items():
                self.assertEqual(sets[key][3], set.intersection(*map(set, groups)))
                self.assertEqual(sets[key][2], set.intersection(*({x for p in g for x in p} for g in groups)))
            for balanced in (False, True):
                keys = [key for key in exact if not balanced or key[0] == key[1]]
                k = max(map(sum, keys))
                self.assertEqual(len(score.choose(edges, balanced)), k)
                if not k:
                    continue
                for metric, sign in product(("order", "R"), (1, -1)):
                    def cost(group):
                        return sum(sign*score.effect(p, metric) for p in group)
                    best = min(cost(g) for key in keys if sum(key) == k for g in exact[key])
                    self.assertEqual(cost(score.choose(edges, balanced, metric, k, sign)), best)


if __name__ == "__main__":
    unittest.main()
