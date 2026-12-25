"""The short-pulse challenge on the same three file minutes as witness.py."""

from pathlib import Path
import sys

import numpy as np
import soundfile
from scipy.ndimage import maximum_filter1d
from scipy.signal import hilbert, sosfiltfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from witness import A, FS, G, SOS, cross, normalize, read, verify

BASE = 60 * FS * (A // (60 * FS) - 1)
B = 2000


def snippets(path):
    verify(path)
    first = A // (60 * FS) - 1
    levels = []
    with soundfile.SoundFile(path) as f:
        pieces = [read(f, i) for i in range(first, first + 3)]
        for i in range(first, first + 3):
            f.seek((60 * i - 1) * FS)
            x = sosfiltfilt(SOS, f.read(62 * FS).T[::-1].copy())
            y = abs(hilbert(x))[:, FS:-FS].reshape(4, 60, FS)
            levels.append(
                (y / np.maximum(np.median(y, -1, keepdims=True), 1e-7)).reshape(4, -1)
            )
    amp = np.concatenate(levels, 1)
    band = np.concatenate([chunk[1] for chunk in pieces], 1)
    marks = [np.concatenate([chunk[0][j] for chunk in pieces]) for j in range(4)]
    early = []
    for t in marks[0][abs(marks[0] - A) <= 60 * FS]:
        row = [t]
        for expected, data in zip((-40, -119, -155), marks[1:]):
            i, j = np.searchsorted(data, [t + expected - 19, t + expected + 20])
            if j - i == 1:
                row.append(data[i])
        if len(row) == 4 and min(cross(band, np.array(row) - BASE)) >= 0.6:
            early.append(row)
    early = np.array(early)
    second = np.setdiff1d(marks[0], early[:, 0])
    left, right = np.searchsorted(second, [early[:, 0] + 196, early[:, 0] + 391])
    idx = np.flatnonzero(left + 1 == right)
    unique = np.unique(left[idx], return_counts=True)
    idx = idx[np.isin(left[idx], unique[0][unique[1] == 1])]
    print("Aligned and short pairs", len(early), len(idx))
    return band, amp, early, idx, second[left[idx]]


def distances(g, q, floor):
    H = 70 if floor else 275
    p = -25 if floor else 25
    L = g * 1500 / FS
    d = q * 1500 / FS
    denom = L / (2 * H) - d / p
    if denom <= 0:
        return
    r = (H - p / 2 + d * d / (2 * p) - L * L / (4 * H)) / denom
    z = L * (2 * r + L) / (4 * H)
    if r <= abs(H - z) or r + d <= 0 or not 0 < z <= (345 if floor else H):
        return
    rho = np.sqrt(r * r - (H - z) ** 2)
    w = p * np.array([1, 3, 4])
    return (
        np.stack(
            [
                np.hypot(rho, H - z - w),
                np.hypot(rho, H + z - w),
                (np.hypot(rho, H + z - 3 * w) + 2 * (r + L)) / 3,
            ]
        )
        * FS
        / 1500
        - r * FS / 1500
    )


def trace(signal, t, wave, radius):
    data = signal[t - radius - 40 : t + radius + 41]
    windows = np.lib.stride_tricks.sliding_window_view(data, 81)
    return normalize(windows) @ normalize(wave)


def score(band, amp, early, later):
    shifts = FS * 0.025 * np.r_[0, -100:0, 1:101]
    hits = np.zeros((len(early), 3, 4, 201), dtype=bool)
    separate = np.zeros(len(early), dtype=bool)
    possible = np.zeros(len(early), dtype=bool)
    for i, (points, late) in enumerate(zip(early, later)):
        x, n = points[:2]
        g = late - x
        first, m, b = distances(g, n - x, False)
        depth = distances(g, n - x, True)
        possible[i] = depth is not None
        same = points[1:] - x + g
        prediction = np.stack([m, b, same, depth[1] if depth is not None else same])
        separate[i] = (
            all(abs(points[2:] - x - first[1:]) <= 0.002 * FS)
            & all(abs(m[1:] - b[1:]) > 0.004 * FS)
            & all(abs(m[1:] - same[1:]) > 0.004 * FS)
        )
        template = band[0, late - BASE - 40 : late - BASE + 41]
        period = 4 * FS
        for ch, t in enumerate(points[1:]):
            sig = band[ch + 1]
            power = maximum_filter1d(
                amp[ch + 1, x - BASE - period : x - BASE + period + 1], 9
            )
            q = trace(sig, x - BASE, template, period)
            pos = prediction[:, ch, None] + shifts + period
            grid = np.ceil(pos - 0.002 * FS).astype(int)[:, :, None] + np.arange(40)
            valid = grid <= pos[:, :, None] + 0.002 * FS
            hits[i, ch] = ((abs(q[grid]) >= 0.6) & (power[grid] >= 4) & valid).any(2)
            if x in (A, A + G):
                test = period + t - x + np.arange(98, 1124)
                print(
                    "Example, channel, first error ms, strongest secondary template anywhere 10 to 115 ms",
                    x,
                    3 - ch,
                    round((t - x - first[ch]) * 1000 / FS, 4),
                    round(max(abs(q[test])), 4),
                )
    for name, keep in (
        ("all", np.ones(len(early), dtype=bool)),
        ("separated", separate),
        ("floor", possible),
    ):
        for j, code in enumerate(("image", "submerged", "fixed", "floor")):
            if name != "floor" and j == 3:
                continue
            pair = hits[keep, 1:, j].all(1).sum(0)
            print(
                name,
                code,
                sum(keep),
                "far hits / median / maximum",
                pair[0],
                np.median(pair[1:]),
                max(pair[1:]),
            )


def pulses(band, events):
    early = events[~np.isin(events[:, 0], [A, A + G])]
    k = (early[:, 0] - A) // (10 * FS)
    for ch in range(4):
        trial = []
        gains = []
        fitted = []
        for block in sorted(set(k)):
            rows = early[k == block, ch] - BASE
            if len(rows) < 20:
                continue
            signals = band[ch]
            templates = normalize(signals[rows[:, None] + np.arange(-40, 41)])
            curves = np.stack(
                [trace(signals, t, s, B) for t, s in zip(rows, templates)]
            )
            peak = maximum_filter1d(abs(curves), 9, axis=1)
            delays = np.arange(98, 1124) if ch else np.arange(196, 391)
            lag = delays[peak[::2, B + delays].mean(0).argmax()]
            fitted.append(int(lag))
            offsets = lag + 25 * np.r_[0, -20:0, 1:21]
            held = peak[1::2, B + offsets]
            held[:, abs(offsets) < 90] = np.nan
            trial.extend(held)
            targets = signals[rows[1::2, None] + lag + np.arange(-44, 45)]
            windows = normalize(
                np.lib.stride_tricks.sliding_window_view(targets, 81, axis=1)
            )
            combos = abs(windows @ templates[1::2].T).max(axis=1)
            gains.append(np.mean(combos.diagonal()) > np.mean(combos))
        scores = np.array(trial)
        limit = np.isfinite(scores).sum(0)[1:] >= len(scores) * 0.8
        best = max(np.nanmean(scores[:, 1:][:, limit], axis=0))
        print(
            "Free fit channel, checks, mean, maximum control, bins above rotations, lags",
            4 - ch,
            len(scores),
            round(scores[:, 0].mean(), 6),
            round(best, 6),
            sum(gains),
            fitted,
        )


if __name__ == "__main__":
    x, env, events, selection, late = snippets(sys.argv[1])
    score(x, env, events[selection], late)
    pulses(x, events)
