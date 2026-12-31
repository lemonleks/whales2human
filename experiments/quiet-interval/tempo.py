"""Refute three proposed tempo caps by exact difference constraints."""

import math
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from quiet import Params, hull, outer, region, MIC


def layouts(bounds, k, L, R, cap):
    # step <= every gap <= R * step. Bound step using each marked pair.
    def extend(z, low, high):
        j = len(z)
        if j == 8:
            yield z, low, high
            return
        for tick in range(z[-1] + 1, cap - 7 + j + 1):
            a, b = low, high
            for i, earlier in enumerate(z):
                m = tick - earlier
                x, y = bounds[i, j]
                a = max(a, x / (m * R))
                b = min(b, y / m)
                if i <= 5 and j >= 6 and m > k:
                    b = min(b, (y - L) / (m - k))
                if a > b:
                    break
            else:
                yield from extend(z + (tick,), a, b)

    yield from extend((0,), L / (k * R), bounds[0, 7][1] / 7)


def witness(n, edges, R, low, high):
    # Choose the lowest possible step. Edges bound time[j]-time[i]
    # by a + b*step. Each negative cycle gives a necessary new bound.
    lines = [(i, j, a, Q(0)) for (i, j), a in edges.items()]
    for i in range(n - 1):
        lines.extend([(i, i + 1, Q(0), R), (i + 1, i, Q(0), Q(-1))])
    while low <= high:
        weights = [a + b * low for _, _, a, b in lines]
        scale = math.lcm(*(w.denominator for w in weights))
        arcs = [
            (i, j, int(w * scale), r)
            for r, ((i, j, _, _), w) in enumerate(zip(lines, weights))
        ]
        dist = [0] * n
        prev = [None] * n
        for _ in range(n):
            change = None
            for i, j, c, r in arcs:
                if dist[j] > dist[i] + c:
                    dist[j] = dist[i] + c
                    prev[j] = r
                    change = j
            if change is None:
                return [Q(x, scale) for x in dist]
        j = change
        for _ in range(n):
            j = lines[prev[j]][0]
        start = j
        a = b = Q(0)
        while True:
            j, _, c, d = lines[prev[j]]
            a += c
            b += d
            if j == start:
                break
        assert a + b * low < 0
        if b <= 0:
            return None
        low = -a / b
    return None


def test(t, p, z, r, s, R, low, high):
    # Entry (i,j): upper bound on the release interval t_j - t_i.
    base = {}
    choices = {(i, h): [{}, {}] for i, h in product(range(8), range(6))}

    def put(edges, key, value):
        edges[key] = min(edges.get(key, value), value)

    a, b, _ = region(p)
    for h, records in enumerate(t):
        starts = [(z[i], y, i) for i, (_, y) in enumerate(records)]
        ends = [(z[i], x, i) for i, (x, _) in enumerate(records)]
        if h == 4:
            starts.append((r, a, None))  # D arrives at or before a
            ends.append((s, b, None))  # S arrives at or after b
        for (u, y, i), (v, x, j) in product(starts, ends):
            if i == j and i is not None:
                continue
            g = x - y
            den = p.C + p.V if v >= u else p.C - p.V
            tight = Q(-p.C * g + p.W * abs(g), den)
            if i is not None and j is not None:
                # Reflect one receiver endpoint. Round up to a micrometre.
                squared = (p.W * g) ** 2 + (2 * p.H * MIC) ** 2
                assert squared.denominator == 1
                length = math.isqrt(int(squared) - 1) + 1
                put(base, (v, u), Q(length - p.C * g, den))
            else:
                put(base, (v, u), tight + Q(2 * p.H * MIC, den))
            # Only D to S can require the surface detour.
            if i is not None:
                put(choices[i, h][1], (v, u), tight)
            if j is not None:
                put(choices[j, h][0], (v, u), tight)

    def possible(edges):
        epochs = witness(z[-1] + 1, edges, R, low, high)
        if epochs is None:
            return False
        for pair in choices.values():
            if all(
                any(epochs[j] - epochs[i] > bound for (i, j), bound in extra.items())
                for extra in pair
            ):
                for extra in pair:
                    child = edges.copy()
                    for key, v in extra.items():
                        put(child, key, v)
                    if possible(child):
                        return True
                return False
        return True

    return possible(base)


def verify(k, ratio, consecutive=False):
    p = Params()
    R = Q(ratio)
    t = hull(p)
    bounds, _ = outer(t, p, range(6))
    a, b, gap = region(p)
    L = (b - a - gap) * (p.C - p.W) / (p.C + p.V)
    assert t[4][5][1] < a and t[4][6][0] > b and a + gap < b
    total = bounds[0, 7][1]
    cap = 7 if consecutive else math.floor(k + k * R * (total - L) / L)
    checked = 0
    for z, lo, hi in layouts(bounds, k, L, R, cap):
        jumps = min(k, z[6] - z[5])
        for r in range(z[5], z[6] - jumps + 1):
            if test(t, p, z, r, r + jumps, R, lo, hi):
                raise ValueError((z, r, ratio))
            checked += 1
    print(
        "consecutive" if consecutive else f"at most {k - 1} confined",
        "ratio >",
        ratio,
        "N through",
        cap,
        "crossings checked",
        checked,
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    verify(1, "1.706000", True)
    verify(1, "1.351450")
    verify(2, "1.015648")
