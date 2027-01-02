"""Measure arrivals directly on one native 16 kHz, 4-channel PCM minute."""

import hashlib
import itertools
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

FS = 16000
MINUTE = 60 * FS
FILTER = signal.butter(4, [2000, 7200], fs=FS, btype="bandpass", output="sos")
COLUMNS = "frame db rail kind x y z cc rms speed_lo speed_hi drift alt margin c44 c80 c96 e44 e80 e96 v44 v80 v96"
PAIRS = np.array(list(itertools.combinations(range(4), 2)))
I, J = PAIRS.T
M = np.eye(4)[J] - np.eye(4)[I]
LAG = np.arange(-288, 289) / 32
WINDOWS = [
    (-20, signal.windows.tukey(44, 0.5)),
    (-24, signal.windows.tukey(80, 0.5)),
    (-24, np.hanning(96)),
]


def geometry(station, stamp):
    # T-2986 calibration in metres and degrees. Zero-based channel 2 is the corner.
    if station == "A":
        lengths = [0.488, 0.490, 0.499]
        tilt, az = (18.2, 170.0) if stamp[:8] < "20191105" else (24.2, 178.0)
    else:
        assert station == "B"
        lengths = [0.487, 0.488, 0.504]
        tilt, az = 1.7, 125.0
    t, p = np.radians([tilt, az])
    up = np.array([np.sin(t) * np.cos(p), np.sin(t) * np.sin(p), np.cos(t)])
    east = np.cross([0, 1, 0], up)
    east /= np.linalg.norm(east)
    basis = np.column_stack([east, np.cross(up, east), up])
    xyz = np.zeros((4, 3))
    xyz[[1, 3, 0], :] = np.diag(lengths)
    return xyz @ basis


def validate_file(path, sha=None):
    if sha is not None:
        assert hashlib.sha256(Path(path).read_bytes()).hexdigest() == sha
    info = sf.info(path)
    assert info.channels == 4 and info.samplerate == FS and info.subtype == "PCM_24"
    return info.frames


def locate(x):
    y = np.diff(x, axis=0, prepend=x[:1])
    power = np.convolve(np.einsum("ij,ij->i", y, y), np.ones(12), "same")
    base = np.median(power[::8].reshape(60, -1), axis=1)
    if np.any(base <= 0):
        raise ValueError("silent second")
    floor = np.repeat(base, FS)
    k = signal.find_peaks(power, height=100 * floor, distance=80)[0]
    k = k[(k >= 128) & (k < MINUTE - 128)]
    db = 10 * np.log10(power[k] / floor[k])
    clipped = abs(x[k[:, None] + np.arange(-96, 97)]).max((1, 2)) >= 1 - 2**-23
    return y, k, db, clipped


def lags(w):
    # Zero pad beyond the correlation support. Evaluate the full real trigonometric
    # interpolant directly, including both endpoints at their single weights.
    n = 128 if w.shape[1] <= 64 else 256
    mag = np.linalg.norm(w, axis=1)
    spec = np.fft.rfft(w, n=n, axis=1)
    z = spec[:, :, J] * np.conjugate(spec[:, :, I])
    phase = np.exp(2j * np.pi / n * np.arange(n // 2 + 1)[:, None] * LAG[None, :]) * (
        2 / n
    )
    phase[[0, -1]] *= 0.5
    corr = (z.transpose(0, 2, 1) @ phase).real / np.maximum(
        (mag[:, I] * mag[:, J])[:, :, None], 1.0e-35
    )
    k = np.argmax(corr, axis=2)
    a = np.arange(len(w))[:, None]
    b = np.arange(6)[None, :]
    j = np.clip(k, 1, len(LAG) - 2)
    l = corr[a, b, j - 1]
    m = corr[a, b, j]
    r = corr[a, b, j + 1]
    d = np.divide(l - r, 2 * (l - 2 * m + r), where=2 * m > l + r, out=np.zeros_like(m))
    tau = LAG[k] + np.where(k == j, np.clip(d, -0.5, 0.5) / 32, 0.0)
    cc = corr[a, b, k]
    alt = np.max(np.where(abs(LAG - tau[:, :, None]) >= 1, corr, -np.inf), axis=-1)
    return tau, cc, alt


def front(w, coord):
    tau, cc, alt = lags(w)
    U = -FS * M @ coord
    u = np.linalg.solve(U.T @ U, U.T @ tau.T).T
    residual = np.sqrt(np.mean((u @ U.T - tau) ** 2, axis=1))
    norm = np.maximum(np.linalg.norm(u, axis=1), 1.0e-30)
    direction = u / norm[:, None]
    return np.column_stack(
        [direction, cc.min(1), residual, 1 / norm, alt.max(1), (cc - alt).min(1)]
    )


def summarize(x, station, stamp, first):
    assert x.shape == (MINUTE, 4) and x.dtype == np.float64
    coord = geometry(station, stamp)
    y, k, db, clip = locate(x)
    if not len(k):
        return []
    z = signal.sosfiltfilt(FILTER, x, axis=0)
    out = []
    for lo in range(0, len(k), 128):
        b = k[lo : lo + 128]
        result = []
        for a, (start, weight) in zip([y, y, z], WINDOWS):
            use = a[b[:, None] + start + np.arange(len(weight))] * weight[None, :, None]
            result.append(front(use, coord))
        f = np.stack(result, axis=1)
        u = f[:, 0, :3]
        v = f[:, :, :3]
        drift = np.degrees(
            np.arctan2(
                np.linalg.norm(np.cross(u[:, None], v), axis=2),
                np.sum(u[:, None] * v, axis=2),
            )
        ).max(1)
        cc = f[:, :, 3].min(1)
        rms = f[:, :, 4].max(1)
        vmin = f[:, :, 5].min(1)
        vmax = f[:, :, 5].max(1)
        valid = (vmin >= 1400) & (vmax <= 1600) & (~clip[lo : lo + 128])
        tests = [
            (valid & (cc >= c) & (rms <= e) & (drift <= t))
            for c, e, t in [(0.5, 0.25, 4.0), (0.65, 0.12, 2.0), (0.8, 0.12, 1.0)]
        ]
        level = np.sum(tests, axis=0)
        for j, t in enumerate(b):
            q = lo + j
            out.append(
                [
                    int(t + first),
                    float(db[q]),
                    int(clip[q]),
                    int(level[j]),
                    *u[j],
                    cc[j],
                    rms[j],
                    vmin[j],
                    vmax[j],
                    drift[j],
                    f[j, :, 6].max(),
                    f[j, :, 7].min(),
                    *f[j, :, 3:6].T.ravel(),
                ]
            )
    return out


def one(path, station, start_frame):
    f = Path(path).name.split(".")
    assert f[0] == {"A": "AMAR384", "B": "AMAR705"}[station]
    x, fs = sf.read(
        path, start=start_frame, frames=MINUTE, dtype="float64", always_2d=True
    )
    assert fs == FS
    return summarize(x, station, f[1], start_frame)
