"""Check bearing and elevation limits using only Python integers and Fractions."""

import math
from fractions import Fraction as Q

if not __debug__:
    raise SystemExit("Run without -O")
LOW = Q("3.1415926535")
HIGH = Q("3.1415926536")


def trig(a, cosine, upper):
    # Evaluate an alternating Taylor bound on [0, pi/2), using monotonicity.
    a = Q(a)
    assert 0 <= a <= 70
    x = a * (HIGH if upper != cosine else LOW) / 180
    count = 9 if upper else 10
    return sum(
        (-1) ** i * x**j / math.factorial(j)
        for i in range(count)
        for j in [2 * i + int(not cosine)]
    )


def si(a, u=False):
    return trig(a, False, u)


def co(a, u=False):
    return trig(a, True, u)


def dot(a, b):
    return sum(u * v for u, v in zip(a, b))


def cross(a, b):
    return [a[j] * b[k] - a[k] * b[j] for j, k in ((1, 2), (2, 0), (0, 1))]


tol = Q("0.000000002")


def disjoint(a, b, epsilon=6, up=3):
    x, y, z = cross(a, b)
    # If the two true rays occupy one vertical plane, then both nominal
    # rays have normal components at most sin(epsilon) of their lengths.
    left = abs(z) * co(up) - 2 * si(epsilon, True) * (1 + tol) ** 2
    return left > 0 and left**2 > (x * x + y * y) * si(up, True) ** 2


def elevations(a, b, start, end, lo, hi, sep):
    for v, m, M in [(a, start, end), (b, lo, hi)]:
        assert si(m, True) * (1 + tol) < v[-1] < si(M) * (1 - tol)
    assert dot(a, b) < co(sep) * (1 - tol) ** 2


def exception(r):
    h, l = pair(r, "local")[::-1]
    assert r["station"] == "A" and r["line"] == "295"
    elevations(h, l, "36.30", "36.31", "7.51", "7.52", "29.93")
    # 6 degrees per ray and 3 of common tilt. High E in [27.30,45.31],
    # lower l in [-1.49,16.52]. One bearing would force E-l >=17.93.
    # Therefore |l| <= E-17.93 and cos(l)/cos(E) >= cos(9.37)/cos(27.30).
    K2 = Q("1.110")
    assert co("9.37") > K2 * co("27.30", True)
    R = Q("1.045")
    assert R * co("27.30", True) < 1  # steep ray cannot turn
    assert (co("45.31") / R) ** 2 > 1 - Q(3, 4) ** 2  # absolute vertical speed < .75 M
    assert R * R < K2
    time_high = Q(800) / (Q("1.6") * Q(3, 4))
    delay = time_high * (1 - R**2 / K2)
    assert abs(int(r["t1"]) - int(r["t2"])) == 2
    gap = Q(2, 16)
    measured = (gap + 8) / Q(".99")
    worst = (2 + 8) / Q(".99")
    assert delay > worst > measured
    # A weaker size-free test from the remote timing alone.
    h, l = pair(r, "far")[::-1]
    elevations(h, l, "31.88", "31.89", "7.77", "7.78", "24.64")
    assert co("10.24") > Q("1.033") ** 2 * co("22.88", True)
    assert int(r["p1"]) - int(r["p2"]) == 352
    early = Q(22) / Q("1.01") - Q(8) / Q(".99")
    assert early > Q("13.7")
    print(
        "Local steep-path travel >",
        time_high,
        "ms, required excess >",
        delay,
        "ms, observed <=",
        measured,
        "ms, even <=",
        worst,
        "ms for a 2 ms gap",
    )
    print("Remote steep arrival earlier by >13.7 ms, speed ratio must exceed 1.033")


def pair(r, key):
    a = [[Q(r[key + j + t]) for t in "xyz"] for j in "12"]
    assert all((1 - tol) ** 2 < dot(x, x) < (1 + tol) ** 2 for x in a)
    return a
