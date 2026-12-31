"""Check the saved marks separately, adapted from T-5142. No detector, matcher or scorer imports."""
from bisect import bisect_left, bisect_right
from collections import Counter
import csv
from fractions import Fraction
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent


def read(name):
    with open(HERE / name, "rt", encoding="ascii") as f:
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


def enumerate_view(t, u, sync, start=128000, stop=2752000):
    trains, clear, linked = [], [], []
    times = [z[1] for z in sync]
    for i in range(bisect_left(t, start), bisect_left(t, stop)):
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
    return trains, clear, kept, len(linked)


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


def outcome(x):
    return np.sign(x[-1]-x[-2])


def check(out):
    data, trained = {}, {}
    for f in ("tails.csv", "controls.csv"):
        rows = read(f)
        next(rows)
        for k, _, _, size in rows:
            with np.load(out / (k+".npz"), allow_pickle=False) as z:
                data[k] = z["t"], z["u"]
            assert len(data[k][0]) == int(size)
            if k[0] == "F":
                trained[k] = enumerate_view(*data[k], [])[0]
    assert len(data) == 561 and len(trained) == 181
    bank = sorted((v[1]-v[0], k, v) for k in trained for v in trained[k])
    spacing = [x[0] for x in bank]
    cases, flow = read("cases.csv"), read("flow.csv")
    next(cases)
    next(flow)
    compared, direct, control = 0, [], []
    for k in sorted(data):
        if k[0] != "A":
            continue
        s = "B"+k[1:]
        t, u = data[k]
        side = enumerate_view(*data[s], [], 64000, 192000)[0]
        trains, clear, links, nlinks = enumerate_view(t, u, side, 64000, 192000)
        targets = {}
        for v in clear:
            targets[v[2]] = min(v, targets.get(v[2], v), key=lambda x: (x[1], x[3]))
        nt = nc = nr = nb = 0
        for _, v in sorted(targets.items()):
            p, a, m, b, n = v
            w = links.get((p, a, b, n))
            if w is None or not timed(v, w):
                continue
            nt += 1
            local = cone(t, u, bisect_left(t, a))
            rival = min(alternatives(v, local, bank, spacing),
                        key=lambda r: (sum(residuals(v, r[1])), r[0], r[1][1]), default=None)
            nr += rival is not None
            x, y = describe(data, k, v), describe(data, s, w)
            z = describe(data, *rival) if rival else [""]*8
            assert list(map(str, x+y+z)) == next(cases), (k, m)
            compared += 1
            if "" in x+y:
                continue
            nc += 1
            direction = outcome(x)
            if nc == 1:
                d = np.diff(v)
                contrasts = np.sign([d[-1]-d[0], sum(d[2:])-sum(d[:2]),
                                     d @ np.array([-3, -1, 1, 3])])
                direct.append((direction, [outcome(y), *contrasts, *(-contrasts), 1, -1]))
            if "" not in z:
                nb += 1
                if nb == 1:
                    control.append((direction, [outcome(y), outcome(z)]))
        record = [k, s, len(t), len(data[s][0]), len(trains), len(side),
                  len(clear), len(targets), nlinks, len(links), nt, nc, nr, nb]
        assert list(map(str, record)) == next(flow), k
    assert next(cases, None) is next(flow, None) is None
    print("All cases and flows agree", compared)
    for table in (direct, control):
        scores = [[0.5 if not ans or not pred else float(ans == pred) for pred in options]
                  for ans, options in table]
        print(len(scores), "pairs, points", np.sum(scores, axis=0))


if __name__ == "__main__":
    assert __debug__
    check(Path(sys.argv[1]))
