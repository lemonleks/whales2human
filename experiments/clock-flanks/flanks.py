"""Conditional timing ceilings for one arbitrary jump. Standard library only."""
import sys
from bisect import bisect_left, bisect_right
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from math import ceil, lcm
from pathlib import Path
from runpy import run_path
from statistics import median

HALF = F(1, 2)
PRIMARY = 20, 50, HALF, False
SETTINGS = [PRIMARY, (40, 50, HALF, False), (100, 50, HALF, False),
            (20, 0, HALF, False), (20, 200, HALF, False),
            (20, 50, 1, False), (20, 50, HALF, True)]


def count_closed(groups):
    """Each B mark votes at most once. Touching intervals share an endpoint."""
    events = []
    for group in groups:
        end = None
        for lo, hi in sorted(group):
            assert lo <= hi
            if end is None or lo > end:
                if end is not None:
                    events.append((end, -1))
                events.append((lo, 1))
            end = hi if end is None else max(end, hi)
        if end is not None:
            events.append((end, -1))
    n = best = 0
    for _, change in sorted(events, key=lambda e: (e[0], -e[1])):
        n += change
        best = max(best, n)
    assert n == 0
    return best


def ceiling(a, b, center, h):
    """b is a list of (time, allowed half-width) on one flank."""
    lo, hi = center-h, center+h
    groups = []
    for y, w in b:
        left = bisect_left(a, y+lo-w)
        right = bisect_right(a, y+hi+w)
        groups.append([(max(lo, x-y-w), min(hi, x-y+w)) for x in a[left:right]])
    return count_closed(groups)


def direct_check(a, b, center, h):
    """At the first possible hit of every edge, test nearest A marks directly."""
    lo, hi = center-h, center+h
    probes = {lo}
    for y, w in b:
        for x in a[bisect_left(a, y+lo+w):bisect_right(a, y+hi+w)]:
            probes.add(x-y-w)
    def active(y, w, u):
        i = bisect_left(a, y+u)
        return ((i and y+u-a[i-1] <= w) or (i < len(a) and a[i]-y-u <= w))
    return max(sum(active(y, w, u) for y, w in b) for u in probes)


def pair(a, b, u, h):
    """Chronological matching at a constant correction, never reusing an A mark."""
    first = 0
    for j, y in enumerate(b):
        i = bisect_left(a, y+u-h, first)
        if i < len(a) and a[i] <= y+u+h:
            yield j, i
            first = i+1


def search(a, b, mid, center, h, caps):
    """At contact onsets, maximize the smaller excess, then total, then -u."""
    if 0 < mid < len(b):
        assert b[mid]-b[mid-1] > 2*h  # no A can be claimed by both flanks
    lo, hi = center-h, center+h
    probes = {lo}
    for y in b:
        for x in a[bisect_left(a, y+lo+h):bisect_right(a, y+hi+h)]:
            probes.add(x-y-h)
    def trial(u):
        left = right = 0
        for j, i in pair(a, b, u, h):
            if j < mid:
                left += 1
            else:
                right += 1
        return min(left-caps[0], right-caps[1]), left+right, -u, left, right
    margin, total, neg, left, right = max(map(trial, probes))
    return margin, total, left, right, -neg


def examples():
    assert count_closed([[(1, 2), (2, 3)], [(2, 2)], [(0, 2)]]) == 3
    assert count_closed([[], [(2, 2), (1, 3)]]) == 1
    for raw in product(range(4), repeat=4):
        a, b = sorted(raw[:2]), sorted(raw[2:])
        for h in (0, 1, 2):
            wide = [(y, h+i) for i, y in enumerate(b)]
            brute = max(sum(any(abs(x-y-u) <= w for x in a) for y, w in wide)
                        for u in range(-h, h+1))
            assert brute == ceiling(a, wide, 0, h) == direct_check(a, wide, 0, h)
            for u in range(-h, h+1):
                hits = len(list(pair(a, b, u, h)))
                both = all(abs(x-y-u) <= h for x, y in zip(a, b))
                one = any(abs(x-y-u) <= h for x in a for y in b)
                assert hits == int(one)+int(both)
    print('768 small envelopes and all associated matchings passed')


