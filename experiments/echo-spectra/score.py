"""Re-read short SRHGOM intervals for T-5220. No network or model files."""
import hashlib
import json
import math
from pathlib import Path
import random
import runpy
import sys
from types import SimpleNamespace

import numpy as np
from scipy.ndimage import maximum_filter1d
from scipy.signal import butter, sosfilt
import soundfile as sf

HERE = Path(__file__).resolve().parent
FS = 197368
BANDPASS = butter(4, (3000, 18000), btype="bandpass", fs=FS, output="sos")
BINS = np.searchsorted(np.fft.rfftfreq(2048, 1/FS), np.arange(3000, 18001, 1000))


def need(test, message):
    if not test:
        raise ValueError(message)


def load(directory, target):
    path = directory / f"{target['encounter']:02d}.flac"
    meta = json.loads(path.with_suffix(".json").read_text(encoding="utf-8"))
    need(all(str(meta[k]) == str(v) for k, v in target.items()), "Target mismatch")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    need(digest == meta["clip_sha256"], "Cache digest")
    with sf.SoundFile(path) as f:
        # Sequential read: partial FLAC still has the original frame numbers.
        need(f.samplerate == FS and f.channels == 1 and f.subtype == "PCM_24", "Format")
        x = f.read(meta["samples"], dtype="float64")
    need(len(x) == meta["samples"] and np.isfinite(x).all(), "Decoded samples")
    first = int(meta["first_sample"])
    t0 = first/FS - float(meta["origin"])
    need(t0 <= meta["start"]-3 and t0+len(x)/FS >= meta["end"]+3, "Padding")
    return SimpleNamespace(**meta), x


def locate(x, info):
    y = sosfilt(BANDPASS, x)
    energy = np.convolve(np.pad(y*y, (19, 20)), np.ones(40), mode="valid")
    np.maximum(energy, 1e-30, out=energy)
    level = np.empty_like(energy)
    for a in range(0, len(y), FS):
        segment = energy[a:a+FS]
        level[a:a+FS] = 10*np.log10(segment / np.median(segment[::40]))
    hit = (energy == maximum_filter1d(energy, 1579)) & (level >= 18)
    pos = np.flatnonzero(hit)
    pos = pos[(pos >= 789) & (pos < len(y)-789)]
    pos = np.array([i for i in pos if np.all(energy[i-789:i] < energy[i])], dtype=int)
    t = (pos + info.first_sample)/FS - float(info.origin)
    inside = (t >= info.start) & (t < info.end)
    return y, level, pos[inside], t[inside]


def spectra(y, pos):
    shape = y[pos[:, None] + np.arange(-197, 1776)] * np.hanning(1973)
    power = abs(np.fft.rfft(shape, 2048))**2
    bands = np.stack([power[:, a:b].sum(axis=1) for a, b in zip(BINS, BINS[1:])], axis=1)
    features = np.log(np.maximum(bands, 1e-30))
    features -= features.mean(axis=1, keepdims=True)
    lengths = np.linalg.norm(features, axis=1)
    return features / np.where(lengths, lengths, 1.)[:, None]


def mark(level, pos, t, info, offset=0, sign=1):
    bits = np.zeros(len(pos), dtype=int)
    for bit, name in [(1, "a"), (2, "b")]:
        center = int(getattr(info, name))
        delay = float(getattr(info, "y"+name)) + (t-center)*float(getattr(info, "v"+name))
        delay = sign*delay + offset

        def probe(shift):
            lo = np.rint(pos + (delay+shift-3)*FS/1000).astype(int)
            hi = np.rint(pos + (delay+shift+3)*FS/1000).astype(int)
            need(np.all(lo >= 0) and np.all(hi < len(level)), "Probe clipped")
            return np.array([level[a:b+1].max() for a,b in zip(lo,hi)])

        middle = probe(0)
        nearby = np.median([probe(s) for s in (-20, -10, 10, 20)], axis=0)
        bits += bit*((middle >= 10) & (middle-nearby >= 4))
    return bits  # 0 neither, 1 A only, 2 B only, 3 both


def matches(labels, times, db, use, tolerance):
    left = np.flatnonzero((labels == 1) & use)
    right = np.flatnonzero((labels == 2) & use)
    gap = abs(times[left, None] - times[right])
    difference = abs(db[left, None] - db[right])
    a, b = np.nonzero((gap >= .05) & (gap <= 5) & (difference <= tolerance))
    i, j = left[a], right[b]
    return i, j, (len(set(i)), len(set(j)), len(i))


