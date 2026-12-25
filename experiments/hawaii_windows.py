"""Post-score check suggested by @vezmenov on PR 433, comment 7898787395.

Compare a one-second lag to the lags of individual pulses. This is a
separate detector. The primary choice of pulses does not change.
"""

from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
import sys

import numpy as np
from scipy.signal import butter, correlate, sosfiltfilt
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hawaii_center import check, manifest  # noqa:E402

RATE = 500000
SOS = butter(4, [3000, 20000], btype="bandpass", fs=RATE, output="sos")
KEYS = (
    "1706_20170719_004046_861",
    "1706_20170718_224046_862",
    "1706_20170716_035021_568",
    "1706_20170714_170709_438",
    "1706_20170715_023939_308",
)


def peak(x, y, t, n, w):
    a = x[t - n : t + n]
    b = y[t - n - w : t + n + w]
    squares = np.cumsum(np.r_[0.0, b * b])
    r = correlate(b, a, mode="valid") / np.sqrt(
        np.maximum(1e-30, (a @ a) * (squares[2 * n :] - squares[: -2 * n]))
    )
    i = int(np.argmax(r))
    return i - w, float(r[i])


def run(folder, key):
    (row,) = [r for r in manifest() if r["filename"] == key + ".flac"]
    p = folder / row["filename"]
    check(p, row)
    stats = Counter()
    mixed = set()
    with sf.SoundFile(p) as f:
        assert f.samplerate == RATE and len(f) == RATE * 60 and f.channels == 6
        for block in range(12):
            a, b, c = sosfiltfilt(SOS, f.read(5 * RATE)[:, :3].T)
            energy = np.cumsum(np.r_[0.0, a * a])
            rms2 = energy[200:] - energy[:-200]
            for i in range(5):
                q = block * 5 + i
                lag, r = peak(b, c, i * RATE + RATE // 2, 247500, 340)
                same = abs(lag) <= 5
                stats["near_seconds"] += int(same)
                stats["630_670_us"] += int(315 <= lag <= 335)
                for j in range(4):
                    t0 = i * RATE + j * (RATE // 4)
                    lower = max(100, t0)
                    u = min(len(a) - 99, t0 + RATE // 4)
                    t = lower + int(np.argmax(rms2[lower - 100 : u - 100]))
                    if not 2500 <= t < len(a) - 2500:
                        continue
                    d, v = peak(a, b, t, 500, 350)
                    e, w = peak(a, c, t, 500, 700)
                    if v < 0.65 or not 125 <= abs(d) <= 330:
                        continue
                    stats["pulses"] += 1
                    stats["near_pulses"] += int(w >= 0.60 and abs(e - d) <= 40)
                    if w >= 0.60 and abs(e - d * 1.98 / 0.98) <= 40:
                        stats["spacing"] += 1
                        if same:
                            mixed.add(q)
                            stats["spacing_in_near_seconds"] += 1
                    if key == KEYS[0] and q == 3 and j == 3:
                        print("Example (s, samples, correlations)", t / RATE, d, e, v, w, lag, r)
    print(key, dict(stats), len(mixed), "seconds with both")


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    args = p.parse_args()
    for key in KEYS:
        run(args.folder, key)
