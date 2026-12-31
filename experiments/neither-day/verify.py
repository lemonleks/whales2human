"""Second implementation from the saved marks. No detector, matcher or scorer imports."""
from bisect import bisect_left, bisect_right
from collections import Counter
import csv
from fractions import Fraction
import gzip
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent


def read(name):
    opener = gzip.open if name.endswith(".gz") else open
    with opener(HERE / name, "rt", encoding="ascii") as f:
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


def enumerate_view(t, u, sync):
    trains, clear, linked = [], [], []
    times = [z[1] for z in sync]
    for i in range(bisect_left(t, 128000), bisect_left(t, 2752000)):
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


def check(out):
    metadata = list(read("views.csv"))[1:]
    days = {row[0]: row[1] for row in metadata}
    data, trained = {}, {}
    for k in days:
        with np.load(out / (k+".npz"), allow_pickle=False) as z:
            data[k] = z["t"], z["u"]
        if k[0] in "SF":
            trained[k] = enumerate_view(*data[k], [])[0]
    bank = sorted((v[1]-v[0], k, v) for k in trained if k[0] == "F" for v in trained[k])
    spacing = [x[0] for x in bank]
    cases, flow = read("cases.csv.gz"), read("flow.csv")
    next(cases)
    next(flow)
    compared = 0
    contribution = Counter()
    for k in days:
        if k[0] not in "ET":
            continue
        t, u = data[k]
        s = "S"+k[1:] if k[0] == "T" else None
        trains, clear, links = enumerate_view(t, u, trained.get(s, []))
        targets = {}
        for v in clear:
            targets[v[2]] = min(v, targets.get(v[2], v), key=lambda x: (x[1], x[3]))
        counts = [0]*5
        for _, v in sorted(targets.items()):
            p, a, m, b, n = v
            w = links.get((p, a, b, n))
            if s and (w is None or not timed(v, w)):
                continue
            counts[0] += 1
            local = cone(t, u, bisect_left(t, a))
            choices = list(alternatives(v, local, bank, spacing))
            counts[1] += bool(choices)
            if len({days[f] for f, seq in choices}) < 2:
                continue
            counts[2] += 1
            for mode in ("first", "closest"):
                def key(item):
                    f, seq = item
                    return (sum(residuals(v, seq)) if mode == "closest" else 0, f, seq[1])
                f, x = min(choices, key=key)
                g, y = min((c for c in choices if days[c[0]] != days[f]), key=key)
                records = [describe(data, k, v), describe(data, f, x), describe(data, g, y)]
                if s:
                    records.append(describe(data, s, w))
                row = [mode] + sum(records, []) + ([] if s else [""]*8)
                assert list(map(str, row)) == next(cases), (mode, k, m)
                compared += 1
                if mode != "first":
                    continue
                sides = [side for side in (-1, -2) if all(rec[side] for rec in records)]
                counts[3] += bool(sides)
                counts[4] += len(sides) == 2
                if not s and sides and min(max(residuals(v, q)) for q in (x, y)) > 22:
                    contribution["trials"] += 1
                    for shift in (0, -1920, 1920):
                        wins = [any(records[0][i]-r[i] in range(shift-96, shift+97) for i in sides)
                                for r in records[1:]]
                        contribution[shift] += sum(wins) == 1
        result = [k, len(t), len(trains), len(clear), len(targets), len(links) if s else "", *counts]
        assert list(map(str, result)) == next(flow), k
    assert next(cases, None) is None and next(flow, None) is None
    print("alternative trains", len(bank), "case rows", compared, "primary", dict(contribution))
    assert contribution == {"trials": 1263, 0: 391, -1920: 23, 1920: 29}


if __name__ == "__main__":
    check(Path(sys.argv[1]).resolve())
