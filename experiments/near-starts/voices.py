"""Rows of clicks of one voice, also where several whales click from nearly one direction (Blake Escarpment, ADEON).

    python3 voices.py scan CLICKS JOBS                 streams 13,075 recordings (285 GB, no sound is kept): loud clicks, their directions and cepstra
A row is linked by rhythm, loudness, direction and the spacing of the pulses inside the clicks. Detector and array: adeon/lander.py by @abarsegov, whale-minutes/listen.py by @lemonleks."""

import base64
import bisect
import csv
import datetime
import gzip
import hashlib
import io
import multiprocessing
import os
import pathlib
import sys

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ.setdefault(k, "1")
import numpy as np
import scipy.fft
from numba import njit

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / p) for p in ("whale-minutes", "adeon", "start-stop")]

FS, LOUD, MOST = 16000, 15.0, 25000  # samples a second, dB over the noise, loud clicks in a recording (above it is noise)
RECORDERS, TWIN = ("BLE2018-384", "BLE2019-705"), "20191028T143956Z"  # from then on the first recorder lay 90 m from the second
NFFT, NLAG = 4096, 8192
BINS = (lambda f: (f > 1800) & (f < 7400))(np.fft.rfftfreq(NFFT, 1 / FS))
LAGS = np.arange(NLAG // 2 + 1) / NLAG / (FS / NFFT) * 1e3  # ms
KEEP, FLOOR = (LAGS >= 2.2) & (LAGS <= 8.0), (LAGS > 5) & (LAGS < 10)
Q = LAGS[KEEP]
BEFORE, AFTER = 64, 224  # samples around a click: 14 ms after it at full weight
WINDOW = np.r_[np.ones(160), np.hanning(128)[64:]].astype("f4")
TOL, AGREE, SAME, SWING, WAY, SKIP, LEAST = 0.3, 1.0, 0.12, 6.0, 3.0, 0.7, 2.5
CLEAN, SHARE = 4.0, 0.6


def cepstra(x):
    """clicks x hydrophones x samples from BEFORE a click -> clicks x lags, over the median of 5 to 10 ms"""
    out = []
    for i in range(0, len(x), 300):
        w = x[i : i + 300, :, :AFTER].astype("f4") * WINDOW
        f = scipy.fft.rfft(w, NFFT, axis=2)[:, :, BINS]
        s = np.log(f.real**2 + f.imag**2 + 1e-12 * np.maximum((w**2).sum((1, 2)), 1e-30)[:, None, None])
        s = (s - s.mean(2, keepdims=True)) * np.hanning(BINS.sum()).astype("f4")
        c = np.abs(scipy.fft.rfft(s, NLAG, axis=2)).mean(1)
        out.append((c[:, KEEP] / np.median(c[:, FLOOR], 1, keepdims=True)).astype("f4"))
    return np.concatenate(out) if out else np.zeros((0, KEEP.sum()), "f4")


def peak(c):
    i = int(np.argmax(c))
    shift = 0.0
    if 0 < i < len(c) - 1 and (bend := c[i - 1] - 2 * c[i] + c[i + 1]) < 0:
        shift = 0.5 * (c[i - 1] - c[i + 1]) / bend
    return Q[0] + (i + shift) * (Q[1] - Q[0]), c[i]


# ---------------------------------------------------------------- sound


def table(x, cal):
    """Loud clicks of a piece of sound: time, dB, direction, cepstrum"""
    import lander
    import length
    from scipy import signal

    d, u = lander.directions(lander.usable(lander.detect(x, thr=6.0)[0]), cal, 0)
    k = np.round(d[:, 0] * FS).astype(int)
    g = (d[:, 1] >= LOUD) & (d[:, 0] > 0.05) & (k > 200) & (k < x.shape[1] - 1344)
    d, u, k = d[g], u[g], k[g]
    if not 5 <= len(d) <= MOST:
        return dict(t=np.zeros(0), snr=np.zeros(0, "f4"), u=np.zeros((0, 3), "f4"), c=np.zeros((0, KEEP.sum()), "f2"))
    y, c = signal.sosfiltfilt(length.SOS, x).astype("f4"), []
    for i in range(0, len(k), 1000):
        w = y[:, k[i : i + 1000, None] + np.arange(-BEFORE, AFTER)].transpose(1, 0, 2)
        c.append(cepstra(w / np.abs(w).max((1, 2), keepdims=True) * 32000).astype("f2"))
    return dict(t=d[:, 0], snr=d[:, 1].astype("f4"), u=u.astype("f4"), c=np.concatenate(c))


def recordings():
    """Within three hours of hunting clicks (#2069) or of hours that JASCO marked for sperm whales, as in T-3099 and T-3213"""
    import inputs

    when = lambda s: datetime.datetime.strptime(s, "%Y%m%dT%H%M%SZ").timestamp()
    lines = [v.split()[:2] for v in gzip.decompress((HERE.parent / "start-stop/inputs-recordings.txt.gz").read_bytes()).decode().splitlines()]
    with (HERE.parent / "adeon-codas-hours.csv").open() as f:
        marked = [datetime.datetime.fromisoformat(r["hour"]).timestamp() for r in csv.DictReader(f) if r["site"] == "BLE"]
    out = []
    with (HERE.parent / "start-stop/inputs.csv").open() as f:
        folders = {r["recorder"]: r["folder"] for r in csv.DictReader(f) if r["recorder"] in RECORDERS}
    for recorder, folder in folders.items():
        sure = sorted([when(n.split(".")[1]) for r, n in lines if r == recorder] + marked + [t + 59 * 60 for t in marked])
        for name, files in sorted(inputs.listing(folder).items()):
            stamp = name.split(".")[1]
            i, t = bisect.bisect(sure, when(stamp)), when(stamp)
            if any(abs(sure[k] - t) <= 3 * 3600 for k in (i - 1, i) if 0 <= k < len(sure)) and not (recorder == RECORDERS[0] and stamp >= TWIN):
                files = [v for v in files if v[0].endswith(".flac")] or files
                out.append((recorder, stamp, sorted(files, key=lambda v: len(v[0]))[0]))
    return out


def scan_one(job):
    import lander
    import listen
    import soundfile

    recorder, stamp, (name, md5, _), out = job
    target = pathlib.Path(out) / f"{recorder}_{stamp}.npz"
    if target.exists():
        return ""
    try:
        b = lander.fetch(name)
        if base64.b64encode(hashlib.md5(b).digest()).decode() != md5:
            raise ValueError("not the file of the list")
        x, rate = soundfile.read(io.BytesIO(b), dtype="float32", always_2d=True)
        if rate != FS or x.shape[1] != 4:
            raise ValueError(f"{x.shape} at {rate} Hz")
        part = target.with_suffix(".part.npz")
        np.savez(part, **table(x.T, listen.array(recorder, stamp)))
        os.replace(part, target)
        return ""
    except Exception as e:  # written down and tried again at the next start
        return f"{recorder} {stamp} {e!r}"


# ---------------------------------------------------------------- rows


@njit(cache=True)
def link(t, s, u, p, alive, way):
    """The best chain: one point a click and one more if the spacing agrees with that of the click before, less the unevenness. One lost click is allowed"""
    n, most = len(t), 120
    val, back, frm, gap, num = np.zeros((n, most)), np.full((n, most), -1), np.full((n, most), -1), np.zeros((n, most)), np.zeros(n, np.int64)
    top, tj, tk, two = 0.0, -1, -1, np.log(2.0)
    for j in range(n):
        if not alive[j]:
            continue
        i = j - 1
        while i >= 0 and t[j] - t[i] <= 1.0 and num[j] < most - 1:
            dt = t[j] - t[i]
            if alive[i] and dt >= 0.05 and abs(s[i] - s[j]) <= SWING and (u[i] * u[j]).sum() > way:
                w, g = 1 + (AGREE if abs(p[i] - p[j]) < SAME else 0.0), np.log(dt)
                b1, h1, b2, h2 = w - 1, -1, -1.0, -1
                for k in range(num[i]):
                    d = g - gap[i, k]
                    if abs(d) < 0.6 and dt <= 0.5 and val[i, k] + w - 0.5 * (d / TOL) ** 2 > b1:
                        b1, h1 = val[i, k] + w - 0.5 * (d / TOL) ** 2, k
                    if abs(d - two) < 0.3 and val[i, k] + w - SKIP - 0.5 * ((d - two) / TOL) ** 2 > b2:
                        b2, h2 = val[i, k] + w - SKIP - 0.5 * ((d - two) / TOL) ** 2, k
                for b, h, less, use in ((b1, h1, 0.0, dt <= 0.5), (b2, h2, two, h2 >= 0 and b2 > 0)):
                    if use:
                        k = num[j]
                        val[j, k], back[j, k], frm[j, k], gap[j, k] = b, h, i, g - less
                        num[j] += 1
                        if b > top:
                            top, tj, tk = b, j, k
            i -= 1
    r = []
    if tj >= 0:
        j, k = tj, tk
        r.append(j)
        while True:
            i, h = frm[j, k], back[j, k]
            r.append(i)
            if h < 0:
                break
            j, k = i, h
    return top, r


def rows(z, seed=0):
    t, s, u, c = z["t"].astype(float), z["snr"].astype(float), z["u"].astype(float), z["c"].astype("f4")
    if len(t) < 5:
        return []
    keep = []
    for i in range(len(t)):  # later pulses and near reflections of a click
        if not any(t[i] - t[j] <= 0.02 and u[i] @ u[j] > np.cos(np.radians(8)) and s[i] <= s[j] + 6 for j in keep[-4:]):
            keep.append(i)
    t, s, u, c = t[keep], s[keep], u[keep], c[keep]
    if seed:
        rng, block = np.random.default_rng(seed), (t // 20).astype(int)
        c = c.copy()
        for b in np.unique(block):
            i = np.flatnonzero(block == b)
            c[i] = c[rng.permutation(i)]
    own, out = np.array([peak(v)[0] for v in c]), []
    for part in np.split(np.arange(len(t)), np.flatnonzero(np.diff(t) > 1.0) + 1):
        alive = np.ones(len(part), bool)
        while alive.sum() >= 5:
            top, r = link(t[part], s[part], u[part], own[part], alive, np.cos(np.radians(WAY)))
            if top < LEAST:
                break
            r = np.array(r[::-1])
            if len(r) < 5:
                alive[r[0]] = False
                continue
            alive[r] = False
            r = part[r]
            if np.median(np.diff(t[r])) > 0.35 or len(r) > 20:
                continue
            m, way = c[r].mean(0), u[r].mean(0)
            spacing, high = peak(m)
            clean = np.mean(abs(own[r] - spacing) < SAME) >= SHARE and high >= CLEAN
            out.append(dict(t=t[r], spacing=spacing, high=high, clean=bool(clean), cepstrum=m, way=way / np.linalg.norm(way), loud=float(np.median(s[r]))))
    return sorted(out, key=lambda r: r["t"][0])


def two(a, b):
    """Two whales, by the spacing of the pulses alone"""
    at = lambda r, s: r["cepstrum"][abs(Q - s) <= 0.07].max()
    apart = abs(a["spacing"] - b["spacing"]) > 0.2
    return a["clean"] and b["clean"] and apart and at(a, b["spacing"]) < 0.8 * a["high"] and at(b, a["spacing"]) < 0.8 * b["high"]


def echo(a, b):
    """The same rhythm once more"""
    a, b = a["t"], b["t"]
    best = max(int((np.abs(a[:, None] + d - b[None]).min(1) < 0.0015).sum()) for d in (b[:, None] - a[None]).ravel())
    return best >= max(4, 0.6 * min(len(a), len(b)))


def pairs(some, longest=10.0):
    """(earlier, later) rows of one recording that two whales side by side made, numbers in the list"""
    out = []
    for i, a in enumerate(some):
        for j in range(i + 1, len(some)):
            b = some[j]
            if b["t"][0] - a["t"][0] >= longest:
                break
            if np.degrees(np.arccos(np.clip(a["way"] @ b["way"], -1, 1))) < 4 and two(a, b) and not echo(a, b):
                out.append((i, j))
    return out


def rows_one(job):
    path, seed = job
    with np.load(path) as z:
        some = rows({k: z[k] for k in ("t", "snr", "u", "c")}, seed)
    return path.stem.split("_"), some, pairs(some)


def every(folder, jobs, seed=0):
    files = sorted(p for p in pathlib.Path(folder).glob("*Z.npz"))
    with multiprocessing.get_context("fork").Pool(int(jobs)) as pool:
        return pool.map(rows_one, [(p, seed) for p in files], chunksize=16)


if __name__ == "__main__":
    step, *rest = sys.argv[1:] or [""]
    if step == "scan" and len(rest) == 2:
        pathlib.Path(rest[0]).mkdir(parents=True, exist_ok=True)
        jobs, bad = [(*r, rest[0]) for r in recordings()], 0
        print(len(jobs), "recordings", flush=True)
        with multiprocessing.get_context("fork").Pool(int(rest[1])) as pool:
            for i, problem in enumerate(pool.imap_unordered(scan_one, jobs), 1):
                if problem:
                    bad += 1
                    print("PROBLEM", problem, flush=True)
                if i % 1000 == 0 or i == len(jobs):
                    print(i, "done,", bad, "problems", flush=True)
    else:
        sys.exit(__doc__)
