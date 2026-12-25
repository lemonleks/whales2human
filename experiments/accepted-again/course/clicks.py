"""Steps 1-3 of the plan: from audio to a table of clicks with delays.

    python clicks.py LIST.csv AUDIO_DIR CLICK_DIR --match ble/adeon_ble_amar705

One small .npz per recording: time, height over the floor (dB), three delays
(channels 2, 3, 4 against 1), worst closure sum and spectral centroid. Clicks
from 11 dB up and with any closure are kept in the file, so that the filters of
the plan (14 dB, 30 microseconds) can be changed or switched off later.
"""
import argparse, csv, os, pathlib, re, sys, time
os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np
import soundfile as sf
from concurrent.futures import ProcessPoolExecutor, as_completed
from scipy.fft import rfft, ifft, next_fast_len
from scipy.ndimage import maximum_filter1d

PAIRS = [(1, 0), (2, 0), (3, 0), (2, 1), (3, 1), (3, 2)]      # delay = arrival at i minus arrival at j
DESIGN = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1], [-1, 1, 0], [-1, 0, 1], [0, -1, 1]], float)
SOLVE = np.linalg.pinv(DESIGN)                                 # six delays -> three (least squares)
CLOSURE = [(0, 1, 3), (0, 2, 4), (1, 2, 5), (3, 4, 5)]         # b - a - c = 0 for these rows
LOWEST_DB = 11.0


def band(fs):
    return (2000.0, 7500.0) if fs == 16000 else (2000.0, 3800.0)


