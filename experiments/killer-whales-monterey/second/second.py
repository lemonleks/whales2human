"""Independent Monterey score from the written plan, without the call overlay check.

Run second.py verdict FILE.npz [FILE.npz ...]. Each archive holds minute arrays
whale (-1 missing), noise (tenths of dB), laid (1 found), and the zero-based
five-second window indices orca_call. Results use t even for question 2.

After the first version, the plan's 17,280-window exclusion sentence was
clarified: compare the moved rounded minute t times 12 with unrounded alarms.
"""

import argparse
import json
from functools import lru_cache
from pathlib import Path

import numpy as np

DAY = 1440
GAPS = [1, 2, 3, 4, 5, 6, 8, 11, 15, 20, 30, 45, 60, 90, 120]


def far(windows, certain, radius):
    left = np.searchsorted(certain, windows - radius)
    right = np.searchsorted(certain, windows + radius, side="right")
    return left == right


def prefix(values):
    return np.cumsum(np.r_[0, values], dtype=np.int64)


def features(whale, noise, length):
    """Index moments by class and preceding count; -1 means ineligible."""
    key = np.full(len(whale), -1, dtype=np.int32)
    actual = np.zeros(len(whale), dtype=np.int16)
    missing = prefix(whale < 0)
    m = np.flatnonzero(missing[180 + length :] == missing[: -180 - length]) + 180
    count = prefix(whale == 1)
    before = count[m] - count[m - 180]
    m = m[before > 0]
    before = before[before > 0]
    actual[m] = count[m + length] - count[m]
    gap = m - 1 - np.flatnonzero(whale == 1)[count[m] - 1]
    level = prefix(noise)
    # Integer arithmetic keeps exact half-dB ties, rounded toward +infinity.
    delta = (level[m + length] - level[m]) * 180 - (level[m] - level[m - 180]) * length
    db = (delta + 900 * length) // (1800 * length)
    group = (db + 3) * 16 + np.searchsorted(GAPS, gap, side="right")
    ok = abs(db) <= 3
    key[m[ok]] = group[ok] * 181 + before[ok]
    return key, actual


def yardsticks(key, actual, certain, length):
    grid = np.flatnonzero(key[::5] >= 0) * 5
    grid = grid[far(grid * 12, certain, 8640)]
    hist = np.zeros((112 * 181, length + 1), dtype=np.int32)
    np.add.at(hist, (key[grid], actual[grid]), 1)
    hist = hist.reshape(112, 181, length + 1)
    totals = hist.sum(axis=2)
    valid = np.r_[np.repeat(totals.sum(axis=1) >= 200, 181), False]
    key[~valid[key]] = -1

    @lru_cache(None)
    def distribution(code):
        group, x = divmod(code, 181)
        distances = abs(np.arange(181) - x)
        by_distance = np.bincount(distances, weights=totals[group])
        d = np.searchsorted(by_distance.cumsum(), 200)
        freq = hist[group, max(0, x - d) : x + d + 1].sum(axis=0)
        return freq / freq.sum()

    return distribution


def chance(codes, observed, distribution):
    # All counts are nonnegative: mass above the observed sum never returns.
    prob = np.ones(1)
    for code in codes:
        prob = np.convolve(prob, distribution(code))[: observed + 1]
    return float(prob.sum())


def interval(t, observed, expected):
    starts = np.r_[0, 1 + np.flatnonzero(np.diff(t) >= 4320)]
    n = len(starts)
    draws = np.random.default_rng(20261224).integers(0, n, (20000, n))
    num = np.add.reduceat(observed, starts)[draws].sum(axis=1)
    den = np.add.reduceat(expected, starts)[draws].sum(axis=1)
    return n, np.quantile(num / den, [0.025, 0.975]).tolist()


def score(whale, laid, noise, certain, encounters, length):
    key, actual = features(whale, noise, length)
    distribution = yardsticks(key, actual, certain, length)
    offset = length - 60
    all_t = (encounters + 11) // 12
    m = all_t - offset
    keep = (m >= 0) & (m < len(key)) & (key[m % len(key)] >= 0)
    m = m[keep]
    t = all_t[keep]
    if not len(t):
        return {"t": [], "encounters": 0, "visits": 0, "heard": [0, 0], "answer": "too few"}
    codes = key[m].tolist()
    observed = actual[m]
    expected = np.array([distribution(c) @ np.arange(length + 1) for c in codes])
    ratio = float(observed.sum() / expected.sum())
    visits, bounds = interval(t, observed, expected)
    p = chance(codes, observed.sum(), distribution)

    moves = below = 0
    for days in range(4, len(whale) // DAY - 3):
        shifted = (all_t + days * DAY) % len(whale)
        moments = shifted[far(shifted * 12, certain, 17280)] - offset
        moments = moments[moments >= 0]
        moments = moments[key[moments] >= 0]
        if len(moments):
            moves += 1
            below += chance(key[moments].tolist(), actual[moments].sum(), distribution) <= p + 1e-12
    moved = (below + 1) / (moves + 1)

    def recovery(start, stop):
        minutes = m[:, None] + np.arange(start, stop)
        quiet = minutes[whale[minutes] == 0]
        return float(laid[quiet].mean()) if quiet.size else 0

    during, before = recovery(0, length), recovery(-180, 0)
    if len(t) < 12:
        answer = "too few"
    elif p <= 0.0125 and moved <= 0.0125:
        answer = "yes" if during >= 0.8 * before else "undecided"
    elif bounds[0] > 0.7:
        answer = "no"
    else:
        answer = "undecided"
    return {
        "t": t.tolist(),
        "encounters": len(t),
        "visits": visits,
        "ratio": ratio,
        "interval": bounds,
        "p": p,
        "moved": moved,
        "moves": moves,
        "heard": [during, before],
        "answer": answer,
    }


def verdict(path):
    with np.load(path) as data:
        whale, laid, noise = data["whale"], data["laid"], data["noise"]
        windows = np.sort(data["orca_call"].astype(np.int64))
    assert len(whale) == len(laid) == len(noise) and len(whale) % DAY == 0
    certain = windows[2:][windows[2:] - windows[:-2] <= 720]
    encounters = certain[np.diff(certain, prepend=-8640) >= 8640]
    return {str(q): score(whale, laid, noise, certain, encounters, q * 60) for q in (1, 2)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["verdict"])
    parser.add_argument("files", nargs="+", type=Path)
    args = parser.parse_args()
    print(json.dumps({f.stem: verdict(f) for f in args.files}, indent=2, allow_nan=False))
