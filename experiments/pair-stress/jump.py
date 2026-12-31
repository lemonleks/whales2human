"""T-5051. Can one change in correction recover all background rows?"""
import sys
from bisect import bisect_left, bisect_right
from fractions import Fraction as F
from itertools import chain, pairwise, product
from math import lcm
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from offset_check import marks, restricted, screen, versions

SETTINGS = [(20, 50), (20, 0), (20, 200), (40, 50), (100, 50)]


def union(intervals):
    out = []
    for l, h in sorted(intervals):
        if out and l <= out[-1][1]:
            out[-1] = out[-1][0], max(out[-1][1], h)
        else:
            out.append((l, h))
    return out


def overlap(a, b):
    i = j = 0
    while i < len(a) and j < len(b):
        l, h = max(a[i][0], b[j][0]), min(a[i][1], b[j][1])
        if l <= h:
            yield l, h
        if a[i][1] < b[j][1]:
            i += 1
        else:
            j += 1


def cells(same, lo, hi):
    """Open pieces use their closure. At a boundary votes can only increase."""
    events = {lo: [0, 0], hi: [0, 0]}
    for i, row in enumerate(same):
        for l, h in overlap(union(row), [(lo, hi)]):
            events.setdefault(l, [0, 0])[0] |= 1 << i
            events.setdefault(h, [0, 0])[1] |= 1 << i
    mask, last = 0, lo
    for u, (starts, ends) in sorted(events.items()):
        if last < u:
            yield last, u, mask
        mask |= starts
        yield u, u, mask
        mask &= ~ends
        last = u
    assert mask == 0


def score(same, other, free, lo, hi, limit):
    """Count free-side upper bound and solve for all votes at minimum step."""
    best, ceiling = None, 0
    full = (1 << len(same)) - 1
    cache = {}
    for l, h, mask in cells(same, lo, hi):
        ceiling = max(ceiling, (mask | free).bit_count())
        if mask | free != full:
            continue
        if mask not in cache:
            possible = [(lo-limit, hi+limit)]
            missing = full ^ mask
            while missing and possible:
                bit = missing & -missing
                row = other[bit.bit_length() - 1]
                possible = list(overlap(possible, union(row)))
                missing ^= bit
            cache[mask] = possible
        for a, b in cache[mask]:
            u = min(h, max(l, a))
            v = min(b, max(a, u))
            trial = abs(v-u), u, v
            if trial[0] <= limit and (best is None or trial < best):
                best = trial
    return ceiling, best


def examples():
    # Compare to an independent integer grid on small integral intervals.
    # Includes touching endpoints, ties, an empty side and a split row.
    choices = [[], [(1, 2)], [(2, 2), (2, 5)], [(-2, -1), (4, 6)]]
    for a, b, c, d in product(choices, repeat=4):
        free = bool(c) + 2*bool(d)
        bound, best = score([a, b], [c, d], free, 0, 4, 2)
        peak, ok = 0, []
        for u in range(5):
            def hit(row, z):
                return any(l <= z <= h for l, h in row)
            peak = max(peak, int(hit(a, u) or bool(c)) + int(hit(b, u) or bool(d)))
            for v in range(u-2, u+3):
                if (hit(a, u) or hit(c, v)) and (hit(b, u) or hit(d, v)):
                    ok.append((abs(v-u), u, v))
        assert bound == peak and best == min(ok, default=None)


def check(a, b, y0, x, h, r, side):
    """Direct nearest-neighbour test in fractions, without interval unions."""
    assert abs(x-y0-side(y0)) <= h
    def hit(y):
        z = y+side(y)
        i = bisect_left(a, z)
        return any(abs(t-z) <= h+r*abs(y-y0) for t in a[max(0, i-1):i+1])
    return sum(any(hit(y) for y in row) for row in b)


