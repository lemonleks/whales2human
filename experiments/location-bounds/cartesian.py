"""Check range exclusions using original Cartesian distances without pair inversion."""

from math import isqrt

from inventory import FLOOR, X, observations

SCALE = 10**24
# Floor the range and each Cartesian distance to 1/SCALE. Even the
# largest sensor position is <40,000 ticks. At R >=10 apertures each
# distance changes <45,000/SCALE per cosine unit of 1/SCALE.
TOL = 400000


def radius(squared):
    return isqrt(squared.numerator * SCALE**2 // squared.denominator)


def violation(r, c, marks, w, use):
    """Excess range of phase centres, and which way c must move if positive."""
    centres = []
    for i in use:
        x = X[i]
        if r is None:
            delay = x*c  # analytic limit at infinity
        else:
            delay = isqrt(r*r + 2*r*c*x + (SCALE*x)**2) - r
        centres.append((marks[i]*SCALE - delay, i))
    top, i = max(centres)
    bottom, j = min(centres)
    return top - bottom - 2*w*SCALE, i-j


def excluded(squared, m, w):
    # If two intervals fail to meet at c, the sign of their index
    # difference excludes that half of the line by delay monotonicity.
    r = radius(squared)
    lo, hi = -SCALE, SCALE
    while lo <= hi:
        c = (lo + hi) // 2
        gap, direction = violation(r, c, m, w, range(4))
        if gap <= TOL:
            return False
        # The safety margin also excludes a complete grid step on
        # either side, covering gaps between tested integer coordinates.
        if direction > 0:
            lo = c + 1
        else:
            hi = c - 1
    return True


def check_ranges(rows, w):
    # Independently exclude a squared range one part per million beyond
    # either endpoint where the model's floor does not already exclude it.
    counts = [0, 0]
    for mark, span in rows.items():
        m = observations(mark)
        below = span.near * 999999 / 1000000
        if below >= FLOOR**2:
            assert excluded(below, m, w), (mark, "near", below)
            counts[0] += 1
        if span.far is not None:
            above = span.far * 1000001 / 1000000
            assert excluded(above, m, w), (mark, "far", above)
            counts[1] += 1
    print("w", w/60, "outside squared-range checks near/far", *counts)
