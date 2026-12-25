"""From sound to echo lines: steps 1 to 6 of plan.md.

python find_lines.py FOLDER OUT.json [workers]
FOLDER holds the first five minutes of archive files as 48 kHz FLAC or WAV (recordings.csv names the files). Needs numpy, scipy, soundfile.
OUT: for each stretch the windows searched, windows with a line, the same with shaken click times, and the kept lines (click times, delays)."""
import json, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, soundfile as sf
from scipy import signal
from scipy.ndimage import maximum_filter1d
from scipy.stats import poisson

SR = 48000; LO, HI, BIN = .016, 2.0, 1e-3; SLOPES = np.arange(-2.5, 2.51, .1) * 1e-3
SOS = signal.butter(4, [3000, 20000], "bandpass", fs=SR, output="sos")


def peaks(x, floor=14):
    """1. times, dB over the median, and dB over the level 25 to 45 ms later"""
    e = np.abs(signal.hilbert(x)).astype(np.float32); db = 20 * np.log10(e / np.median(e[::7]) + 1e-6)
    k = np.flatnonzero((db >= floor) & (maximum_filter1d(e, 289) == e)); k = k[(k > 4000) & (k < len(x) - 4000)]
    return k / SR, db[k], db[k] - np.array([np.median(db[a + 1200:a + 2160]) for a in k])


def best_line(tau, u):
    best = (0, 0, 0, 0)
    for s in SLOPES:
        b = ((tau - s * u - LO) / BIN).astype(int); h = np.bincount(b[(b >= 0) & (b < 2000)], minlength=2000); h2 = h + np.r_[h[1:], 0]
        bg = np.maximum((np.convolve(h2, np.ones(61), "same") - np.convolve(h2, np.ones(5), "same")) / 56, .02)
        v = np.where(h2 >= 8, np.minimum(-poisson.logsf(h2 - 1, bg) / np.log(10), 300), 0); m = int(v.argmax())
        if v[m] > best[0]: best = (float(v[m]), float(s), LO + (m + 1) * BIN, int(h2[m]))
    return best


def search(t, a, q, name):
    """2 to 5. rows: side, window start, score, slope, delay, shaken, chained share"""
    rng = np.random.default_rng(sum(map(ord, name))); ref = (a >= 20) & (q >= 14); out = []; n = 0
    for t0 in np.arange(0, 271, 15.):
        idx = np.flatnonzero(ref & (t >= t0) & (t < t0 + 30))
        if len(idx) < 10: continue
        n += 1
        if len(idx) > 1500: idx = np.sort(idx[np.argsort(-a[idx])[:1500]])
        for sign, shaken in ((1, 0), (-1, 0), (1, 1), (-1, 1)):
            I, J = [], []
            for i in idx:
                l, r = np.searchsorted(t, (t[i] + LO, t[i] + HI) if sign > 0 else (t[i] - HI, t[i] - LO)); j = np.arange(l, r); j = j[a[j] <= a[i] - 2]; I += [i] * len(j); J += list(j)
            if len(I) < 8: continue
            I, J = np.array(I), np.array(J); jit = rng.uniform(-.02, .02, len(t)) if shaken else np.zeros(len(t))
            tau = np.abs(t[J] - t[I] - jit[I]); tc = t0 + 15; v, s, m, c = best_line(tau, t[I] - tc); hit = np.abs(tau - m - s * (t[I] - tc)) <= 1.2e-3
            near = lambda p: np.searchsorted(t, p - 1.5e-3) < np.searchsorted(t, p + 1.5e-3)
            chain = near(t[np.maximum(I[hit], J[hit])] + m) | near(t[np.minimum(I[hit], J[hit])] - m)
            out.append((sign, float(t0), v, s, m, shaken, float(chain.mean()) if hit.any() else 1.))
    return n, out


