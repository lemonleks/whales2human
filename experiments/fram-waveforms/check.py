"""Rebuild Wave 2 triggers and test pulse-specific waveform similarity."""
import csv
import hashlib
import io
from collections import defaultdict
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import soundfile as sf
from scipy.ndimage import median_filter
from scipy.signal import butter, find_peaks, sosfiltfilt

ROOT = Path(__file__).resolve().parents[1] / "midwater-three-ears"
URL = "https://storage.googleapis.com/noaa-passive-bioacoustic/fram/audio/fram_f5-17_sv1088/audio/"


def verified(name, digest):
    data = (ROOT / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(name)
    return data.decode().splitlines()


def recording(name, digest):
    with urlopen(URL + name, timeout=120) as response:
        data = response.read()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(name)
    x, rate = sf.read(io.BytesIO(data), 180 * 48000, dtype="int16")
    if rate != 48000 or x.shape != (180 * rate,):
        raise ValueError(name)
    sos = butter(4, [2000, 14000], btype="bandpass", fs=rate, output="sos")
    y = sosfiltfilt(sos, x.astype(float))
    level = np.log10(abs(y.reshape(-1, 48)).max(axis=1) + 1e-9)
    return y, level - median_filter(level, size=201)


def maxima(segment, templates):
    windows = np.lib.stride_tricks.sliding_window_view(segment, 192)
    norms = np.linalg.norm(windows, axis=1)
    scales = np.linalg.norm(templates, axis=1)
    if min(norms.min(), scales.min()) <= 0:
        raise ValueError("zero norm")
    direct = abs((windows / norms[:, None]) @ (templates / scales[:, None]).T).max(axis=0)
    # Independent convolution and running-energy normalization.
    sums = np.r_[0., np.cumsum(segment**2)]
    energy = np.sqrt(sums[192:] - sums[:-192])
    scores = [np.max(abs(np.correlate(segment, t)) / energy) / np.sqrt(t @ t)
              for t in templates]
    np.testing.assert_allclose(scores, direct, atol=1e-8, rtol=0)
    return direct.reshape(2, 3)


def score(y, centers, delay):
    pulses = y[centers[:, None] + np.arange(-96, 96)]
    scores = []
    for i, center in enumerate(centers[1:-1], 1):
        triplet = pulses[i-1:i+2]
        j = center + delay
        scores.append(maxima(y[j-336:j+336], np.vstack((triplet, triplet[:, ::-1]))))
    avg = np.mean(scores, axis=0)
    return np.column_stack((avg[:, 1], avg[:, [0, 2]].mean(axis=1)))


def main():
    hashes = verified("decisive_recordings.sha256",
                      "d09181f935c77bacbae6c3fd79b62ebd5a35ce0eb6a99f3ec9b6d472c3d43884")
    digests = {name: h for h, name in (s.split() for s in hashes if not s.startswith("#"))}
    rows = verified("test_windows_wave2.csv",
                    "7c3285de17338baa5fcce2029cdb33bb7c7866afd7e8dfce92a72a6242d8e3bd")
    days = defaultdict(list)
    last = None
    print("file_start t0 n_interior own1 adjacent1 own2 adjacent2 delta1 delta2 rev1 rev2")
    for row in csv.DictReader(rows):
        if row["real_rz"] != "1":
            continue
        name = row["file"]
        if name != last:
            y, level = recording(name, digests[name])
            last = name
        start = int(row["t0"]) * 1000
        peaks, _ = find_peaks(level[start:start+30000], height=.65, distance=260)
        centers = (start + peaks) * 48 + 24
        if len(peaks) != int(row["n_trig"]) or centers[0] < 96:
            raise ValueError(row)
        values = np.stack([score(y, centers, int(float(row[key]) * 48))
                           for key in ("lag1_ms", "lag2_ms")])
        delta = values[:, :, 0] - values[:, :, 1]
        days[row["date"]].append(delta.min(axis=0))
        print(name[-20:-5], row["t0"], len(peaks)-2,
              *(f"{v:.6f}" for v in np.r_[values[:, 0].ravel(), delta.T.ravel()]))
    means = np.array([np.mean(items, axis=0) for items in days.values()])
    print("date minimum_averaged reversed")
    for date, pair in zip(days, means):
        print(date, *pair.round(7))
    loo = (means.sum(axis=0) - means) / (len(days)-1)
    print("mean", *means.mean(axis=0), "positive", *(means > 0).sum(axis=0))
    print("omit one", *loo.min(axis=0), "to", *loo.max(axis=0))


if __name__ == "__main__":
    main()