def scan(a, b, target, x, h, r):
    y0 = target[0]
    lo, hi = x-y0-h, x-y0+h
    n, u0, _, _ = restricted(a, b, y0, lo, hi, h, r)
    assert check(a, b, y0, x, h, r, lambda y: u0) == n
    times = sorted(set(chain(target, *b)))
    seq = {t: i for i, t in enumerate(times)}
    spans = [(seq[min(row)], seq[max(row)]) for row in b + [target] if row]
    # Convert the exact contacts to integers just once.
    contacts = []
    scale = lcm(lo.denominator, hi.denominator)
    for j, row in enumerate(b):
        for y in row:
            w = h + r*abs(y-y0)
            start = bisect_left(a, y+lo-500-w)
            stop = bisect_right(a, y+hi+500+w)
            for t in a[start:stop]:
                l, z = t-y-w, t-y+w
                scale = lcm(scale, l.denominator, z.denominator)
                contacts.append((j, seq[y], l, z))
    arcs = [(j, i, int(l*scale), int(z*scale)) for j, i, l, z in contacts]
    L, H = int(lo*scale), int(hi*scale)
    stats = {key: [] for key in ('any', 'whole')}
    for k in range(len(times)):  # k=0 verifies the no-cut solution
        earlier = seq[y0] < k
        same, other = [[] for _ in b], [[] for _ in b]
        free = sum(1 << j for j, row in enumerate(b)
                   if any((seq[y] < k) != earlier for y in row))
        for j, i, l, z in arcs:
            (same if (i < k) == earlier else other)[j].append((l, z))
        ceiling, best = score(same, other, free, L, H, 500*scale)
        if k == 0:
            assert ceiling == n and (best is not None) == (n == len(b))
            if best:
                assert best[0] == 0
            continue
        if best:
            step, u, v = (F(z, scale) for z in best)
            assert step == abs(v-u) <= 500
            signed = v-u if earlier else u-v
            assert check(a, b, y0, x, h, r,
                         lambda y: u if (seq[y] < k) == earlier else v) == len(b)
            best = (step, k, signed, u, v, times[k-1]-y0, times[k]-y0)
        stats['any'].append((ceiling, best))
        if all(not (l < k <= z) for l, z in spans):
            stats['whole'].append((ceiling, best))
    results = []
    for label, cuts in stats.items():
        ok = [w for c, w in cuts if w is not None]
        upper = max([n] + [c for c, w in cuts])
        results.append((label, n, upper, len(cuts), len(ok), min(ok, default=None)))
    return results


def island(a, b, target, ax):
    h = F(20000, 1495) + 1
    y0 = target[0]
    u = ax[0]-y0
    n, v, _, _ = restricted(a, b, y0, ax[1]-y0-h, ax[1]-y0+h, h, 0)
    def side(y):
        return u if y == y0 else v
    score0 = check(a, b, y0, ax[0], h, 0, side)
    times = sorted(set(chain(target, *b)))
    gaps = [(t+side(t))-(s+side(s)) for s, t in pairwise(times) if y0 in (s, t)]
    assert len(gaps) == 2
    print('isolated B0: baseline, votes, u, v, adjacent corrected gaps', n, score0, u, v, *gaps)


def main(root):
    if not __debug__:
        raise RuntimeError('Assertions required')
    examples()
    print('D ppm A cut noStep freeBound internal feasible',
          '(absStep cutIndex signedStep u v leftMinusB0 rightMinusB0) in ms')
    for name, rows, parents in versions(root):
        if name == 'original':
            continue
        ax = list(marks(rows[2164-2]))
        by = list(marks(rows[2452-2]))
        assert len(by) == 15
        for veto in (False, True):
            a, b = screen(rows, parents, veto)
            assert len(b) == 43
            print(name, 'veto', int(veto), len(a), sum(map(len, b)))
            for d, ppm in (SETTINGS[:1] if veto else SETTINGS):
                r = F(ppm, 10**6)
                h = F(d*1000, 1495) + (2+r)/2
                for i in range(2):
                    for label, n, c, k, m, w in scan(a, b, by, ax[i], h, r):
                        print(d, ppm, i, label, n, c, k, m, *(w or ['-']))
            island(a, b, by, ax)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
