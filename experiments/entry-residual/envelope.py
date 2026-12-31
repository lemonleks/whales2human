"""Bound every common partial-transfer weight, with a separate interpolation check."""
from collections import Counter
from contextlib import redirect_stdout
from fractions import Fraction as F
from io import StringIO
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import verify
import score_entry as other

mean = verify.mean


def rational(ref, tags, drop):
    rows = verify.independent(ref, tags, drop)
    mass = Counter(r[0] for r in rows.values())
    counts = [0]*4
    cases = []
    for v in ref.mark:
        key = tags[v[0]], int(v[1])
        if key not in rows:
            continue
        d, _, y, prior, _, p, _, moved, plus, copied, _, _ = rows[key]
        b = r = F(0)
        if prior:
            b = ref.learn(drop | {d})[0]
            prev = ref.earlier(v, drop, False)
            old = mean(mean(ref.base(t, drop) for t in seq) for seq in prev)
            r = copied-old
            counts[0] += 1
            counts[1] += p == old
            counts[2] += moved == copied
            counts[3] += moved != plus
        cases.append((F(1, len(mass)*mass[d]), y, p, b, r))
    return cases, counts


def exact(cases):
    # For L(x + w*r), slope is r in the middle and zero outside.
    cuts = {F(0), F(1)}
    for _, _, p, b, r in cases:
        for x in (p, p+b):
            if r:
                cuts.update(t for t in (-x/r, (1-x)/r) if 0 < t < 1)
    cuts = sorted(cuts)
    points = [[], [], []]
    ends = {}
    for lo, hi in zip(cuts, cuts[1:]):
        coefs = []
        for mark in range(2):
            a = h = c = F(0)
            for weight, y, p, b, r in cases:
                x = p + b*mark
                z = x + (lo+hi)*r/2
                if z <= 0:
                    x, r = 0, 0
                elif z >= 1:
                    x, r = 1, 0
                a += weight*r*r
                h += 2*weight*r*(x-y)
                c += weight*(x-y)**2
            coefs.append((a, h, c))
        coefs.append(tuple(x-y for x, y in zip(*coefs)))
        for j, (a, h, c) in enumerate(coefs):
            options = [lo, hi]
            if a > 0 and lo < -h/(2*a) < hi:
                options.append(-h/(2*a))
            for w in options:
                loss = c + w*(h+a*w)
                points[j].append((loss, w))
                if w in (0, 1):
                    ends[j, int(w)] = loss
    return [min(g) for g in points], ends


def floating(model, drop):
    samples = []
    for i in model.targets:
        d = model.group[i]
        if d in drop:
            continue
        p = model.baseline(i, drop)
        b, n = model.fold(d, drop)
        if p is None or n < 1:
            continue
        prev = model.previous(i, drop)
        r = 0.
        if prev:
            r = other.avg(other.avg(model.r.y[u]-model.baseline(u, drop)
                                    for u in group) for group in prev)
        samples.append((d, p, r, b if prev else 0., model.r.y[i]))
    return samples


def interpolate(samples):
    grid = {0., 1.}
    for _, p, r, b, _ in samples:
        if r:
            for t in (0, 1, -b, 1-b):
                grid.add(other.clip((t-p)/r))
    grid = sorted(grid)

    def evaluate(w):
        result = []
        for which in (0, 1):
            by = {}
            for d, p, r, b, y in samples:
                err = y-other.clip(p+w*r+which*b)
                by.setdefault(d, []).append(err*err)
            result.append(other.avg(map(other.avg, by.values())))
        return result + [result[0]-result[1]]

    best = [float('inf')]*3
    for left, right in zip(grid, grid[1:]):
        mid = (left+right)/2
        for j, (x, y, z) in enumerate(zip(evaluate(left), evaluate(mid), evaluate(right))):
            # In local coordinates -1, 0, 1 the quadratic is y + h*t + a*t*t.
            a, h = (x+z)/2-y, (z-x)/2
            best[j] = min(best[j], x, z, y)
            if a > 0 and abs(h) < 2*a:
                best[j] = min(best[j], evaluate(mid-(right-left)*h/(4*a))[j])
    return best


def tests():
    # A and B have interior minima at .5 and .25. B clips at .75.
    cases = [(F(1, 2), y, F(0), F(1, 4), F(1)) for y in (0, 1)]
    minima, end = exact(cases)
    assert minima[:2] == [(F(1, 4), F(1, 2)), (F(1, 4), F(1, 4))]
    assert end[1, 1] == F(1, 2)
    assert interpolate([(0, 0., 1., .25, y) for y in (0, 1)]) == [float(v) for v, _ in minima]
    assert exact([(F(1), 0, F(1, 3), 0, 0)])[0][0] == (F(1, 9), 0)


def main(path):
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    tests()
    ref = verify.check.Recount(list(verify.check.old.load(path)), True)
    with redirect_stdout(StringIO()):
        m, c = other.parent.read(path)
        tags = sorted(set(m['Deploy'])-{'sw19_255d'})
        model = other.parent.Forecast(other.parent.roster(m, c, True),
                                      other.parent.blocks(m), True)
    print('omit paired equal_p equal_copy changed wA wB wD minA-B0 minB-B0 minD')
    for day in [None]+model.keys:
        drop = frozenset([day]) if day else frozenset()
        cases, counts = rational(ref, tags, drop)
        mins, ends = exact(cases)
        numeric = interpolate(floating(model, drop))
        assert all(abs(float(a)-v)<1e-12 for (a, _), v in zip(mins, numeric))
        rows = other.calculate(model, drop)
        for j, k, column in ((0, 0, 5), (1, 0, 6), (0, 1, 7), (1, 1, 8)):
            by = {}
            for row in rows.values():
                by.setdefault(row[0], []).append((row[column]-row[2])**2)
            assert abs(float(ends[j, k])-other.avg(map(other.avg, by.values()))) < 1e-12
        gaps = [mins[0][0]-ends[1, 0], mins[1][0]-ends[1, 0], mins[2][0]]
        print(day or 'none', *counts, *(f'{float(w):.8f}' for _, w in mins),
              *(f'{float(x):+.12f}' for x in gaps))
    print('All exact minima matched independent interpolation and all endpoints matched the first scores.')


if __name__ == '__main__':
    main(sys.argv[1])
