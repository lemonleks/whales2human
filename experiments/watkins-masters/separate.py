"""Caller separation on one hydrophone pair that shares a clock (Watkins 60.6 kHz masters).

A click is labelled by its arrival delay between the two channels, measured on the waveform (GCC-PHAT). The delay
does not depend on the other pair's clock. Steps: detect clicks on the reference channel; up to KC delay candidates
each; the candidate best supported by neighbouring clicks wins; clicks join the nearest running-median track;
clicks left out get a second chance against the longer tracks; pulses of one click are merged; tracks that trail a louder
one at a fixed short lag are its echoes and are dropped. Delays at zero and stretches with mains pulses are electrical and left out."""
import struct
from pathlib import Path
from statistics import median

import numpy as np
from scipy.fft import ifft, next_fast_len, rfft
from scipy.signal import butter, find_peaks, sosfiltfilt

BAND = (2000, 15000)
K, SPACE = 6.0, 0.003             # detector threshold (median + K MAD per 2 s), s between detections
MAXLAG, KC, HMIN = 0.060, 4, 0.12  # s, candidates per click, smallest GCC height
TPRE, TPOST = 0.001, 0.003
ZERO = 0.00015                     # s: a delay this close to zero is taken for an electrical pulse in both channels
WIN, TOL, TOLJ, NMED, ACTIVE = 1.0, 0.0003, 0.0004, 7, 3.0
CAP = 6.0                          # support counts up to this; beyond it the match height decides
MINTR, NEARC, TOLR, HR, ARAT = 5, 0.6, 0.0003, 0.07, 3.5   # rescue: see rescue()
PULSE = 0.012                      # s: detections of one track closer than this are pulses of one click
SIL = 0.6                          # s of same-source silence that ends a train
ECHO = 0.060
BUZZ = (0.014, 0.018, 0.00015, 12, 0.3)   # mains pulses: period range (s), tolerance (s), fewest detections, share


