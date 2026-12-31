"""Independent click-pattern checks. Local pinned PCM only. No waveforms written."""
from hashlib import sha256
from itertools import permutations
from pathlib import Path
import csv
import sys
import wave
import numpy as np


def verified(path, pin):
    if sha256(path.read_bytes()).hexdigest() != pin:
        raise ValueError(f"Unexpected file {path.name}")
    return path


def read(path, pin):
    with verified(path, pin).open(encoding="utf-8-sig", newline="") as f:
        return {i: r for i, r in enumerate(csv.DictReader(f), 2)}


def audio(directory, k, pins):
    path = verified(directory / f"{k}.wav", pins[k])
    with wave.open(str(path), "rb") as wav:
        assert wav.getsampwidth() == 2 and wav.getcomptype() == "NONE"
        data = np.frombuffer(wav.readframes(wav.getnframes()), dtype="<i2")
        return data.reshape(-1, wav.getnchannels()).astype(float).T, wav.getframerate()


def energy(x, rate):
    f = np.fft.rfftfreq(x.shape[1], 1 / rate)
    gain = np.interp(f, [1500, 2000, 18000, 20000], [0, 1, 1, 0])
    y = np.fft.irfft(np.fft.rfft(x - x.mean(axis=1, keepdims=True)) * gain, x.shape[1])
    n = 2 * round(rate * 0.0001) + 1
    return np.array([np.sqrt(np.convolve(row**2, np.ones(n) / n, mode="same")) for row in y])


def peaks(y, rate, soft=False):
    cut = max(np.median(y) * (3 if soft else 6), y.max() * (.02 if soft else .05))
    top = (y[1:-1] > y[:-2]) & (y[1:-1] >= y[2:]) & (y[1:-1] > cut)
    idx = np.flatnonzero(top) + 1
    keep = []
    for i in idx[np.argsort(-y[idx], kind="stable")]:
        if all(abs(i - j) > .004 * rate for j in keep):
            keep.append(i)
    return np.sort(keep) / rate


def template(r):
    gaps = np.array([float(r[f"ICI{j}"]) for j in range(1, int(r["nClicks"]))])
    assert gaps.min() * .99 > .01
    return np.r_[0., np.cumsum(gaps)]


def sweep(t, p, tol, total, mode):
    """Maximum number of hits for a common offset over closed intervals."""
    if not len(p):
        return 0
    br = np.flatnonzero(np.diff(p) > 2 * tol)
    starts, ends = p[np.r_[0, br + 1]] - tol, p[np.r_[br, len(p) - 1]] + tol
    # Merging intervals for the same mark prevents counting two peaks as two hits.
    best = 0
    for scale in (1 + np.arange(-4, 5) / 400 if mode == "free" else [1.]):
        left, right = {"nominal": (.5, .5), "fixed": (.495, .505),
                       "free": (0., total - t[-1] * scale)}[mode]
        a = (starts - t[:, None] * scale).ravel()
        b = (ends - t[:, None] * scale).ravel()
        ok = (a <= right) & (b >= left)
        if not np.any(ok):
            continue
        a = np.sort(np.maximum(a[ok], left))
        b = np.sort(np.minimum(b[ok], right))
        coverage = np.arange(1, len(a) + 1) - np.searchsorted(b, a, side="left")
        best = max(best, int(coverage.max()))
    assert best <= len(t)
    return best


def evaluate(t, p, total, tol):
    return [sweep(t, p, tol, total, m) for m in ("nominal", "fixed", "free")]


def decoys(t, p, total):
    rng = np.random.default_rng(20261231)
    g = np.diff(t)
    test = lambda z: sweep(np.r_[0, np.cumsum(z)], p, .002, total, "free")
    original = test(g)
    reverse = test(g[::-1])
    null = np.array([test(rng.permutation(g)) for _ in range(999)])
    q99 = np.sort(null)[989]
    print("free comparison original reversal permutation-median p99 maximum >=original/999",
          original, reverse, int(np.median(null)), q99, null.max(), (null >= original).sum())
    if len(g) == 4:
        print("at least as high among all 24 permutations", sum(test(z) >= original for z in permutations(g)))
    return original > max(reverse, q99)


def candidate(k, label, t, rms, rate):
    total = rms.shape[1] / rate
    print("clip", k, label, "marks", len(t))
    peak = peaks(rms.max(axis=0), rate)
    count = sweep(t, peak, .002, total, "fixed")
    sep = min(sweep(t, peaks(channel, rate), .002, total, "fixed") for channel in rms)
    for soft in (False, True):
        for ch, trace in enumerate([rms.max(axis=0), *rms] if len(rms) > 1 else [rms.max(axis=0)]):
            p = peaks(trace, rate, soft)
            print("soft" if soft else "main", "channel", ch or "max", "peaks", len(p),
                  *["/".join(map(str, evaluate(t, p, total, tol))) for tol in (.001, .002, .005)])
    margin = decoys(t, peak, total)
    print("constrained criterion", (count >= 12 and sep >= 10 and margin) if len(t) == 15 else count == 5)


def run(s19, s01, dom, pair, controls):
    pins = {int(i): h for i, h in csv.reader(Path(__file__).with_name("pins_s07.tsv").open(), delimiter="\t")}
    a = read(s19, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    b = read(s01, "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")
    d = read(dom, "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45")
    t = template(b[2486])
    y = np.zeros((1, round((1 + t[-1]) * 48000)))
    for phase, count in ((0, 0), (1, 15)):
        y[0, np.rint((t + .5) * 48000).astype(int)] = phase
        p = peaks(energy(y, 48000)[0], 48000)
        assert evaluate(t, p, len(y[0]) / 48000, .002) == [count] * 3
    print("Silent and impulse checks passed")
    tests = []
    for k in range(1204, 1214):
        x, rate = audio(controls, k, pins)
        u = template(a[k - 1202])
        p = peaks(energy(x, rate).max(axis=0), rate)
        h = sweep(u, p, .002, x.shape[1] / rate, "fixed")
        tests.append((h, len(u)))
    print("Controls 1204-1213", *[f"{h}/{n}" for h, n in tests])
    print("Controls at >=80% of marks", sum(5*h >= 4*n for h, n in tests), "of", len(tests))
    print("Columns nominal/constrained/free at 1, 2 and 5 ms")
    for k, rules in [(1495, [("S01-2486", t)]), (246, [("S19A-2166", template(a[2166])),
                     ("S19A-2035", template(a[2035])), ("Dominica-856", template(d[856]))])]:
        x, rate = audio(pair, k, pins)
        rms = energy(x, rate)
        for label, u in rules:
            candidate(k, label, u, rms, rate)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
