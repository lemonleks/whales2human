"""Small synthetic controls. No whale data needed."""

from fractions import Fraction as F
from itertools import permutations, product
from pathlib import Path
from random import Random
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from challenge import measurement, pava, pairs
from completion import projection, roots
from exact import pack, margins
from identity import ratio_bounds
from linkage import Peak, US, thin, best, peak, reciprocal, holdout
from minute import File, propose
from score import dates_interval, blocks
from selective import options, combinations, recover


def depth(d, angle):
    return dict(
        clicks="22", height="17", bearing=str(angle), interval="0.5", loud="20", depth=str(d)
    )


class LinkTests(unittest.TestCase):
    def test_right_and_left_cut(self):
        self.assertEqual(thin([1, 20000, 20001, 20002, 40001]), [1, 20001, 40001])
        self.assertEqual(best([2, 12002, 12003]), (2, 0))
        self.assertEqual(best([]), (0, 0))

    def test_offset_and_tie(self):
        # Each file is cut before reading test outcomes. Only 12 of 14 survive.
        x = [(42 * i + 3 * i * i) * 10_000 for i in range(12)]
        x[-1] = 25 * US
        y = [t + 330 * US for t in x]
        p = peak(x + [60 * US, 90 * US], y + [390 * US, 420 * US], 381, 51)
        self.assertEqual((p.n, p.span), (12, 25 * US))
        self.assertEqual(peak(x, y, 381, 51), p)
        self.assertTrue(p.acceptable(12))
        self.assertFalse(peak(x, y, 381, 31).acceptable(12))
        self.assertFalse(peak(x, sorted(y + [s + US for s in y]), 381, 51).acceptable(12))

    def test_unique_both_directions(self):
        a = Peak(14, 102 * US, 21 * US, 7)
        b = Peak(13, 102 * US, 23 * US, 1)
        self.assertEqual(reciprocal({(0, 3): a, (2, 3): b}), {0: (3, a)})
        self.assertFalse(reciprocal({(0, 3): a, (2, 3): a}))
        self.assertFalse(reciprocal({(0, 3): a, (0, 4): a}))
        self.assertFalse(reciprocal({(0, 3): a, (2, 3): Peak(14, 102 * US, 3, 0)}))

    def test_coincidences_are_not_reused(self):
        self.assertEqual(
            holdout(
                [60 * US, 60 * US + 20_000, 85 * US], [390 * US + 10_000, 415 * US], 381, 102 * US
            ),
            1,
        )
        self.assertFalse(Peak(12, 0, 20 * US - 1, 0).acceptable(12))
        self.assertFalse(Peak(12, 0, 20 * US, 7).acceptable(12))

    def test_future_blind_and_two_excluded(self):
        k = ("x", "20191030T004200Z")
        d = {m: {0: depth(140, 0), 1: depth(230, 40), 2: depth(455, -50)} for m in (5, 6)}
        f = File(539, True, {0: 160, 1: 180, 2: 420}, d)
        before = propose(k, f, 6)
        self.assertEqual(len(before), 3)
        self.assertEqual(before[0]["A"], 342.5)
        f.data[7] = {0: depth(2000, 0)}
        self.assertEqual(propose(k, f, 6), before)
        for x in before:
            x.update(block="d", y=100 + x["track"])
        q = pairs(before, {k: f}, "y")
        self.assertEqual(len(q), 3)
        self.assertEqual(q[0]["external"], 0)
        self.assertEqual(q[0]["A"], 45)
        f.ready[2] = 421
        after = propose(k, f, 6)
        self.assertEqual(len(after), 2)
        for x in after:
            x.update(block="d", y=100 + x["track"])
        self.assertEqual(pairs(after, {k: f}, "y"), [])


