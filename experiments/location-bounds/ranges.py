"""Project the four arrival boxes to a continuous interval of squared ranges."""

from dataclasses import dataclass
from fractions import Fraction as F

from inventory import FLOOR, L, PRIOR, X, observations


@dataclass(frozen=True)
class Extent:
    near: F
    far: F | None
    strict: bool


def lines(x, m, w):
    # Bounds on M*y, y = 2 R cos(alpha). Include the projected upper
    # timing bounds needed for a real transverse distance.
    scale = 3 * L
    lower, upper = [], []
    for xi, mi in zip(x, m, strict=True):
        lower.append((-2 * scale, -2 * scale * (mi + w + xi)))
        upper.append((2 * scale, 2 * scale * (mi + w - xi)))
        for xj, mj in zip(x, m, strict=True):
            if xi == xj:
                continue
            d = scale // (xj - xi)
            assert d * (xj - xi) == scale
            a, b = mi - w, mj + w
            target = upper if xi < xj else lower
            target.append((2 * d * (b - a), d * (b*b - a*a + xi*xi - xj*xj)))
    # All affine choices of y make squared timing bounds increase with q.
    # A nonincreasing lower y cannot bind at the positive axial cap.
    for a, b in lower + upper:
        assert 2 * (FLOOR - 2*w + min(m)) * scale > max(0, a) * L
        assert a > 0 or b < 2 * (FLOOR - 2*w) * scale
    return lower, upper


def extreme(q, bound, x, m, w, near):
    # Clear q's denominator once. For the upper radial endpoint use
    # the smallest permitted y. For the lower, minimize a maximum.
    p, d = q.numerator, q.denominator
    scale = 3 * L
    if near:
        high = min(a*p + b*d for a, b in bound[1])
        low = max(a*p + b*d for a, b in bound[0])
        cross = 2 * scale * (p + d * max(t-w-xi for t, xi in zip(m, x)))
        y = min(high, max(low, cross))
    else:
        y = max(a*p + b*d for a, b in bound[0])
    offset = -w if near else w
    bands = [
        ((p + (mi + offset)*d)**2 - (d*xi)**2) * scale - xi * d * y
        for xi, mi in zip(x, m)
    ]
    if near:
        return F(max(y*y, 4*scale*max(bands)), 4*(scale*d)**2)
    return F(min(bands), scale*d*d)


def extent(mark, w=30, use=(0, 1, 2, 3)):
    assert use[0] == 0 and use[-1] == 3 and w in (30, 36)
    x = tuple(X[i] for i in use)
    m = observations(mark)
    m = tuple(m[i] for i in use)
    bounds = lines(x, m, w)
    span = PRIOR["project"](*bounds, FLOOR - w)
    if span is None:
        return None
    left, right, strict = span
    far = None if right is None else extreme(right, bounds, x, m, w, False)
    if far is not None and far < FLOOR**2:
        return None
    near = max(F(FLOOR**2), extreme(left, bounds, x, m, w, True))
    assert far is None or near <= far
    return Extent(near, far, strict and (far is None or far > FLOOR**2))
