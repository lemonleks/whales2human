"""Exploratory constructions following supplement-plan.md. Report aggregates only."""
from bisect import bisect_left, bisect_right
from collections import Counter
from fractions import Fraction as F
from math import ceil, floor, isfinite, isqrt
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import controls
import inputs
from windows import (windows, CENTRAL, ESSENTIAL, H, LIMITS, PHOTO, RATE, RUN,
                     TICK, bound, depth, lag)


def stationary(values, w, offset, limits, error):
    pad = F("2.1")
    i = floor(10*(w[0]-pad-offset))
    j = ceil(10*(w[1]+pad-offset))
    if i < 10*limits[0] or j > 10*limits[1] or j >= len(values):
        return None
    readings = values[i:j+1]
    if not readings or not all(map(isfinite, readings)):
        return None
    # Use the recorded values at full precision for the constructive check.
    low = max(F(1), F(max(readings))-error)
    high = F(min(readings))+error
    return (low, high) if low <= high else None


def examples(p, w, error):
    a = stationary(p[0], w, 0, LIMITS[0], error)
    b = stationary(p[1], w, RUN, LIMITS[1], error)
    if a is None or b is None:
        return None
    z = max(F(0), a[0]-b[1], b[0]-a[1])
    sq = [d*d + z*z for d in (50, 500)]
    # A at the left edge receives last. B at the right receives last.
    # Check emissions and both receptions within the padded local interval.
    travel = 40+1500*H
    if not all(40**2 < s <= travel**2 for s in sq):
        return None
    assert F(20, 1500) + H < F("2.1")
    # Compare before rounding square roots, with and without a two-mark guard.
    raw = sq[0] <= 340**2 < sq[1]
    safe = sq[0] <= 337**2 and sq[1] > 343**2
    low_us = [floor(F(isqrt(floor(s*10**12)) - 40*10**6, 1500)) for s in sq]
    return raw, safe, low_us


def constructions(p, ws):
    for error in (5, 20):
        all_examples = {i: examples(p, w, error) for i, w in ws.items()}
        print("Static examples at 50 and 500 m | depth error", error)
        for name, subset in [("required", ESSENTIAL), ("other", set(ws)-ESSENTIAL)]:
            good = [all_examples[i] for i in subset if all_examples[i] is not None]
            print(" ", name, "available / split / split with guard",
                  len(good), sum(r[0] for r in good), sum(r[1] for r in good))
        val = all_examples[9]
        if val is None:
            print("  9 unavailable")
        else:
            print("  9 delay floors (us)", *val[2], "split", val[0], "with guard", val[1])


def common(x, y, scale, ws):
    excluded = [((a-60)*scale, (b+60)*scale) for a, b in ws.values()]
    gx, ix, _ = controls.trains(x, scale, excluded)
    gy, iy, _ = controls.trains(y, scale, [(a-s*scale, b-s*scale)
                                         for a, b in excluded for s in (PHOTO, RUN)])
    sy = [y[j] for j in iy]
    nominal = int(RUN*scale)
    edges = []
    for i in ix:
        start = bisect_left(sy, x[i]-nominal-6*scale)
        stop = bisect_right(sy, x[i]-nominal+6*scale)
        for j in iy[start:stop]:
            if max(abs(gx[i+h]-gy[j+h]) for h in range(8)) <= scale//250:
                edges.append((i, j))
    links = controls.singles(edges)
    assert len(links) == 333
    assert all(abs(x[i+h]-y[j+h]-nominal) <= scale//5
               for i, j in links for h in range(9))
    return [[(F(x[i+h], scale), F(y[j+h], scale)) for h in range(9)] for i, j in links]


def train_check(p, pairs, trains):
    possible = {}
    for t, x in pairs:
        a = depth(p[0], (t-TICK, t+TICK), LIMITS[0], 5, 20)
        b = depth(p[1], (x-TICK, x+TICK), LIMITS[1], 5, 20)
        if a is None or b is None:
            continue
        lower = lag(max(F(0), a[0]-b[1], b[0]-a[1]), 20)
        d = RUN+x-t
        possible[t, x] = d+2*TICK >= lower, 2*TICK-d >= lower
    count = Counter()
    for tr in trains:
        if all(v in possible for v in tr):
            count[tuple(all(possible[v][i] for v in tr) for i in (0, 1))] += 1
    print("Paired marks", len(pairs), "with pressure", len(possible))
    print("Trains with pressure", count.total(), "out of", len(trains))
    print("  A only / B only / both / neither",
          *(count[a, b] for a, b in [(1, 0), (0, 1), (1, 1), (0, 0)]))
    # Dependence diagnostic after the primary calculation. Join trains sharing
    # a mark on either instrument, transitively, ignoring their 30 s bins.
    pools = []
    for tr in trains:
        keys = {(i, mark) for pair in tr for i, mark in enumerate(pair)}
        others = []
        size = 1
        for prev, num in pools:
            if keys.isdisjoint(prev):
                others.append((prev, num))
            else:
                keys |= prev
                size += num
        pools = others+[(keys, size)]
    print("  overlapping components", len(pools), "largest", max(n for _, n in pools))


def clip(polygon, margin):
    """Intersect a convex polygon with one closed affine half-plane."""
    if not polygon:
        return []
    new = []
    for u, v in zip(polygon[-1:] + polygon[:-1], polygon):
        a, b = margin(u), margin(v)
        if a*b < 0:
            new.append(tuple(x+(y-x)*a/(a-b) for x, y in zip(u, v)))
        if b >= 0:
            new.append(v)
    return new


def locators(p, pairs, y, scale, w):
    q, r = RATE
    a, b = map(F, CENTRAL)
    poly = [(a, q), (b, q), (b, r), (a, r)]
    width = F(1, 5)
    for t, x in pairs:
        assert abs(RUN+x-t) <= width
        for sign in (-1, 1):
            poly = clip(poly, lambda v: width+sign*(v[0]+v[1]*x-t))
    assert poly and all(abs(c+rate*x-t) <= width for c, rate in poly for t, x in pairs)

    def endpoints(left, right):
        return (min(c+rate*left for c, rate in poly),
                max(c+rate*right for c, rate in poly))

    lo, hi = endpoints(w[0]-PHOTO, w[1]-PHOTO)
    print("Locator vertices", len(poly), "| disjoint from photo", lo > w[1] or hi < w[0])
    selected = [F(v, scale) for v in y if w[0]-PHOTO <= F(v, scale) <= w[1]-PHOTO]
    assert len(selected) == 3
    lower = bound(p, w)
    if lower is None:
        print("  9 pressure unavailable")
        return
    checks = [endpoints(x-TICK, x+TICK) for x in selected]
    print("  9 possible by this screen A-near / B-near",
          sum(v-w[0]+TICK >= lower for u, v in checks),
          sum(w[1]+TICK-u >= lower for u, v in checks))


def main(codas, clicks, folder):
    ws = windows(inputs.table(codas))
    p = tuple(inputs.pressure(folder, tag) for tag in inputs.PRESSURE)
    constructions(p, ws)
    scale, marks = inputs.clicks(clicks, inputs.PRESSURE)
    x, y = (marks[tag] for tag in inputs.PRESSURE)
    trains = common(x, y, scale, ws)
    pairs = sorted(set(v for tr in trains for v in tr))
    train_check(p, pairs, trains)
    locators(p, pairs, y, scale, ws[9])


if __name__ == "__main__":
    main(*sys.argv[1:])