def pcm(path):
    with open(path, 'rb') as f:
        head = f.read(12)
        assert head[:4] == b'RIFF' and head[8:] == b'WAVE', path
        while True:
            cid, size = struct.unpack('<4sI', f.read(8))
            if cid == b'fmt ':
                fmt = f.read(size + size % 2)
                ch, sr = struct.unpack('<HI', fmt[2:8]); bits = struct.unpack('<H', fmt[14:16])[0]
            elif cid == b'data':
                start = f.tell(); break
            else:
                f.seek(size + size % 2, 1)
    assert ch == 1 and bits == 16, path
    return sr, np.memmap(path, dtype='<i2', mode='r', offset=start, shape=((Path(path).stat().st_size - start) // 2,))


def band(x, fs):
    sos = butter(4, BAND, btype='band', fs=fs, output='sos')
    out, n, pad = np.empty(len(x), np.float32), int(60 * fs), int(0.1 * fs)
    for a in range(0, len(x), n):
        lo, hi = max(a - pad, 0), min(a + n + pad, len(x))
        out[a:a + n] = sosfiltfilt(sos, np.asarray(x[lo:hi], float))[a - lo:a - lo + min(n, len(x) - a)]
    return out


def detect(b, fs):
    psi = b[1:-1].astype(float) ** 2 - b[:-2].astype(float) * b[2:]
    psi = np.sqrt(np.clip(np.concatenate([[0], psi, [0]]), 0, None))
    w = int(0.0005 * fs); e = np.convolve(psi, np.ones(w) / w, 'same')
    thr, nb = np.empty_like(e), int(2 * fs)
    for s in range(0, len(e), nb):
        g = e[s:s + nb]; m = np.median(g); thr[s:s + nb] = m + K * (np.median(np.abs(g - m)) + 1e-12)
    pk, _ = find_peaks(e, height=thr, distance=int(SPACE * fs))
    return pk, e[pk], float(np.median(e[pk]) / np.median(e)) if len(pk) else 0.0


def buzz(t):
    """Detections inside 2 s windows where at least BUZZ[4] of them have another detection one mains period away (one period
    for the whole window)."""
    lo, hi, tol, least, share = BUZZ; bad = np.zeros(len(t), bool); w = (t // 2).astype(int)
    for k in np.unique(w):
        i = np.flatnonzero(w == k)
        if len(i) >= least:
            d = np.abs(t[i][None, :] - t[i][:, None])
            bad[i] = max(np.mean(np.any(np.abs(d - p) <= tol, axis=1)) for p in np.arange(lo, hi, 5e-5)) >= share
    return bad


def delays(ba, bb, pk, fs):
    """Correlation peaks (delay s, height) per click of channel a, from channel b, highest first."""
    pre, post, L = int(TPRE * fs), int(TPOST * fs), int(MAXLAG * fs)
    nt = pre + post; n = next_fast_len(2 * nt + 2 * L); f = np.fft.rfftfreq(n, 1 / fs)
    mask = (f >= BAND[0]) & (f <= BAND[1]); win = np.hanning(nt); out = []
    for p in pk:
        if p - pre - L < 0 or p + post + L >= len(ba):
            out.append([]); continue
        S, T = rfft(bb[p - pre - L:p + post + L].astype(float), n), rfft(ba[p - pre:p + post] * win, n)
        R = S * np.conj(T); a = np.abs(R); R = np.where(mask & (a > 0), R / np.maximum(a, 1e-30), 0)
        Z = np.zeros(n, complex); Z[:len(R)] = 2 * R
        r = np.abs(ifft(Z))[:2 * L + 1] * n / (2 * mask.sum())
        loc, _ = find_peaks(r, height=min(HR, HMIN), distance=int(0.0005 * fs))
        c = []
        for i in loc[np.argsort(r[loc])[::-1][:12]]:
            den = r[i - 1] - 2 * r[i] + r[i + 1]
            v = (i + (0.5 * (r[i - 1] - r[i + 1]) / den if den < 0 else 0) - L) / fs
            if abs(v) > ZERO:
                c.append((v, float(r[i])))
        out.append(c)
    return out


def label(t, cand):
    """Tracks as lists of (click index, delay); a click belongs to one track at most."""
    n = len(t); C = [(i, d, h) for i, c in enumerate(cand) for d, h in c[:KC] if h >= HMIN]
    if not C:
        return []
    ci = np.array([c[0] for c in C]); cd = np.array([c[1] for c in C]); chh = np.array([c[2] for c in C]); ct = t[ci]
    lo, hi = np.searchsorted(ct, ct - WIN), np.searchsorted(ct, ct + WIN, side='right')
    sup = np.empty(len(C)); cnt = np.empty(len(C), int)
    for k in range(len(C)):
        s = slice(lo[k], hi[k]); m = (np.abs(cd[s] - cd[k]) <= TOL) & (ci[s] != ci[k])
        j = ci[s][m]; cnt[k] = len(np.unique(j)); sup[k] = chh[s][m].sum() + chh[k]
    tracks = []
    by = {}
    for k in range(len(C)):
        by.setdefault(ci[k], []).append(k)
    for i in range(n):
        ks = [k for k in by.get(i, []) if cnt[k] >= 2]
        if not ks:
            continue
        hit = None
        ks.sort(key=lambda k: -chh[k] * min(sup[k], CAP))
        for k in ks:
            near = [(abs(np.median(x['d'][-NMED:]) - cd[k]), j) for j, x in enumerate(tracks) if t[i] - x['t'] <= ACTIVE]
            if near and min(near)[0] <= TOLJ:
                hit = (min(near)[1], k); break
        if hit is None:
            tracks.append(dict(d=[], i=[], t=0.)); hit = (len(tracks) - 1, ks[0])
        j, k = hit; tracks[j]['d'].append(cd[k]); tracks[j]['i'].append(i); tracks[j]['t'] = t[i]
    return [(np.array(x['i']), np.array(x['d'])) for x in tracks]


def rescue(t, amp, tracks, tb, cand):
    """Second chance for clicks outside tracks of MINTR or more clicks. A click joins such a track if the track has a click
    within NEARC, their amplitudes differ by less than ARAT, and the track's local delay is met within TOLR either by a
    click detected on the second channel or by any correlation peak of height HR. Shorter tracks are dissolved first and
    keep only what is left of them."""
    big = [x for x in tracks if len(x[0]) >= MINTR]; used = np.zeros(len(t), bool)
    for q, _ in big:
        used[q] = True
    add = [[] for _ in big]; free = np.flatnonzero(~used); best = {}
    for j, (q, d) in enumerate(big):
        a, b = np.searchsorted(t[free], [t[q[0]] - NEARC, t[q[-1]] + NEARC])
        for i in free[a:b]:
            k = np.searchsorted(q, i); w = slice(max(k - 4, 0), k + 4)
            if np.min(np.abs(t[q[w]] - t[i])) > NEARC or not 1 / ARAT < amp[i] / np.median(amp[q[w]]) < ARAT:
                continue
            m = np.median(d[w]); c = [x for x, h in cand[i] if h >= HR]
            x = np.searchsorted(tb, t[i] + m); c += [tb[y] - t[i] for y in (x - 1, x) if 0 <= y < len(tb)]
            if c:
                c = min(c, key=lambda v: abs(v - m)); e = abs(c - m)
                if e <= TOLR and e < best.get(i, (9,))[0]:
                    best[i] = (e, j, c)
    for i, (_, j, c) in best.items():
        add[j].append((i, c))
    out = []
    for (q, d), x in zip(big, add):
        q2 = np.concatenate([q, [i for i, _ in x]]).astype(int); d2 = np.concatenate([d, [c for _, c in x]]); o = np.argsort(q2)
        out.append((q2[o], d2[o]))
    for q, d in tracks:
        if len(q) < MINTR:
            k = np.array([i not in best for i in q])
            if k.any():
                out.append((q[k], d[k]))
    return out


def merge_pulses(t, amp, tracks):
    """Within a track, drop weaker detections less than PULSE from a stronger one."""
    out = []
    for q, d in tracks:
        dead = np.zeros(len(q), bool)
        for i in np.argsort(-amp[q]):
            if not dead[i]:
                near = np.abs(t[q] - t[q[i]]) < PULSE; near[i] = False; dead |= near
        out.append((q[~dead], d[~dead]))
    return out


def drop_echoes(t, amp, tracks):
    """Drop a track if at least 60 % of its clicks trail clicks of one louder track by the same lag (within 0.6 ms, lag up to ECHO)."""
    keep, med = [], [np.median(amp[q]) for q, _ in tracks]
    span = [(t[q[0]], t[q[-1]]) for q, _ in tracks]
    for j, (q, d) in enumerate(tracks):
        bad = False
        for s, (p, _) in enumerate(tracks):
            if s == j or med[s] < med[j] or span[s][0] > span[j][1] or span[s][1] < span[j][0] - ECHO or len(q) < 3:
                continue
            lo, hi = np.searchsorted(t[p], t[q] - ECHO), np.searchsorted(t[p], t[q] - .001)
            me = np.repeat(np.arange(len(q)), hi - lo)
            if len(np.unique(me)) < .6 * len(q):
                continue
            lag = t[q][me] - t[p][np.concatenate([np.arange(a, b) for a, b in zip(lo, hi)])]
            if any(len(np.unique(me[np.abs(lag - c) <= .0006])) >= .6 * len(q) for c in np.unique(np.round(lag, 4))):
                bad = True; break
        if not bad:
            keep.append((q, d))
    return keep


def trains(t, tracks):
    """(track, click indices, delays) of every train, cut at SIL of silence from that source."""
    out = []
    for j, (q, d) in enumerate(tracks):
        c = np.where(np.diff(t[q]) >= SIL)[0] + 1
        out += [(j, a, b) for a, b in zip(np.split(q, c), np.split(d, c))]
    return sorted(out, key=lambda z: t[z[1][0]])


def w01_opening(q):
    if len(q) < 8 or min(q[:8]) < .015 - 1e-8 or max(q[:2]) > .23 + 1e-7:
        return False
    k = 1 if q[1] > q[0] else 0
    return .030 <= median(q[k + 1:k + 7] if q[k] >= .1 - 1e-10 else q[:6]) <= .060


def separate(xa, xb, fs, r=None):
    """The channel with the better click-to-floor ratio is the reference (0 or 1)."""
    B = [band(x, fs) for x in (xa, xb)]; D = [detect(b, fs) for b in B]
    r = int(D[1][2] > D[0][2]) if r is None else r
    pk, amp, _ = D[r]; t = pk / fs; z = [np.unique(d[0][buzz(d[0] / fs)] // (2 * fs)) for d in D]
    ok = ~np.isin(pk // (2 * fs), np.concatenate(z)); pk, amp, t = pk[ok], amp[ok], t[ok]
    cand = delays(B[r], B[1 - r], pk, fs); tr = rescue(t, amp, label(t, cand), D[1 - r][0] / fs, cand)
    return dict(ref=r, snr=[d[2] for d in D], ndet=[len(d[0]) for d in D], buzz_s=2 * len(np.unique(np.concatenate(z))), t=t, amp=amp,
                tracks=drop_echoes(t, amp, merge_pulses(t, amp, tr)))


def run(pa, pb):
    fs, xa = pcm(pa); fs2, xb = pcm(pb); assert fs == fs2
    n = min(len(xa), len(xb)); R = separate(xa[:n], xb[:n], fs)
    if R['ref']:
        R['tracks'] = [(q, -d) for q, d in R['tracks']]      # delay = second channel minus first, always
    return dict(R, fs=fs, minutes=n / fs / 60)
