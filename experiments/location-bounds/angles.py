"""Invert pairwise delays at a common range, with outward integer bounds."""

from dataclasses import dataclass
from fractions import Fraction as F
from itertools import combinations
from math import acos, degrees, isqrt

from inventory import X, observations

P = 10**24
FOUR = (0, 1, 2, 3)
THREE = (0, 1, 3)
ENDS = (0, 3)


def root(num, den):
    """Enclose P sqrt(num/den) by adjacent integers, or one exact value."""
    value = num * P**2
    low = isqrt(value // den)
    return low, low + int(low*low*den != value)


def inverse(x, y, delay, squared):
    """Bounds for cos(alpha) when D(y)-D(x)=delay. None is infinite range."""
    gap = y - x
    assert gap > 0 and abs(delay) <= gap
    num, den = (1, 0) if squared is None else (squared.numerator, squared.denominator)
    u = gap**2 - delay**2
    # k sqrt(1 - xy (1-k²)/R²) - (x+y)(1-k²)/(2R), k=delay/gap.
    a, b = root(delay**2 * (gap*gap*num - x*y*u*den), gap**4*num)
    if delay < 0:
        a, b = -b, -a
    c, d = root(((x+y)*u)**2 * den, 4*gap**4*num)
    return a-d, b-c


def limits(mark, w, squared, use=FOUR, widths=None):
    """Bound each end of the cosine interval. Caller checks range feasibility."""
    m = observations(mark)
    widths = widths or (w,)*4
    low, high = (-P, -P), (P, P)
    for i, j in combinations(use, 2):
        x, y = X[i], X[j]
        center = m[j] - m[i]
        margin = widths[i] + widths[j]
        if isinstance(center, F):
            assert center.denominator == 1
            center = center.numerator
        a, b = max(x-y, center-margin), min(y-x, center+margin)
        assert a <= b
        lower = inverse(x, y, a, squared)
        upper = inverse(x, y, b, squared)
        low = tuple(map(max, low, lower))
        high = tuple(map(min, high, upper))
    assert low[0] <= high[1]
    return low, high


@dataclass(frozen=True)
class Arc:
    low: tuple[int, int]
    high: tuple[int, int]

    def __post_init__(self):
        assert -P <= self.low[0] <= self.high[1] <= P
        assert all(0 <= b-a <= 2 for a, b in (self.low, self.high))

    def degrees(self):
        return degrees(acos(self.high[1] / P)), degrees(acos(self.low[0] / P))

    def width(self):
        a, b = self.degrees()
        return b-a

    def side(self):
        # A boundary or a sign below the interval resolution abstains.
        return 1 if self.low[0] > 0 else -1 if self.high[1] < 0 else 0

    def contains(self, c):
        return F(self.low[0], P) <= c <= F(self.high[1], P)


def fixed(mark, w, squared, use=FOUR):
    return Arc(*limits(mark, w, squared, use))


def envelope(mark, w, span, use=FOUR):
    a = limits(mark, w, span.near, use)[0]
    b = limits(mark, w, span.far, use)[1]
    return Arc(a, b)
