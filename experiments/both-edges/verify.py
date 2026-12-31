"""Separate scan of the saved marks, extending the T-5142 spacing check to simultaneous buoys."""
from bisect import bisect_left, bisect_right
from collections import Counter
import csv
from fractions import Fraction
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent


def read(name):
    with (HERE / name).open(encoding="ascii") as f:
        yield from csv.reader(f)


def cone(t, u, i):
    # Covers all four possible flanks plus both outside intervals.
    l = bisect_left(t, t[i]-57600)
    r = bisect_right(t, t[i]+96000)
    return t[l:r][np.sum(u[l:r]*u[i], axis=1) >= np.cos(np.pi/30)].tolist()


def sequence(local, a):
    j = bisect_right(local, a-2400)
    if not j:
        return
    v = [local[j-1], a]
    while len(v) < 5:
        j = bisect_left(local, v[-1]+2400)
        if j == len(local):
            return
        v.append(local[j])
    # Median of four spacings is the average of the middle two.
    lo, b, c, hi = sorted(y-x for x, y in zip(v, v[1:]))
    if 5600 <= lo and hi <= 19200 and 5*lo >= 2*(b+c) and 5*hi <= 3*(b+c):
        return tuple(v)


def interior(local, a, b):
    return local[bisect_left(local, a+2400):bisect_right(local, b-2400)]


def enumerate_view(t, u, sync, stop):
    trains, clear, linked = [], [], []
    times = [z[1] for z in sync]
    for i in range(bisect_left(t, 128000), bisect_left(t, stop)):
        a = int(t[i])
        local = cone(t, u, i)
        for j in range(bisect_left(times, a-32000), bisect_right(times, a+32000)):
            P, A, M, B, N = sync[j]
            windows = [local[bisect_left(local, x+a-A-96):bisect_right(local, x+a-A+96)] for x in (P, B, N)]
            if all(len(r) == 1 for r in windows):
                (p,), (b,), (n,) = windows
                if not interior(local, p, a) and not interior(local, b, n):
                    linked.append(((p, a, b, n), sync[j]))
        v = sequence(local, a)
        if v:
            trains.append(v)
            p, _, m, b, n = v
            if not interior(local, p, a) and not interior(local, b, n) and interior(local, a, b) == [m]:
                clear.append(v)
    middle = Counter(s[2] for f, s in linked)
    bracket = Counter(f[1:3] for f, s in linked)
    kept = {f: s for f, s in linked if middle[s[2]] == bracket[f[1:3]] == 1}
    return trains, clear, kept


def timed(v, w):
    _, a, m, b, _ = v
    _, A, M, B, _ = w
    return m-64 <= round(Fraction(a*(B-M)+b*(M-A), B-A)) <= m+64


def alternatives(v, local, bank, spacing):
    p, a, _, b, n = v
    start = bisect_left(spacing, a-p-96)
    stop = bisect_right(spacing, a-p+96)
    for _, k, w in bank[start:stop]:
        P, A, _, B, N = w
        if abs((B-A)-(b-a)) > 96 or abs((N-A)-(n-a)) > 96 or not timed(v, w):
            continue
        if all(bisect_right(local, x+a-A+96) - bisect_left(local, x+a-A-96) == 1 for x in (P, B, N)):
            yield k, w


def residuals(v, w):
    lag = v[1]-w[1]
    return [abs(v[i]-w[i]-lag) for i in (0, 3, 4)]


def describe(data, k, v):
    p, a, m, b, n = v
    t, u = data[k]
    local = cone(t, u, bisect_left(t, a))
    left = min((p-x for x in local if p-38400 <= x <= p-2400), default="")
    right = min((x-n for x in local if n+2400 <= x <= n+38400), default="")
    return [k, *v, left, right]


def direct(grids, first, second):
    def point(k, t):
        return np.array([np.interp(t, np.arange(240)*16000, row) for row in grids[k]])

    k, v = first
    j, w = second
    return max(abs(x-y)*1468/16000 - np.linalg.norm(point(k, x)-point(j, y)) for x, y in zip(v, w))


