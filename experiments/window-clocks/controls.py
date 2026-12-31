"""Search and coda timing controls. Compare the two center choices without fitting."""
from bisect import bisect_left, bisect_right
from collections import Counter
from fractions import Fraction as F
from itertools import pairwise

PAIRS = (
    ("sw15_061b", "sw15_061c", F("3833.84")),
    ("sw14_119a", "sw14_119b", F("1870.17")),
    ("sw15_090a", "sw15_090b", F("1449.72")),
)
SHIFT = F("1.84")


def singles(edges):
    a, b = Counter(i for i, _ in edges), Counter(j for _, j in edges)
    return [(i, j) for i, j in edges if a[i] == b[j] == 1]


def trains(t, scale, excluded):
    g = [b-a for a, b in pairwise(t)]
    tol = 4*(scale//1000)
    out = []
    for i in range(len(t)-8):
        v = g[i:i+8]
        if min(v) <= scale//5 or max(v) >= 3*scale:
            continue
        if 8*sum(x*x for x in v) - sum(v)**2 <= 64*tol**2:
            continue
        out.append(i)
    kept = [i for i in out if not any(t[i] <= b and t[i+8] >= a for a, b in excluded)]
    return g, kept, len(out)-len(kept)


def search(x, y, origin, intervals, scale, label):
    guard = 60
    cut_x = [((a-guard)*scale, (b+guard)*scale) for a, b in intervals.values()]
    cut_y = [(a-o*scale, b-o*scale) for a, b in cut_x for o in (origin, origin-SHIFT)]
    gx, ix, ex = trains(x, scale, cut_x)
    gy, iy, ey = trains(y, scale, cut_y)
    sy = [y[j] for j in iy]
    print(label, "marks", len(x), len(y), "eligible trains", len(ix), len(iy),
          "guard exclusions", ex, ey)
    result = {}
    for shift in (0, -60, 60):
        center = int((origin+shift)*scale)
        edges = []
        for i in ix:
            left = bisect_left(sy, x[i]-center-6*scale)
            right = bisect_right(sy, x[i]-center+6*scale)
            for j in iy[left:right]:
                if all(abs(gx[i+h]-gy[j+h]) <= scale//250 for h in range(8)):
                    edges.append((i, j))
        matched = singles(edges)
        print("  origin shift", shift, "matching pairs", len(edges), "unique", len(matched))
        offsets = (0, -SHIFT, SHIFT) if shift == 0 else (0,)
        for off in offsets:
            accept = [(i, j) for i, j in matched
                      if all(abs(x[i+h]-y[j+h]-center-int(off*scale)) <= scale//5
                             for h in range(9))]
            count = len({x[i]//(30*scale) for i, _ in accept})
            result[off+shift] = count
            print("  at", f"{float(off+shift):+.2f}", "trains", len(accept), "bins", count)
            if off == shift == 0:
                supported = True
                if intervals:
                    left, right = intervals[9]
                    before = [x[i] for i, j in accept if x[i+8] < left*scale]
                    after = [x[i] for i, j in accept if x[i] > right*scale]
                    supported = bool(before and after and max(after)-min(before) >= 3600*scale)
                    print("  trains before / after 9", len(before), len(after), "bracket", supported)
    return result[0] >= 4 and all(k == 0 or v < result[0] for k, v in result.items()) and supported


def codas(rows, tag):
    # Keep the uncut S19A table for each control pair. No cross-tag time gate.
    out = []
    selected = [r for r in rows if r["Tag"] == tag]
    for row in selected:
        count = F(row["nClicks"])
        if count < 5 or count.denominator != 1:
            continue
        gaps = tuple(F(row.get(f"ICI{i}") or "0") for i in range(1, int(count)))
        if min(gaps) > 0:
            out.append((F(row["TsTo"]), gaps))
    return out, len(selected)-len(out)


def transfer(rows, a, b, origin):
    x, ex = codas(rows, a)
    y, ey = codas(rows, b)
    edges = [(i, j) for i, (_, g) in enumerate(x) for j, (_, h) in enumerate(y)
             if len(g) == len(h) and all(abs(m-n) <= F(1, 500) for m, n in zip(g, h))]
    pairs = singles(edges)
    counts = [sum(abs(x[i][0]-y[j][0]-origin-s) <= F(1, 5) for i, j in pairs)
              for s in (0, -SHIFT, SHIFT)]
    print(a, b, "eligible codas", len(x), len(y), "excluded", ex, ey, "pairs",
          len(edges), "unique", len(pairs), "at O / O-1.84 / O+1.84", *counts)
    return len(pairs) >= 5 and 2*counts[0] > len(pairs) and counts[0] > max(counts[1:])


def report(rows, marks, scale, intervals):
    gates = []
    for a, b, origin in PAIRS:
        target = a == "sw15_061b"
        passed = search(marks[a], marks[b], origin, intervals if target else {}, scale, a)
        gates.append(passed)
        if not target:
            gates.append(transfer(rows, "sw"+a[5:], "sw"+b[5:], origin))
    print("Timing controls in order", *gates, "| overall", all(gates))