def filtered(x, fs):
    """Zero-phase band-pass in the frequency domain; returns the analytic signal."""
    n = next_fast_len(len(x) + fs)
    f = np.arange(n // 2 + 1) * fs / n
    lo, hi = band(fs)
    gain = 1 / (1 + (lo / np.maximum(f, 1.0)) ** 16) / (1 + (f / hi) ** 60)
    gain[0] = 0
    spec = np.zeros(n, np.complex128)
    spec[:n // 2 + 1] = 2 * rfft(x, n) * gain
    return ifft(spec, overwrite_x=True)[:len(x)]


def floor_of(env, fs):
    """Running median over 10 s, taken every second on every 16th sample."""
    small = env[::16]; rate = fs / 16
    centre = np.arange(0.5, len(env) / fs, 1.0)
    med = [np.median(small[max(0, int((c - 5) * rate)):int((c + 5) * rate)]) for c in centre]
    return np.interp(np.arange(len(env)) / fs, centre, med)


def delays(win, fs):
    """win: clicks x 4 x samples. Peak of the cross-correlation, on a 16 times finer grid plus a parabola."""
    n = win.shape[2]; nfft = 2 * n
    spec = np.fft.rfft(win, nfft, axis=2)
    step = 1 / 16
    lags = np.arange(-round(0.0006 * fs / step), round(0.0006 * fs / step) + 1) * step
    k = np.arange(nfft // 2 + 1)
    wave = np.exp(2j * np.pi * np.outer(k, lags) / nfft)
    out = np.full((len(win), 6), np.nan)
    for c, (i, j) in enumerate(PAIRS):
        cross = spec[:, i] * np.conj(spec[:, j])
        r = cross.real @ wave.real - cross.imag @ wave.imag
        m = r.argmax(1); ok = (m > 0) & (m < len(lags) - 1); row = np.arange(len(r))[ok]; m = m[ok]
        a, b, d = r[row, m - 1], r[row, m], r[row, m + 1]
        bend = a - 2 * b + d
        shift = np.where(bend < 0, 0.5 * (a - d) / np.where(bend < 0, bend, -1), 0)
        out[row, c] = (lags[m] + shift * step) / fs
    return out


def table(x, fs):
    """x: samples x 4."""
    half = int(0.002 * fs)
    sound = np.empty(x.shape, np.float32); env = np.zeros(len(x))
    for c in range(4):
        z = filtered(x[:, c].astype(float), fs)
        sound[:, c] = z.real; env += np.abs(z) / 4
    floor = np.maximum(floor_of(env, fs), 1e-12)
    top = maximum_filter1d(env, 2 * int(0.005 * fs) + 1)
    at = np.flatnonzero((env >= top) & (env > floor * 10 ** (LOWEST_DB / 20)))
    at = at[(at >= half) & (at < len(x) - half)]
    names = ("t", "db", "d", "closure", "centroid")
    if len(at) == 0:
        return dict(zip(names, (np.zeros(0), np.zeros(0), np.zeros((0, 3)), np.zeros(0), np.zeros(0))))
    d, closure, centroid = [], [], []
    freq = np.fft.rfftfreq(2 * half, 1 / fs)
    for part in np.array_split(at, len(at) // 4000 + 1):
        win = sound[part[:, None] + np.arange(-half, half)].transpose(0, 2, 1).astype(float)
        tau = delays(win, fs)
        d.append(tau @ SOLVE.T)
        closure.append(np.max([np.abs(tau[:, a] + tau[:, c] - tau[:, b]) for a, b, c in CLOSURE], 0))
        power = (np.abs(np.fft.rfft(win, axis=2)) ** 2).sum(1)
        centroid.append(power @ freq / np.maximum(power.sum(1), 1e-300))
    return dict(t=at / fs, db=20 * np.log10(env[at] / floor[at]), d=np.concatenate(d),
                closure=np.concatenate(closure), centroid=np.concatenate(centroid))


def load(paths):
    """One four-channel file, or four one-channel files of equal length and start."""
    parts = [sf.read(p, dtype="float32", always_2d=True) for p in paths]
    if len({fs for _, fs in parts}) != 1 or len({len(x) for x, _ in parts}) != 1:
        raise ValueError(f"channels differ in rate or length: {paths}")
    x = np.concatenate([x for x, _ in parts], 1)
    if x.shape[1] != 4:
        raise ValueError(f"not four channels: {paths}")
    return x, parts[0][1]


def recordings(files):
    """Group the files of a list into recordings: {name: [paths in channel order]}."""
    groups = {}
    for f in files:
        recorder, middle, stamp = re.fullmatch(r"(AMAR\d+)(\.[^.]+)?\.(\d{8}T\d{6})Z\.flac", f.split("/")[-1]).groups()
        groups.setdefault(f"{recorder}.{stamp}", []).append(((middle or "")[1:2], f.split("/")[-1]))
    return {k: [f for _, f in sorted(v)] for k, v in sorted(groups.items())}


def one(name, paths, out):
    x, fs = load(paths)
    got = table(x, fs)
    np.savez_compressed(out / f"{name}.npz", fs=fs, seconds=len(x) / fs, **got)
    return name, len(got["t"]), int(((got["db"] >= 14) & (got["closure"] < 30e-6)).sum())


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("list"); p.add_argument("audio"); p.add_argument("out"); p.add_argument("--match", default="")
    p.add_argument("--first", type=int, default=0, help="only so many recordings")
    a = p.parse_args(); began = time.time()
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    groups = recordings([r["file"] for r in csv.DictReader(open(a.list)) if a.match in r["file"]])
    for name, files in groups.items():
        if len(files) not in (1, 4):
            sys.exit(f"{name}: {len(files)} channel files")
    todo = [(k, [str(pathlib.Path(a.audio) / f) for f in v]) for k, v in groups.items() if not (out / f"{k}.npz").exists()]
    todo = todo[:a.first] if a.first else todo
    with ProcessPoolExecutor(3) as pool:
        for job in as_completed([pool.submit(one, k, v, out) for k, v in todo]):
            print(*job.result(), flush=True)            # name, clicks from 11 dB, clicks passing 14 dB and closure
    print(f"{len(list(out.glob('*.npz')))} tables for {len(groups)} recordings, {time.time() - began:.0f} s")
