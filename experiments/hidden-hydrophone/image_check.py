"""Independent spherical-time check. Arguments are dates.csv, features.csv and held.csv."""

import csv
import sys

import numpy as np

FS = 16000
ARMS = np.array([[0, 0, 0], [0.5, 0, 0], [0, 0.5, 0], [0, 0, -0.5]])


def length(v):
    return np.linalg.norm(v, axis=-1)


def extra(v, p):
    """Rationalized change in path length from corner to each receiver."""
    x = v[:, None, :]
    return ((p - 2 * x) * p).sum(-1) / (length(x - p) + length(x))


def differences(image, p):
    R = length(image)[:, None]
    x = (image[:, None, :] * p).sum(-1) / R
    w2 = (p * p).sum(-1) - x * x

    def bend(s):
        return w2 / (np.sqrt((s - x) ** 2 + w2) + s - x)

    residual = extra(image / 3, p) - extra(image, p)
    check = bend(R / 3) - bend(R)
    assert np.max(abs(check - residual)) * FS / 1450 < 1e-8
    return residual


def trials():
    n, b, t = 100000, 0.65, 740
    bound = FS / 1450 * b**2 * t / ((t - 3 * b) * (t - b))
    rng = np.random.default_rng(2795)
    h = rng.uniform(t, 950, n)
    z = rng.uniform(0.001, 1, n) * h
    rho = np.exp(rng.uniform(0, np.log(10000), n))
    c = rng.uniform(1450, 1550, n)
    p = rng.normal(size=(n, 3, 3))
    p = p * b / length(p)[:, :, None]
    a = np.column_stack((rho, np.zeros(n), z - h))
    image = np.column_stack((rho, np.zeros(n), -z - h))
    R = length(image)
    slack = (2 * R / 3 - length(a - image / 3)) / c
    err = differences(image, p) * FS / c[:, None]
    direct = (
        (
            length(image[:, None] / 3 - p)
            + 2 * R[:, None] / 3
            - length(image[:, None] - p)
        )
        * FS
        / c[:, None]
    )
    worst = np.ptp(np.column_stack((err, np.zeros(n))), axis=1).max()
    print(
        "Bound, trial max, direct check, min slack s, B speed limit",
        bound,
        worst,
        np.max(abs(err - direct)),
        slack.min(),
        15 / (3 - 30 / 1450),
    )
    assert (
        worst <= bound < 0.01 and np.max(abs(err - direct)) < 1e-8 and np.all(slack > 0)
    )
    assert np.all((h + image[:, 2] / 3 > 0) & (image[:, 2] < 0))


def circle():
    h, z, r, c = 868, 320, 1600, 1500
    t = np.arange(180)

    def orbit(s, depth):
        theta = s * 3 / r
        return np.column_stack(
            (r * np.cos(theta), r * np.sin(theta), np.full(len(s), depth - h))
        )

    a, image = orbit(t, z), orbit(t, -z)
    delay = 2 * length(image) / (3 * c)
    lo, hi = t, t + delay
    for _ in range(60):
        mid = (lo + hi) / 2
        moving = orbit(mid - delay, -z) / 3
        waiting = c * (mid - t) < length(moving - a)
        lo, hi = np.where(waiting, mid, lo), np.where(waiting, hi, mid)
    reply = t + delay - hi
    gaps = (length(image) - length(a)) / c
    compact = np.ptp(differences(image, ARMS), axis=1) * FS / c
    fifth = differences(image, np.array([[0, 100.0, 0]])) * FS / c
    print(
        "Circle gap s, min reply s, spread s, array max, fifth min",
        gaps.mean(),
        reply.min(),
        np.ptp(reply),
        compact.max(),
        fifth.min(),
    )
    assert (
        gaps.min() >= 0.030
        and gaps.max() <= 0.450
        and reply.min() > 0.05
        and np.ptp(reply) < 1e-8
    )
    assert compact.max() < 0.01 and fifth.min() >= 1


def rows(path):
    with open(path) as f:
        yield from csv.DictReader(f)


def observations(dates, features, held):
    depths = {row["file"]: int(row["depth"]) for row in rows(dates)}

    def key(row):
        return row["recording"], int(row["a"]), int(row["b"])

    m = {key(row): row for row in rows(held) if row["echo"] == "True"}
    points = []
    for r in rows(features):
        k = key(r)
        if k in m and int(r["zqb"]):
            u, g = float(m[k]["u"]), float(m[k]["g"])
            assert (k[2] - k[1]) / FS == g
            points.append(
                (
                    k[0],
                    (
                        u,
                        g,
                        depths[k[0]],
                        float(r["xa"]),
                        float(r["ya"]),
                        float(r["zb"]) - float(r["za"]),
                    ),
                )
            )
    assert len(points) == 5126
    files = np.array([name for name, vals in points])
    u, g, h, x, y, zobs = np.stack([vals for name, vals in points]).T
    ok = (u >= 0) & (u <= 1)
    d = g * 750 / h
    distance = h[ok] * (1 - d[ok] ** 2) / (u[ok] + d[ok])
    scale = distance * np.sqrt(1 - u[ok] ** 2) / np.hypot(x[ok], y[ok])
    a = np.column_stack((x[ok] * scale, y[ok] * scale, -distance * u[ok]))
    image = a.copy()
    image[:, 2] = -2 * h[ok] - a[:, 2]
    assert np.all((a[:, 2] + h[ok] > 0) & (a[:, 2] <= 0))
    assert np.max(abs(length(image) - length(a) - g[ok] * 1500)) * FS / 1500 < 1e-8
    spread = np.ptp(differences(image, ARMS), axis=1) * FS / 1500
    separation = length(a - image / 3)

    def win(late):
        shift = (extra(a, ARMS) - extra(late, ARMS))[:, 3] * FS / 1500
        return abs(zobs[ok]) - abs(zobs[ok] - shift) > 1e-12

    first, second = win(image), win(image / 3)
    print(
        "File measured eligible imagewins emitterwins changes max_difference at_least_50m"
    )
    for name in [*depths, "Total"]:
        mask = (files == name) | (name == "Total")
        see = mask[ok]
        print(
            name,
            mask.sum(),
            see.sum(),
            first[see].sum(),
            second[see].sum(),
            (first[see] != second[see]).sum(),
            spread[see].max(initial=0),
            (separation[see] >= 50).sum(),
        )
    assert np.mean(first != second) < 0.01 and spread.max() < 0.01


if __name__ == "__main__":
    trials()
    circle()
    observations(*sys.argv[1:])
