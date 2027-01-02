"""A two-receiver consistency bound. Only standard library, angles in degrees."""

from itertools import product
from math import asin, atan2, cos, hypot, inf, isfinite, pi, sin, sqrt
from math import degrees as deg
from math import radians as rad


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    x, y, z = a
    u, v, w = b
    return y * w - z * v, z * u - x * w, x * v - y * u


def unit(a):
    d = hypot(*a)
    return tuple(x / d for x in a)


def latitude(a):
    return atan2(a[2], hypot(a[0], a[1]))


def item(x):
    return x if isinstance(x, (tuple, list)) else (x, x)


def latitude_bounds(e, tilt):
    return sin(max(-pi / 2, e - tilt)), sin(min(pi / 2, e + tilt))


def direction_limits(a, b, epsilon=6, tilt=3):
    """Lower projected angle and maximum absolute elevation.
    The tilt is a single error of the vertical shared by a and b."""
    a, b = unit(a), unit(b)
    e, f = latitude(a), latitude(b)
    g = rad(tilt)
    r, s = map(rad, item(epsilon))
    high = max(abs(e) + r, abs(f) + s) + g
    if high >= pi / 2:
        return 0.0, 90.0
    p = cross(a, b)
    # Minimum possible absolute signed area projected on the true horizontal.
    area = max(0.0, abs(p[2]) * cos(g) - hypot(p[0], p[1]) * sin(g))
    # Upper bound on scalar product of nominal projected rays.
    horizontal = dot(a, b) - min(
        u * v for u, v in product(latitude_bounds(e, g), latitude_bounds(f, g))
    )
    # Any horizontal separation >=90 degrees is at least as useful as 90.
    low = atan2(area, max(horizontal, 0.0)) if area > 0 or horizontal >= 0 else pi / 2
    # Maximum azimuth error about the true vertical, fixing that vertical first.
    low -= asin(min(1.0, sin(r) / cos(abs(e) + g))) + asin(
        min(1.0, sin(s) / cos(abs(f) + g))
    )
    return max(0.0, deg(low) - 1.0e-6), min(90.0, deg(high) + 1.0e-6)


def slope(phi, E, water="layered", cmin=1400, cmax=1600, loose=False):
    """Return seconds per horizontal metre. The two travel times can use different rays."""
    if phi <= 0 or E >= 90:
        return inf
    if water == "layered":
        a = 1 / cmax
        b = cmax / (cmin**2 * cos(rad(E)))
    elif water == "uniform":
        # The common reciprocal speed factors out of both travel times.
        a = 1 / cmin
        b = a / cos(rad(E))
    elif water == "fixed":
        return 1 / cmin
    else:
        raise ValueError(water)
    if loose:
        return b + (b - a) / sin(rad(min(90.0, phi)))
    if cos(rad(phi)) <= a / b:
        return b
    return hypot(b - a, 2 * sqrt(a * b) * sin(rad(phi / 2))) / sin(rad(phi))


def time_interval(g, e=4, rho=0.01):
    """All inputs and output in physical ms except the nominal measured gap g (ms)."""
    return max(0.0, abs(g) / (1 + rho) - 2 * e / (1 - rho)), (abs(g) + 2 * e) / (
        1 - rho
    )


def endpoints(gaps, slopes, e=4, rho=0.01):
    """Gaps in ms. Return the limiting distances, speeds and two interval endpoints."""
    interval = [time_interval(g, x, v) for g, x, v in zip(gaps, item(e), item(rho))]
    first = min(range(2), key=lambda j: interval[j][1])
    short = interval[first][1] / 1000
    long = interval[1 - first][0] / 1000
    a, b = slopes[first], slopes[1 - first]
    delta = max(0.0, long - short)
    if delta <= 0 or not (isfinite(a) and isfinite(b)):
        return 0.0, 0.0, short, long
    displacement = delta / (a + b)
    velocity = delta / (long * a + short * b)
    return displacement, velocity, short, long


def bounds(
    gaps,
    directions,
    error=6,
    tilt=3,
    ms=4,
    rho=0.01,
    water="layered",
    loose=False,
    speeds=(1400, 1600),
):
    # Per station, give two nominal unit directions in its own local level frame.
    limits = [
        direction_limits(*r, x, t)
        for r, x, t in zip(directions, item(error), item(tilt))
    ]
    K = [slope(p, E, water, *speeds, loose=loose) for p, E in limits]
    dist, speed, short, long = endpoints(gaps, K, ms, rho)
    return {
        "angle_a": limits[0][0],
        "angle_b": limits[1][0],
        "elev_a": limits[0][1],
        "elev_b": limits[1][1],
        "s_km_a": K[0] * 1000,
        "s_km_b": K[1] * 1000,
        "distance": dist,
        "speed": speed,
        "short_ms": short * 1000,
        "long_ms": long * 1000,
    }
