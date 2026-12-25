"""Small independent checks of the index restriction and T-264 counterexample."""
from fractions import Fraction as F
from itertools import combinations_with_replacement, permutations, product
from math import comb
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit import inspect, legal


def indices():
    # Compare against the literal intersection, including constant and aperiodic words.
    for n in range(1, 7):
        ix = tuple(range(n))
        cyclic = {ix[-s:] + ix[:-s] for s in range(n)}
        for word in product(range(2), repeat=n):
            frozen = {p for p in permutations(ix) if tuple(word[i] for i in p) == word}
            assert cyclic & frozen == {ix[-s:] + ix[:-s] for s in legal(word)}
    # A recipient comparison can collapse raw cue differences. Only one
    # position can ever match. Two of four shifts give the observed cue.
    v = [dict(tag="day", rec="rec", role=1, row=j, k=0, f=f, own=4 if j else 1)
         for j, f in enumerate([1, 2, 1, 3])]

    def join(rows, order):
        return np.array([rows[j]["f"] == c["own"] for c, j in zip(rows, order)])

    def check(views, expected):
        s, r, mobile, mass, _ = inspect(v, iter(views), join)
        assert not s.any() and not r.any() and mobile.tolist() == [True, False, False, False]
        assert mass == expected
    check([v], F(1, 2))
    check([v, [dict(c, f=3) if j == 2 else c for j, c in enumerate(v)]], F(1, 4))
    for bad in ([], [v[::-1]]):
        try:
            inspect(v, bad, join)
        except ValueError:
            pass
        else:
            raise AssertionError("must reject a missing or changed fold roster")


def small():
    # At m=4 and delta=1/1024 scale centered CVs by 8192.
    # A score with mixed context signs is separated by the bound in README.
    q = 1024**2 + 1
    tol = F(1, 10**12)
    margin = (F(3, 4) - F(1, 49**2))/7 - F(36, 1024)
    assert margin*q/8192**2 > tol
    # For context-aligned draws, sum exact held-date gains. Each reversed
    # cell has two mismatches, costing four in the date cross product.
    buckets = [[] for _ in range(29)]
    for counts in combinations_with_replacement(range(5), 7):
        t = [8*q - 4*j for j in counts]
        b = [F(sum(t)-v, 49*q) for v in t]
        gain = sum(x*(2*v - 8*q*x) for v, x in zip(t, b))/(7*8*8192**2)
        buckets[sum(counts)].append(gain)
    assert max(max(g)-min(g) for g in buckets) < tol
    assert min(min(g)-max(h) for g, h in zip(buckets, buckets[1:])) > tol

    def cdf(n, b):
        return F(sum(comb(n, i) for i in range(b+1)), 2**n)

    rate_i = rate_c = F(0)
    for live in range(15):
        for b in range(live+1):
            prob = F(comb(14, live)*comb(live, b), 2**(14+live))
            rate_i += prob * (cdf(live, b) <= F(1, 420))
            rate_c += prob * (cdf(28, 14-live+2*b) <= F(1, 420))
    print("m=4 exact null, add I and add C", rate_i, rate_c)
    assert rate_i == F(83763, 268435456) and rate_c == F(249589, 134217728)


if __name__ == "__main__":
    indices()
    small()
    print("OK")
