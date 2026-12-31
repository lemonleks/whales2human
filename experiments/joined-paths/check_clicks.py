"""Independent path count by dynamic programming over the lag extremes."""
import csv
import hashlib
import sys
import unittest
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import permutations
from pathlib import Path

HERE = Path(__file__).resolve().parent
UNIT = 10**16
MS = UNIT // 1000


def read(name):
    with name.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def ticks(s):
    try:
        n = Decimal(s) * UNIT
        if n.is_finite():
            assert int(n) == n
            return int(n)
    except ArithmeticError:
        pass
    return None


def count(query, stream, width=5*MS):
    if len(query) < 3:
        return Counter()
    # Owner zero identifies a mixture of rows. Distinct alternatives are counted.
    states = Counter({(None, None, None, None): 1})
    for t in query:
        nxt = Counter()
        for u, owner in stream:
            lag = u - t
            if abs(lag) > 401*MS:
                continue
            for (prev, low, high, row), mult in states.items():
                if prev is None:
                    nxt[u, lag, lag, owner] += mult
                elif u > prev and max(lag, high) - min(lag, low) <= width:
                    nxt[u, min(lag, low), max(lag, high), owner if owner == row else 0] += mult
        states = nxt
    owners = Counter()
    for (_, _, _, row), mult in states.items():
        owners[row] += mult
    return owners


def verify(inputs, results):
    src = inputs / "retag.csv"
    assert hashlib.sha256(src.read_bytes()).hexdigest() == "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    rows = dict(enumerate(read(src), 2))
    skip = set()
    for r in read(HERE.parents[1] / "tools/shared-clicks.csv"):
        if r["table"] == "S19A":
            for p in ("", "other_"):
                skip.add((int(r[p+"line"]), int(r[p+"click"])))
    marks, streams = {}, defaultdict(list)
    for i, row in rows.items():
        t = ticks(row["TsTo"])
        n = ticks(row["nClicks"])
        if t is None or n is None or n % UNIT or not 3 <= n // UNIT <= 41:
            continue
        stamps = [t]
        for j in range(1, n // UNIT):
            gap = ticks(row[f"ICI{j}"])
            if not gap or gap < 0:
                break
            stamps.append(stamps[-1] + gap)
        else:
            marks[i] = stamps
            streams[row["Tag"], row["REC"]].extend((s, i, j) for j, s in enumerate(stamps, 1))

    details = {int(r["opener"]): r for r in read(results / "identity.csv")}
    all_queries = {int(r["opener"]): r for r in read(results / "queries.csv")}
    total = hit = elsewhere = removed = 0
    for case in read(results / "endpoints.csv"):
        op, alt, ref = [int(case[k]) for k in ("opener", "matched_opener", "ref_join")]
        z = rows[alt]
        offset = marks[alt][0] - marks[op][0]
        all_marks = [(s-offset, i, j) for s, i, j in streams[z["Tag"], z["REC"]]
                     if marks[ref][0] - 401*MS <= s-offset <= marks[ref][-1] + 401*MS]
        stream = [(t, i) for t, i, j in all_marks if (i, j) not in skip]
        q = [t for j, t in enumerate(marks[ref], 1) if (ref, j) not in skip]
        tail = [t for j, t in enumerate(marks[ref], 1) if j >= 3 and (ref, j) not in skip]
        owners = count(q, stream)
        assert sum(owners.values()) == int(all_queries[op]["paths"])
        assert owners[0] == int(all_queries[op]["mixed"])
        if op not in details:
            continue
        info = details[op]
        owner = int(info["nominated"])
        desired = Counter({owner: 1})
        assert int(owners == desired) == int(info["primary"])
        assert int(count(tail, stream) == desired) == int(info["suffix"])
        assert int(count(q, stream, 2*MS) == desired) == int(info["narrow"])
        assert int(count(marks[ref], [(s, i) for s, i, _ in all_marks]) == desired) == int(info["retain_shared"])
        assert sum(count(q, [(s, i) for s, i in stream if i != owner]).values()) == int(info["alternatives"])
        gone = sum(count(q[:j] + q[j+1:], stream) == desired for j in range(len(q)))
        assert gone == int(info["drop_success"])
        removed += gone
        gaps = tuple(b-a for a, b in zip(q, q[1:]))
        result = []
        for perm in set(permutations(gaps)) - {gaps}:
            decoy = [q[0] + sum(perm[:i]) for i in range(len(q))]
            result.append(count(decoy, stream))
        assert len(result) == int(info["decoys"]) and sum(bool(r) for r in result) == int(info["hits"])
        assert sum(sum(r.values()) == 1 and not r[0] for r in result) == int(info["unique_hits"])
        total += len(result)
        hit += sum(bool(r) for r in result)
        elsewhere += sum(any(k != owner for k in r) for r in result)
    print("Confirmed", len(all_queries), "queries and", len(details), "proposed links.")
    print("Successful single deletions", removed, "decoys", total, "hits", hit, "other rows or mixed", elsewhere)


class Examples(unittest.TestCase):
    def test_examples(self):
        sys.path.insert(0, str(HERE))
        from clicks import paths, unique
        q = [Decimal(x) for x in ("0", "1", "2")]
        stream = [(q[0], 1), (q[1], 1), (q[2] + Decimal(".005"), 1)]
        self.assertEqual(unique(paths(q, stream)), 1)
        self.assertEqual(paths(q, stream[:-1]), [])
        self.assertEqual(paths(q, stream + [(q[2] + Decimal(".0051"), 2)]), [(1, 1, 1)])
        mixed = sorted(stream + [(q[1], 2)])
        self.assertEqual(set(paths(q, mixed)), {(1, 1, 1), (1, 2, 1)})
        self.assertIsNone(unique(paths(q, mixed)))
        self.assertEqual(count([int(t*UNIT) for t in q], [(int(t*UNIT), i) for t, i in mixed]), {0: 1, 1: 1})


if __name__ == "__main__":
    Examples("test_examples").debug()
    verify(*(Path(x) for x in sys.argv[1:]))
