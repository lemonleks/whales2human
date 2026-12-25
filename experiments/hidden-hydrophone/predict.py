"""Select and predict using only corner and horizontal waveforms."""

from hashlib import sha256
from pathlib import Path
import sys
import csv
import numpy as np
from scipy.signal import butter, find_peaks, sosfiltfilt
import soundfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from inputs import recordings  # noqa:E402

FS = 16000
C = 1500.0
K = 0.5 * FS / C
COS = np.cos(np.deg2rad(5))
BAND = butter(4, [2000, 7400], fs=FS, btype="bandpass", output="sos")


def filtered(path, selected):
    data = soundfile.read(path)[0][:, selected].T.copy()
    return sosfiltfilt(BAND, data, axis=1)


def detect(x):
    values = np.abs(x)
    threshold = 12 * np.array(
        [np.median(values[i : i + FS]) for i in range(0, len(x), FS)]
    )
    idx = find_peaks(values, distance=320)[0]
    return idx[
        (idx >= 80)
        & (idx + 80 < len(x))
        & (values[idx] > 0)
        & (values[idx] >= threshold[idx // FS])
    ]


def lead(corner, arm, t):
    center = t[:, None] + np.arange(-16, 32)
    reference = corner[center]
    norm = (reference**2).sum(1)
    scores = []
    for delta in range(-8, 9):
        other = arm[center + delta]
        scale = np.sqrt(norm * (other**2).sum(1))
        scores.append(
            np.divide(
                (reference * other).sum(1), scale, out=np.zeros(len(t)), where=scale > 0
            )
        )
    scores = np.stack(scores, axis=1)
    i = scores.argmax(1)
    a, b, c = (scores[np.arange(len(t)), np.clip(i + d, 0, 16)] for d in [-1, 0, 1])
    denom = 2 * (a + c - 2 * b)
    shift = np.divide(
        a - c, denom, out=np.zeros(len(t)), where=(denom != 0) & (i > 0) & (i < 16)
    )
    return 8 - i - np.clip(shift, -0.5, 0.5), (b >= 0.65) & (abs(i - 8) <= 6), b


def direction(corner, x, y):
    peaks = detect(corner)
    dx, a, _ = lead(corner, x, peaks)
    dy, b, _ = lead(corner, y, peaks)
    vec = np.column_stack((dx, dy))
    hor = np.linalg.norm(vec, axis=1)
    keep = a & b & (hor / K >= 0.2) & (hor / K <= 1.08)
    return (
        len(peaks),
        peaks[keep],
        vec[keep] / hor[keep, None],
        np.sqrt(np.maximum(0.0, 1 - (hor[keep] / K) ** 2)),
    )


def repeated(t, unit):
    lo = np.searchsorted(t, t + 480)
    hi = np.searchsorted(t, t + 7200, side="right")
    ii = np.repeat(np.arange(len(t)), hi - lo)
    jj = np.arange(len(ii)) + np.repeat(
        lo - np.r_[0, np.cumsum(hi - lo)[:-1]][: len(t)], hi - lo
    )
    close = np.sum(unit[ii] * unit[jj], axis=1) >= COS
    i, j = ii[close], jj[close]
    early = t[i]
    lag = t[j] - early
    supports = []
    left = np.searchsorted(early, early - 5 * FS)
    right = np.searchsorted(early, early + 5 * FS, side="right")
    for k in range(len(i)):
        s = slice(left[k], right[k])
        ok = (i[s] != i[k]) & (i[s] != j[k]) & (j[s] != i[k]) & (j[s] != j[k])
        ok &= 250 * np.abs(lag[s] - lag[k]) <= 4000 + np.abs(early[s] - early[k])
        ok &= (unit[i[s]] @ unit[i[k]]) >= COS
        supports.append(len(np.unique(i[s][ok])))
    used = set()
    links = []
    for k, n in sorted(enumerate(supports), key=lambda item: -item[1]):
        if n >= 4 and i[k] not in used and j[k] not in used:
            links.append((i[k], j[k], n))
            used.update([i[k], j[k]])
    return len(ii), len(i), sum(n >= 4 for n in supports), sorted(links)


def change(u, g, depth):
    d = C * g / (2 * depth)
    return K * ((u * (1 + d * d) + 2 * d) / (1 + d * d + 2 * d * u) - u)


def run(folder, out):
    with out.open("x", newline="") as f:
        log = csv.writer(f, lineterminator="\n")
        log.writerow(["file", "H", "a", "b", "support", "u", "w", "mirror", "free"])
        for path, h, _ in recordings(folder):
            corner, x, y = filtered(path, [2, 1, 3])
            n, t, unit, sine = direction(corner, x, y)
            total, az, support, links = repeated(t, unit)
            print(
                path.name,
                "peaks qualified combinations bearing supported assigned",
                n,
                len(t),
                total,
                az,
                support,
                len(links),
                flush=True,
            )
            for i, j, m in links:
                u, w = sine[i], sine[j]
                log.writerow(
                    [
                        path.name,
                        h,
                        t[i],
                        t[j],
                        m,
                        u,
                        w,
                        change(u, (t[j] - t[i]) / FS, h),
                        K * (w - u),
                    ]
                )
    print(sha256(out.read_bytes()).hexdigest(), out.name)


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]))
