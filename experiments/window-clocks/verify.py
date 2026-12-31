"""Independent score checks. Shares only the input pins and MAT-v5 reader."""
import csv
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from decimal import Decimal, getcontext
from fractions import Fraction as F
from itertools import combinations, pairwise
from math import ceil, floor, isfinite
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from inputs import CODAS, CLICKS, PRESSURE, pinned, pressure

getcontext().prec = 60
D = Decimal
U = 10**18
MS = U//1000
C = 3833840*MS
NEEDED = {2, 5, 8, 9, 12, 13, 16, 18, 19, 20, 21, 22, 23, 24, 29, 30}


def ticks(s):
    x = D(s)*U
    assert x == int(x)
    return int(x)


def lists(source, click_file):
    codes = defaultdict(list)
    rows = []
    with pinned(source, CODAS).open(encoding="utf-8-sig", newline="") as stream:
        for r in csv.DictReader(stream):
            tag = r["Tag"]
            if tag == "sw061b":
                rows.append((ticks(r["TsTo"]), r["REC"], D(r["Focal"] or -1)))
            elif tag in ("sw090a", "sw090b", "sw119a", "sw119b"):
                n = int(D(r["nClicks"]))
                v = [ticks(r.get(f"ICI{i}") or "0") for i in range(1, n)]
                if len(v) >= 4 and min(v) > 0:
                    codes[tag].append((v, ticks(r["TsTo"])))
    counts = Counter(a for a, _, _ in rows)
    gaps = [(b-10*U, a+10*U) for (a, r, u), (b, s, v) in pairwise(sorted(rows))
            if 10*U < b-a <= 20*U and r == s and counts[a] == counts[b] == 1
            and u in (0, 1) and v in (0, 1)]
    assert len(gaps) == 32
    events = defaultdict(set)
    names = {f'"sw{t}"'.encode() for t in ("14_119a", "14_119b", "15_061b",
                                            "15_061c", "15_090a", "15_090b")}
    with pinned(click_file, CLICKS).open("rb") as stream:
        next(stream)
        for line in stream:
            _, value, tag, _ = line.split()
            if tag in names:
                events[tag[-5:-1].decode()].add(ticks(value.decode()))
    return gaps, codes, {k: sorted(v) for k, v in events.items()}


def unique(edges):
    left, right = defaultdict(list), defaultdict(list)
    for i, j in edges:
        left[i].append(j)
        right[j].append(i)
    return [(i, js[0]) for i, js in left.items()
            if len(js) == 1 and len(right[js[0]]) == 1]


def coda_check(codes, tag, offset):
    a = codes["sw"+tag+"a"]
    b = codes["sw"+tag+"b"]
    edges = [(i, j) for i, (g, _) in enumerate(a) for j, (h, _) in enumerate(b)
             if len(g) == len(h) and max(abs(x-y) for x, y in zip(g, h)) <= 2*MS]
    delays = [a[i][1]-b[j][1]-offset for i, j in unique(edges)]
    out = [sum(abs(x-s*MS) <= 200*MS for x in delays) for s in (0, -1840, 1840)]
    print("Coda pairs", tag, len(edges), len(delays), "in windows", *out)
    assert out == [len(delays), 0, 0]


def candidates(events, exclude):
    output = []
    for i in range(len(events)-8):
        w = events[i:i+9]
        g = [b-a for a, b in pairwise(w)]
        if min(g) <= U//5 or max(g) >= 3*U:
            continue
        if sum((a-b)**2 for a, b in combinations(g, 2)) <= (8*4*MS)**2:
            continue
        if all(w[-1] < l or w[0] > r for l, r in exclude):
            output.append(w)
    return output