def vote(x, train, test):
    if min(*train[2][:2], *test[2][:2]) < 3:
        return None
    template = (x[train[0]] - x[train[1]]).mean(axis=0)
    margins = (x[test[0]] - x[test[1]]) @ template
    return (sum(margins > 1e-12) + 0.5*sum(abs(margins) <= 1e-12)) / len(margins)


def checks():
    t = np.r_[np.arange(6), np.arange(10, 16)]
    db = np.full(12, 20.)
    lab = np.tile([1, 2], 6)
    train = matches(lab, t, db, t < 6, 6)
    test = matches(lab, t, db, t >= 10, 6)
    need(train[2] == test[2] == (3,3,9), "Pair counts")
    need(vote(db[:,None], train, test) == .5, "Identical signatures")
    need(vote(lab[:,None], train, test) == 1, "Aligned signatures")
    x = lab.copy()
    x[6:] = 3 - x[6:]
    need(vote(x[:,None], train, test) == 0, "Opposite signatures")
    need(vote(lab[:,None], train, matches(lab, t, db, t > 10, 6)) is None, "Coverage")


def score(directory, row):
    info, x = load(directory, row)
    y, level, pos, t = locate(x, info)
    del x
    spec, before = spectra(y, pos), spectra(y, pos-5921)
    db = level[pos]
    midpoint = (info.start+info.end)/2
    labels = mark(level, pos, t, info)
    shifted = mark(level, pos, t, info, offset=35)
    mirror = mark(level, pos, t, info, sign=-1)

    def halves(bits, tol):
        return (matches(bits, t, db, t <= midpoint-1, tol),
                matches(bits, t, db, t >= midpoint+1, tol))

    train, test = halves(labels, 6)
    estimates = (vote(spec, train, test), vote(db[:,None], train, test),
                 vote(before, train, test), vote(spec, test, train),
                 vote(spec, *halves(labels, 3)), vote(spec, *halves(shifted, 6)))
    counts = [np.bincount(a, minlength=4) for a in (labels, shifted, mirror)]
    return (info.encounter, len(t), *counts[0], *train[2], *test[2]), estimates, counts


def run(directory, older=False):
    checks()
    select = runpy.run_path(str(HERE / ("older.py" if older else "candidates.py")))["selected"]
    records = [score(directory, row) for row in select()]
    need(len(records) == 12, "Recheck selection")
    names = ["spectrum", "level", "earlier", "reverse", "tight", "shift"]
    print("id peaks neither A B both earlyA earlyB pairs lateA lateB pairs", *names)
    for counts, values, _ in records:
        print(*counts, *("-" if v is None else f"{v:.6f}" for v in values))
    print("window neither A B both")
    for name, counts in zip(["observed", "shift", "mirror"], np.sum([r[2] for r in records], axis=0)):
        print(name, *counts)
    for counts, _, probes in records:
        print("diagnostics", counts[0], "shift", *probes[1], "mirror", *probes[2])

    means = []
    for name, values in zip(names, zip(*(r[1] for r in records))):
        used = [float(v) for v in values if v is not None]
        means.append(math.fsum(used)/len(used) if used else float("nan"))
        print(name, len(used), f"{means[-1]:.8f}")
        if name == "spectrum":
            supported = used
    n = len(supported)
    passed = False
    if n >= 2:
        rng = random.Random(521819)
        samples = sorted(math.fsum(supported[rng.randrange(n)] for i in range(n))/n
                         for _ in range(20000))
        low, high = np.quantile(samples, [.025,.975])
        loo = [(math.fsum(supported)-v)/(n-1) for v in supported]
        print(f"interval {low:.8f} {high:.8f} omit {min(loo):.8f} {max(loo):.8f}")
        passed = (means[0] >= .65 and low > .5 and min(loo) > .5
                  and means[0] > means[1] and means[0] > means[2])
    if n < 8:
        print("INCONCLUSIVE: insufficient coverage")
    elif means[0] <= .5:
        print("FAIL: sample direction")
    elif passed:
        print("PASS: selected-peak comparison only")
    else:
        print("INCONCLUSIVE: score or control")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Do not disable selector checks")
    if sys.argv[1:] == ["--test"]:
        checks()
        print("synthetic tests passed")
    else:
        run(Path(sys.argv[1]), "--older" in sys.argv[2:])
