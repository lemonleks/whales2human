"""Independent recount of the recovered 3f7e0cf0 plan, recreated from the
reviewer's first in-memory replay after the cloud scratch was lost.
No code or intermediate data imported from score.py. Read-only inputs.
Usage: python -I -B independent_recount.py INPUT_DIR [LOCAL_OUTPUT_DIR]
"""
import collections
import csv
import hashlib
import json
import math
import pathlib
import random
import sys
import wave
from statistics import mean

import numpy as np
from scipy.fft import rfft
from scipy.signal import butter, sosfiltfilt, hilbert, find_peaks, resample_poly

P = pathlib.Path(sys.argv[1])
R = pathlib.Path(__file__).resolve().parents[2]
E = pathlib.Path(__file__).resolve().parent
fs = 120000
pins = {
    'DominicaCodas.csv': '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45',
    'time.csv': '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
    'codasp.csv': '770af6f8057d6b88ccbf18b815015955795cbd7b20ae65733153d28cf117cb5b',
    'codamd.csv': 'e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899',
}


def read(f):
    with open(f, encoding='utf-8-sig', newline='') as h:
        return list(csv.DictReader(h))


def digest(f):
    with open(f, 'rb') as h:
        return hashlib.file_digest(h, 'sha256').hexdigest()


for fn, sha in pins.items():
    assert digest(P/fn) == sha, fn
idx = {int(x['clip']): int(x['line']) for x in read(R/'experiments/s07-join-audit/clip-rows.csv') if 1204 <= int(x['clip']) <= 1422}
files = {int(x['clip']): (int(x['bytes']), x['sha256']) for x in read(E/'wav-sha256.csv')}
assert len(idx) == 200 and idx.keys() == files.keys()
for c, (size, sha) in files.items():
    f = P/f'{c}.wav'
    assert f.stat().st_size == size and digest(f) == sha, c
print('Unmapped clips:', sorted(set(range(1204, 1423))-set(idx)))
print('Verified WAV size/hash:', len(files))
D = read(P/'DominicaCodas.csv')
T = read(P/'time.csv')
A = read(P/'codasp.csv')
B = read(P/'codamd.csv')
assert T[0]['Tag'] == 'sw061b'


def index(table, key):
    out = collections.defaultdict(list)
    for i, x in enumerate(table):
        try:
            out[int(float(x[key]))].append(i)
        except (ValueError, TypeError):
            pass
    return out


DI = index(D, 'codaNUM2018')
TI = index(T, 'codaNUM2018')
AI = index(A, 'codanum')
BI = index(B, 'codanum')
reci = {r: i for i, r in reversed(list(enumerate(x['REC'] for x in T[:218])))}
tag_sort = sorted(range(218), key=lambda i: (reci[T[i]['REC']], int(T[i]['Whale']), i))
TMAP = dict(zip([i for i in range(1204, 1423) if i != 1390], tag_sort, strict=True))
second = {int(x['click_twice']) if x['click_twice'] else max(int(x['line']), int(x['other_line'])) for x in read(R/'tools/coda-pairs.csv') if x['table'] == 'S19A'}


def gg(x, n):
    try:
        return np.array([float(x['ICI'+str(j)]) for j in range(1, n)])
    except (ValueError, KeyError, TypeError):
        return None


N = [int(float(r['nClicks'])) for r in D]
dg = [gg(r, n) for r, n in zip(D, N)]
decoys = collections.defaultdict(list)
for i in range(len(D)):
    if N[i] >= 2 and dg[i] is not None and np.isfinite(dg[i]).all() and (dg[i] > 0).all():
        decoys[N[i]].append(i)
ints = []
bad = []
for i, t in enumerate(T):
    if t['Tag'] != 'sw061b':
        continue
    try:
        s = float(t['TsTo']); e = s + float(t['Duration'])
    except (ValueError, TypeError):
        bad.append(i); continue
    if math.isfinite(s) and math.isfinite(e):
        ints.append((i, s, e))
    else:
        bad.append(i)
assert not bad, 'same-tag timestamps unresolved'
print('Same-tag finite annotated intervals:', len(ints))
sos = butter(4, [2000, 20000], btype='bandpass', fs=fs, output='sos')
offs = np.arange(495, 505.001, .25)/1000


