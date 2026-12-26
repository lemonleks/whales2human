"""Sound in layered water over a flat floor: when, and how steeply, does each path from a whale reach a recorder on the floor?

The speed of sound changes with depth only. A path is fixed by its angle at the floor. From the floor up to a depth z it covers the distance X(z) in the time T(z), layer by layer in
closed form, up to the surface or to the depth where the warm water above bends it back. A whale at depth z that clicks downwards is heard after X(z) + 2 n X(top), one that clicks
upwards after 2 X(top) - X(z) + 2 n X(top), n = 0, 1, 2 ..."""

import pathlib

import numpy as np
from numba import njit

HERE = pathlib.Path(__file__).resolve().parent
ANGLES = np.radians(np.r_[np.arange(0.05, 12, 0.02), np.arange(12, 65, 0.05)])  # at the floor, from the horizon
STEP = 1.0  # m


def speed(t, s, z):
    """Mackenzie 1981, m/s"""
    return (
        1448.96
        + 4.591 * t
        - 5.304e-2 * t**2
        + 2.374e-4 * t**3
        + 1.340 * (s - 35)
        + 1.630e-2 * z
        + 1.675e-7 * z**2
        - 1.025e-2 * t * (s - 35)
        - 7.139e-13 * t * z**3
    )


def legs(nodes, c, floor):
    """For each angle and each whole metre of depth: distance and time from the floor up to it. NaN above the depth where the path turns back; and both up to the top"""
    z = np.arange(0, floor + STEP / 2, STEP)
    v = np.interp(z, nodes, c)
    p = np.cos(ANGLES)[:, None] / v[-1]
    q = np.sqrt(np.maximum(1 - (p * v) ** 2, 0))  # sine of the angle at each depth
    dead = (p * v) >= 1
    low, high, qa, qb = v[:-1], v[1:], q[:, :-1], q[:, 1:]
    g = (high - low) / STEP
    even = abs(g) < 1e-3  # layers of one speed: there the path is straight, and the formulas for a gradient would divide nothing by nothing
    g = np.where(even, 1, g)
    c, s = (low + high) / 2, (qa + qb) / 2
    with np.errstate(divide="ignore", invalid="ignore"):
        x = np.where(even, STEP * p * c / s, (qa - qb) / (p * g))
        t = np.where(even, STEP / (c * s), (np.log((1 + qa) / (p * low)) - np.log((1 + qb) / (p * high))) / g)
    # the layer in which a path turns: from its lower edge up to where p c = 1
    turn = dead[:, :-1] & ~dead[:, 1:]
    x = np.where(turn, qb / (p * abs(g)), x)
    with np.errstate(divide="ignore", invalid="ignore"):
        t = np.where(turn, np.log((1 + qb) / (p * high)) / abs(g), t)
    gone = np.maximum.accumulate(dead[:, ::-1], 1)[:, ::-1]  # everything above the first turn, seen from the floor
    use = ~gone[:, 1:]
    x, t = np.where(use, x, 0), np.where(use, t, 0)
    up = lambda a: np.concatenate([np.cumsum(a[:, ::-1], 1)[:, ::-1], np.zeros((len(a), 1))], 1)
    X, T = up(x), up(t)
    return z, np.where(gone, np.nan, X), np.where(gone, np.nan, T), X[:, 0], T[:, 0], gone[:, 0]


def paths(water, depth, far, most=8, steepest=50):
    """All paths from a whale at this depth to the recorder at this distance (m): time (s), angle at the floor (degrees), times at the top, times on the floor before the end, up or down.
    Where sound is fastest at the floor, clear paths end some kilometres away, but the recorders hear a first sound that comes in level or a little from below. So one more path
    comes down onto the floor and runs along it"""
    _, X, T, top, whole, _ = water
    i = round(depth / STEP)
    out = []
    if np.isfinite(X[0, i]) and far > X[0, i]:
        out.append((T[0, i] + (far - X[0, i]) / SPEED_AT_FLOOR(water), 0.0, 0, 0, True))
    for n in range(most + 1):
        for down in (True, False):
            x = X[:, i] + 2 * n * top if down else 2 * top - X[:, i] + 2 * n * top
            t = T[:, i] + 2 * n * whole if down else 2 * whole - T[:, i] + 2 * n * whole
            d = x - far
            k = np.flatnonzero((d[:-1] * d[1:] < 0) & (abs(d[:-1] - d[1:]) < 0.5 * far))
            for j in k:
                w = d[j] / (d[j] - d[j + 1])
                a = np.degrees(ANGLES[j] + w * (ANGLES[j + 1] - ANGLES[j]))
                # time to the exact distance: along a front, dt = p dx
                p = np.cos(ANGLES[j]) / SPEED_AT_FLOOR(water)
                s = t[j] - p * d[j]
                if a <= steepest:
                    out.append((s, a, n + (not down), n, down))
    return sorted(out)


