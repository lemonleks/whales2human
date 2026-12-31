"""T-4910. Independent lower certificates for two freely assigned dates.

Inputs are one type component, counts per evaluation date and slope
endpoints in millionths. Output includes the factor 1/10 for equal dates.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/"caller-permutations"))
import hull_gain

UNIT = 10**12
M = 10**6
# Candidate multipliers for x and y in log units, integers divided by UNIT.
# Rows follow product((0,1), repeat=3), columns are chronological dates.
PRICES = (
    ((51081713, -124346765), (-144858473, 137151002), (-103438303, 30426131)),
    ((50964307, -124265396), (-120068194, 147463377), (-117577803, 42444902)),
    ((51420160, -127377989), (-275391972, 279771355), (-86499631, -4497949)),
    ((51059439, -129518133), (-275391972, 279771355), (-106505910, 25922468)),
    ((75130335, -159626962), (-55721279, 177970112), (-101472316, 57185131)),
    ((84225144, -164506620), (-84094514, 165082262), (-119493441, 64747086)),
    ((91228319, -168264049), (-185523279, 328529786), (-97381791, 42024939)),
    ((92318942, -168849203), (-176858844, 332568191), (-116876534, 48783507)),
)


def layout(rows):
    assert len({r.kind for r in rows}) == 1
    days = sorted({r.day for r in rows})
    blocks = [[r for r in rows if r.day == d] for d in days]
    used = Counter(name for g in blocks for name in {r.name for r in g})
    name, = [t for t, n in used.items() if n > 1]
    sizes = [sum(r.name == name for r in g) for g in blocks]
    assert all(k and sum(sizes)-k >= 2 for k in sizes)
    return days, blocks, sizes


def level(test, held, train, n, beta, count, own, other):
    """Price the training total here and subtract other dates' prices per target."""
    a, b = own
    costs = [other[0]*r.x+other[1]*r.y for r in test]
    best = None
    for x, y in hull_gain.vertices(train, test, n):
        # Training totals are in grid units. Vertical cuts keep y integral.
        p, q = x.numerator, x.denominator
        assert y.denominator == 1
        den = q*M*n*10*count
        terms = []
        for r, price in zip(test, costs):
            vertical = M*q*(n*r.y-y)
            horizontal = beta*(q*n*r.x-p)
            gain = abs(vertical)-abs(vertical-horizontal)
            terms.append(UNIT*gain-den*price)
        value = (a*p+b*y*q)*(den//q)+sum(sorted(terms)[:held])
        candidate = F(value, den*UNIT**2)
        best = candidate if best is None else min(best, candidate)
    assert best is not None
    return best


def certificate(rows, counts, slopes, prices):
    days, blocks, sizes = layout(rows)
    all_x, all_y = (sum(v) for v in zip(*prices))
    result = F()
    for j, d in enumerate(days):
        train = [(g, k) for i, (g, k) in enumerate(zip(blocks, sizes)) if j != i]
        a, b = prices[j]
        result += level(blocks[j], sizes[j], train, sum(sizes)-sizes[j],
                        slopes[d], counts[d], (a, b), (all_x-a, all_y-b))
    return result


def bounds(rows, counts, endpoints):
    days, blocks, sizes = layout(rows)
    assert list(map(len, blocks)) == [64, 150, 120] and sizes == [52, 150, 13]
    assert len([v for v in counts.values() if v]) == 10
    return {bits: certificate(rows, counts,
                              {d: endpoints[d][b] for d, b in zip(days, bits)}, prices)
            for bits, prices in zip(product((0, 1), repeat=3), PRICES, strict=True)}


def check():
    """Exhaustive small problems with ties, fixed groups and arbitrary prices."""
    from itertools import combinations
    from random import Random
    from types import SimpleNamespace as Row

    rng = Random(4910)
    problems = assignments = 0
    for sizes in ((1, 1, 1), (2, 2, 1), (3, 1, 2), (3, 3, 3)):
        for repeat in range(24):
            rows = [Row(day=d, kind="test", name=-1 if i < h else d,
                        x=rng.randrange(-4, 5)*10**11, y=rng.randrange(-4, 5)*10**11)
                    for d, h in enumerate(sizes) for i in range(3)]
            days, groups, k = layout(rows)
            totals = {d: rng.randrange(4, 12) for d in days}
            slopes = {d: rng.randrange(-M, M) for d in days}
            prices = [(rng.randrange(-10**10, 10**10), rng.randrange(-10**10, 10**10))
                      for _ in days]
            lower = certificate(rows, totals, slopes, prices)
            for selected in product(*(combinations(g, v) for g, v in zip(groups, k))):
                value = F()
                for d, test in enumerate(selected):
                    train = [r for u, g in enumerate(selected) if u != d for r in g]
                    x, y = (F(sum(getattr(r, a) for r in train), len(train)) for a in ("x", "y"))
                    for r in test:
                        e = r.y-y
                        value += (abs(e)-abs(e-F(slopes[d], M)*(r.x-x)))/(UNIT*10*totals[d])
                assert lower <= value
                if sizes == (3, 3, 3):
                    assert lower == value
                assignments += 1
            problems += 1
    print("problems, allocations", problems, assignments)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    check()
