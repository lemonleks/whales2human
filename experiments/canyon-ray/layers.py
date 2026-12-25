"""Check a sufficient bound for fixed receivers in a horizontally layered sea."""

from fractions import Fraction as Q
from itertools import product
from math import sqrt

g = Q(1797, 9766)
lags = {25: 40, 75: 119, 100: 155}


def check(length, ms, low, high):
    z = Q(9 * length, 10)
    e = Q(ms, 1000)
    a = (g - 2 * e) / (2 * (300 - z))
    late = Q(lags[length], 9766) + 2 * e
    assert 0 < a < Q(1, low)
    square = a * a if high is None else a * a - Q(1, low**2) + Q(1, high**2)
    if square <= 0:
        return "no bound"
    margin = low * (float(z) * sqrt(square) - float(late))
    flags = []
    for offset in (0, Q(length, 10), 10):
        excluded = z * z * square > (late + Q(offset, low)) ** 2
        assert excluded == (margin > offset)
        flags.append(str(int(excluded)))
    return f"{margin:.6f} " + " ".join(flags)


if __name__ == "__main__":
    print(
        "minimum and maximum speed (mono = nonincreasing), baseline, error ms, critical offset m, excluded at 0, 10 percent and 10 m"
    )
    for (low, high), length, ms in product(
        ((1400, None), (1400, 1600), (1450, 1550), (1500, 1550)), lags, (1, 2, 5, 10)
    ):
        print(low, high or "mono", length, ms, check(length, ms, low, high))
