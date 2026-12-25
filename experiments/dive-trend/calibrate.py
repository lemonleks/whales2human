"""Finite-sample power and false alarms. No animal data."""

from collections import defaultdict
from pathlib import Path
import sys

import numpy as np
from scipy.stats import binomtest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from challenge import shape
from trend import adjacency, indices, residual

N, D, B = 500, 12, 1999
rng = np.random.default_rng(20261225)
x = np.linspace(-1, 1, 8)
grid = 2*indices(8).astype(int) - 7
a = adjacency(grid)
s = grid @ np.arange(8)
rho = s/s.max()
refit = residual(grid/np.sqrt(21))
group = {v: a[s == v] for v in np.unique(s)}


def worlds():
    yield "uniform", grid[rng.integers(len(grid), size=(N, D))]
    for label, theta in (("tilt", 0.), ("plant", 1.5)):
        w = np.exp(8*rho + theta*7*a)
        yield label, grid[rng.choice(len(grid), size=(N, D), p=w/w.sum())]
    for label, f in zip(("line", "bend", "step"), (x, abs(x), x > 0)):
        z = 4*f + rng.normal(size=(N, D, 8))
        yield label, 2*z.argsort().argsort()-7
    z = rng.normal(size=(N, D, 8))
    for j in range(1, 8):
        z[..., j] = .6*z[..., j-1] + .8*z[..., j]
    yield "AR", 2*z.argsort().argsort()-7
    yield "ascending", np.broadcast_to(grid[0], z.shape)
    yield "copies", np.repeat(grid[rng.integers(len(grid), size=(N, 3))], 4, axis=1)
    # Post hoc falsification: change point differs across series.
    for label in ("off-bend", "off-step"):
        knot = rng.uniform(-.6, .6, (N, D, 1))
        v = abs(x-knot) if label == "off-bend" else x > knot
        z = 4*v + rng.normal(size=(N, D, 8))
        yield label, 2*z.argsort().argsort()-7


def rate(obs, null):
    hit = ((1+(null >= obs[:, None]-1e-12).sum(1))/(B+1) <= .05/3).sum()
    lo, hi = binomtest(hit, N).proportion_ci()
    return f"{hit:3d} [{lo:.3f}, {hi:.3f}]"


def main():
    # Exploratory extension. Its independent stream leaves the locked simulations unchanged.
    rng2 = np.random.default_rng(2855)
    design = np.column_stack([np.arange(8), shape(8)])
    conditional = defaultdict(list)
    for key, val in zip(grid @ design, a):
        conditional[tuple(key)].append(val)
    for label, rows in worlds():
        null = np.zeros((4, N, B))
        for j in range(D):
            u = rng.integers(len(grid), size=(N, B))
            null[0] += a[u]
            null[1] += refit[u]
            for i, v in enumerate(rows[:, j] @ np.arange(8)):
                null[2, i] += rng.choice(group[v], B)
                key = tuple(rows[i, j] @ design)
                null[3, i] += rng2.choice(conditional[key], B)
        obs = adjacency(rows).sum(1)
        detr = residual(rows/np.sqrt(21)).sum(1)
        print(f"{label:10s}", rate(obs, null[0]), rate(detr, null[1]), rate(obs, null[2]),
              "post hoc", rate(obs, null[3]))


if __name__ == "__main__":
    main()
