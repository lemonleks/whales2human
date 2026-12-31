"""Exact synthetic audit of T01 #14. Python 3.10+, standard library."""
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import product
from math import comb
import csv
import sys


def day(m, fast, model):
    """Integer weights by (fast starts minus slow starts, total starts).

    Risks are in tenths. In the stress model a whole date repeats one pair.
    """
    if model == 'fair-extreme':
        return Counter({(m, m): 1, (-m, m): 1})
    if model not in ('independent', 'copies'):
        raise ValueError(model)
    unit = m if model == 'copies' else 1
    mass = Counter({(0, 0): 1})
    for _ in range(m // unit):
        nxt = Counter()
        for (gap, starts), weight in mass.items():
            for f, s in product((0, 1), repeat=2):
                wf = fast if f else 10 - fast
                ws = 1 if s else 9
                nxt[gap + unit * (f - s), starts + unit * (f + s)] += weight * wf * ws
        mass = nxt
    return mass


@lru_cache(None)
def sign_pass(wins, losses):
    k = wins + losses
    return 20 * sum(comb(k, j) for j in range(wins, k + 1)) <= 2**k


def audit(m, fast, model, grid):
    """Convolve independent dates. All probabilities use the full denominator."""
    weights = day(m, fast, model)
    by_gap, by_starts = Counter(), Counter()
    for (gap, starts), weight in weights.items():
        by_gap[gap] += weight
        by_starts[starts] += weight
    states = {(0, 0, 0): 1}
    few = {0: 1}
    for d in range(1, max(grid) + 1):
        more, low = Counter(), Counter()
        for (wins, losses, gap), mass in states.items():
            for g, w in by_gap.items():
                more[wins + (g > 0), losses + (g < 0), gap + g] += mass * w
        for n, mass in few.items():
            for h, w in by_starts.items():
                if n + h < 3:
                    low[n + h] += mass * w
        states, few = more, low
        if d not in grid:
            continue
        total = sum(weights.values())**d
        assert sum(states.values()) == total
        old = proposed = 0
        enough = d >= 3 and d * m >= 10
        inconclusive = sum(few.values()) if enough else total
        # A passing rule already requires >=3 positive days, hence >=3 starts.
        if enough:
            for (wins, losses, gap), count in states.items():
                if 10 * gap < d * m:
                    continue
                if wins == d:
                    old += count
                if sign_pass(wins, losses):
                    assert wins >= 5
                    proposed += count
        assert max(old, proposed) + inconclusive <= total
        yield d, tuple(Fraction(x, total) for x in
                       (old, proposed, inconclusive, total - inconclusive - old,
                        total - inconclusive - proposed))


def checks():
    # A separate one-day calculation using binomial count masses.
    for f in (1, 2, 3):
        p = sum(comb(4, i) * f**i * (10-f)**(4-i) * comb(4, j) * 9**(4-j)
                for i in range(5) for j in range(i))
        for d, (old, *_) in audit(4, f, 'independent', [5, 10]):
            assert old == Fraction(p, 10**8)**d
    # Exhaust all 4^5 sequences of repeated-pair days without the DP.
    totals = [0, 0, 0]
    for seq in product(((0, 0, 72), (1, 0, 18), (0, 1, 8), (1, 1, 2)), repeat=5):
        effect = [a-b for a, b, _ in seq]
        mass = 1
        for _, _, w in seq:
            mass *= w
        n = sum(effect.count(v) for v in (-1, 1))
        favorable = sum(sum(signs) >= sum(effect) for signs in product((-1, 1), repeat=n))
        if 4 * sum(a+b for a, b, _ in seq) < 3:
            totals[2] += mass
        elif Fraction(sum(effect), 5) >= Fraction(1, 10):
            totals[0] += mass * (min(effect) > 0)
            totals[1] += mass * (20 * favorable <= 2**n)
    assert tuple(Fraction(x, 100**5) for x in totals) == next(audit(4, 2, 'copies', [5]))[1][:3]
    assert next(audit(4, None, 'fair-extreme', [3]))[1][:3] == (Fraction(1, 8), 0, 0)
    assert next(audit(1, 2, 'independent', [9]))[1][2] == 1
    assert not sign_pass(4, 0) and sign_pass(5, 0)
    assert not sign_pass(6, 1) and sign_pass(7, 1)


def report():
    checks()
    out = csv.writer(sys.stdout, lineterminator='\n')
    out.writerow(['model', 'dates', 'pairs_per_date', 'slow_risk', 'fast_risk',
                  'original_pass', 'sign_pass', 'inconclusive', 'original_retire',
                  'sign_retire', 'min_flip_tail'])
    for model, m, grid in [('independent', 4, [3, 5, 9, 10, 20, 40]),
                           ('independent', 1, [10, 20]), ('copies', 4, [5, 10, 20]),
                           ('fair-extreme', 4, [3])]:
        for f in ([None] if model == 'fair-extreme' else [1, 2, 3]):
            for d, scores in audit(m, f, model, grid):
                rates = [0.5, 0.5] if f is None else [0.1, f/10]
                out.writerow([model, d, m, *rates,
                              *(format(float(x), '.12g') for x in scores), 2.0**(-d)])


if __name__ == '__main__':
    report()
