"""Arrivals in a stretch of sound, without the click finder, the trains and the clock lines of the tracker.

    python3 gcc.py SOUND OUT [WINDOW ...]     a window is FROM_TO, for example 2024-07-17T0830_2024-07-17T0845; without any: all of sample.csv

OUT/WINDOW.npz holds time (s of the day's clock), delay (ms), match (0 to 1), energy (dB over the middle of 10 s) of every arrival, and the clock."""
import csv, os, sys
from datetime import datetime, timezone
from multiprocessing import Pool

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

FS, HERE = 64000, os.path.dirname(os.path.abspath(__file__))
N, HOP, UP, LOUD, REACH = 512, 256, 8, 0.10, 1.7      # frame, step, finer lags, share of frames kept in every 10 s, ms
PING, HOPP, NEAR = 4096, 2048, 0.02                    # frame and step for the ping of the station; ms, width of its line
FAR = {"2024-07-17T1830": 3.4}                         # ms, reach where the line sits on another part of the ping, 1.6 ms off (seen after the first count)
utc = lambda s: datetime.strptime(s, "%Y-%m-%dT%H%M").replace(tzinfo=timezone.utc).timestamp()
name = lambda t: datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H%M")


def slots(window):
    a, b = window.split("_")
    return [name(t) for t in np.arange(utc(a), utc(b) + 1, 300)]


def frames(x, n, hop, at=None):
    v = sliding_window_view(x, n)[::hop] if at is None else sliding_window_view(x, n)[at]
    return np.fft.rfft(v * np.hanning(n).astype("f4"), axis=1).astype("c8")


def lags(X, Y, lo, hi, n, up, reach):
    """lag of the best match of two sets of spectra in a band, ms, positive if the second hydrophone hears it later; and the match"""
    f = np.fft.rfftfreq(n, 1 / FS)
    b = np.clip((f - lo + 300) / 300, 0, 1) * np.clip((hi + 300 - f) / 300, 0, 1)
    X, Y = X * b, Y * b
    m = int(reach / 1000 * FS * up)
    lag = np.arange(-m, m + 1)
    k = np.flatnonzero(b)
    E = np.exp(2j * np.pi * np.outer(k, lag) / (n * up)).astype("c8")
    c = ((np.conj(X[:, k]) * Y[:, k]) @ E).real / np.sqrt((abs(X[:, k]) ** 2).sum(1) * (abs(Y[:, k]) ** 2).sum(1) + 1e-20)[:, None]
    i = c.argmax(1)
    j, r = np.clip(i, 1, len(lag) - 2), np.arange(len(c))
    p, q, s = c[r, j - 1], c[r, j], c[r, j + 1]
    d = np.where(p - 2 * q + s < 0, 0.5 * (p - s) / np.minimum(p - 2 * q + s, -1e-9), 0)
    return (lag[j] + np.clip(d, -1, 1)) / FS / up * 1000, c[r, i]


def pings(x, y):
    """times and lags of the 3% of long frames that are loudest where the station's sonar sounds, 26.5 to 30.5 kHz. Lag from 8 to 24 kHz"""
    f = np.fft.rfftfreq(PING, 1 / FS)
    X, Y = frames(x, PING, HOPP), frames(y, PING, HOPP)
    e = (abs(X[:, (f > 26500) & (f < 30500)]) ** 2).sum(1)
    k = np.sort(np.argsort(e)[-int(0.03 * len(e)) :])
    X, Y = X[k] / np.median(abs(X), 0), Y[k] / np.median(abs(Y), 0)
    b = (f > 8000) & (f < 24000)
    c = np.fft.irfft(np.conj(X * b) * Y * b, PING * 4, axis=1)
    i = np.fft.fftshift(c, 1).argmax(1) - PING * 2
    return (k * HOPP + PING / 2) / FS, i / 4 / FS * 1000


