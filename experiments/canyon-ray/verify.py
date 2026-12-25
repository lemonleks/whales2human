"""Check printed coordinates by actual three-dimensional distances in the water."""

from collections import defaultdict
import csv
from math import cos, dist, isclose, radians, sin, sqrt
from pathlib import Path

early = [0, -40, -119, -155]
observed = [t / 9766 for n in (0, 1797) for t in [q + n for q in early]]


def receivers(h, v, k, u):
    y = sqrt(max(0, k**2 - v**2))
    return [(u * y * p, sqrt(1 - u**2) * y * p, h - v * p) for p in (0, 25, 75, 100)]


def shifts(a, b, tau, group, c):
    prediction = [dist(a, p) / c for p in group] + [tau + dist(b, p) / c for p in group]
    residual = [x - y for x, y in zip(prediction, observed, strict=True)]
    centre = 0.5 * (max(residual) + min(residual))
    rel = [1e3 * (e - centre) for e in residual]
    return rel, [1000 * (x - centre) for x in prediction], 1000 * (tau - dist(a, b) / c)


def reconstruct(row):
    kind, model, seed, *num = row
    target, x, z, h, c, v, k, u, f = map(float, num)
    assert (
        250 <= h <= 300 and 1400 <= c <= 1600 and 0.9 <= v <= k <= 1.02 and -1 <= u <= 1
    )
    assert 0.1 <= x <= 5000 and 0.001 * h - 1e-8 <= z <= h
    hydro = receivers(h, v, k, u)
    corner = hydro[0]
    a = (x, 0, z)
    mirror = (x, 0, -z)
    b = tuple(t + f * (m - t) for t, m in zip(corner, mirror, strict=True))
    tx = dist(mirror, b) / c
    if model == "surface":
        assert f == 1
    else:
        assert 0 < b[-1] < h and 0 < f < 1
        if model == "third":
            assert isclose(f, 1 / 3, abs_tol=1e-12)
    err, arrivals, latency = shifts(a, b, tx, hydro, c)
    maximum = max(map(abs, err))
    assert abs(maximum - target) < 1e-6
    if model != "surface":
        assert latency > 0
    print(
        kind,
        model,
        seed,
        "max ms",
        round(maximum, 7),
        "closer than 1/2/4/5/10 ms",
        *[int(maximum <= t) for t in [1, 2, 4, 5, 10]],
    )
    print("times", *[round(t, 6) for t in arrivals])
    print("errors", *[round(t, 6) for t in err])
    if model != "surface":
        print(
            "A to B, B depth, range, available ms",
            *[round(q, 6) for q in (dist(a, b), b[2], dist(b, corner), latency)],
        )
    return maximum, dist(a, b), latency


def main():
    path = Path("solutions.csv")
    with path.open() as f:
        rows = list(csv.reader(f))[1:]
    assert len(rows) == 27
    groups = defaultdict(list)
    for row in rows:
        score, separation, latency = reconstruct(row)
        groups[tuple(row[:2])].append((score, row[2], separation >= 50 and latency > 0))
    for (kind, mode), values in groups.items():
        lowest, seed, okay = min(values)
        print(
            kind,
            mode,
            "best seed",
            seed,
            "error ms",
            round(lowest, 7),
            "eligible ray",
            mode == "ray" and lowest <= 5 and okay,
        )
        if mode != "ray":
            assert lowest > 5
    P = receivers(275, 1, 1, 0)
    a = 940, 0, 5
    for turn in [0, 10]:
        b = 940 * cos(radians(turn)), 940 * sin(radians(turn)), 5
        err, predicted, latency = shifts(a, b, 1797 / 9766, P, 1500)
        print(
            turn,
            "degrees",
            "A to B",
            round(dist(a, b), 6),
            "available ms",
            round(latency, 6),
            "times",
            *[round(t, 6) for t in predicted],
        )
        print("errors", *[round(t, 6) for t in err])
        assert max(map(abs, err)) < 1 and latency > 0


if __name__ == "__main__":
    main()
