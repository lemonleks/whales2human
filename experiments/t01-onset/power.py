"""Rejection probabilities for independent fast/slow pairs in plan.md.

All probabilities are exact until printed. Only the Neyman-Pearson (NP)
test randomizes, and it controls size for the specified 15/15 null only.
"""

import argparse
from fractions import Fraction
from functools import lru_cache
from math import comb


def optimal(n):
    """Most powerful 5% test of 15/15 vs 20/10 given two start counts."""
    counts = range(n + 1)

    def masses(p):
        # Binomial(n, p/20), with common denominator 20**n.
        return [comb(n, i) * p**i * (20 - p) ** (n - i) for i in counts]

    null, fast, slow = map(masses, (3, 4, 2))
    total = 400**n
    # Likelihood ratio proportional to (17/12)**f * (17/27)**s.
    # Clear denominators before ranking to avoid rounding at the boundary.
    a = [17**i * 12 ** (n - i) for i in counts]
    b = [17**i * 27 ** (n - i) for i in counts]
    ranked = sorted(((a[f] * b[s], f, s) for f in counts for s in counts), reverse=True)
    remaining = total // 20
    hits = 0
    for _, f, s in ranked:
        cost = null[f] * null[s]
        gain = fast[f] * slow[s]
        if cost >= remaining:
            fraction = Fraction(remaining, cost)
            return (hits + fraction * gain) / total
        remaining -= cost
        hits += gain


def paired(n, fast, slow):
    """One-sided exact McNemar test, with start rates in twentieths."""
    # The three pair outcomes have denominator 400.
    win = fast * (20 - slow)
    loss = slow * (20 - fast)
    tie = 400 - win - loss
    hits = 0
    for d in range(1, n + 1):  # d discordances, k of them fast-only
        tail = 0
        for k in range(d, -1, -1):
            ways = comb(d, k)
            tail += ways
            if 20 * tail > 2**d:  # conditional fair-sign tail exceeds 5%
                break
            hits += comb(n, d) * tie ** (n - d) * ways * win**k * loss ** (d - k)
    return Fraction(hits, 400**n)


@lru_cache(None)
def row(n):
    bound = optimal(n)
    rates = [paired(n, f, s) for f, s in ((3, 3), (3, 2), (4, 2))]
    assert rates[0] <= Fraction(1, 20) and rates[2] <= bound
    return bound, *rates


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ceiling", type=int, metavar="CEILING")
    parser.add_argument("observed", type=int, metavar="OBSERVED")
    parser.add_argument("deleted", type=int, metavar="DELETED", nargs="?")
    args = parser.parse_args()
    sizes = {k: v for k, v in vars(args).items() if v is not None}
    if min(sizes.values()) < 0:
        parser.error("pair counts must be nonnegative")
    # The optimum cannot fall as n grows: a test can ignore the extra pair.
    assert row(153)[0] < Fraction(4, 5) <= row(154)[0]
    print("sample pairs NP20/10 paired15/15 paired15/10 paired20/10")
    for label, n in [("plan", 40), ("plan", 153), ("plan", 154), *sizes.items()]:
        if n == 0:
            print(label, 0, "undefined")
        else:
            print(label, n, *(f"{float(x):.10f}" for x in row(n)))


if __name__ == "__main__":
    main()
