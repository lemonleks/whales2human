"""Upper bounds with unresolved source flags. Read role-plan.md before use."""
from collections import Counter, defaultdict
from csv import DictReader
from hashlib import sha256
from itertools import chain, combinations, product
from math import floor
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import csc_matrix

sys.path.insert(0, str(Path(__file__).resolve().parent))
from link_bound import S01, TAGS, link, openings, eligible

STOP = {"119a": 33440, "119b": 31580, "078a": 35570, "078c": 16346,
        "090a": 36851, "090b": 32455}
DAYS = tuple(x[:3] for x in TAGS)
PANELS = ("fixed", "both", "neither", "primary", "free", "marks", "outer", "five")


def development(path):
    if sha256(path.read_bytes()).hexdigest() != S01:
        raise ValueError("Wrong S01 version")
    tags = {d[:3] + c for d in TAGS for c in d[3:]}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        header = next(stream)
        # Keep line locators, omitting non-development fields before CSV parsing.
        lines = (s if s.partition(",")[0].strip('"')[2:6] in tags else "skip\n"
                 for s in stream)
        return list(DictReader(chain([header], lines)))


def digest(rows):
    return sha256("".join(",".join(map(str, r)) + "\n" for r in sorted(rows)).encode()).hexdigest()


def catalogue(data, five):
    if five:
        data = data.copy()
        data[3514-2] = dict(data[3514-2], nClicks="5")
    calls, near = openings(data)
    links = sorted(link(calls))
    assert len(links) == 273 and len(set(chain.from_iterable(links))) == 546
    flags = {}
    counts = Counter()
    for i, j in links:
        n = int(calls[i][1]) + int(calls[j][1])
        flags[i, j] = ("neither", "single", "both")[n]
        contested = i in near or j in near
        counts["competing" if n == 1 and contested else flags[i, j]] += 1
    assert counts == {"both": 45, "neither": 114, "single": 97, "competing": 17}
    return calls, near, flags


def choices(table, panel):
    calls, near, flags = table
    directed, rejected = [], Counter()
    for (i, j), kind in sorted(flags.items()):
        if kind != "single" and panel in ("fixed", "both", "neither") and panel != kind:
            continue
        if (sum(calls[i][2]) < .5) != (sum(calls[j][2]) < .5):
            rejected[kind, "tempo"] += 1
            continue
        if panel not in ("marks", "outer") and (i in near or j in near):
            rejected[kind, "mark"] += 1
            continue
        for a, b in ((i, j), (j, i)):
            if kind == "single" and panel not in ("free", "outer") and not calls[a][1]:
                continue
            if any(floor(calls[k][3][0]*10) < 154 or
                   floor(calls[k][3][4]*10) + 350*(k == b) >= 10*STOP[calls[k][0]]
                   for k in (a, b)):
                rejected[kind, "clock direction"] += 1
                continue
            directed.append((a, b))
    return sorted(directed), rejected


def candidates(calls, directions):
    groups = defaultdict(lambda: ([], []))
    for a, b in directions:
        groups[calls[a][0], calls[b][0]][int(sum(calls[b][2]) >= .5)].append((a, b))

    def event(row):
        t = calls[row][3]
        return t[0], row, t[4]

    return sorted((a, b, c, d) for fast, slow in groups.values()
                  for (a, b), (c, d) in product(fast, slow) if eligible(event(b), event(d)))