def trains(gaps, a, b, o):
    ex = [(l-60*U, r+60*U) for l, r in gaps]
    x = candidates(a, ex)
    y = candidates(b, [(l-v, r-v) for v in (C, 3832*U) for l, r in ex])
    starts = [t[0] for t in x]
    for wrong in (0, 60, -60):
        center = o+wrong*U
        matched = []
        for j, marks in enumerate(y):
            t = marks[0]+center
            for i in range(bisect_left(starts, t-6*U), bisect_right(starts, t+6*U)):
                d = [left-right for left, right in zip(x[i], marks)]
                if max(d)-min(d) <= 32*MS and max(abs(a-b) for a, b in pairwise(d)) <= 4*MS:
                    matched.append((i, j))
        combined = [(x[i], y[j]) for i, j in unique(matched)]
        for shift in ((0,) if wrong else (0, -1840, 1840)):
            good = [(aa, bb) for aa, bb in combined
                    if max(abs(l-r-center-shift*MS) for l, r in zip(aa, bb)) <= U//5]
            if wrong or shift:
                assert not good
            else:
                assert len(combined) == len(good)
                selected = good
    print("Trains", len(x), len(y), "accepted", len(selected),
          "bins", len({a[0]//(30*U) for a, _ in selected}), "shifted hits 0")
    return selected


def limits(values, begin, end, delay, error, last):
    # begin and end are in tenths of seconds. Return micrometres.
    i = floor(begin)-10*delay
    j = ceil(end)+10*delay
    assert 600 <= i <= j <= 10*last < len(values)
    z = values[i:j+1]
    assert all(map(isfinite, z))
    margin = error*10**6 + 1500075
    return floor(D(min(z))*1000)*1000-margin, ceil(D(max(z))*1000)*1000+margin


def necessary(x, y, r=20):
    dz = F(max(0, max(x[0], y[0])-min(x[1], y[1])), 10**6)
    return min(F(2), max(-F(r, 1435), (1435*dz-3050*r)/(1600*1435)))


def geometry(data, gaps):
    clocks = [(3823000, 3839000, 50), (3832000, 3832000, 0),
              (3833840, 3833840, 0), (3675000, 3691000, 50),
              (3971000, 3987000, 50), (3823000, 3839000, 50)]
    results = []
    for i, (l, h, ppm) in enumerate(clocks):
        delay, error, radius = (10, 50, 50) if i == 5 else (5, 20, 20)
        column = []
        for x, y in gaps:
            t, u = x-MS, y+MS
            start = F((t-2*U-h*MS)*10**7, (1000000+ppm)*U)
            stop = F((u+2*U-l*MS)*10**7, (1000000-ppm)*U)
            a = limits(data[0], F(10*t, U), F(10*u, U), delay, error, 26678)
            b = limits(data[1], start, stop, delay, error, 21683)
            column.append(necessary(a, b, radius))
        results.append(column)
    g, p, r, low, high, stress = results
    all_modes = list(map(min, zip(g, low, high)))
    for name, col in zip(("central", "photo", "train", "all", "stress"),
                         (g, p, r, all_modes, stress)):
        over = {j for j, delay in enumerate(col, 1) if delay > F(1, 5)}
        print(name, "9 (ms)", floor(col[8]*1000),
              "required", sorted(over & NEEDED), "others", sorted(over-NEEDED))
    print("9 central (s)", f"{float(g[8]):.9f}")
    return g[8], p[8], r[8]


def fit_check(data, trains, w, marks, floors):
    # Every affine locator interpolates between the extreme B times in matched trains.
    # Bound the arrival at the earliest possible B start using only those two anchors.
    points = sorted({(bb, aa) for a, b in trains for aa, bb in zip(a, b)})
    (l, y), (r, z) = points[0], points[-1]
    start = w[0]-3832*U-MS
    assert l < start < w[1]-3832*U+MS < r
    minimum = F((start-l)*(z-y), r-l)+y-U//5
    assert minimum > w[1]+MS
    print("Affine bound from two bracketing anchors alone excludes overlap")
    outcomes = {}
    for x, t in points:
        a = limits(data[0], F(10*(t-MS), U), F(10*(t+MS), U), 5, 20, 26678)
        b = limits(data[1], F(10*(x-MS), U), F(10*(x+MS), U), 5, 20, 21683)
        m = necessary(a, b)*U-2*MS
        outcomes[t, x] = (C+x-t >= m, t-C-x >= m)
    counts = Counter((all(outcomes[v][0] for v in zip(a, b)),
                      all(outcomes[v][1] for v in zip(a, b))) for a, b in trains)
    print("Marks", len(points), "train A only / B only / both / neither",
          counts[1, 0], counts[0, 1], counts[1, 1], counts[0, 0])
    chosen = [x for x in marks if w[0] <= x+3832*U <= w[1]]
    assert len(chosen) == 3
    central, photo, run = floors
    for m, a, b, v in [(photo, 3832*U, 3832*U, 0), (run, C, C, 0),
                       (central, 3823*U, 3839*U, F(1, 20000))]:
        first = sum(b+(1+v)*(x+MS) < w[0]-MS+m*U for x in chosen)
        second = sum(a+(1-v)*(x-MS) > w[1]+MS-m*U for x in chosen)
        print("9 vetoes A / B", first, second)


def example_check(data, gaps):
    for e in (5, 20):
        counts = Counter()
        for j, (l, u) in enumerate(gaps, 1):
            bands = []
            for d, shift in zip(data, (0, C)):
                i = (l-shift-21*(U//10))//(U//10)
                k = -((shift-u-21*(U//10))//(U//10))
                p = [D(v) for v in d[i:k+1]]
                bands.append((max(D(1), max(p)-e), min(p)+e))
            if any(lo > hi for lo, hi in bands):
                continue
            high_floor = max(lo for lo, _ in bands)
            zs = [min(hi, high_floor) for _, hi in bands]
            ds = [((D(h)**2+(zs[0]-zs[1])**2).sqrt()-40)/1500 for h in (50, 500)]
            assert 0 < ds[0] < ds[1] <= 2
            for t in ds:
                src = t*1500+40
                assert abs(src/1500-D(40)/1500-t) < D("1e-50")
            counts[j in NEEDED, "eligible"] += 1
            if ds[0] <= D(".198") and ds[1] > D(".202"):
                counts[j in NEEDED, "guard"] += 1
            if j == 9:
                print("9 static error", e, "delay floors (us)", *(int(d*10**6) for d in ds))
        print("  eligible / split with guard", [(counts[i, "eligible"], counts[i, "guard"])
                                                  for i in (True, False)])


def main(source, click_file, folder):
    gaps, codes, records = lists(source, click_file)
    p = [pressure(folder, t) for t in PRESSURE]
    assert tuple(map(len, p)) == (350694, 242212)
    floors = geometry(p, gaps)
    example_check(p, gaps)
    for day, a, b, o in [("061", "b", "c", C), ("119", "a", "b", 1870170*MS),
                         ("090", "a", "b", 1449720*MS)]:
        tr = trains(gaps if day == "061" else [], records[day+a], records[day+b], o)
        if day == "061":
            fit_check(p, tr, gaps[8], records["061c"], floors)
        else:
            coda_check(codes, day, o)


if __name__ == "__main__":
    main(*sys.argv[1:])