def anchor(peaks, g):
    if not len(peaks):
        return 0
    pos = np.r_[0, np.cumsum(g)]
    q = np.array([.99, 1., 1.01])[:, None, None]*pos[None, None, :]+offs[None, :, None]
    hi = peaks[np.searchsorted(peaks, q, side='left').clip(0, len(peaks)-1)]
    lo = peaks[(np.searchsorted(peaks, q, side='right')-1).clip(0, len(peaks)-1)]
    return int((np.minimum(abs(q-hi), abs(q-lo)) <= .002).sum(axis=-1).max())


def spectral(x, nfft, rate, minsep):
    # Direct periodic Hann DFT, with discrete local maxima and independent
    # greedy distance rejection. One-sided density scaling is constant
    # within the tested band, hence irrelevant to relative peak heights.
    n = len(x)
    w = .5-.5*np.cos(2*np.pi*np.arange(n)/n)
    power = abs(rfft((x-x.mean())*w, nfft))**2
    ff = np.arange(len(power))*rate/nfft
    y = power[(ff >= 1000) & (ff <= 10000)]
    assert np.isfinite(y).all() and y.max() > 0
    cand = []
    i = 1
    while i < len(y)-1:
        if y[i] > y[i-1]:
            j = i
            while j+1 < len(y) and y[j+1] == y[i]:
                j += 1
            if j < len(y)-1 and y[j] > y[j+1] and y[i] >= .25*y.max():
                cand.append((i+j)//2)
            i = j+1
        else:
            i += 1
    kept = []
    for i in sorted(cand, key=lambda i: (y[i], i), reverse=True):
        if all(abs(i-j) >= minsep for j in kept):
            kept.append(i)
    return int(len(kept) >= 2)


def variants(seg):
    v = seg[960:1380]
    rs = resample_poly(seg, 25, 24)[1000:1438]
    return [spectral(v, 512, fs, 6), spectral(v, 512, fs, 7),
            spectral(v, 2048, fs, 26), spectral(rs, 512, 125000, 7),
            spectral(rs, 2048, 125000, 25)]


def work(c):
    d_i = idx[c]-2; t_i = TMAP[c]
    d = D[d_i]; t = T[t_i]
    k = int(float(d['codaNUM2018']))
    if DI[k] != [d_i] or TI[k] != [t_i]:
        return 'id', None
    if t['Tag'] != 'sw061b':
        return 'tag', None
    n = int(float(t['nClicks']))
    if n < 3 or N[d_i] != n:
        return 'count', None
    g = gg(t, n); gd = dg[d_i]
    if g is None or gd is None or not np.isfinite(np.r_[g, gd]).all() or np.min(np.r_[g, gd]) < .010 or np.max(abs(g-gd)) > .001:
        return 'gaps', None
    if len(AI[k]) != 1 or len(BI[k]) != 1:
        return 'missing_label', None
    aa = A[AI[k][0]]; bb = B[BI[k][0]]
    if aa['focal'] != 'True' or bb['focal'] != 'True' or float(t['Focal']) != 1:
        return 'not_focal', None
    labs = aa['autovpkcodastr']
    if len(labs) != n or set(labs)-{'a', 'i'}:
        return 'label_length', None
    if t_i+2 in second:
        return 'second_view', None
    s = float(t['TsTo']); e = s+float(t['Duration'])
    if not math.isfinite(s+e):
        return 'time', None
    if any(i != t_i and a <= e+.01 and b >= s-.01 for i, a, b in ints):
        return 'overlap', None
    with wave.open(str(P/f'{c}.wav'), 'rb') as f:
        if (f.getframerate(), f.getsampwidth(), f.getnchannels()) != (fs, 2, 2) or abs(f.getnframes()/fs-1-(e-s)) > 2/fs+1e-6:
            return 'format', None
        pcm = np.frombuffer(f.readframes(f.getnframes()), dtype='<i2').reshape(-1, 2)[:, 0].astype(float)
    x = sosfiltfilt(sos, pcm/32768.)
    en = abs(hilbert(x)); en = np.convolve(en, np.ones(60)/60, 'same')
    en /= np.median(en)+1e-12
    mad = np.median(abs(en-1))+1e-12
    pt = find_peaks(en, height=max(1+15*mad, .05*en.max()), distance=600)[0]/fs
    if anchor(pt, gd) != n:
        return 'join', None
    pool = [i for i in decoys[n] if D[i]['Date'] != d['Date']]
    dec = random.Random(c).sample(pool, min(40, len(pool)))
    if not dec or sum(anchor(pt, dg[i])/n >= .8 for i in dec)/len(dec) > .25:
        return 'decoys', None
    marks = np.rint((.5+np.r_[0, np.cumsum(g)])*fs).astype(int)
    found = []
    for j, m in enumerate(marks):
        lo = m-240; hi = m+241
        p = lo+int(abs(pcm[lo:hi]).argmax()); deadline = max(hi, p+180)
        if p < 1200 or p+1200 > len(pcm) or p-240 < 0 or deadline > len(pcm):
            return 'window', None
        if any(abs(p-o) < 1200 for i, o in enumerate(marks) if i != j):
            return 'near_mark', None
        bg = pcm[m-3600:m-600]
        if len(bg) != 3000:
            return 'background', None
        if abs(pcm[p])/max(1., np.sqrt(np.dot(bg, bg)/3000)) < 8:
            return 'snr', None
        if max(abs(pcm[p-240:p+180])) >= 32767 or max(abs(pcm[lo:hi])) >= 32767:
            return 'clipped', None
        v = variants(pcm[p-1200:p+1200])
        ptr = pcm[:deadline]; p2 = lo+int(abs(ptr[lo:hi]).argmax())
        v2 = spectral(ptr[p2-240:p2+180], 512, fs, 6)
        assert p == p2 and v[0] == v2 and max(hi, p2+180) == deadline
        found.append((j+1, int(labs[j] == 'i'), v, int(labs[j] != labs[j-1]) if j else None, deadline-m, deadline-p))
    return 'ok', (c, t['REC'], s, e, labs, found)


flow = collections.Counter(); result = []; reasons = {}
for c in sorted(idx):
    reason, r = work(c)
    flow[reason] += 1; reasons[c] = reason
    if r:
        result.append(r)
print('Funnel:', dict(flow))
if len(sys.argv) > 2:
    previous = read(pathlib.Path(sys.argv[2])/'eligibility.csv')
    assert {int(k['clip']): k['reason'] for k in previous} == reasons
    print('Exact per-clip funnel agreement: 200/200')
print('Accepted codas, clicks, a-containing, i-containing:', len(result), sum(len(r[-1]) for r in result), sum('a' in r[-2] for r in result), sum('i' in r[-2] for r in result))
print('Pooled errors:', np.sum([[int(x != t) for x in v] for r in result for _, t, v, *_ in r[-1]], axis=0).tolist())
print('Flips:', np.sum([[v[a] != v[b] for a, b in [(0, 1), (1, 2), (1, 3), (2, 4)]] for r in result for _, t, v, *_ in r[-1]], axis=0).tolist())
print('Interior errors:', sum(v[0] != t for r in result for j, t, v, b, *_ in r[-1] if 1 < j < len(r[-1])), sum(b for r in result for j, t, v, b, *_ in r[-1] if 1 < j < len(r[-1])))
print('Interior coda-balanced errors:', mean(mean(v[0] != t for j, t, v, b, *_ in r[-1] if 1 < j < len(r[-1])) for r in result), mean(mean(b for j, t, v, b, *_ in r[-1] if 1 < j < len(r[-1])) for r in result))
print('Conditional prefixes matched:', sum(len(r[-1]) for r in result))
# Independent synthetic truth control with the same frozen phases/envelope.
z = (np.arange(2400)-1200)/fs
w = np.exp(-.5*(z/.0004)**2)
s = np.zeros((2, 5), int)
for truth in (0, 1):
    for phase in np.arange(16)*2*np.pi/16:
        x = w*np.cos(2*np.pi*3500*z+phase)
        if truth:
            x += w*np.cos(2*np.pi*7000*z+phase)
        s[truth] += np.array(variants(x)) == truth
print('Synthetic truth passes:', s.tolist())
