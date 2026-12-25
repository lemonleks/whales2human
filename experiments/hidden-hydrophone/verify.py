"""Rebuild candidate pairs and mast errors without importing the scoring code."""

from collections import defaultdict
from pathlib import Path
import csv
import sys

import numpy as np
from scipy.signal import butter, find_peaks, sosfiltfilt
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from inputs import recordings  # noqa:E402

K = 16 / 3


def offsets(waves, idx):
    measure = []
    admitted = []
    ts = idx[:, None] + np.arange(-16, 32)
    x = waves[2, ts]
    ref = x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-30)
    for arm in [1, 3, 0]:
        stack = np.lib.stride_tricks.sliding_window_view(waves[arm], 48)[
            idx[:, None] + np.arange(-24, -7)
        ]
        y = stack / np.maximum(np.linalg.norm(stack, axis=2, keepdims=True), 1e-30)
        cc = np.einsum("ab,acb->ac", ref, y)
        best = np.argmax(cc, axis=1)
        jj = np.arange(len(idx))
        middle = cc[jj, best]
        high = cc[jj, np.minimum(best + 1, 16)]
        low = cc[jj, np.maximum(best - 1, 0)]
        denom = 2 * middle - high - low
        delta = np.divide(
            0.5 * (high - low),
            denom,
            out=np.zeros_like(middle),
            where=(denom != 0) & (best > 0) & (best < 16),
        )
        measure.append(8 - (best + delta.clip(-0.5, 0.5)))
        admitted.append((middle >= 0.65) & (2 <= best) & (best <= 14))
    return np.array(measure), np.array(admitted)


def restore(waves):
    x = np.abs(waves[2])
    t = find_peaks(x, distance=320)[0]
    scale = np.repeat(
        [12 * np.quantile(x[j : j + 16000], 0.5) for j in range(0, len(x), 16000)],
        16000,
    )
    t = t[(t >= 80) & (t < len(x) - 80) & (x[t] >= scale[t]) & (x[t] > 0)]
    (dx, dy, z), (gx, gy, gz) = offsets(waves, t)
    h = np.hypot(dx, dy) / K
    valid = gx & gy & (h <= 1.08) & (h >= 0.2)
    bearing = np.arctan2(dy, dx)

    def gap(phi):
        return np.abs((phi + np.pi) % (2 * np.pi) - np.pi) <= np.pi / 36

    ii, jj = [], []
    for a in np.flatnonzero(valid):
        b = np.arange(a + 1, np.searchsorted(t, t[a] + 7201))
        b = b[valid[b] & ((t[b] - t[a]) >= 480) & gap(bearing[b] - bearing[a])]
        ii.extend([a] * len(b))
        jj.extend(b)
    i, j = np.array(ii, int), np.array(jj, int)
    dt = t[j] - t[i]
    rank = []
    for a, b, d in zip(i, j, dt, strict=True):
        sl = slice(
            np.searchsorted(t[i], t[a] - 80000), np.searchsorted(t[i], t[a] + 80001)
        )
        prev, late = i[sl], j[sl]
        different = (prev != a) & (prev != b) & (late != a) & (late != b)
        angle = gap(bearing[prev] - bearing[a])
        close = np.abs(dt[sl] - d) * 250 <= np.abs(t[prev] - t[a]) + 4000
        n = len(set(prev[angle & different & close]))
        if n >= 4:
            rank.append((-n, a, b))
    seen = set()
    for negative, a, b in sorted(rank):
        if a in seen or b in seen:
            continue
        seen.update((a, b))
        yield (
            (t[a], t[b]),
            (
                -negative,
                np.sqrt(max(0, 1 - h[a] ** 2)),
                np.sqrt(max(0, 1 - h[b] ** 2)),
                bool(gz[a] and gz[b]),
                z[b] - z[a],
            ),
        )


def run(folder, pairs):
    with pairs.open() as f:
        table = list(csv.DictReader(f))
    by_day = defaultdict(list)
    for file, H, _ in recordings(folder):
        data = sf.read(file, dtype="int32")[0].T / 2147483648
        filt = sosfiltfilt(
            butter(4, [0.25, 0.925], btype="bandpass", output="sos"), data
        )
        events = dict(restore(filt))
        ref = {(int(r["a"]), int(r["b"])): r for r in table if r["file"] == file.name}
        assert events.keys() == ref.keys()
        for (a, b), (n, u, w, good, observed) in events.items():
            row = ref[a, b]
            assert n == int(row["support"])
            D = 1500 * (b - a) / 16000
            R = (4 * H**2 - D**2) / (2 * D + 4 * H * u)
            horizontal = R * np.sqrt(max(0, 1 - u**2))
            elevation = np.arctan2(2 * H - R * u, horizontal)
            prediction = K * (np.sin(elevation) - u)
            assert abs(prediction - float(row["mirror"])) < 1e-7
            by_day[file.name[8:16]].append((good, observed, prediction, K * (w - u)))
    for day, rows in sorted(by_day.items()):
        mask, y, p, free = np.array(rows).T
        keep = mask > 0
        print(
            day,
            len(rows),
            sum(keep),
            *(
                f"{np.median(np.abs(y[keep] - v[keep])):.5f}"
                for v in (p, np.zeros_like(p), free)
            ),
        )


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]))