def clock(L):
    """one straight line for all files of a window. A file may sit a whole multiple of 10 ms off it (beginnings are rounded in the archive).
    L: for every file its begin, times and lags of pings. Returns the slope, the level of every file at its begin, the share of pings on it"""
    t0, best = L[0][0], None
    M = [(a - t0 + t, z) for a, t, z in L]
    for s in np.arange(0, 5e-4, 1e-5):
        R = [z - s * t for t, z in M]
        W = np.concatenate([r % 10 for r in R])
        h = np.histogram(W, np.arange(0, 10.011, 0.01))[0]
        h = h + np.roll(h, 1) + np.roll(h, -1)
        k = h.argmax()
        if best is None or h[k] > best[0]:
            best = h[k], s, (k + 0.5) * 0.01
    _, s, l = best
    off = lambda r, l: (r - l + 5) % 10 - 5
    for _ in range(5):
        T, D = np.concatenate([t for t, _ in M]), np.concatenate([off(z - s * t, l) for t, z in M])
        q = abs(D) < NEAR
        ds, dl = np.polyfit(T[q], D[q], 1)
        s, l = s + ds, l + dl
    out = []
    for (a, t, z), (u, _) in zip(L, M):
        r = z - s * u
        q = abs(off(r, l)) < NEAR
        step = np.round((r[q] - l) / 10)
        n = np.median(step) if q.any() else 0
        out.append((l + 10 * n + s * (a - t0), q.mean(), np.median(abs(off(r[q], l))) if q.any() else 1, np.median(off(r[q], l)) if q.any() else 1))
    return s, np.array(out)


def arrivals(x, y, line, reach=REACH):
    """frames of 8 ms among the loudest tenth of every 10 s at 3 to 8 kHz, evened out by the middle spectrum of the file, and their delays"""
    shift = int(round(np.polyval(line, len(x) / FS / 2) / 1000 * FS))
    y = np.r_[y[shift:], np.zeros(shift, "f4")] if shift >= 0 else np.r_[np.zeros(-shift, "f4"), y[:shift]]
    X, Y = frames(x, N, HOP), frames(y, N, HOP)
    X, Y = X / np.median(abs(X), 0), Y / np.median(abs(Y), 0)
    f = np.fft.rfftfreq(N, 1 / FS)
    e = 10 * np.log10((abs(X[:, (f >= 3000) & (f <= 8000)]) ** 2).mean(1) + 1e-9)
    b = 10 * FS // HOP
    keep = np.zeros(len(e), bool)
    for i in range(0, len(e), b):
        keep[i : i + b] = e[i : i + b] >= np.quantile(e[i : i + b], 1 - LOUD)
        e[i : i + b] -= np.median(e[i : i + b])
    k = np.flatnonzero(keep)
    d, m = lags(X[k], Y[k], 3000, 8000, N, UP, reach)
    t = (k * HOP + N / 2) / FS
    d = d + shift / FS * 1000 - np.polyval(line, t)
    return np.column_stack([t, d, m, e[k]])


def merge(A):
    """within 12 ms only the best match is kept"""
    out, last = np.zeros(len(A), bool), np.full(len(A), False)
    for i in np.argsort(-A[:, 2]):
        if not last[i]:
            out[i] = True
            last[abs(A[:, 0] - A[i, 0]) < 0.012] = True
    return A[out]


def sound(folder, window):
    S = []
    for s in slots(window):
        z = np.load(f"{folder}/{s}.npz")
        S.append((utc(s) + float(z["late"]), z["x"].astype("f4"), z["y"].astype("f4")))
    return S


def picture(S, reach=REACH):
    """arrivals and clock of a window: S is a list of begin, first and second hydrophone"""
    s, C = clock([(a, *pings(x, y)) for a, x, y in S])
    return np.concatenate([merge(arrivals(x, y, (s, c[0]), reach)) + [a, 0, 0, 0] for (a, x, y), c in zip(S, C)]), np.column_stack([[a for a, *_ in S], [len(x) / FS for _, x, _ in S], np.full(len(S), s), C])


def one(j):
    folder, out, w = j
    p = f"{out}/{w}.npz"
    if not os.path.exists(p):
        A, C = picture(sound(folder, w), FAR.get(w.split("_")[0], REACH))
        np.savez(p, A=A, C=C)
    return w, np.load(p)["C"]


if __name__ == "__main__":
    folder, out, W = sys.argv[1], sys.argv[2], sys.argv[3:]
    os.makedirs(out, exist_ok=True)
    W = W or sorted({r["from"] + "_" + r["to"] for r in csv.DictReader(open(os.path.join(HERE, "sample.csv")))})
    with Pool(3) as p:
        for w, C in p.imap(one, [(folder, out, w) for w in W]):
            print(w, "slope %.6f ms/s," % C[0, 2], "pings on the line", C[:, 4].round(2), "their middle distance", C[:, 5].round(3), "ms, step between files", np.diff(C[:, 6]).round(3), flush=True)
