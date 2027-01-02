"""One stationary point and one speed, allowing a new emission time per pulse."""

from itertools import combinations, permutations
from math import dist
from typing import NamedTuple

import numpy as np

EPS = 1e-6  # metres
DELTA = .001001  # seconds


class Result(NamedTuple):
    status: str
    method: str
    point: tuple = ()  # internal witness only
    speed: float = 0


def drift_cycle(points, times):
    """Upper bounds on emission differences must sum to at least zero."""
    motion = np.linalg.norm(points[None, :] - points[:, None], axis=-1)
    edges = (1450 * (times[None, :] - times[:, None] + 2 * DELTA) + motion + 4).min(axis=-1)
    for size in (2, 3, 4):
        for first, *rest in combinations(range(4), size):
            for tail in permutations(rest):
                path = (first, *tail, first)
                if sum(edges[i, j] for i, j in zip(path, path[1:])) < -EPS:
                    return size
    return 0


def limits(points):
    centers = points.mean(axis=1)
    return (np.r_[centers[:, :2].max(axis=0) - 25000, -600],
            np.r_[centers[:, :2].min(axis=0) + 25000, -1])


def verify(x, c, points, times):
    """Recheck each emission interval without the box or speed approximations."""
    low, high = limits(points)
    if not (1450 <= c <= 1500 and np.all((low <= x) & (x <= high))):
        return False
    w = 2 + c * DELTA - EPS
    for positions, row in zip(points, times, strict=True):
        values = [c*t - dist(x, p) for t, p in zip(row, positions, strict=True)]
        if max(values) - w > min(min(values) + w, c * min(row)):
            return False
    return True


def difference(values):
    return values[..., :, None] - values[..., None, :]


def speed(times, pair, single):
    """Intersect all linear speed constraints per box or candidate point."""
    lo = np.full(len(pair), 1450.)
    hi = np.full(len(pair), 1500.)
    for a, b in ((difference(times) - 2*DELTA, pair + 4),
                 (times - times.min(axis=1, keepdims=True) - DELTA, single + 2)):
        neg, pos = a < 0, a > 0
        lo = np.maximum(lo, (b[:, neg] / a[neg]).max(axis=1, initial=-np.inf))
        hi = np.minimum(hi, (b[:, pos] / a[pos]).min(axis=1, initial=np.inf))
        hi[(b[:, a == 0] < 0).any(axis=1)] = -np.inf
    return lo, hi


def padding(vectors, radii, h):
    # Convex lower bound for distance j and tangent upper bound for
    # distance i. The triangle bound also handles a center on a buoy.
    rho = np.linalg.norm(h)
    with np.errstate(invalid="ignore", divide="ignore"):
        unit = vectors / radii[..., None]
        delta = unit[..., :, None, :] - unit[..., None, :, :]
        linear = np.abs(delta) @ h
        extra = linear + rho**2 / (2 * radii[..., None])
    return np.fmin(2 * rho, extra)


def solve(points, times, max_depth=60, max_boxes=32768):
    cycle = drift_cycle(points, times)
    if cycle:
        return Result("X", f"cycle{cycle}")
    low, high = limits(points)
    if np.any(low > high):
        return Result("X", "empty_box")
    centers = ((low + high) / 2)[None, :]
    h = (high - low) / 2
    for depth in range(max_depth + 1):
        v = centers[:, None, None, :] - points
        r = np.linalg.norm(v, axis=-1)
        diff = difference(r)
        lo, hi = speed(times, diff - 2*EPS, r - EPS)
        for j in np.flatnonzero(lo <= hi):
            x, c = centers[j], (lo[j] + hi[j]) / 2
            if not verify(x, c, points, times):
                raise ValueError("witness failed the emission check")
            return Result("F", f"point{depth}", tuple(x), float(c))

        lo, hi = speed(times, diff + padding(v, r, h) + EPS,
                       r + np.linalg.norm(h) + EPS)
        keep = centers[lo <= hi]
        if not len(keep):
            return Result("X", f"cover{depth}")
        if depth == max_depth or 2 * len(keep) > max_boxes:
            return Result("U", f"limit{depth}")
        axis = int(np.argmax(h))
        h[axis] /= 2
        centers = np.repeat(keep, 2, axis=0)
        centers[::2, axis] -= h[axis]
        centers[1::2, axis] += h[axis]
