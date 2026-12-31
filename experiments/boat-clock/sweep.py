"""Independent check by sliding along lower boundaries of closed strips."""
from bisect import bisect_left, bisect_right
from fractions import Fraction as F
from pathlib import Path
from runpy import run_path
import sys

import openpyxl

M = 10**6
U = 10**21
W = 10*U*M//1000  # full width in scaled ticks, i.e. 2 x 5 ms
READER = Path(__file__).resolve().parent/'independent.py'


def ticks(x):
    q = F(str(x))*U
    assert q.denominator == 1
    return q.numerator


def inputs(book, table, clall):
    # The sibling reader checks all three SHA256s and reconstructs the 29 marks.
    reader = run_path(str(READER))
    views, _, _, _, subset = reader['read'](book, table, clall)
    wb = openpyxl.load_workbook(book, read_only=True, data_only=True)
    series = {}
    for _, mode, _, name, t, *_ in wb['F&U'].iter_rows(min_row=2, values_only=True):
        key = str(name).strip()
        if (str(mode).strip().upper().startswith('S') and key.startswith('D15_20150331_')
                and t is not None and t >= 0):
            series.setdefault(key[-6:], set()).add(ticks(t))
    wb.close()
    assert len(series) == 12
    for name, seq in subset.items():
        assert sorted(series[name]) == list(map(ticks, seq))
    return ({k: list(map(ticks, v)) for k, v in views.items()},
            {k: sorted(v) for k, v in sorted(series.items())})


def overlap(m, c, low, high):
    """Closed interval of scales q in [low,high] where 0 <= m*q+c <= W."""
    if not m:
        return (low, high) if 0 <= c <= W else None
    if m > 0:
        left, right = F(-c, m), F(W-c, m)
    else:
        left, right = F(W-c, m), F(-c, m)
    lo, hi = max(low, left), min(high, right)
    return (lo, hi) if lo <= hi else None


def along(lower, lines, anchors, lo, hi):
    # Translate a compatible set until a lower boundary touches. Along this
    # boundary every other edge is present over a closed interval of scales.
    m, c = lower
    for p, a in anchors:
        window = overlap(m-p, c-a, lo, hi)
        if window is None:
            return 0
        lo, hi = window
    events = []
    for i, p, a in lines:
        span = overlap(m-p, c-a, lo, hi)
        if span is not None:
            events.extend([(span[0], 0, i), (span[1], 1, i)])
    # Union intervals per tag index with reference counts. At a tie, starts
    # precede ends. A boat detection cannot be used by two distinct marks.
    freq = [0]*29
    live = best = 0
    for _, end, i in sorted(events):
        if end:
            freq[i] -= 1
            live -= freq[i] == 0
        else:
            live += freq[i] == 0
            freq[i] += 1
            best = max(best, live)
    assert live == 0
    return best


def coverage(t, lo, hi):
    # Integer b-a distances that might be shared with the first anchor a.
    lower = t*M-W
    upper = t*M+W
    return -((-lower)//(hi if lower >= 0 else lo)), upper//(lo if upper >= 0 else hi)


def count(t, b, bound):
    assert len(t) == 29 and t[12] == 0 and min(y-x for x,y in zip(t,t[1:]))*M > W
    lo, hi = M-bound, M+bound
    spans = [coverage(v, lo, hi) for v in t]
    first, last = spans[14]
    pairs = best = 0
    for j, a in enumerate(b):
        start, stop = bisect_left(b, a+first, j+1), bisect_right(b, a+last, j+1)
        for k in range(start, stop):
            # Eliminate the common shift by subtracting the first boat time.
            # In these coordinates a line gives the lower d endpoint plus eps.
            anchors = [(0, 0), (b[k]-a, -t[14]*M)]
            pairs += 1
            lines = [(12, *anchors[0]), (14, *anchors[1])]
            for i, (left, right) in enumerate(spans):
                if i in (12, 14):
                    continue
                begin, end = ((0, j) if i < 12 else
                              (j+1, k) if i == 13 else (k+1, len(b)))
                ix = bisect_left(b, a+left, begin, end)
                for r in range(ix, bisect_right(b, a+right, ix, end)):
                    lines.append((i, b[r]-a, -t[i]*M))
            if len({i for i, _, _ in lines}) <= best:
                continue
            for _, m, c in lines:
                best = max(best, along((m,c), lines, anchors, lo, hi))
    assert bool(pairs) == (best >= 2)
    return pairs, best


def tests():
    # Equality at an endpoint, both signs, and two partners for one mark.
    assert overlap(1, -1, -1, 1) == (1, 1)
    assert overlap(-1, -1, -1, 1) == (-1, -1)
    assert overlap(0, W+1, -1, 1) is None
    assert along((0, 0), [(1, 1, 0), (2, -1, 0), (1, 0, 0)], [(0, 0)], -1, 1) == 2
    t = [(i-12)*U for i in range(29)]
    for r in (0, 200, 4000):
        # Relative scale exactly at the admissible endpoint.
        b = [x*M for x in t]
        v = [x*(M+r) for x in t]
        assert count(v, b, r)[1] == 29
        if r:
            assert count(v, b, r-1)[0] == 0
        # A two-mark fit pinched to one shift at a rate endpoint.
        # Moving the tag gap 1 ns farther must exclude that pair.
        sep = 25*U//2
        for sign in (-1, 1):
            for extra in (-1, 0, 1):
                gap = sep+sign*(sep*r//M+W//M+extra*U//10**9)
                trial = t[:13]+[U]+[gap+i*U for i in range(15)]
                assert count(trial, [0, sep], r) == ((1, 2) if extra <= 0 else (0, 0))


def main(*paths):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    tests()
    marks, files = inputs(*paths)
    reference = {('195623','A'): (21,5), ('195623','B'): (20,5),
                 ('165950','A'): (11,3), ('165950','B'): (19,4)}
    print('ppm file tag forward_pairs forward_best reverse_pairs reverse_best')
    for rate in (0, 200, 4000):
        for name, b in files.items():
            for label, t in marks.items():
                forward = count(t, b, rate)
                backward = count(t, [-x for x in reversed(b)], rate)
                assert forward[0] == backward[0]
                if not rate and (name, label) in reference:
                    assert forward == reference[name,label]
                print(rate, name, label, *forward, *backward)


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
