"""T-5223. Independent fractional reconstruction and two-marker audit."""
import csv
import io
import sys
from bisect import bisect_left, bisect_right
from collections import Counter
from contextlib import redirect_stdout
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from math import lcm
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory
from typing import NamedTuple

PINS = {
    's19a.csv': '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
    's01.csv': '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2',
    'experiments/s19a-rows/rows.csv': 'cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494',
    'experiments/s19a-rows/mend.py': 'ef3cc9354ed76bdcd763c9cb080787f31c097dda4bcdad508271ac068c2aac17',
}
TRANSFER = '85e276fbb01896a0378d6d88a3c1bbbb7ebe3f704acf645d4c1a11c84ecf01b6'
R = F(50, 10**6)
H0 = F(20000, 1495)+1
H = H0+R/2
FIXED = F(4334505891, 2990)  # primary output, exact ms


class Mark(NamedTuple):
    t: F
    line: int
    ordinal: int
    parent: int


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as handle:
        return dict(enumerate(csv.DictReader(handle), 2))


def times(row):
    t = F(row['TsTo'])
    out = [1000*t]
    for j in range(1, int(F(row['nClicks']))):
        gap = F(row[f'ICI{j}'] or 0)
        if gap <= 0:
            break
        t += gap
        out.append(1000*t)
    return out


def data(root):
    for name, digest in PINS.items():
        if sha256((root/name).read_bytes()).hexdigest() != digest:
            raise ValueError(name)
    source = root/'s19a.csv'
    base = read(source)
    repair = root/'experiments/s19a-rows'
    helper = run_path(str(repair/'mend.py'))
    cuts = {int(row['line']): len(row['clicks'].split())-1
            for row in read(repair/'rows.csv').values()}
    extra = [k for k in base for _ in range(cuts.get(k, 0))]
    def build(rows):
        def tag(name):
            marks = []
            for k, row in rows.items():
                if row['Tag'] != name:
                    continue
                p = k if k in base else extra[k-len(base)-2]
                assert all(row[f] == base[p][f] for f in ('Tag', 'REC', 'Bout'))
                marks.extend(Mark(t, k, j, p) for j, t in enumerate(times(row)))
            return sorted(marks)
        a, b = tag('sw090a'), tag('sw090b')
        block = [y for y in b if y.parent != 2452 and all(
            rows[y.line][k] == base[2460][k] for k in ('REC', 'Bout'))]
        return a, b, block
    yield 'original', build(base), base
    for name, s01 in [('sum', None), ('s01', root/'s01.csv')]:
        with TemporaryDirectory() as tmp:
            dest = Path(tmp)/'corrected.csv'
            with redirect_stdout(io.StringIO()):
                helper['main'](source, dest, s01=s01)
            rows = read(dest)
        assert len(rows) == len(base)+len(extra)
        yield name, build(rows), rows


def vetoed(pool):
    return {m for i, mark in enumerate(pool)
            for other in pool[i+1:bisect_right(pool, (mark.t+1, float('inf')))]
            if mark.line != other.line for m in (mark, other)}


def candidates(a, b, y0, center):
    """Any edge whose projected interval touches the target domain."""
    for y in b:
        radius = 2*H+R*abs(y.t-y0)
        lo = bisect_left(a, (y.t+center-radius,))
        hi = bisect_right(a, (y.t+center+radius, float('inf')))
        for x in a[lo:hi]:
            yield x, y


def peak(a, b, y0, center):
    """Mark bitsets over right endpoints. No envelope union or time sweep."""
    links = []
    for x, y in candidates(a, b, y0, center):
        w = H+R*abs(y.t-y0)
        c = x.t-y.t
        links.append((max(center-H, c-w), min(center+H, c+w), y))
    ends = sorted({r for _, r, _ in links})
    masks = [0]*len(ends)
    indices = {y: j for j, y in enumerate(b)}
    for l, r, y in links:
        bit = 1 << indices[y]
        for i in range(bisect_left(ends, l), bisect_right(ends, r)):
            masks[i] |= bit
    return max(map(int.bit_count, masks), default=0)


def constant(a, b, y0, center):
    """Longest increasing chain among contacts at the fixed offset."""
    edges = [(x, y) for x, y in candidates(a, b, y0, center)
             if abs(x.t-y.t-FIXED) <= H0]
    paths = []
    for i, (x, y) in enumerate(edges):
        prev = max((paths[k] for k in range(i)
                    if edges[k][0] < x and edges[k][1] < y), key=len, default=[])
        paths.append(prev+[(x, y)])
    solution = max(paths, key=len)
    support = [center]+[x.t-y.t for x, y in solution]
    lo, hi = max(support)-H0, min(support)+H0
    assert lo <= FIXED <= hi
    print('chain before/after', sum(y.t < y0 for x, y in solution),
          sum(y.t > y0 for x, y in solution), 'common interval ms', lo, hi,
          'width ms', hi-lo)
    ax = Counter(x for x, y in edges)
    by = Counter(y for x, y in edges)
    print('fixed contacts, B with multiple A, A with multiple B, mutually single',
          len(edges), sum(n > 1 for n in by.values()), sum(n > 1 for n in ax.values()),
          sum(ax[x] == by[y] == 1 for x, y in edges))


