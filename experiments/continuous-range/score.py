"""One affine clock and a continuous horizontal path per pair of coda windows."""

import csv
import hashlib
import sys
from decimal import Decimal
from itertools import pairwise
from pathlib import Path

import numpy as np
from scipy.io import loadmat

EXP = Path(__file__).resolve().parents[1]
BLOCKS = {
    1: ([2609, 2610, 2611, 2612, 2616, 2621], 91),
    7: ([2687, 2689, 2691, 2693, 2695, 2697, 2699], 70),
}
SCENARIOS = [
    # horizontal speed sum, initial gap, lag tolerance, drift
    ("free", np.inf, 10, 1.5, 0.075),
    ("both", 1, 10, 1.5, 0.075),
    ("A", 0.5, 10, 1.5, 0.075),
    ("fixed", 0, 10, 1.5, 0.075),
    ("far", 1, 30, 1.5, 0.075),
    ("constant", 1, 10, 1.5, 0),
    ("wide", 1, 10, 3, 0.075),
]


def read(folder):
    pins = (EXP / "inputs.sha256").read_text().splitlines()

    def checked(name, key):
        p = folder / name
        if hashlib.sha256(p.read_bytes()).hexdigest() + "  " + key not in pins:
            raise ValueError(name)
        return p

    with checked("codas.csv", "S19A/dswp-2014-2016-retagged-maor-2025.csv").open(
        encoding="utf-8-sig"
    ) as f:
        rows = dict(enumerate(csv.DictReader(f), 2))
    pressure = []
    for tag in "ab":
        name = f"sw15_091{tag}prh10.mat"
        mat = loadmat(checked(name, "S06/" + name), variable_names=["p", "fs"])
        if mat["fs"].item() != 10:
            raise ValueError(name)
        pressure.append(mat["p"].ravel())
    return rows, pressure


def observations(rows, pressure, lines, offset):
    # First columns are marks. Append prior, issue and outcome for each anchor.
    n = len(lines)
    endpoints = [(n + 1, n + 2), (n + 4, n + 5), (n, 0), (n + 3, n - 2), (0, n - 1)]
    with (EXP / "nose-axis/stays.csv").open() as f:
        stays = list(csv.DictReader(f))
    times, depths = [], []
    for k, tag in enumerate("ab"):
        marks = [rows[i + k * offset] for i in lines]
        if any(
            m["Tag"] != "sw091" + tag or Decimal(m["Focal"]) != 1 - k for m in marks
        ):
            raise ValueError("unexpected credit")
        ts = [Decimal(m["TsTo"]) for m in marks]
        ts += [ts[i] + s for i in (0, n - 2) for s in (-5, 2, 7)]
        ticks = [int(t * 10) for t in ts]
        start, end = min(ticks) - 9, max(ticks)
        if not any(
            r["tag"] == "sw15_091" + tag
            and float(r["from_s"]) * 10 <= start
            and end < float(r["to_s"]) * 10
            for r in stays
        ):
            raise ValueError("stay")
        p = pressure[k]
        if (
            start < 10
            or end >= len(p)
            or (not k and start <= 64320 <= end)
            or not np.isfinite(p[start : end + 1]).all()
        ):
            raise ValueError("coverage")
        depths.append(np.array([p[j - 9 : j + 1].mean() for j in ticks]))
        times.append(ts)
    lag = [b - a for a, b in zip(*times)]
    t = np.array([float(a - times[0][0]) for a in times[0]])
    y = np.array([float(1500 * (v - lag[0])) for v in lag[:n]])
    return t, abs(depths[1] - depths[0]), y, endpoints


def envelopes(lo, hi, t, speed):
    """Propagate interval constraints along adjacent times, then back."""
    if np.isfinite(speed):
        order = np.argsort(t)
        for seq in (order, order[::-1]):
            for i, j in pairwise(seq):
                move = speed * abs(t[i] - t[j])
                lo[j] = np.maximum(lo[j], lo[i] - move)
                hi[j] = np.minimum(hi[j], hi[i] + move)
    return (lo <= hi).all(axis=0)