def compare(a, rows, y0, centers, h, h0, rate):
    b = [t for t, row, cluster in rows]
    mid = bisect_left(b, y0)
    assert y0 not in b
    wide = [(t, h+rate.numerator*abs(t-y0)//rate.denominator) for t in b]
    assert all((w-h)*rate.denominator == rate.numerator*abs(y-y0) for y, w in wide)
    bounds = []
    for center in centers:
        result = []
        for side in (wide[:mid], wide[mid:]):
            n = ceiling(a, side, center, h)
            assert n == direct_check(a, side, center, h)
            result.append(n)
        bounds.append(tuple(result))
    best = search(a, b, mid, centers[1], h0, bounds[0])
    margin, total, left, right, u = best
    assert abs(u-centers[1]) <= h0 and left <= bounds[1][0] and right <= bounds[1][1]
    matches = list(pair(a, b, u, h0))
    assert all(abs(a[i]-b[j]-u) <= h0 for j, i in matches)
    assert len({i for j, i in matches}) == len({j for j, i in matches}) == total
    assert sum(j < mid for j, i in matches) == left and right == total-left
    return bounds, best, mid, [rows[j] for j, i in matches]


def controls(a, rows, mid, center, h0, scale, caps, best):
    b = [t for t, row, cluster in rows]
    scores = [search(a, b, mid, center+sign*k*100*scale, h0, caps)
              for k in range(10, 301) for sign in (-1, 1)]
    assert len(scores) == 582
    print('metric observed median p95 max n_ge')
    for j, metric in enumerate(('margin', 'total', 'before', 'after')):
        ys = sorted(row[j] for row in scores)
        print(metric, best[j], median(ys), ys[ceil(95*len(ys)/100)-1], max(ys),
              sum(y >= best[j] for y in ys))


def run(name, inputs, table, parents, setting):
    spacing, ppm, error, veto = setting
    ax = list(inputs['marks'](table[2164-2]))
    by = list(inputs['marks'](table[2452-2]))
    xs, groups = inputs['screen'](table, parents, veto)
    assert len(ax) == 16 and len(by) == 15 and len(groups) == 43
    rate = F(ppm, 10**6)
    half = F(1000*spacing, 1495)+(2+rate)*error
    fixed = F(1000*spacing, 1495)+2*error
    ticks = [*xs, *ax, *by, *(y for group in groups for y in group)]
    scale = lcm(half.denominator, fixed.denominator,
                lcm(*(x.denominator for x in ticks))*rate.denominator)
    def units(q):
        assert (q*scale).denominator == 1
        return int(q*scale)
    h, h0 = units(half), units(fixed)
    a = list(map(units, xs))
    y0 = units(by[0])
    centers = [units(x)-y0 for x in ax[:2]]
    rows = []
    cluster = 0
    for t, row in sorted((units(t), k) for k, group in enumerate(groups) for t in group):
        if rows and t-rows[-1][0] > 1000*scale:
            cluster += 1
        rows.append((t, row, cluster))
    assert len({t for t, row, cluster in rows}) == len(rows)
    args = y0, centers, h, h0, rate
    bounds, best, mid, hits = compare(a, rows, *args)
    margin, total, left, right, u = best
    print(name, spacing, ppm, str(error), int(veto), len(a), mid, len(rows)-mid,
          *bounds[0], *bounds[1], left, right, total, margin, F(u, scale), flush=True)
    if setting != PRIMARY:
        return
    for j, label in [(1, 'rows'), (2, 'clusters')]:
        print(label, 'available before/after, contributing before/after',
              *(len({entry[j] for entry in rr if (entry[0] < y0) == pre})
                for rr in (rows, hits) for pre in (True, False)))
        margins = Counter()
        for dropped in sorted({entry[j] for entry in rows}):
            reduced = [entry for entry in rows if entry[j] != dropped]
            score = compare(a, reduced, *args)[1]
            margins[score[0]] += 1
        print('drop one', label, 'margin:count', *[f'{k}:{n}' for k, n in sorted(margins.items())])
    # Two steps isolate B0. Include the other target times only for checking order.
    correction = centers[0]-u
    prev = max(t for t, row, cluster in rows if t < y0)
    following = min([units(by[1])]+[t for t, row, cluster in rows if t > y0])
    print('two-step corrected adjacent gaps ms',
          F(y0-prev+correction, scale), F(following-y0-correction, scale))
    controls(a, rows, mid, centers[1], h0, scale, bounds[0], best)


def main(root):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    examples()
    file = Path(__file__).resolve().parents[1]/'pair-stress'/'offset_check.py'
    digest = sha256(file.read_bytes().replace(b'\r\n', b'\n')).hexdigest()
    assert digest == 'e27b6167b4a3f441ce4f03621690f14b1a9ae5a786c9b2c2a274f09a956a7586'
    inputs = run_path(str(file))
    print('repair m ppm error veto A Bpre Bpost cap0pre cap0post cap1pre cap1post',
          'fixed_pre fixed_post total margin offset_ms')
    for name, table, parents in inputs['versions'](root):
        if name in ('sum', 's01'):
            for setting in SETTINGS:
                run(name, inputs, table, parents, setting)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