def classify(name, pools, y0, c0, c1):
    a, b, block = pools
    filtered = [x for x in a if x.parent not in (2164, 2165)]
    blocked = vetoed(a) | vetoed(b)
    wrong = {y for x, y in candidates(a, block, y0, c0)}
    other = list(candidates(a, b, y0, c1))
    ax, by = Counter(x for x, y in other), Counter(y for x, y in other)
    result = set()
    print(name, 'full A and B pools', len(a), len(b))
    if name != 'original':
        constant(filtered, block, y0, c1)
    for side in ('before', 'after'):
        group = {y for y in block if (y.t < y0) == (side == 'before')}
        assert all(y.t != y0 for y in group)
        print(side, 'ceilings A0/A1 excluding two A rows, then all A',
              *(peak(pool, group, y0, c) for pool in (filtered, a) for c in (c0, c1)))
        available = {(x, y) for x, y in other if y in group}
        unique = {(x, y) for x, y in available if ax[x] == by[y] == 1}
        safe = {(x, y) for x, y in unique if y not in wrong and x in filtered
                and x not in blocked and y not in blocked}
        print(side, 'B marks, impossible A0, multiple A at A1, mutual single, eligible',
              len(group), len(group-wrong), sum(by[y] > 1 for y in group), len(unique), len(safe))
        result.update(safe)
    return result


def earlier(root):
    path = Path(__file__).resolve().parents[1]/'coda-clock-transfer'/'run.py'
    if sha256(path.read_bytes().replace(b'\r\n', b'\n')).hexdigest() != TRANSFER:
        raise ValueError(path)
    f = run_path(str(path))
    groups = f['read'](root/'s19a.csv')
    keep = [pair for k in (1, 2) for pair in f['links'](
        groups[k, 'sw090a'], groups[k, 'sw090b'])[0]]
    labels = sorted({b.rec for k in (1, 2) for b in groups[k, 'sw090b']})
    assert len(keep) == 83 and len(labels) == 10
    return [f['fit']([(a, b) for a, b in keep if b.rec != omit])
            for omit in [None]+labels]


def excess(x, y, y0, c0, spacing, ppm, error):
    rate = F(ppm, 10**6)
    budget = 2*F(1000*spacing, 1495)+4*error+rate*(abs(y.t-y0)+2*error)
    return abs(x.t-y.t-c0)-budget


def report(selected, y0, c0, c1, models):
    def fmt(z):
        return f'{float(z):.6f}'
    centers = [c1]
    for x, y in selected:
        span = abs(y.t-y0)
        gap = abs(x.t-y.t-c0)
        print('locator A line/zero-based ordinal B line/zero-based ordinal',
              x.line, x.ordinal, y.line, y.ordinal)
        print('B elapsed ms, contrast ms, maximum drift ms', fmt(span), fmt(gap), fmt(R*span))
        print('excess ms, primary and joint broad',
              fmt(excess(x, y, y0, c0, 20, 50, F(1, 2))),
              fmt(excess(x, y, y0, c0, 100, 200, 1)))
        print('break-even ppm and spacing m', fmt(10**6*(gap-2*H0)/(span+1)),
              fmt((gap-2-R*(span+1))*1495/2000))
        errors = [abs(x.t-y.t-1000*intercept-slope*y.t) for intercept, slope in models]
        print('early-line error ms and worst of ten omissions', fmt(errors[0]), fmt(max(errors[1:])))
        centers.append(x.t-y.t)
    print('A1 and both locators constant intersection ms', max(centers)-H0, min(centers)+H0)
    print('A1 and both pass primary fixed offset', int(all(abs(c-FIXED) <= H0 for c in centers)))


def aliases(root, name, rows, points):
    """Post hoc convenience for copies put into two other orders by T-4592."""
    # links.py sorts by tag order of appearance, floating start time, then row.
    order = {}
    for item in rows.values():
        order.setdefault(item['Tag'], len(order))
    lines = sorted(rows, key=lambda k: (order[rows[k]['Tag']], float(rows[k]['TsTo']), k))
    print('links order A-before A-target A-after B-before B-target B-after',
          *(lines.index(k)+2 for k in points))
    with TemporaryDirectory() as tmp:
        dest = Path(tmp)/'bytime.csv'
        helper = run_path(str(root/'experiments/s19a-rows/mend.py'))['main']
        with redirect_stdout(io.StringIO()):
            helper(root/'s19a.csv', dest, by_time=True,
                   s01=root/'s01.csv' if name == 's01' else None)
        by_time = read(dest)
    found = []
    for k in points:
        j, = (idx for idx in by_time if by_time[idx] == rows[k])
        found.append(j)
    print('mend --by-time', *found)


