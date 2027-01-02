"""Windowed reconstruction. No source IDs, track counts or individual sizes as input."""

import numpy as np
from scipy.signal import butter, sosfiltfilt, find_peaks
from scipy.spatial.distance import cdist


def prepare(x, fs):
    y = sosfiltfilt(
        butter(3, [3000, 20000], btype="bandpass", fs=fs, output="sos"), x, axis=0
    )
    width = round(0.00025 * fs)
    energy = np.convolve(y[:, 0] ** 2, np.ones(width) / width, "same")
    return y, energy


def detect(e, fs):
    peaks = find_peaks(e, height=100 * np.median(e), distance=0.006 * fs)[0]
    return peaks[(peaks >= 0.005 * fs) & (peaks < len(e) - 0.005 * fs)]


def center(e, t, fs):
    r = round(0.0015 * fs)
    return np.array([i - r + np.argmax(e[i - r : i + r + 1]) for i in t])


def delay(y, t, fs):
    half = round(0.001 * fs)
    lags = 100 if fs == 256000 else 6
    scale = 40 if fs == 256000 else 8
    v = np.correlate(
        y[t - half - lags : t + half + lags, 1], y[t - half : t + half, 0], "valid"
    )
    j = int(np.argmax(v))
    adjust = 0
    if 0 < j < len(v) - 1:
        a, b, c = v[j - 1 : j + 2]
        if a + c != 2 * b:
            adjust = (a - c) / (2 * (a + c - 2 * b))
    return (j - lags + adjust) * 1e6 / (fs * scale)


def features(y, fs, peaks):
    r = round(0.002 * fs)
    data = np.array([y[i - r : i + r, 0] for i in peaks])
    level = 10 * np.log10(np.mean(data**2, axis=1) + 1e-15) / 6
    power = np.abs(np.fft.rfft(data * np.hanning(2 * r))) ** 2
    freq = np.fft.rfftfreq(2 * r, 1 / fs)
    edges = np.array([3, 5, 7, 9, 12, 16, 20]) * 1000
    bands = np.array(
        [
            power[:, (freq >= left) & (freq < h)].sum(1)
            for left, h in zip(edges, edges[1:])
        ]
    ).T
    shape = np.sqrt(bands / np.maximum(bands.sum(1, keepdims=True), 1e-30)) / 0.25
    mono = np.column_stack((level, shape))
    out = {"L": level[:, None], "S": shape, "M": mono}
    if y.shape[1] == 2:
        lag = np.array([delay(y, i, fs) for i in peaks])
        out.update(
            D=lag[:, None],
            F=np.column_stack((mono, lag)),
            P=np.column_stack((mono, np.roll(lag, -1))),
        )
    return out


def medoids(x, d, exact):
    i, j = np.triu_indices(len(x), 1)
    cost = np.minimum(d[i], d[j]).sum(axis=1)
    best = int(np.argmin(cost))
    if exact and x.shape[1] == 1:
        # Many 1-D medians have identical mathematical cost. Recheck nearby
        # candidates as integers over a common binary denominator.
        v = [float(a).as_integer_ratio() for a in x[:, 0]]
        den = max(b for a, b in v)
        w = [a * (den // b) for a, b in v]
        near = np.flatnonzero(cost <= cost[best] + 1e-11 * max(1.0, cost[best]))

        def objective(k):
            a, b = w[i[k]], w[j[k]]
            return sum(min(abs(u - a), abs(u - b)) for u in w)

        best = min(near, key=objective)
    return i[best], j[best]


def split(x, exact=True):
    d = cdist(x, x)
    i, j = medoids(x, d, exact)
    g = (d[j] < d[i]).astype(int)
    # Index order is chronological. Two or more transitions mean overlap.
    one = np.zeros(len(g), int)
    if (
        min(np.bincount(g, minlength=2)) < 3
        or np.count_nonzero(np.diff(g)) < 2
        or d[i, j] < 1
    ):
        return one
    same = g[:, None] == g
    a = (d * same).sum(1) / (same.sum(1) - 1)
    b = (d * ~same).sum(1) / (~same).sum(1)
    sil = (b - a) / np.maximum(np.maximum(a, b), 1e-30)
    return g if sil.mean() >= 0.50 else one


def reconstruct(y, fs, t, peaks, exact=True):
    names = "LSMDFP" if y.shape[1] == 2 else "LSM"
    if len(t) > 50:
        return {k: None for k in names + "G"}
    if len(t) < 6:
        pred = {k: np.zeros(len(t), int) for k in names}
    else:
        pred = {k: split(x, exact) for k, x in features(y, fs, peaks).items()}
    pred["G"] = (
        np.cumsum(np.r_[0, np.diff(t) > 0.55 * fs]) if len(t) else np.array([], int)
    )
    return pred
