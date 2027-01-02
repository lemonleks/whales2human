"""One-degree decision without floating-point trigonometry."""

from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from fractions import Fraction as F
from math import factorial, isqrt

from angles import P, Arc


def atan_interval(n):
    # atan(1/n) by two consecutive alternating partial sums.
    a = sum(F((-1)**k, (2*k+1)*n**(2*k+1)) for k in range(24))
    return a, a + F(1, 49*n**49)


def cutoff():
    # Machin's identity, then enclose cos(pi/180) by alternating sums.
    a, b = atan_interval(5)
    c, d = atan_interval(239)
    x, y = (16*a - 4*d)/180, (16*b - 4*c)/180
    assert 0 < x <= y < 1

    def series(v, terms):
        return sum((-1)**j * v**(2*j) / factorial(2*j) for j in range(terms))

    lo, hi = series(y, 10), series(x, 11)
    assert 0 < hi-lo < F(1, P)
    return int(lo*P**2), int(hi*P**2) + 1


LOW, HIGH = cutoff()


def cosine(x, y):
    """Integer enclosure of P² cos(acos(x/P) - acos(y/P))."""
    v = (P*P - x*x) * (P*P - y*y)
    f = isqrt(v)
    return x*y + f, x*y + f + int(f*f != v)


def decision(arc):
    # The outer span has the smallest cosine, the inner span the largest.
    a, b = arc.low
    c, d = arc.high
    if cosine(a, d)[0] >= HIGH:
        return True
    if b <= c and cosine(b, c)[1] < LOW:
        return False
    return None


if __name__ == "__main__":
    assert decision(Arc((0, 0), (0, 0))) is True
    assert decision(Arc((0, 0), (P, P))) is False
    assert decision(Arc((-P, -P), (P, P))) is False
    assert decision(Arc((LOW//P, HIGH//P+1), (P, P))) is None
    print("zero, right angle, straight angle and cutoff checks passed")
