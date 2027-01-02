"""Independent ranks and hypergeometric sums for the primary and every omission."""

from collections import defaultdict
from functools import lru_cache
from math import comb
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import components_check as alternate

HERE = Path(__file__).resolve().parent


@lru_cache(maxsize=2048)
def fractions(n, m):
    # Enumerate possible first ranks, stopping only when every remaining
    # subset together has probability below 1e-16.
    total = comb(n, m)
    pieces = []
    left = total
    while left * 10**16 > total:
        k = len(pieces) + 1
        pieces.append(comb(n-k, m-1))
        left -= pieces[-1]
    assert 0 <= left
    return np.array([v / total for v in pieces])


def compare(row, truth):
    assert len(row) == len(truth)
    np.testing.assert_allclose(np.array(row, float), truth, atol=5.1e-10, rtol=0)


def verify(folder):
    alternate.check(folder)
    alt, events, _ = alternate.reconstruct(folder)
    anchors = {}
    refs = []
    for key in sorted(alt):
        if key[0] == "S19A":
            anchors.setdefault(events[key], key)
        else:
            refs.append(key)
    x = np.array([alt[k][2] for k in refs], dtype=np.int64)
    line = np.array([k[1] for k in refs])
    truth = np.array([alt[k][3] for k in refs])
    groups = sorted({alt[k][1] for k in anchors.values()})
    code = {g: j for j, g in enumerate(groups)}
    by_group = np.array([code[alt[k][1]] for k in refs])
    members = defaultdict(list)
    for j, k in enumerate(refs):
        members[events[k]].append(j)

    totals = defaultdict(lambda: defaultdict(list))
    checks = 0
    for event, key in anchors.items():
        day, block, prefix, ends, _, _ = alt[key]
        # Lexicographic (distance, CSV line) as one integer instead of stable ties.
        distance = sum(abs(x[:, j] - value) for j, value in enumerate(prefix))
        rank = np.argsort(distance * (line.max()+1) + line)
        miss = truth[rank] != ends
        block_id = by_group[rank]
        full = np.ones(len(refs), bool)
        full[members[event]] = False
        disjoint = full[rank]
        for omit in ["all", *groups]:
            if omit == block:
                continue
            pool = block_id != code.get(omit, -1)
            other = pool & (block_id != code[block])
            m = np.count_nonzero(other)
            assert m >= 5
            first, fixed = [], []
            for keep in (pool, pool & disjoint, other):
                err = miss[keep]
                p = fractions(len(err), m)
                first.append(int(err[0]))
                fixed.append(p @ err[:len(p)])
            totals[omit][day].append(first + fixed)
            checks += 1
    posted = (HERE / "omissions.txt").read_text().splitlines()
    assert len(posted[1:-2]) == len(totals)
    penalties = {}
    for row in posted[1:-2]:
        title, n, dates, *values = row.split()
        cells = totals[title]
        assert int(n) == sum(map(len, cells.values())) and int(dates) == len(cells)
        means = np.mean([np.sum(v, axis=0) / len(v) for v in cells.values()], axis=0)
        penalties[title] = means[4] - means[3]
        compare(values, [*means, penalties[title]])
    total = penalties.pop("all")
    assert set(penalties) == set(groups)
    lo, hi = min(penalties.values()), max(penalties.values())
    compare(posted[-2].split()[-2:], [lo, hi])
    verdict = "PASS" if total >= .05 and lo > 0 else "FAIL"
    assert posted[-1] == verdict
    print("query and deletion combinations", checks, "summaries", len(totals))
    print("primary penalty and deletion limits", *(f"{v:.9f}" for v in (total, lo, hi)), verdict)


if __name__ == "__main__":
    verify(sys.argv[1])
