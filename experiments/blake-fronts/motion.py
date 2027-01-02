"""Independent rational calculation for a single source emitting two separate pulses."""

import math
import sys
from fractions import Fraction as Q
from functools import lru_cache
from pathlib import Path

V = Path(__file__).resolve().parent
sys.path.insert(0, str(V))
from certificate import co, cross, pair, si, tol

si = lru_cache(None)(si)
co = lru_cache(None)(co)


def down(x, n=10**9):
    return Q(math.isqrt(x.numerator * n * n // x.denominator), n)


def up(x, n=10**9):
    return down(x, n) + Q(1, n)


def slope(data, epsilon, tilt):
    x, y, z = cross(*data)
    area = (abs(z) * co(tilt) - up(x * x + y * y) * si(tilt, True)) / (1 + tol) ** 2
    sine = area - 4 * si(Q(epsilon, 2), True)
    if sine <= 0:
        return None
    h = max(abs(t[2]) for t in data) / (1 - tol)
    c = down(1 - h * h) * co(epsilon + tilt) - h * si(epsilon + tilt, True)
    assert c > 0
    a = Q(1000, 1600)
    b = Q(1000 * 1600, 1400**2) / c
    u = up(1 - sine * sine)
    # The displacement using a hypothetical angle arccos(u) can only shrink.
    # Bound |b r - a s| on r,s >= 0 in that smaller metric.
    K = b if u * b <= a else up((a * a + b * b - 2 * a * b * u) / (1 - u * u))
    # Round upwards to the next thousandth of a millisecond per metre.
    K = Q(math.ceil(K * 1000), 1000)
    assert K >= b
    if u * b > a:
        assert (K * K - b * b) * (K * K - a * a) >= (K * K * u - a * b) ** 2
    return K


def prove(r, e=6, t=3, ms=4, rho=Q(1, 100)):
    A = slope(pair(r, "local"), e, t)
    B = slope(pair(r, "far"), e, t)
    s = Q(abs(int(r["t1"]) - int(r["t2"])), 16)
    g = Q(abs(int(r["p1"]) - int(r["p2"])), 16)
    S = (s + 2 * ms) / (1 - rho)
    L = g / (1 + rho) - 2 * ms / (1 - rho)
    if not A or not B or L <= S:
        return S, L, A, B, Q(0), Q(0)
    return S, L, A, B, (L - S) / (A + B), 1000 * (L - S) / (A * L + B * S)