def rivals(a, selected, y0):
    """Post hoc reversal. Which A could be B0 given both named arrivals?"""
    for ppm, error, grid in [(50, F(1, 2), (20, 40, 100)), (200, 1, (100,))]:
        r = F(ppm, 10**6)
        def needed(mark):
            offset = mark.t-y0
            return max(0, min((abs(x.t-y.t-offset)-r*abs(y.t-y0)-2*(2+r)*error)
                              *1495/2000 for x, y in selected))
        distances = [(needed(m), m) for m in a]
        for d in grid:
            eligible = {m for value, m in distances if value <= d}
            # Independent reconstruction by intersecting A-time windows.
            allowed = set()
            h = F(d*1000, 1495)+(2+r)*error
            for x, y in selected:
                mid = y0+x.t-y.t
                width = 2*h+r*abs(y.t-y0)
                allowed.update(a[bisect_left(a, (mid-width,)):
                                 bisect_right(a, (mid+width, float('inf')))])
            assert eligible == allowed
            print('B0 scan m ppm error n A1', d, ppm, str(error), len(eligible),
                  int(any((m.line, m.ordinal) == (2164, 1) for m in eligible)))
        first, alternative = min((d, m) for d, m in distances if (m.line, m.ordinal) != (2164, 1))
        print('first rival in union m line ordinal', f'{float(first):.6f}',
              alternative.line, alternative.ordinal)


def simultaneous(left, right, center, diameter):
    """Three equal-radius intervals intersect iff the centers span <= diameter."""
    lo = center-diameter
    hi = center+diameter
    for p in left[bisect_left(left, lo):bisect_right(left, hi)]:
        j = bisect_left(right, max(lo, p-diameter))
        if j < len(right) and right[j] <= min(hi, p+diameter):
            return True
    return False


def shifts(pools, selected, y0, c1):
    a, b, block = pools
    ticks = [x.t for x in a]+[y.t for y in block]+[c1, H0]
    unit = lcm(*(q.denominator for q in ticks))
    def ints(q):
        assert unit % q.denominator == 0
        return q.numerator*(unit//q.denominator)
    mid, d = ints(c1), ints(2*H0)
    at = [ints(x.t) for x in a if x.parent not in (2164, 2165)]
    before = [ints(y.t) for y in block if y.t < y0]
    after = [ints(y.t) for y in block if y.t > y0]
    assert min(after)-max(before) > d  # two hits cannot reuse a common A
    def diffs(ys):
        return sorted(x-y for y in ys for x in at if abs(x-y-mid) <= 30000*unit+d)
    any_pair = diffs(before), diffs(after)
    named_b = tuple(diffs([ints(y.t)]) for x, y in selected)
    fixed = tuple([ints(x.t-y.t)] for x, y in selected)
    for label, grid in [('far', range(1000, 30001, 100)), ('near', range(30, 501))]:
        tests = [mid+sign*unit*t for t in grid for sign in (-1, 1)]
        print(label, 'shifts, any two, named B with any A, fixed edges', len(tests),
              *(sum(simultaneous(*group, u, d) for u in tests)
                for group in (any_pair, named_b, fixed)))


def main(root):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    for l, r, c, d in product(range(5), repeat=4):
        assert simultaneous([l], [r], c, d) == (max(l, r, c)-min(l, r, c) <= d)
    loaded = {name: (pools, rows) for name, pools, rows in data(root)}
    versions = {name: tables[0] for name, tables in loaded.items()}
    a, b, _ = versions['original']
    y0 = next(y.t for y in b if y.line == 2452 and y.ordinal == 0)
    c0, c1 = [x.t-y0 for x in a if x.line == 2164 and x.ordinal < 2]
    for aa, bb, _ in versions.values():
        assert [x.t-y0 for x in aa if x.line == 2164 and x.ordinal < 2] == [c0, c1]
        assert [y.t for y in bb if y.line == 2452 and y.ordinal == 0] == [y0]
    common = set.intersection(*(classify(name, pools, y0, c0, c1) for name, pools in versions.items()))
    chosen = []
    for pre in (True, False):
        choices = [(x, y) for x, y in common if (y.t < y0) == pre]
        print('stable locators', 'before' if pre else 'after', len(choices))
        if choices:
            chosen.append(min(choices, key=lambda pair: (
                abs(pair[1].t-y0), pair[1].line, pair[1].ordinal)))
    if len(chosen) != 2:
        print('No two-sided locator')
        return
    report(chosen, y0, c0, c1, earlier(root))
    for name in ('sum', 's01'):
        print(name)
        shifts(versions[name], chosen, y0, c1)
    print('post hoc')
    for name, (pools, rows) in loaded.items():
        print(name)
        rivals(pools[0], chosen, y0)
        if name != 'original':
            (x, y), (u, v) = chosen
            aliases(root, name, rows, [x.line, 2164, u.line, y.line, 2452, v.line])


if __name__ == '__main__':
    main(Path(sys.argv[1]))