def check(out):
    sys.path.insert(0, str(HERE.parent / "third-buoy"))
    from paths import positions
    rounded = positions()
    data, grids, trains, clear, days = {}, {}, {}, {}, {}
    for row in list(read("views.csv"))[1:]:
        k, src, day, _, _, _, unit = row[:7]
        days[k] = day
        with np.load(out / (k+".npz"), allow_pickle=False) as z:
            data[k] = z["t"], z["u"]
        if src == "S09":
            grids[k] = (rounded[day, unit][:, 1:].T if k.startswith("P") else
                        np.load(out / (k+"-xyz.npy"), allow_pickle=False))
        trains[k], clear[k], _ = enumerate_view(*data[k], [], 2752000 if src == "SADEON" else 3712000)
    bank = sorted((r[1]-r[0], k, r) for k in days if k[0] == "V" for r in trains[k])
    spacing = [x[0] for x in bank]
    cases, flow = read("cases.csv"), read("flow.csv")
    next(cases)
    next(flow)
    totals = Counter()
    for k in days:
        t, u = data[k]
        is_v = k[0] == "V"
        linked = {}
        if not is_v:
            for other in sorted(j for j in days if j[:-1] == k[:-1] and j != k):
                _, _, linked[other] = enumerate_view(t, u, trains[other], 3712000)
        targets = {}
        for v in clear[k]:
            targets[v[2]] = min(v, targets.get(v[2], v), key=lambda x: (x[1], x[3]))
        counts = [0]*5
        for _, v in sorted(targets.items()):
            p, a, m, b, n = v
            sim = [(j, d[(p, a, b, n)]) for j, d in linked.items() if (p, a, b, n) in d
                   and timed(v, d[(p, a, b, n)])]
            if not is_v and not sim:
                continue
            counts[0] += 1
            local = cone(t, u, bisect_left(t, a))
            choices = [(j, seq) for j, seq in alternatives(v, local, bank, spacing)
                       if not is_v or (days[j] != days[k] and j.split("_")[0] == k.split("_")[0])]
            counts[1] += bool(choices)
            if len({days[j] for j, seq in choices}) < (2 if is_v else 1):
                continue
            counts[2] += 1
            for mode in ("first", "closest"):
                def key(item):
                    f, seq = item
                    return (sum(residuals(v, seq)) if mode == "closest" else 0, f, seq[1])
                lead = min(choices, key=key)
                if is_v:
                    first = lead
                    second = min((c for c in choices if days[c[0]] != days[first[0]]), key=key)
                else:
                    first, second = sim[0], lead
                rec = [describe(data, *record) for record in ((k, v), first, second)]
                row = next(cases)
                assert row[:25] == [mode] + list(map(str, sum(rec, []))), (mode, k, m)
                if not is_v:
                    pair = direct(grids, (k, v), first)
                    assert abs(float(row[25])-pair) < 1e-7
                    assert row[26].split() == ["/".join(map(str, [j, *seq])) for j, seq in sim[1:]]
                    if len(sim) > 1:
                        best = min(max(pair, direct(grids, (k, v), x), direct(grids, first, x)) for x in sim[1:])
                        assert abs(float(row[27])-best) < 1e-7
                    else:
                        assert not row[27]
                totals["rows"] += 1
                if mode != "first":
                    continue
                sides = [side for side in (-1, -2) if all(r[side] for r in rec)]
                counts[3] += bool(sides)
                counts[4] += len(sides) == 2
                if len(sides) < 2 or min(max(residuals(v, x[1])) for x in (first, second)) <= 22:
                    continue
                edges = [sum(abs(rec[0][i]-other[i]) < 97 for i in sides) for other in rec[1:]]
                if edges.count(0) != 1 or (not is_v and edges[0] == 0):
                    continue
                label = "V" if is_v else "N"
                totals[label+"_old"] += 1
                totals[label+"_confirm"] += 2 in edges
        result = [k, len(t), len(trains[k]), len(clear[k]), len(targets), *counts]
        assert list(map(str, result)) == next(flow), k
    assert next(cases, None) is None and next(flow, None) is None
    print("verified", dict(totals))


if __name__ == "__main__":
    check(Path(sys.argv[1]).resolve())
