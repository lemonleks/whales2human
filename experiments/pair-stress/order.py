"""T-5051. One missing A mark, one possible change in correction."""
import sys
from bisect import bisect_left, bisect_right
from fractions import Fraction as F
from math import lcm
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from jump import SETTINGS, check, marks, score, screen, versions


def clip(rows, low, high):
    """Clip other-side row intervals to the target domain on that side."""
    return [[(max(l, low), min(z, high)) for l, z in row
             if l <= high and z >= low] for row in rows]


def prepare(a, b, by, ax, h, r):
    y0 = by[0]
    times = sorted({y for row in b+[by] for y in row})
    ix = {t: i for i, t in enumerate(times)}
    spans = [(ix[min(row)], ix[max(row)]) for row in b+[by] if row]
    def band(x, y):
        w = h+r*abs(y-y0)
        return x-y-w, x-y+w
    lo, hi = ax[0]-y0-h-500, ax[1]-y0+h+500
    pairs = []
    for j, row in enumerate(b):
        for y in row:
            w = h+r*abs(y-y0)
            start = bisect_left(a, y+lo-w)
            stop = bisect_right(a, y+hi+w)
            for x in a[start:stop]:
                pairs.append((j, ix[y], *band(x, y)))
    edges = [[(ix[y], *band(x, y)) for x, y in zip(ax[:i]+ax[i+1:], by, strict=True)]
             for i in range(len(ax))]
    scale = lcm(lo.denominator, hi.denominator,
                *(t.denominator for row in edges for _, l, z in row for t in (l, z)),
                *(t.denominator for _, _, l, z in pairs for t in (l, z)))
    stop = 500*scale
    pairs = [(j, t, int(l*scale), int(z*scale)) for j, t, l, z in pairs]
    edges = [[(t, int(l*scale), int(z*scale)) for t, l, z in row] for row in edges]

    for k in range(len(times)):
        before = ix[y0] < k
        candidates = []
        for skip, row in enumerate(edges):
            low, high = [int(lo*scale)]*2, [int(hi*scale)]*2
            for t, l, z in row:
                s = int((t < k) != before)
                low[s] = max(low[s], l)
                high[s] = min(high[s], z)
            if all(l <= z for l, z in zip(low, high)) and max(low)-min(high) <= stop:
                candidates.append((skip, *low, *high))
        if not candidates:
            continue
        same, other = [[] for _ in b], [[] for _ in b]
        for j, t, l, z in pairs:
            (same if (t < k) == before else other)[j].append((l, z))
        whole = all(not (l < k <= z) for l, z in spans)
        for skip, l, a0, z, b0 in candidates:
            # A compulsory extra vote enforces the v-domain even if
            # the 43 background rows all vote on the u side.
            ss = same + [[]]
            oo = clip(other, a0, b0) + [[(a0, b0)]]
            free = sum(1 << j for j, row in enumerate(oo) if row)
            _, best = score(ss, oo, free, l, z, stop)
            if best is None:
                continue
            step, u, v = (F(t, scale) for t in best)
            sign = v-u if before else u-v
            assert step == abs(sign) <= 500 and (k > 0 or step == 0)
            left = times[k-1]-y0 if k else None
            right = times[k]-y0 if k else None
            yield skip, whole, (step, k, sign, u, v, left, right)


def verify(a, b, by, xs, d, r, w, slope=None):
    step, k, signed, u, v, left, right = w
    y0 = by[0]
    def base(y):
        other = k and ((y-y0 < right) != (0 < right))
        return (v if other else u) + (slope or 0)*(y-y0)
    h = F(1000*d, 1495) + 1 + (r if slope is None else slope)/2
    spread = r if slope is None else 0
    if any(abs(x-y-base(y)) > h+spread*abs(y-y0)
           for x, y in zip(xs, by, strict=True)):
        return False
    return check(a, b, y0, xs[0], h, spread, base) == len(b)


def trial(a, b, by, ax, d, ppm):
    r = F(ppm, 10**6)
    h = F(1000*d, 1495) + 1 + r/2
    winners = {'any': {}, 'whole': {}}
    for skip, whole, w in prepare(a, b, by, ax, h, r):
        xs = ax[:skip]+ax[skip+1:]
        assert verify(a, b, by, xs, d, r, w)
        for key in (['any', 'whole'] if whole else ['any']):
            best = winners[key]
            best[skip] = min(best.get(skip, w), w)
    for key, best in winners.items():
        print(d, ppm, key, 'feasible omissions', *sorted(best))
        for i, w in sorted(best.items()):
            ok = [s for s in sorted({-ppm, 0, ppm})
                  if verify(a, b, by, ax[:i]+ax[i+1:], d, r, w, F(s, 10**6))]
            assert ppm or ok == [0]
            print('  skip', i, 'step k signed u v left right', *w, 'linear ppm', ok)


def main(root):
    if not __debug__:
        raise RuntimeError('Assertions required')
    for name, rows, parents in versions(root):
        if name == 'original':
            continue
        ax, by = [list(marks(rows[j-2])) for j in (2164, 2452)]
        assert (len(ax), len(by)) == (16, 15)
        for veto in (False, True):
            a, b = screen(rows, parents, veto)
            print(name, 'veto', int(veto), 'anchors 15 background', len(b), 'units ms')
            for d, ppm in SETTINGS[:1] if veto else SETTINGS:
                trial(a, b, by, ax, d, ppm)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
