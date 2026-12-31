"""Keep the same allocation across date folds. Exact lower bounds on T-4910."""
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, product
from math import comb, prod
from pathlib import Path
from statistics import mean
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import joint_dates
from targets import inputs, repair, NANO
from exchange import assign, score

M = 10**6
SCALE = 10**19  # 10 equal dates, slopes in millionths, logs in trillionths


def subsets(group, k):
    return combinations(group, k)


def numerator(r, n, x, y, b):
    dy = (n*r.y-y)*M
    return abs(dy)-abs(dy-b*(n*r.x-x))


def exhaustive(groups, sizes, slopes, counts):
    """One repeated label. A chosen subset supplies both test and training rows."""
    def value(chosen):
        z = Q()
        for i, held in enumerate(chosen):
            train = [r for j, g in enumerate(chosen) if i != j for r in g]
            n = len(train)
            if n >= 2:
                x, y = sum(r.x for r in train), sum(r.y for r in train)
                z += Q(sum(numerator(r, n, x, y, slopes[i]) for r in held), SCALE*n*counts[i])
        return z
    return min(value(c) for c in product(*(subsets(g, k) for g, k in zip(groups, sizes))))


def two_dates(free, k, fixed, slopes, counts):
    """Support the baseline absolute error, try all pieces of the negative residual."""
    n = len(fixed)
    assert n >= 1
    x, y = sum(r.x for r in fixed), sum(r.y for r in fixed)
    own = [numerator(r, n, x, y, slopes[0]) if n >= 2 else 0 for r in free]
    a, b = n*counts[0], k*counts[1]
    if k < 2:
        return Q(sum(sorted(own)[:k]), SCALE*a)

    def residual(r):
        return M*r.y-slopes[1]*r.x

    raw = sorted(k*M*r.y for r in fixed)
    corrected = sorted(k*residual(r) for r in fixed)
    grid = 2**15

    def support(piece):
        offset = (2*sum(corrected[:piece])-sum(corrected))*a
        base = [u*b+(n-2*piece)*residual(r)*a for u, r in zip(own, free)]
        rates = [2*M*r.y*a for r in free]
        lo, hi = 0, n*grid
        best = None
        while lo <= hi:
            t = (lo+hi)//2
            j, fraction = divmod(t, grid)
            intercept = grid*(sum(raw)-2*sum(raw[:j]))-(2*fraction*raw[j] if fraction else 0)
            lines = [(grid*v+(t-grid*n//2)*s, s) for v, s in zip(base, rates)]
            chosen = sorted(lines)[:k]
            value = grid*offset+a*intercept+sum(v for v, _ in chosen)
            best = value if best is None else max(best, value)
            if j < n and sum(s for _, s in chosen) > 2*a*raw[j]:
                lo = t+1
            else:
                hi = t-1
        return best

    return Q(min(support(i) for i in range(n+1)), SCALE*a*b*grid)


def one_fold(train, test, k, slope, count):
    options = repair.hull_gain.costs(train, test, sum(v for _, v in train), slope)
    return Q(min(sum(sorted(line)[:k]) for line in options), count*10*NANO)


def condition(groups, sizes, endpoints, counts):
    """Pin the same small subset in three folds, relax the other selections."""
    a, b, c = groups
    na, nb, nc = sizes
    assert na < len(a) and nb < len(b) and nc == len(c)
    bits = list(product((0, 1), repeat=3))
    best = {}
    for pick in subsets(b, nb):
        choices = [a, pick, c]
        per_date = []
        for i, test in enumerate(choices):
            train = [(g, sizes[j]) for j, g in enumerate(choices) if i != j]
            per_date.append([one_fold(train, test, sizes[i], s, counts[i]) for s in endpoints[i]])
        for which in bits:
            v = sum(z[p] for z, p in zip(per_date, which))
            best[which] = min(v, best.get(which, v))
    return best


def component(rows, totals, ends):
    """Each active group has just one name on multiple dates. Verify this."""
    days = sorted({r.day for r in rows})
    groups = [[r for r in rows if r.day == d] for d in days]
    labels = Counter(s for g in groups for s in {r.name for r in g})
    repeated = [s for s, n in labels.items() if n > 1]
    if not repeated:
        return
    name, = repeated
    sizes = [sum(r.name == name for r in g) for g in groups]
    use = [i for i, k in enumerate(sizes) if sum(sizes)-k >= 2]
    if not use:
        return
    assert min(sizes) > 0 and all(d in ends for d in days)
    counts = [totals[d] for d in days]
    endpoints = [ends[d] for d in days]
    table = {}
    for i in use:
        train = [(g, sizes[j]) for j, g in enumerate(groups) if i != j]
        table[i] = [one_fold(train, groups[i], sizes[i], s, counts[i]) for s in endpoints[i]]

    free = [i for i, g in enumerate(groups) if len(g) != sizes[i]]
    cases = prod(comb(len(g), k) for g, k in zip(groups, sizes))
    priced = {}
    conditioned = {}
    method = "fixed"
    if cases > 50000 and len(days) == 3:
        if list(map(len, groups)) == [51, 16, 2]:
            conditioned = condition(groups, sizes, endpoints, counts)
            method = "condition"
        else:
            priced = joint_dates.bounds(rows, totals, ends)
            method = "prices"
    options = {}
    for bits in product((0, 1), repeat=len(days)):
        slopes = [e[b] for e, b in zip(endpoints, bits)]
        old = sum(table[i][bits[i]] for i in use)
        value = old
        if len(days) == 2 and len(free) == 1:
            i, = free
            j = 1-i
            value = max(old, two_dates(groups[i], sizes[i], groups[j],
                                       [slopes[i], slopes[j]], [counts[i], counts[j]]))
            method = "support"
        if free and cases <= 50000:
            actual = exhaustive(groups, sizes, slopes, counts)
            assert actual >= value
            value, method = actual, "enumerate"
        value = max(value, conditioned.get(bits, old))
        options[bits] = old, value, max(value, priced.get(bits, old))
    print(rows[0].kind, len(rows), method, *(min(z)*NANO//1 for z in zip(*options.values())))
    return days, options


def verify(rows):
    counts, daily, _ = repair.fits(rows)
    listed = mean(daily.values())
    intervals = repair.components.slopes(rows)
    ends = {d: repair.bounds.outward(v) for d, v in intervals.items() if d in counts}
    assert len(ends) == 10 and len(rows) == 1318
    print("type rows method separate / linked / with prices (component minima in billionths down)")
    blocks = [b for g in repair.components.parts(rows) if (b := component(g, counts, ends))]
    corners = []
    for bits in product((0, 1), repeat=len(ends)):
        take = dict(zip(sorted(ends), bits))
        values = [z[tuple(take[d] for d in days)] for days, z in blocks]
        corners.append(tuple(map(sum, zip(*values))))
    old, linked, final = map(min, zip(*corners))
    assert old == repair.hull_gain.lower(rows, {d: intervals[d] for d in ends})[-1]
    witness = assign(rows, (HERE/"cycles.txt").read_text(encoding="ascii"))
    upper = score(rows, witness)[0]
    assert old <= linked <= final <= upper <= listed
    outcome = "certified" if 20*final >= listed else "refuted" if 20*upper < listed else "open"
    print("global corners", len(corners))
    print("lower bounds down", *(x*NANO//1 for x in (old, linked, final)))
    print("feasible upper up", -((-upper*NANO)//1))
    print("fraction of listed gain", f"{float(final/listed):.9f}", f"{float(upper/listed):.9f}")
    print("5 percent target", outcome)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    data, links = inputs(sys.argv[1:])
    panels = [repair.panel(s, links) for s in data]
    assert panels[0] == panels[1]
    verify(panels[0])
