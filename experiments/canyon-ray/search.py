"""Numerical existence searches. A failed run is never an exclusion."""

import csv
from itertools import product
import math
from scipy.optimize import differential_evolution

P = (0, 25, 75, 100)
data = (0, -40, -119, -155, 1797, 1757, 1678, 1642)
times = tuple(t / 9766 for t in data)


def setup(kind, source):
    bounds = [(0.1, 5000), (0.001, 1)]
    if kind == "tilt":
        bounds.extend([(0.9, 1), (-1, 1)])
    elif kind == "wide":
        bounds.extend([(250, 300), (1400, 1600), (0.9, 1.02), (0, 1), (-1, 1)])
    if source == "ray":
        bounds.append((0.001, 0.999))

    def unpack(params):
        x, ratio, *other = params
        h, c, v, k, u = 275, 1500, 1, 1, 0
        if source == "ray":
            f = other.pop() / (1 + ratio)
        else:
            f = 1 if source == "surface" else 1 / 3
        if kind == "tilt":
            v, u = other
        elif kind == "wide":
            h, c, v, t, u = other
            k = v + (1.02 - v) * t
        return tuple(map(float, (x, ratio * h, h, c, v, k, u, f)))

    def loss(params):
        x, z, h, c, v, k, u, f = unpack(params)
        w = u * math.sqrt(max(0, k * k - v * v))
        R = math.hypot(x, h + z)
        direct = x * x + (h - z) ** 2
        q1 = x * w + (h - z) * v
        q2 = x * w + (h + z) * v
        delta = []
        for i, p in enumerate(P):
            first = math.sqrt(max(0, direct + p * (p * k * k - 2 * q1))) / c
            second = (
                (1 - f) * R
                + math.sqrt(max(0, (f * R) ** 2 + p * (p * k * k - 2 * f * q2)))
            ) / c
            delta.extend([first - times[i], second - times[i + 4]])
        return (max(delta) - min(delta)) * 500

    return bounds, unpack, loss


def main():
    with open("solutions.csv", "x", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            "geometry source seed milliseconds x z h c v k u fraction".split()
        )
        for kind, mode in product(
            ("vertical", "tilt", "wide"), ("ray", "surface", "third")
        ):
            bounds, unpack, loss = setup(kind, mode)
            for seed in (7, 19, 31):
                res = differential_evolution(
                    loss,
                    bounds,
                    seed=seed,
                    popsize=15,
                    workers=1,
                    tol=1e-9,
                    maxiter=1200,
                )
                row = [
                    kind,
                    mode,
                    seed,
                    f"{res.fun:.10f}",
                    *[f"{x:.12f}" for x in unpack(res.x)],
                ]
                writer.writerow(row)
                print(*row, flush=True)
                f.flush()


if __name__ == "__main__":
    main()
