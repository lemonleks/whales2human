"""T-5051. Cross-check by a finite grid of contacts on both axes."""
from bisect import bisect_left, bisect_right
from fractions import Fraction as F
from pathlib import Path
from runpy import run_path
import sys


def contacts(a, y, w, lo, hi):
    for x in a[bisect_left(a, y+lo-w):bisect_right(a, y+hi+w)]:
        yield max(lo, x-y-w), min(hi, x-y+w)


def grid(a, b, target, required, h, r):
    # For any chosen set of one contact per row, (u,v) belongs to a
    # closed rectangle before the step limit. Its minimum separation
    # occurs at endpoints, or is zero on the diagonal. Use endpoints
    # from either coordinate for both, including singleton contacts.
    y0 = target[0]
    lo, hi = required[0]-y0-h, required[0]-y0+h
    spans = [(min(ys), max(ys)) for ys in b+[target] if ys]
    times = sorted({y for ys in b+[target] for y in ys})
    marks = [(i, y, list(contacts(a, y, h+r*abs(y-y0), lo-500, hi+500)))
             for i, ys in enumerate(b) for y in ys]
    for i, x in enumerate(required[1:], 1):
        y = target[i]
        w = h+r*abs(y-y0)
        marks.append((None, y, [(x-y-w, x-y+w)]))
    points = {lo, hi}
    for _, _, pairs in marks:
        for l, z in pairs:
            points.update((l, z))
    p = sorted(points)
    ix = {t: j for j, t in enumerate(p)}
    events = []
    for row, y, pairs in marks:
        mask = 0
        for l, z in pairs:
            mask |= (1 << (ix[z]+1)) - (1 << ix[l])
        events.append((row, y, mask))
    probes = range(ix[lo], ix[hi]+1)
    full = (1 << len(p))-1
    scores = [None]*len(times)
    for k in reversed(range(len(times))):  # no cut first
        t = times[k]
        whole = not any(l <= t < z for l, z in spans)
        if scores[-1] and scores[-1][3]:
            u = scores[-1][3][2]
            scores[k] = whole, t < y0, len(b), (0, k+1, u, u)
            continue
        same, other = [0]*len(b), [0]*len(b)
        free = set()
        must = [full, full]
        for i, y, mask in events:
            across = (y <= t) != (y0 <= t)
            if i is None:
                must[across] &= mask
            elif not across:
                same[i] |= mask
            else:
                other[i] |= mask
                free.add(i)
        peak, best = 0, None
        for j in probes:
            bit = 1 << j
            if not must[0] & bit or not must[1]:
                continue
            possible = must[1]
            votes = 0
            for i, mask in enumerate(same):
                if not mask & bit:
                    possible &= other[i]
                    votes += i in free
                else:
                    votes += 1
            peak = max(peak, votes)
            left = possible & (bit-1)
            right = possible ^ left
            for z in (left.bit_length()-1, (right & -right).bit_length()-1):
                if z < 0:
                    continue
                trial = abs(p[z]-p[j]), k+1, p[j], p[z]
                if trial[0] <= 500 and (best is None or trial < best):
                    best = trial
        scores[k] = whole, t < y0, peak, best
    return times, scores


def count(a, b, y0, h, r, correction):
    def hit(y):
        x = y+correction(y)
        j = bisect_left(a, x)
        return any(abs(z-x) <= h+r*abs(y-y0) for z in a[max(0, j-1):j+1])
    return sum(any(map(hit, row)) for row in b)


def ordered(a, b, x, target, h, r):
    y0 = target[0]
    assert len(x) == len(target)+1 == 16
    failed = []
    for omit in range(len(x)):
        req = x[:omit]+x[omit+1:]
        times, scores = grid(a, b, target, req, h, r)
        if not any(s[3] for s in scores):
            failed.append(omit)
            continue
        for whole in (0, 1):
            ok = [s[3] for s in scores[:-1] if s[0] >= whole and s[3]]
            if not ok:
                print(omit, whole, 'none')
                continue
            dist, k, u, v = min(ok)
            t = times[k-1]

            def votes(slope, slack):
                def corr(y):
                    return (u if (y <= t) == (y0 <= t) else v)+slope*(y-y0)
                w = h+(slope+slack-r)/2
                hits = sum(abs(xx-y-corr(y)) <= w+slack*abs(y-y0)
                           for xx, y in zip(req, target, strict=True))
                return hits, count(a, b, y0, w, slack, corr)

            assert votes(0, r) == (15, 43)
            print(omit, whole, len(ok), dist, k, u, v,
                  *(votes(s, 0) for s in ([0, -r, r] if r else [0])))
    print('no solution with either cut rule', *failed)


def main(root, order=False):
    if not __debug__:
        raise RuntimeError('Assertions required')
    d = run_path(str(Path(__file__).with_name('offset_check.py')))
    for name, rows, parents in d['versions'](root):
        if name == 'original':
            continue
        x = list(d['marks'](rows[2164-2]))
        target = list(d['marks'](rows[2452-2]))
        y0 = target[0]
        if order:
            print(name, 'omit whole feasible min-ms cut-index u v (target, background) at 0 then -r +r')
        else:
            print(name, 'm ppm veto anchor no-step | cuts free-before free-after feasible min-ms cut-index signed-ms (all then whole)')
        for m, ppm, veto in [(20, 0, 0), (20, 50, 0), (20, 200, 0),
                             (40, 50, 0), (100, 50, 0), (20, 50, 1)]:
            a, b = d['screen'](rows, parents, veto)
            r = F(ppm, 10**6)
            h = F(m*1000, 1495)+1+r/2
            if order:
                if m == 20 and ppm in (0, 50) and not veto:
                    print('ppm', ppm)
                    ordered(a, b, x, target, h, r)
                continue
            for anchor in (0, 1):
                times, scores = grid(a, b, target, [x[anchor]], h, r)
                line = [m, ppm, veto, anchor, scores[-1][2]]
                for whole in (0, 1):
                    cuts = [s for s in scores[:-1] if s[0] >= whole]
                    feasible = [s[3] for s in cuts if s[3]]
                    line.extend(['|', len(cuts), *(max(s[2] for s in cuts if s[1] == before)
                                                  for before in (True, False)), len(feasible)])
                    if feasible:
                        dist, k, u, v = min(feasible)
                        step = v-u if y0 <= times[k-1] else u-v
                        line.extend([f'{float(dist):.9f}', k, step])
                        assert abs(u-(x[anchor]-y0)) <= h
                        t = times[k-1]
                        assert count(a, b, y0, h, r, lambda y: u if (y <= t) == (y0 <= t) else v) == 43
                print(*line)
                if ppm == 0 and anchor == 1:
                    _, _, u, _ = scores[-1][3]
                    assert count(a, b, y0, h, r, lambda y: x[0]-y0 if y == y0 else u) == 43
                    corrected = [t+(x[0]-y0 if t == y0 else u) for t in times]
                    print('B0 alone, constants ms, reversed adjacent pairs',
                          x[0]-y0, u, sum(q > z for q, z in zip(corrected, corrected[1:])))


if __name__ == '__main__':
    main(Path(sys.argv[1]), sys.argv[2:] == ['order'])