def grow(t, d, t0, m, s, gate=1.3e-3):
    """6. follow a line click by click, both ways, with a straight fit to the last 12 s"""
    got = {}
    def pick(i, p):
        j = np.arange(*np.searchsorted(t, (t[i] + p - gate, t[i] + p + gate))); return None if len(j) == 0 else j[np.argmin(np.abs(t[j] - t[i] - p))]
    for i in np.flatnonzero((t >= t0 - 15) & (t < t0 + 15) & (d >= 14)):
        j = pick(i, m + s * (t[i] - t0))
        if j is not None and max(d[i], d[j]) >= 18: got[i] = j
    if len(got) < 8: return got
    for way in (1, -1):
        K = sorted(got); edge = t[K[-1]] if way > 0 else t[K[0]]; cand = np.flatnonzero(d >= 14); cand = cand[t[cand] > edge] if way > 0 else cand[t[cand] < edge][::-1]
        pts = [(t[i], t[got[i]] - t[i]) for i in K][::way]
        for i in cand:
            if abs(t[i] - pts[-1][0]) > 10: break
            u = np.array([p for p in pts[-40:] if abs(p[0] - pts[-1][0]) < 12])
            if len(u) < 5: break
            c = np.clip(np.polyfit(u[:, 0] - u[-1, 0], u[:, 1], 1)[0], -3e-3, 3e-3); p = np.median(u[:, 1] - c * (u[:, 0] - u[-1, 0])) + c * (t[i] - u[-1, 0]); j = pick(i, p)
            if j is not None and max(d[i], d[j]) >= 18: got[i] = j; pts.append((t[i], t[j] - t[i]))
    return got


def shape(T, D):
    near = [D[np.abs(T - a) < 5] for a in T]; return float(np.median([np.median(np.abs(x - np.median(x))) for x in near])), len(np.unique((T // 5).astype(int))) / ((T[-1] - T[0]) / 5 + 1)


def lines(t, d, rows):
    used, L = set(), []
    for w in sorted([w for w in rows if not w[5] and w[2] >= 12 and w[6] <= .25 and w[4] > .025], key=lambda w: -w[2]):
        g = {i: j for i, j in grow(t, d, w[1] + 15 - (w[4] if w[0] < 0 else 0), w[4], w[3]).items() if (i, j) not in used}
        if len(g) < 25: continue
        used |= set(g.items()); K = np.array(sorted(g)); T = t[K].round(6); D = (t[[g[k] for k in K]] - t[K]).round(6); low = np.flatnonzero(D < 8e-3)
        if len(low): e = np.r_[-1, low, len(D)]; k = int(np.argmax(np.diff(e))); T, D = T[e[k] + 1:e[k + 1]], D[e[k] + 1:e[k + 1]]
        if len(T) < 30 or T[-1] - T[0] < 20: continue
        rough, fill = shape(T, D)
        if rough < .6e-3 and .3 <= len(T) / (T[-1] - T[0]) <= 2.5 and round(fill, 2) >= .6: L.append((T, D))
    L.sort(key=lambda q: -len(q[0])); keep = []
    for T, D in L:
        s = set(np.round(T, 4))
        if all(len(s & set(np.round(u, 4))) < .3 * len(s) for u, _ in keep): keep.append((T, D))
    return [dict(t=T.tolist(), delay=D.tolist()) for T, D in keep]


def one(p):
    x, sr = sf.read(p, dtype="float32", always_2d=True); assert sr == SR, "needs 48 kHz"
    t, d, q = peaks(signal.sosfiltfilt(SOS, x[:300 * SR, 0]).astype(np.float32)); n, rows = search(t, d, q, p.stem)
    ok = lambda k: sum(1 for w in rows if w[5] == k and w[2] >= 12 and w[6] <= .25)
    return p.stem, dict(searched=n, with_line=ok(0), with_line_shaken=ok(1), lines=lines(t, d, rows))


if __name__ == "__main__":
    F = sorted(p for p in Path(sys.argv[1]).iterdir() if p.suffix in (".flac", ".wav"))
    with Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 4) as pool: json.dump(dict(pool.imap_unordered(one, F)), open(sys.argv[2], "w"))