class Objectives(unittest.TestCase):
    def test_shared_denominator_global_optimum(self):
        rng = Random(284)
        parts = [[0, 1], [2, 3, 4]]
        w = np.array([0.25, 0.25, 1 / 6, 1 / 6, 1 / 6])
        witness = 0
        for _ in range(120):
            h, p, y = [np.array([rng.uniform(-2, 5) for _ in range(5)]) for _ in range(3)]
            got = ratio_bounds(y, h, p, w, parts)
            losses = []
            for a, b in product(*(permutations(y[s]) for s in parts)):
                z = np.array(a + b)
                losses.append(100 * (1 - sum(w * (z - p) ** 2) / sum(w * (z - h) ** 2)))
            self.assertAlmostEqual(got["min_pct"], min(losses), places=8)
            self.assertAlmostEqual(got["max_pct"], max(losses), places=8)
            witness += abs(got["min_pct"] - got["min_gain_fixed_scale"]) > 1
        self.assertGreater(witness, 30)

    def test_total_loss_zero_precludes_ratio(self):
        with self.assertRaises(ValueError):
            ratio_bounds(
                np.array([0.0, 1.0]), np.array([1.0, 0.0]), np.zeros(2), np.ones(2) / 2, [[0, 1]]
            )

    def test_centered_gain_invariant_to_level_and_unknown_extrema(self):
        rows = [
            dict(file="f", day="d", block="d", m=2, track=i, y=i, h=i * 1.5, p=i * 3)
            for i in range(4)
        ]
        x = measurement(rows, "y", "h", "p")
        for r in rows:
            r["y"] += 3000
        self.assertAlmostEqual(measurement(rows, "y", "h", "p")["nominal_m2"], x["nominal_m2"])
        rows[0]["y"] = rows[2]["y"] = None
        want = measurement(rows, "y", "h", "p")
        v = []
        for a, b in product((0, 1500), repeat=2):
            rows[0]["y"], rows[2]["y"] = a, b
            v.append(measurement(rows, "y", "h", "p")["nominal_m2"])
        self.assertAlmostEqual(min(v), want["min_m2"])
        self.assertAlmostEqual(max(v), want["max_m2"])

    def test_monotone_envelope_by_partitions(self):
        rng = Random(193)
        for k in range(1, 8):
            for _ in range(23):
                a = sorted(rng.randrange(5) for _ in range(k))
                b = np.array([rng.randrange(-4, 5) for _ in range(k)], float)
                v = pava(a, b)
                opt = float("inf")
                for mask in range(1 << (k - 1)):
                    edges = (
                        [0]
                        + [i for i in range(1, k) if mask >> (i - 1) & 1 and a[i] != a[i - 1]]
                        + [k]
                    )
                    z = [sum(b[i:j]) / (j - i) for i, j in zip(edges, edges[1:])]
                    if z != sorted(z):
                        continue
                    opt = min(
                        opt, sum(sum((b[i:j] - x) ** 2) for i, j, x in zip(edges, edges[1:], z))
                    )
                self.assertAlmostEqual(sum((b - v) ** 2), opt)

    def test_zero_loss_block_and_clustering(self):
        self.assertEqual(len(set(blocks(["20200131", "20200201", "20200204"]).values())), 2)
        obs = [dict(file=i, day=i, block=i) for i in range(2)]
        v, t = dates_interval(obs, [np.array([0.0, 2.0]), np.array([0.0, 4.0])])
        self.assertEqual(v, 0.5)
        self.assertIsNone(t["day"]["groups"][0]["estimate"])
        self.assertGreater(t["block"]["undefined_draws"], 0)
        self.assertEqual(t["block"]["undefined_deletions"], 1)
        self.assertEqual(t["block"]["interval"], [0.5, 0.5])


def edge(i, j, a, b):
    return dict(file="x", m=0, src=i, dst=j, left=a, right=b, ids=(i, j), y=(a, b))


class Recovery(unittest.TestCase):
    def test_one_depth_cannot_split(self):
        rows = [edge(0, 1, None, 2), edge(0, 2, None, 1)]
        z, v, proof, count = projection(rows, np.array([1.0, 3.0]), np.array([1.0, -1.0]))
        self.assertEqual(count, 1)
        np.testing.assert_allclose(z, [-1, 1], atol=1e-10)
        np.testing.assert_allclose(v, 0, atol=1e-10)
        self.assertEqual(len(proof), 1)

    def test_fully_unobserved_triangle(self):
        rows = [edge(0, 1, None, None), edge(1, 2, None, None), edge(0, 2, None, None)]
        # Exact cycle consistency forbids a difference of 1,1,-1.
        v = np.array([1.0, 1.0, -1.0])
        z, d, _, n = projection(rows, v, v)
        self.assertEqual(n, 3)
        np.testing.assert_allclose(z, v, atol=1e-10)
        np.testing.assert_allclose(d, 0, atol=1e-10)
        tab, _ = options(rows, v, v)
        self.assertEqual(sorted(tab[:, 3]), [0, 0, 0, 0, 1, 1, 1, 3])

    def test_graph_dynamic_program_against_cartesian_products(self):
        rng = Random(545)
        for trial in range(40):
            grouped = []
            exact = []
            for m in range(2):
                edges = [
                    edge(0, 1, 3, 8),
                    edge(0, 2, 3, None),
                    edge(1, 2, 8, None),
                    edge(0, 3, 3, None),
                    edge(2, 3, None, None),
                ]
                pred = np.array([rng.randrange(-3, 4) for _ in edges], float)
                diff = np.array([rng.randrange(-2, 3) for _ in edges], float)
                for r, h, p in zip(edges, pred, diff):
                    r.update(m=m, own_hat=F(int(h)), outside_hat=F(int(h + p)))
                grouped.append(options(edges, pred, diff))
                exact.append(pack(edges))
            table = combinations(grouped)
            for q in (1, -1, 3):
                # Max q times the margin, at threshold q/20, in either direction.
                a, b, c, n = table
                val = q * 20 * a - q * q * b + 400 * c
                (value,) = margins([exact], q, 20, 2520, "select")
                self.assertAlmostEqual(float(value) / 2520, float(max(val)))
                num, den, k = recover(grouped, int(np.argmax(val)), q / 20)
                self.assertAlmostEqual(q * 20 * num - q * q * den, float(max(val)))
                self.assertEqual(k, n[np.argmax(val)])

    def test_real_extremes(self):
        for a in (-4, 0, 8):
            for q in roots(a, 9, 3):
                self.assertAlmostEqual(9 * q * q - a * q, 3)
                self.assertAlmostEqual((a + 6 / q) / (9 + 3 / q**2), q)
        with self.assertRaises(ValueError):
            roots(0, 0, 1)


if __name__ == "__main__":
    unittest.main()
