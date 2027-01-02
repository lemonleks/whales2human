"""Average the binary errors over every size-m reference subset analytically."""

from functools import lru_cache
from itertools import combinations, product
from math import comb, fsum
import numpy as np


@lru_cache(maxsize=512)
def weights(n, m):
    if not 1 <= m <= n:
        raise ValueError("Invalid subset size")
    # Probability of the next rank winning, conditional on skipping all earlier rows.
    remaining = 1.0
    p = []
    for left in range(n, m-1, -1):
        p.append(remaining * (m / left))
        remaining *= (left - m) / left
        if remaining < 1e-17:
            break
    assert abs(fsum(p) - 1) < 1e-14
    return np.array(p)


def expected(errors, size):
    p = weights(len(errors), size)
    return float(p @ errors[:len(p)])


def checks():
    # The single-element case, censuses, and every binary vector to length seven.
    tested = 0
    for n in range(1, 8):
        for m in range(1, n+1):
            ranks = [min(s) for s in combinations(range(n), m)]
            for bits in product((False, True), repeat=n):
                exact = sum(bits[i] for i in ranks) / comb(n, m)
                assert abs(expected(bits, m) - exact) < 1e-14
                tested += 1
    print("exhaustive subset expectations checked", tested)


if __name__ == "__main__":
    checks()