def minimum(i, j, t, z, lo, hi, speed):
    """The upper feasible start for end h is min(hi[i], h + reach)."""
    reach = speed * abs(t[i] - t[j])
    candidates = [lo[j], hi[j], np.clip(hi[i] - reach, lo[j], hi[j])]
    if z[i] > z[j]:
        candidates.append(np.clip(reach * z[j] / (z[i] - z[j]), lo[j], hi[j]))
    return min(
        (np.hypot(h, z[j]) - np.hypot(np.minimum(hi[i], h + reach), z[i])).min()
        for h in candidates
    )


def opposite(name, t, z, lo, hi, speed, c, d, pairs):
    """Keep the same observed positions, prehistory and issue positions."""
    mid = (lo + hi) / 2
    low, high = mid.copy(), mid.copy()
    for _, j in pairs:
        low[j], high[j] = lo[j], hi[j]
    envelopes(low, high, t, speed)
    if np.max(low - high) > 1e-12:  # roundoff at pinned midpoints
        raise ValueError("infeasible midpoint")
    delta = np.array(
        [
            [np.hypot(h[j], z[j]) - np.hypot(h[i], z[i]) for i, j in pairs]
            for h in [low, high]
        ]
    )
    margins = np.minimum(-delta[0], delta[1]).min(axis=0)
    k = margins.argmax()
    if margins[k] > 1e-6:
        print(
            f"  joint {name} c={c[k]:.9f} d={d[k]:.9f} changes",
            *(f"{v:+.5f}" for v in delta[:, :, k].flat),
        )
        for label, h in zip(("close", "open"), (low, high)):
            print(" ", label, *(f"{v:.12f}" for v in h[:, k]))


def centres(width):
    return np.linspace(-width * 0.995, width * 0.995, 200) if width else [0.0]


def solve(obs, name, speed, gap, error, drift, outer):
    t, z, y, pairs = obs
    n = len(y)
    c, d = [v.ravel() for v in np.meshgrid(centres(error), centres(drift))]
    r = np.hypot(gap, z[0]) + y[:, None] + c + d * t[:n, None]
    e = error + ((error + drift * t[:n, None]) / 200 + 1e-8 if outer else -1e-8)
    lo, hi = np.zeros((len(t), len(c))), np.full((len(t), len(c)), np.inf)
    for h, sign in [(lo, -1), (hi, 1)]:
        h[:n] = np.sqrt(np.maximum(r + sign * e, z[:n, None]) ** 2 - z[:n, None] ** 2)
    valid = (r + e >= z[:n, None]).all(axis=0) & (lo[0] <= gap) & (hi[0] >= gap)
    lo[0] = hi[0] = gap
    valid &= envelopes(lo, hi, t, speed)
    print(f"{name:8} {'outer' if outer else 'inner'} {valid.sum():5}", end="")
    if not valid.any():
        print(" empty")
        return
    lo, hi = lo[:, valid], hi[:, valid]
    for i, j in pairs:
        if np.isinf(speed):
            bounds = [
                np.hypot(h[j], z[j]) - np.hypot(g[i], z[i])
                for h, g in [(lo, hi), (hi, lo)]
            ]
            a, b = bounds[0].min(), bounds[1].max()
        else:
            a = minimum(i, j, t, z, lo, hi, speed)
            b = -minimum(j, i, t, z, lo, hi, speed)
        print(f" [{a:+.5f},{b:+.5f}]", end="")
    print()
    if not outer and name in ("both", "A"):
        opposite(name, t, z, lo, hi, speed, c[valid], d[valid], pairs[:2])


if __name__ == "__main__":
    data = read(Path(sys.argv[1]))
    print("clocks | after 1,2 | before 1,2 | first to last (metres)")
    for block, locators in BLOCKS.items():
        obs = observations(*data, *locators)
        print("block", block)
        for args in SCENARIOS:
            for outer in (True, False):
                solve(obs, *args, outer)
