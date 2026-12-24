"""Independent Monterey score from the written plan, before the detector check.

Run second.py verdict FILE.npz [FILE.npz ...]. Each archive holds minute arrays
whale (-1 missing), noise and level (tenths of dB), laid (1 found), song
(humpback windows), and the zero-based five-second window indices orca_call.
Results use t for both questions.
"""

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.stats import binom

DAY = 1440
GAPS = [1, 2, 3, 4, 5, 6, 8, 11, 15, 20, 30, 45, 60, 90, 120]
HISTORY = [5, 10, 30, 60, 90, 120, 150, 180]


def far(windows, certain, radius):
    left = np.searchsorted(certain, windows - radius)
    right = np.searchsorted(certain, windows + radius, side="right")
    return left == right


def prefix(values):
    return np.cumsum(np.r_[0, values], dtype=np.int64)


def candidates(whale, noise, rare, certain, t, length):
    """Return eligible moments and their row: -1 yardstick, 0 real, 1... moves."""
    n = len(whale)
    grid = np.arange(0, n, 5)
    grid = grid[far(grid * 12, certain, 8640)]
    days = np.arange(4, n // DAY - 3)
    shifted = (days[:, None] * DAY + t) % n
    rows, cols = np.nonzero(far(shifted * 12, certain, 17280))
    offset = length - 60
    m = np.r_[grid, t - offset, shifted[rows, cols] - offset]
    row = np.r_[np.full(len(grid), -1), np.zeros(len(t), dtype=int), rows + 1]
    good = (m >= 720) & (m + length <= n)
    m, row = m[good], row[good]
    missing = prefix(whale < 0)
    count = prefix(whale == 1)
    good = (missing[m + length] == missing[m - 720]) & (count[m] > count[m - 180])
    good &= rare[m + offset - 1]  # The alarm minute u is t - 1, also for yardsticks and moves.
    m, row = m[good], row[good]
    background = prefix(noise)
    before = background[m] - background[m - 180]
    after = background[m + length] - background[m]
    good = abs(180 * after - length * before) <= 30 * 180 * length
    m, row = m[good], row[good]
    gap = m - 1 - np.flatnonzero(whale == 1)[count[m] - 1]
    group = np.searchsorted(GAPS, gap, side="right")
    x = np.column_stack([np.ones(len(m)), *(count[m] - count[m - h] for h in HISTORY), before[good] / 1800, after[good] / (10 * length)])
    return m, row, group, x, count[m + length] - count[m]


def neighbors(sorted_forecasts, forecast):
    """Locate the closest 200 forecasts, expanding both edges to include ties."""
    # Slide the block right if the incoming forecast is closer than the outgoing one.
    y = sorted_forecasts
    start = np.searchsorted(y[:-200] + y[200:], 2 * forecast)
    radius = np.maximum(forecast - y[start], y[start + 199] - forecast)
    return np.searchsorted(y, forecast - radius), np.searchsorted(y, forecast + radius, side="right")


def match(row, group, x, actual):
    expected = np.zeros(len(row))
    variance = np.zeros(len(row))
    counted = np.zeros(len(row), dtype=bool)
    distributions = {}
    for g in range(len(GAPS) + 1):
        yard = np.flatnonzero((group == g) & (row < 0))
        test = np.flatnonzero((group == g) & (row >= 0))
        if len(yard) < 200 or not len(test):
            continue
        design = x[yard]
        beta = np.linalg.lstsq(design, actual[yard], rcond=None)[0]
        forecasts = np.rint(100 * (design @ beta)).astype(int)
        order = np.argsort(forecasts)
        values = actual[yard[order]]
        lo, hi = neighbors(forecasts[order], np.rint(100 * (x[test] @ beta)).astype(int))
        sums, squares = prefix(values), prefix(values**2)
        total, size = sums[hi] - sums[lo], hi - lo
        expected[test] = total / size
        variance[test] = ((squares[hi] - squares[lo]) * size - total**2) / size**2
        counted[test] = True
        for i in np.flatnonzero(row[test] == 0):
            distributions[test[i]] = np.bincount(values[lo[i] : hi[i]]) / size[i]
    return counted, expected, variance, distributions


def recovery(whale, laid, level, moments, length, weights):
    prior = moments[:, None] + np.arange(-180, 0)
    loudness = np.nanmedian(np.where(whale[prior] == 1, level[prior], np.nan), axis=1)

    def share(minutes):
        eligible = (whale[minutes] == 0) & (level[minutes] <= loudness[:, None])
        total = weights @ eligible.sum(axis=1)
        found = (eligible & (laid[minutes] == 1)).sum(axis=1)
        return float((weights @ found) / total) if total else 0

    return [share(moments[:, None] + np.arange(length)), share(prior)]


def score(whale, noise, level, laid, rare, certain, t, length):
    m, row, group, x, actual = candidates(whale, noise, rare, certain, t, length)
    counted, expected, variance, distributions = match(row, group, x, actual)
    real = np.flatnonzero(counted & (row == 0))
    heard = recovery(whale, laid, level, m[real], length, expected[real])
    h = heard[0] / heard[1] if heard[0] < heard[1] else 1
    if h < 1:
        counts = np.arange(length + 1)
        thinning = binom.pmf(counts[:, None], counts, h)
    observed = actual[real].sum()
    prob = np.ones(1)
    for i in real:
        dist = distributions[i]
        if h < 1:
            dist = thinning[: len(dist), : len(dist)] @ dist
        prob = np.convolve(prob, dist)[: observed + 1]
    p = min(float(prob.sum()), 1.0)

    def totals(values):
        return np.bincount(row[counted], weights=values[counted], minlength=1)

    means, variances = totals(expected), totals(variance)
    residuals = totals(actual) - means
    usable = variances[1:] > 0
    z = residuals[1:][usable] / np.sqrt(variances[1:][usable])
    spread = float(np.sqrt(np.mean(z**2))) if len(z) else None
    moved = None
    # Total variance of a binomial draw with a random number of trials.
    reduced_variance = h**2 * variances[0] + h * (1 - h) * means[0]
    if reduced_variance > 0:
        real_z = (observed - h * means[0]) / np.sqrt(reduced_variance)
        moved = (1 + np.count_nonzero(z <= real_z + 1e-9)) / (1 + len(z))
    ratio, bounds = None, None
    if means[0] > 0:
        ratio = float(observed / means[0])
        width = 1.96 * np.sqrt(variances[0]) / means[0] * max(1, spread or 0)
        bounds = [ratio - width, ratio + width]
    if len(real) < 12 or means[0] == 0 or variances[0] == 0:
        answer = "too few"
    elif min(heard) == 0 or min(heard) < 0.8 * max(heard):
        answer = "undecided"
    elif p <= 0.0125 and moved <= 0.0125:
        answer = "yes"
    elif bounds[0] > 0.7:
        answer = "no"
    else:
        answer = "undecided"
    return {
        "t": (m[real] + length - 60).tolist(),
        "encounters": len(real),
        "ratio": ratio,
        "interval": bounds,
        "p": p,
        "moved": moved,
        "moves": len(z),
        "spread": spread,
        "heard": heard,
        "answer": answer,
    }


def verdict(path):
    with np.load(path) as data:
        whale, noise, level, laid = (data[k] for k in ("whale", "noise", "level", "laid"))
        song = data["song"]
        windows = np.sort(data["orca_call"].astype(np.int64))
    assert len(whale) == len(noise) == len(level) == len(laid) == len(song) and len(whale) % DAY == 0
    counts = prefix(np.pad(song, (60, 0)))
    rare = counts[60:-1] - counts[:-61] < 72  # Before minute u, excluding u itself.
    windows = windows[rare[windows // 12]]
    certain = windows[4:][windows[4:] - windows[:-4] <= 720]
    t = certain[np.diff(certain, prepend=-8640) >= 8640] // 12 + 1
    return {str(q): score(whale, noise, level, laid, rare, certain, t, q * 60) for q in (1, 2)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["verdict"])
    parser.add_argument("files", nargs="+", type=Path)
    args = parser.parse_args()
    print(json.dumps({f.stem: verdict(f) for f in args.files}, indent=2, allow_nan=False))