def fit(calls, edges, cost=None):
    """One binary variable per comparison. Each row or incompatible pair has capacity one."""
    if not edges:
        return []
    used, ends, days = defaultdict(set), defaultdict(set), defaultdict(set)
    for k, edge in enumerate(edges):
        for row in edge:
            used[row].add(k)
        for listener in edge[1::2]:
            ends[listener].add(k)
        days[calls[edge[1]][0][:3]].add(k)
    limits = list(used.values())
    order = sorted(ends, key=lambda i: (calls[i][3][0], i))
    for i, j in combinations(order, 2):
        if calls[i][0] == calls[j][0] and calls[j][3][4] - calls[i][3][4] <= 35:
            limits.append(ends[i] | ends[j])
    lo, hi = [0]*len(limits), [1]*len(limits)
    if cost is not None:
        assert len(days) == 3
        limits.extend([set(range(len(edges))), *days.values()])
        lo.extend([10, 1, 1, 1])
        hi.extend([10]*4)
    rr, cc = zip(*((r, c) for r, group in enumerate(limits) for c in group))
    mat = csc_matrix((np.ones(len(rr)), (rr, cc)), shape=(len(limits), len(edges)))
    target = -np.ones(len(edges)) if cost is None else np.array(cost)
    sol = milp(target, integrality=1, bounds=Bounds(0, 1),
               constraints=LinearConstraint(mat, lo, hi), options={"mip_rel_gap": 0.0})
    if sol.status == 2 and cost is not None:
        return None
    if not sol.success or sol.mip_gap > 1e-9:
        raise RuntimeError(sol.message)
    x = np.rint(sol.x).astype(int)
    assert np.all((0 <= x) & (x <= 1)) and np.allclose(sol.x, x, atol=1e-6)
    assert np.all(mat@x >= lo) and np.all(mat@x <= hi)
    assert abs(target@x - sol.fun) < 1e-6
    return [edges[k] for k in np.flatnonzero(x)]


def minimum(calls, flags, edges):
    def uncertain(edge):
        return {tuple(sorted(pair)) for pair in (edge[:2], edge[2:])
                if flags[tuple(sorted(pair))] != "single"}

    solution = fit(calls, edges, [len(uncertain(e)) for e in edges])
    assert solution is not None
    tested = sorted(set().union(*(uncertain(e) for e in solution)))
    print("minimum disputed links", len(tested), "ten-pair witness", solution)
    for pair in tested:
        remaining = [e for e in edges if pair not in uncertain(e)]
        best = [len(fit(calls, [e for e in remaining if calls[e[1]][0][:3] == d])) for d in DAYS]
        print("omit", pair, "pairs", sum(best), "dates", sum(n > 0 for n in best))


def main(path):
    data = development(path)
    table = catalogue(data, False)
    print("link digest", digest(table[2]))
    print("dates", *DAYS)
    for panel in PANELS:
        version = catalogue(data, True) if panel == "five" else table
        calls, _, flags = version
        directed, rejected = choices(version, panel)
        edges = candidates(calls, directed)
        best = {d:fit(calls, [e for e in edges if calls[e[1]][0][:3] == d]) for d in DAYS}
        n = [len(w) for w in best.values()]
        total, dates = sum(n), sum(k > 0 for k in n)
        if panel == "fixed":
            assert len(directed) == 97 and total == 4 and n[-1] == 4
        print(panel, "links", len({tuple(sorted(x)) for x in directed}),
              "directions", len(directed), "edges", len(edges),
              "by date", *n, "total", total, "dates", dates)
        print("hashes", digest(directed), digest(edges))
        if panel in ("fixed", "primary"):
            print("exclusions", sorted(rejected.items()))
            for d, witness in best.items():
                if witness:
                    print("witness", d, witness)
                    print("without", d, total-len(witness), "pairs on", dates-1, "dates")
        if panel == "primary" and total >= 10 and dates >= 3:
            minimum(calls, flags, edges)


def self_test():
    assert not eligible((0, 1, 1), (35, 2, 36)) and eligible((0, 1, 1), (900, 2, 901))
    assert not eligible((0, 1, 1), (900, 2, 901.001))
    calls = {i:("x" if i%2 else "y", None, None, [i*100]*5) for i in range(1, 9)}
    assert len(fit(calls, [(1, 2, 3, 4), (2, 1, 6, 5)])) == 1
    assert len(fit(calls, [(1, 2, 3, 4), (5, 6, 7, 8)])) == 2
    calls[6] = ("y", None, None, [435]*5)
    assert len(fit(calls, [(1, 2, 3, 4), (5, 6, 7, 8)])) == 1


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit("Use python3 -IB role_bound.py path/to/sperm-whale-dialogues.csv")
    self_test()
    main(Path(sys.argv[1]))
