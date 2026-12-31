"""Exact independent finite schedules plus all-period quiet tail."""

from pathlib import Path
from fractions import Fraction as Q
from itertools import product, combinations
from dataclasses import dataclass, replace
import csv
import math

HERE = Path(__file__).resolve().parent
MIC = 10**6
PAIRS = list(combinations(range(8), 2))
WORDS = list(product((0, 1), repeat=8))


@dataclass(frozen=True)
class Params:
    C: int = 1450
    V: int = 10
    W: int = 6
    H: Q = Q(20)
    e: int = 2100
    pad: int = 2101
    chord: Q = Q(1)
    begin: int = 55140000
    end: int = 55265000


def read(p):
    with open(p, newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def hull(p):
    data = read(HERE / "anchors.tsv")
    assert len(data) == 48
    d = {
        (int(r["mark"]) - 1, int(r["phone"])): (int(r["lo"]) - p.e, int(r["hi"]) + p.e)
        for r in data
    }
    return [[d[i, h] for i in range(8)] for h in range(6)]


def pair(t, p, i, j, a, b):
    x = t[j][0] - t[i][1]
    y = t[j][1] - t[i][0]
    G = 2 * p.H * MIC
    assert x > 0
    return Q((p.C - p.W) * x - G * (a == 0 and b == 1), p.C + p.V), Q(
        (p.C + p.W) * y + G * (a == 1 and b == 0), p.C - p.V
    )


def limits(t, p):
    return {
        (i, j, a, b): pair(t, p, i, j, a, b)
        for i, j in PAIRS
        for a, b in product((0, 1), repeat=2)
    }


def outer(T, p, phones):
    d = {h: limits(T[h], p) for h in phones}
    E = {
        (i, j): (
            max(q[i, j, 0, 1][0] for q in d.values()),
            min(q[i, j, 1, 0][1] for q in d.values()),
        )
        for i, j in PAIRS
    }
    assert all(a > 0 for a, b in E.values())
    return E, d


def schedules(N, E):
    a, b = E[0, 7]
    a /= N
    b /= N
    if a > b:
        return

    def descend(z, l, u):
        j = len(z)
        if j == 7:
            cand = (N,)
        else:
            x, y = E[j, 7]
            lo = max(z[-1] + 1, N - math.floor(y / l))
            hi = min(N - (7 - j), N - math.ceil(x / u))
            cand = range(lo, hi + 1)
        for k in cand:
            x, y = l, u
            for i, n in enumerate(z):
                c, d = E[i, j]
                x = max(x, c / (k - n))
                y = min(y, d / (k - n))
                if x > y:
                    break
            else:
                if j == 7:
                    yield (*z, k), (x, y)
                else:
                    yield from descend((*z, k), x, y)

    yield from descend((0,), a, b)


def words(z, d, dom):
    O = []
    for bits in WORDS:
        l, u = dom
        for i, j in PAIRS:
            a, b = d[i, j, bits[i], bits[j]]
            m = z[j] - z[i]
            l = max(l, a / m)
            u = min(u, b / m)
            if l > u:
                break
        else:
            O.append((bits, l, u))
    return O


def merge(q):
    out = []
    for l, u in sorted(q):
        if not out or l > out[-1][1]:
            out.append([l, u])
        else:
            out[-1][1] = max(out[-1][1], u)
    return out


def common(groups):
    dom = [(l, u) for _, l, u in groups[0]]
    for scope in groups[1:]:
        dom = merge(
            [
                (max(a, l), min(b, u))
                for a, b in dom
                for _, l, u in scope
                if max(a, l) <= min(b, u)
            ]
        )
    return merge(dom)


def inverse_low(x, p):
    return x / (p.C + p.W if x >= 0 else p.C - p.W)


def inverse_high(x, p):
    return x / (p.C - p.W if x >= 0 else p.C + p.W)


def range_one(t, p, z, bits, n, a, l, u):
    lo = []
    hi = []
    G = 2 * p.H * MIC
    for i, k in enumerate(z):
        delta = n - k
        E1, E2 = sorted((delta * l, delta * u))
        low = p.C * E1 - p.V * abs(E1) - G * (bits[i] == 1 and a == 0)
        high = p.C * E2 + p.V * abs(E2) + G * (bits[i] == 0 and a == 1)
        lo.append(t[i][0] + inverse_low(low, p))
        hi.append(t[i][1] + inverse_high(high, p))
    return max(lo), min(hi)


def region(p):
    guard = p.pad + p.chord * MIC / (p.C - p.W)
    gap = 2 * p.H * MIC / (p.C - p.W)
    return Q(p.begin) + guard, Q(p.end) - guard, gap


def tail(T, p, phones):
    E, _ = outer(T, p, phones)
    _, K = E[0, 7]
    a, b, gap = region(p)
    width = b - gap - a
    # all first-direct anchors before and last-direct anchors after the direct-safe region
    assert T[4][0][1] < a and T[4][-1][0] - gap > b - gap
    n = (
        max(7, math.ceil(Q(2) * (p.C + p.V) * K / ((p.C - p.W) * width)))
        if width > 0
        else 0
    )
    if n:
        assert Q(2) * (p.C + p.V) * K / ((p.C - p.W) * n) <= width
    return n, K, a, b, gap, width


def word_count(t, p, z, bits, l, u, step=0):
    # Count uniform-forced hidden beats for entire closed period interval in each subcell.
    a, b, _ = region(p)
    parts = [l, u]
    if step:
        q = math.ceil(l / step) * step
        while q < u:
            parts.append(Q(q))
            q += step
    parts = sorted(set(parts))
    out = []
    for x, y in list(zip(parts, parts[1:])) or [(l, u)]:
        res = []
        impossible = False
        for n in range(z[-1] + 1):
            if n in z:
                continue
            D = range_one(t, p, z, bits, n, 0, x, y)
            S = range_one(t, p, z, bits, n, 1, x, y)
            if D[0] > D[1] or S[0] > S[1]:
                impossible = True
                break
            if min(D[0], S[0]) >= a and max(D[1], S[1]) <= b:
                res.append((n, D, S))
        if not impossible:
            out.append((len(res), x, y, res))
    return min(out, key=lambda v: v[0]) if out else None


def count(p, phones, step):
    t = hull(p)
    n0, total, a, b, gap, width = tail(t, p, phones)
    assert n0 and all(y < a or x > b for x, y in t[4])
    bounds, edges = outer(t, p, phones)
    print(
        "From N =",
        n0,
        "width",
        round(float(width), 3),
        "twice the step at cutoff",
        round(float(2 * (p.C + p.V) * total / (n0 * (p.C - p.W))), 3),
        "us",
    )
    outside = 0
    kept = set()
    counts = []
    for n in range(7, n0):
        for z, iv in schedules(n, bounds):
            outside += 1
            groups = [words(z, edges[h], iv) for h in phones]
            if not all(groups):
                continue
            for x, y in common(groups):
                for bits, l, u in groups[phones.index(4)]:
                    lo, hi = max(x, l), min(y, u)
                    if lo > hi:
                        continue
                    kept.add(z)
                    answer = word_count(t[4], p, z, bits, lo, hi, step)
                    if answer is not None:
                        counts.append(answer[0])
                        if p == Params() and len(phones) == 6:
                            print(
                                "ticks",
                                z,
                                "channel 4",
                                "".join("DS"[i] for i in bits),
                                "inside",
                                [row[0] for row in answer[3]],
                            )
    print(
        "outer",
        outside,
        "grids",
        len(kept),
        "spans",
        sorted({z[-1] for z in kept}),
        "bound",
        min([2] + counts),
    )
    return min([2] + counts)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    p = Params()
    for name, q, phones, step in [
        ("six channels", p, range(6), 0),
        ("channel 4 only", p, (4,), 10),
        ("2 m spacing cap", replace(p, chord=Q(2)), range(6), 0),
        ("30 m depth cap", replace(p, H=Q(30)), range(6), 0),
        ("faster motion", replace(p, V=20, W=10), range(6), 0),
    ]:
        print(name)
        bound = count(q, phones, step)
        if q == p:
            assert bound == 2
