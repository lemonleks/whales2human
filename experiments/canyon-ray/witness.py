"""Self-contained check on one known pair. File sample numbers start at zero."""

import hashlib
import itertools
import sys
from pathlib import Path

import numpy as np
import soundfile
from scipy.signal import butter, find_peaks, hilbert, sosfiltfilt

FS = 9766
A = 23398064
G = 1797
SHA = "fcf510f028dc484a1fc26aa2b5a7434457010c63f1a5f205d110bdf2b7aaaeac"
SOS = butter(4, (1800, 4500), btype="bandpass", fs=FS, output="sos")
LENGTH = 13743


def verify(path):
    with open(path, "rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == SHA
    hdr = soundfile.info(path)
    assert (hdr.samplerate, hdr.channels, hdr.frames // FS, hdr.subtype) == (
        FS,
        4,
        LENGTH,
        "PCM_16",
    )


def read(f, minute):
    start = 60 * minute
    left = max(0, start - 1)
    end = min(start + 60, LENGTH)
    right = min(end + 1, LENGTH)
    f.seek(left * FS)
    array = f.read((right - left) * FS, always_2d=True).T[::-1].copy()
    band = sosfiltfilt(SOS, array, axis=1)
    env = abs(hilbert(band, axis=1))
    scale = np.maximum(np.median(env.reshape(4, -1, FS), axis=2), 1e-7)
    marks = []
    for i, (x, y) in enumerate(zip(array, env)):
        rails = np.flatnonzero((x <= -1) | (x >= 32767 / 32768))
        peaks = find_peaks(y, distance=196)[0]
        ticks = peaks + left * FS
        valid = (ticks >= max(1, start) * FS) & (ticks < min(end, LENGTH - 1) * FS)
        good = y[peaks] >= (6 if i == 0 else 4) * scale[i, peaks // FS]
        clean = np.searchsorted(rails, peaks - 196) == np.searchsorted(
            rails, peaks + 196, side="right"
        )
        live = x.reshape(-1, FS).any(1)[peaks // FS]
        marks.append(ticks[valid & good & clean & live])
    portion = slice((start - left) * FS, (end - left) * FS)
    return marks, band[:, portion], array[:, portion]


def normalize(samples):
    y = samples - samples.mean(-1, keepdims=True)
    denom = np.linalg.norm(y, axis=-1, keepdims=True)
    return np.divide(y, denom, out=np.zeros_like(y), where=denom > 0)


def cross(data, ticks):
    x = data[np.arange(4)[:, None], ticks[:, None] + np.arange(-44, 45)]
    windows = np.lib.stride_tricks.sliding_window_view(x[1:], 81, axis=-1)
    return abs(normalize(windows) @ normalize(x[0, 4:-4])).max(axis=1)


def exclusion(p, times, us, j):
    """Strict sign of a conservative lower bound. Exact integers, times in ticks."""
    x0, y0, u0, v0 = map(int, times)
    G0, U, V = [(q - x0) * 1_000_000 for q in (y0, u0, v0)]
    size = 1_000_000 * FS
    epsilon = int(us) * FS
    if G0 <= 2 * epsilon or (V - U - 2 * epsilon) * 3000 <= (3000 - 9 * p) * (
        G0 + 2 * epsilon
    ):
        return False
    for h, c, x, u in itertools.product(
        (250, 300), (1400, 1600), (-epsilon, epsilon), (U - epsilon, U + epsilon)
    ):

        def f(v, y):
            t = 2 * h * (v - y - u + x) * size + 9 * p * (y - x) * (size // 5)
            t += c * ((v - u) * (u + v - x - y) + (j - 1) * (v - y) ** 2)
            return 1400 * 2500 * t - (j - 1) * (51 * p * size) ** 2

        # Minimum on the boundary of the v,y rectangle, along each edge.
        for e in (-epsilon, epsilon):
            v, y = V + e, G0 + e
            edges = (
                (f(V - epsilon, y), f(V, y), f(V + epsilon, y)),
                (f(v, G0 - epsilon), f(v, G0), f(v, G0 + epsilon)),
            )
            for left, middle, right in edges:
                if min(left, right) <= 0:
                    return False
                a, b = left + right - 2 * middle, right - left
                if a > 0 and abs(b) <= 2 * a and 8 * a * middle <= b * b:
                    return False
    return True


def contrast(raw, ticks):
    f = np.fft.rfftfreq(96, 1 / FS)
    bands = ((2000 <= f) & (f < 3000), (4000 <= f) & (f < 4700))
    energy = []
    details = []
    for channel, t in zip(raw, ticks):
        centers = np.r_[t, np.linspace(200, len(channel) - 200, 400).astype(int)]
        x = channel[centers[:, None] + np.arange(-48, 48)] * np.hanning(98)[1:-1]
        power = abs(np.fft.rfft(x, axis=-1)) ** 2
        bins = power @ np.asarray(bands).T
        energy.append(bins[0] / (np.median(bins[1:], axis=0) + 1e-20))
        part = power[0, (f >= 1800) & (f < 4500)]
        details.append(
            (
                f[np.flatnonzero(f >= 1800)[0] + part.argmax()],
                np.convolve(part, np.ones(3), "valid").max() / part.sum(),
            )
        )
    db = 10 * np.log10(np.mean(energy[-2:], axis=0) + 1e-9)
    return db[0] - db[1], np.array(details)


def run(path):
    verify(path)
    minute = A // (60 * FS)
    base = 60 * (minute - 1) * FS
    with soundfile.SoundFile(path) as f:
        sets = [read(f, m) for m in range(minute - 1, minute + 2)]
    marks = [np.concatenate([row[0][j] for row in sets]) for j in range(4)]
    band = np.concatenate([row[1] for row in sets], axis=1)
    pupils = []
    for t in (A, A + G):
        (near,) = marks[1][abs(marks[1] - t) * 1500 <= FS * 25]
        found = [t]
        assert t in marks[0]
        for factor, channel in zip((1, 3, 4), marks[1:]):
            expected = t + factor * (near - t)
            (candidate,) = channel[abs(channel - expected) * 1000 <= 2 * FS]
            found.append(candidate)
        ticks = np.array(found)
        pupils.append(ticks)
        print("Observed times less first O", ticks - A)
        print("Waveform correlations", cross(band, ticks - base).round(6))
        value, stats = contrast(sets[1][2], ticks - 60 * minute * FS)
        print(
            "Lower minus upper dB",
            round(value, 3),
            "peak Hz and spectral shares",
            stats.round(3).tolist(),
        )
        (late,) = marks[0][(marks[0] - t >= 196) & (marks[0] - t <= 390)]
        w = band[0, t - base + np.arange(-40, 41)]
        y = band[0, late - base + np.arange(-44, 45)]
        fit = normalize(np.lib.stride_tricks.sliding_window_view(y, 81)) @ normalize(w)
        print(
            "Short O-only lag and signed match",
            late - t,
            round(fit[np.argmax(abs(fit))], 6),
        )
    x, y = pupils
    for k, p in enumerate((75, 100), 2):
        data = (x[0], y[0], x[k], y[k])
        for j in (1, 3):
            lo, hi = 0, 20001
            while hi > lo + 1:
                m = (lo + hi) // 2
                if exclusion(p, data, m, j):
                    lo = m
                else:
                    hi = m
            print(
                "Baseline, divisor, excluded at 4/5 ms, last excluded microsecond",
                p,
                j,
                *[int(exclusion(p, data, m, j)) for m in (4000, 5000)],
                lo,
            )
    anchors = marks[0][abs(marks[0] - A) <= 60 * FS]
    keep = np.ones(len(anchors), dtype=bool)
    where = [anchors]
    for offset, stream in zip(x[1:] - x[0], marks[1:]):
        left, right = np.searchsorted(
            stream, [anchors + offset - 19, anchors + offset + 20]
        )
        keep &= right - left == 1
        where.append(stream[left])
    coherent = np.array(
        [
            z[0]
            for z in np.column_stack(where)[keep]
            if min(cross(band, z - base)) >= 0.6
        ]
    )
    grid = np.r_[-100:0, 2:102]
    counts = []
    for delta in np.r_[0, -100:0, 1:101]:
        desired = A + grid * (G + delta)
        counts.append(
            sum(
                np.searchsorted(coherent, desired + 3)
                > np.searchsorted(coherent, desired - 2)
            )
        )
    print(
        "Coherent marks in two minutes, adjacent gaps equal to 1797 ticks",
        len(coherent),
        sum(np.diff(coherent) == G),
    )
    print(
        "Other occupied slots and nearby periods median/max",
        counts[0],
        np.median(counts[1:]),
        max(counts[1:]),
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]))