@njit(cache=True)
def _all(X, T, top, whole, angles, slow, i, far, most, steepest, out, count):
    """What paths() finds, for many distances (rising) at once. Rows of out: time (s), angle (degrees), touches of the floor, came down (1) or up (0)"""
    room = out.shape[1]
    for k in range(len(far)):
        count[k] = 0
        if far[k] > X[0, i]:  # along the floor
            out[k, 0, 0], out[k, 0, 1], out[k, 0, 2], out[k, 0, 3] = T[0, i] + (far[k] - X[0, i]) * slow, 0.0, 0.0, 1.0
            count[k] = 1
    for n in range(most + 1):
        for down in (1, 0):
            for j in range(len(angles) - 1):
                x0 = X[j, i] + 2 * n * top[j] if down else 2 * top[j] - X[j, i] + 2 * n * top[j]
                x1 = X[j + 1, i] + 2 * n * top[j + 1] if down else 2 * top[j + 1] - X[j + 1, i] + 2 * n * top[j + 1]
                if np.isnan(x0) or np.isnan(x1):
                    continue
                low, high = min(x0, x1), max(x0, x1)
                k = np.searchsorted(far, low, side="right")
                while k < len(far) and far[k] < high:
                    if high - low < 0.5 * far[k] and count[k] < room:
                        w = (x0 - far[k]) / (x0 - x1)
                        a = np.degrees(angles[j] + w * (angles[j + 1] - angles[j]))
                        if a <= steepest:
                            t = T[j, i] + 2 * n * whole[j] if down else 2 * whole[j] - T[j, i] + 2 * n * whole[j]
                            m = count[k]
                            out[k, m, 0], out[k, m, 1], out[k, m, 2], out[k, m, 3] = t - np.cos(angles[j]) * slow * (x0 - far[k]), a, n, down
                            count[k] += 1
                    k += 1


def many(water, depth, far, most=8, steepest=50, room=64):
    """paths() for many distances: one array (time in s, angle at the floor, touches of the floor, down) for each, by time"""
    _, X, T, top, whole, _ = water
    out, count = np.empty((len(far), room, 4)), np.empty(len(far), int)
    _all(X, T, top, whole, ANGLES, 1 / SPEED_AT_FLOOR(water), round(depth / STEP), np.asarray(far, float), most, steepest, out, count)
    return [v[:n][np.argsort(v[:n, 0], kind="stable")] for v, n in zip(out, count)]


def SPEED_AT_FLOOR(water):
    return water[-1] if np.isscalar(water[-1]) else _speed[id(water)]


_speed = {}


def prepare(nodes, c, floor):
    w = legs(np.asarray(nodes, float), np.asarray(c, float), floor)
    _speed[id(w)] = float(np.interp(floor, nodes, c))
    return w


def step_by_step(nodes, c, floor, depth, angle, down, far, dt=2e-5):
    """The same path in small steps: time, metres above the floor and steepness when it has come so far"""
    x, z, a, t = 0.0, float(depth), (1 if down else -1) * angle, 0.0
    f = lambda z: np.interp(z, nodes, c)
    while x < far:
        v, g = f(z), (f(z + 0.05) - f(z - 0.05)) / 0.1
        am, zm = a - 0.5 * dt * g * np.cos(a), z + 0.5 * dt * v * np.sin(a)
        vm, gm = f(np.clip(zm, 0, floor)), (f(zm + 0.05) - f(zm - 0.05)) / 0.1
        x, z, a, t = x + dt * vm * np.cos(am), z + dt * vm * np.sin(am), a - dt * gm * np.cos(am), t + dt
        if z < 0:
            z, a = -z, -a
        if z > floor:
            z, a = 2 * floor - z, -a
    return t, floor - z, abs(np.degrees(a))


if __name__ == "__main__":
    # water of one speed: compare with mirror images
    H, c = 236.0, 1490.0
    w = prepare([0, H], [c, c], H)
    for far, depth in ((1500, 150), (6000, 80), (20000, 200)):
        got = paths(w, depth, far)
        want = sorted(
            (np.hypot(far, h) / c, np.degrees(np.arctan2(h, far)))
            for n in range(9)
            for h in ((2 * n + 1) * H - depth, (2 * n + 1) * H + depth)
            if np.degrees(np.arctan2(h, far)) <= 50
        )
        assert len(got) == len(want)
        print(
            "one speed",
            far,
            depth,
            len(got),
            "paths, times off by at most",
            f"{1e6 * max(abs(a[0] - b[0]) for a, b in zip(got, want)):.1f} microseconds,",
            "angles by",
            f"{max(abs(a[1] - b[1]) for a, b in zip(got, want)):.4f} degrees",
        )
    # many distances at once
    rng = np.random.default_rng(0)
    for v in ([1469.4, 1469.4, 1474.1, 1475.7, 1492.4, 1492.7], [1504.5, 1504.5, 1479.9, 1482.1, 1489.4, 1489.8]):
        w, far, off = prepare([0, 10, 50, 100, 200, H], v, H), np.sort(np.exp(rng.uniform(np.log(300), np.log(40000), 60))), 0
        for depth in (10, 60, 150, 230):
            for r, got in zip(far, many(w, depth, far, most=10, steepest=60)):
                want = np.array([(x[0], x[1], x[3], x[4]) for x in paths(w, depth, r, most=10, steepest=60)])
                assert got.shape == want.shape and (got[:, 2:] == want[:, 2:]).all()
                off = max(off, abs(got - want).max())
        print("many distances at once: the same paths, off by at most", f"{off:.1e}")
    # layered water, among it layers of one speed: compare with the path in small steps
    nodes = [0, 10, 50, 100, 200, H]
    for name, v in (
        ("March", [1469.4, 1469.4, 1474.1, 1475.7, 1492.4, 1492.7]),
        ("July", [1504.5, 1504.5, 1479.9, 1482.1, 1489.4, 1489.8]),
        ("a layer of one speed in the middle", [1500, 1500, 1485, 1485, 1489, 1489]),
    ):
        w, worst = prepare(nodes, v, H), 0
        for far, depth in ((2500, 150), (6000, 120)):
            for s, a, tops, _, down in [q for q in paths(w, depth, far) if q[1] > 0][:6]:
                start = np.arccos(np.cos(np.radians(a)) * np.interp(depth, nodes, v) / v[-1])
                t, above, end = step_by_step(nodes, v, H, depth, start, down, far)
                if above < 3:  # some paths near a caustic run off
                    worst = max(worst, 1000 * abs(t - s))
        print(name, f"against small steps: times off by at most {worst:.2f} ms")
