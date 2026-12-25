"""Boundaries and a replay on the T-2942 tables, without the new labels."""
import csv
import gzip
import sys
import unittest
from decimal import Decimal
from hashlib import sha256
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run


class Choices(unittest.TestCase):
    def test_split(self):
        rows = run.read()
        times = run.screen(rows)
        cuts = list(run.windows(times))
        self.assertEqual((len(rows), len(times), len(cuts)), (6944, 30, 24))
        self.assertEqual(len({name for name, _, _ in cuts}), 19)
        self.assertEqual(sum(hi-lo for _, lo, hi in cuts), 2400)
        self.assertEqual(sum(x["t"] in times for x in rows.values()), 160)

    def test_wrap(self):
        a = dict(way=359, pulse=Decimal("6.401"))
        b = dict(way=2, pulse=Decimal("6.501"))
        self.assertTrue(run.pair(a, b))
        self.assertFalse(run.pair(a, dict(b, way=1)))
        self.assertFalse(run.pair(a, dict(b, pulse=Decimal("6.500"))))

    def test_overlap(self):
        a = set(range(8))
        self.assertTrue(run.strong(a, set(range(16))))
        self.assertFalse(run.strong(a, set(range(17))))
        self.assertFalse(run.strong(a, set(range(7))))

    def test_competitor(self):
        s = {1: set(range(12)), 2: set(range(12)), 3: {0, 1}}
        self.assertEqual(list(run.links([1], [2, 3], s, run.Counter())), [(1, 2)])
        s[3].add(2)
        self.assertFalse(list(run.links([1], [2, 3], s, run.Counter())))
        self.assertFalse(list(run.links([2, 3], [1], s, run.Counter())))

    def test_fallback(self):
        a = dict(pulse=6, gap=1, level=3, s="A", t=1, night="x",
                 at={k: set() for k in ("C", "A1", "B1")})
        b = dict(a, pulse=8, gap=2)
        q = dict(a, s="B", pulse=7)
        for value, answer in ((None, "W"), (7, "T"), (8, "L")):
            trial = run.trial([a, b, dict(q, pulse=value)], 0, 1, 2)
            self.assertEqual((trial["gap"], trial["both"]), ("W", answer))
        self.assertEqual(run.judge(1, 2, None), "-")

    def test_parent(self):
        rows = run.parse((run.PARENT/"voices.csv.gz").read_bytes(), run.archive("files.sha256"))
        key = {(x["t"], x["s"], x["way"]): x for x in rows.values()}
        self.assertEqual(len(key), len(rows))
        for side in "AB":
            with gzip.open(run.PARENT/f"decisive-{side}.csv.gz", "rt") as f:
                for r in csv.DictReader(f):
                    x = key[int(r["time"]), side, Decimal(r["way"])]
                    at = x.setdefault("at", {h: set() for h in ("A1", "B1", "C")})
                    at[r["hydrophone"]] = set(map(Decimal, r["clicks"].split()))
        self.assertEqual(run.exported(rows), {i for i, x in rows.items() if "at" in x})
        cases, _, control = run.collect(rows, rows)
        self.assertEqual((len(cases), *run.wins(cases)), (80, 75, 68, 55, 39))
        self.assertAlmostEqual(float(control), 1.474223, places=6)
        # T-2942's original --details lines reordered into run.ledger format.
        self.assertEqual(sha256("\n".join(run.ledger(cases)).encode()).hexdigest(),
                         "c73108c2ebb882cde9093bb769467fab794927f6e985d5f504f55cb66e794415")


if __name__ == "__main__":
    unittest.main()
