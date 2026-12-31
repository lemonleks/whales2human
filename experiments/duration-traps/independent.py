"""Direct-window, integer-rank replay. Python 3.11+, NumPy and SciPy."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from itertools import accumulate
from math import gcd
from pathlib import Path
import csv
import sys
import wave

import numpy as np
from scipy.signal import butter, resample_poly, sosfiltfilt

S01 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
S19 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
FIX = "cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494"
PINS = "1511145cda657fe198c5b96239d6ff5cba6b3770441ed182686dc362dab8f383"
TARGETS = [
    (1495, 2486, "25520bbbbcbf96e922bb94a8370e7fd1d6fc2facc797ccd9c3be5d92893438aa"),
    (246, 2200, "43d5bdbbecbc78fff8cfa397b63d16c151d25f921401acb2ae3dbda791ffd907"),
]
SOS = butter(3, (3000, 18000), btype="bandpass", fs=48000, output="sos")
LAGS = 48*np.r_[np.arange(-25, -5), np.arange(6, 26)]


def verify(path, expected):
    if sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Wrong bytes for {path.name}")


def table(path, expected):
    verify(path, expected)
    with path.open(encoding="utf-8-sig", newline="") as src:
        return dict(enumerate(csv.DictReader(src), 2))


def gaps(row):
    return [F(row[f"ICI{j}"]) for j in range(1, int(row["nClicks"]))]


def cues(intervals):
    return [round(48000*x) for x in accumulate(intervals, initial=F(1, 2))]


def ranks(path, grid):
    """Direct sums over 192 samples. Compare squared RMS without taking square roots."""
    centers, inverse = np.unique(grid.ravel(), return_inverse=True)
    local = centers[:, None]+LAGS
    wanted = np.unique(np.concatenate((centers, local.ravel())))
    with wave.open(str(path), "rb") as w:
        assert w.getsampwidth() == 2
        rate, nc = w.getframerate(), w.getnchannels()
        channels = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, nc).T
    d = gcd(rate, 48000)
    values = []
    for pcm in channels:
        y = resample_poly(pcm.astype(float)/32768, 48000//d, rate//d)
        square = sosfiltfilt(SOS, y)**2
        assert wanted.min() >= 96 and wanted.max()+96 <= len(square)
        direct = np.lib.stride_tricks.sliding_window_view(square, 192)
        energy = np.full(len(square), np.nan)
        for chunk in np.array_split(wanted, 1+len(wanted)//4096):
            energy[chunk] = direct[chunk-96].sum(axis=1)
        difference = energy[centers, None]-energy[local]
        assert np.isfinite(difference).all()
        units = 40+np.sign(difference).sum(axis=1, dtype=int)
        values.append(units[inverse].reshape(grid.shape))
    return np.asarray(values)


def report_tests(scores):
    """Grid rows 0 and 1 are the target and its reversal, respectively."""
    n = scores.shape[-1]
    sums = scores[:, :, 1:-1].sum(axis=2)
    hits = (scores[:, 0] >= 76).sum(axis=1)
    tests = np.stack((sums[:, 0] >= 68*(n-2), 5*hits >= 4*n, sums[:, 0] > sums[:, 1]), axis=1)
    return sums, hits, tests


def alternatives(rows, line):
    target = gaps(rows[line])
    options = {}
    lost = Counter()
    for i, row in rows.items():
        if int(row["nClicks"]) != 15 or i == line:
            continue
        g = gaps(row)
        if not F(7, 10) <= sum(g) <= 2:
            lost["duration"] += 1
        elif min(g) < F(3, 100):
            lost["short"] += 1
        else:
            alt = [x*sum(target)/sum(g) for x in g]
            if max(abs(a-b) for a, b in zip(accumulate(alt), accumulate(target))) <= F(1, 1000):
                lost["near"] += 1
            else:
                options[i] = cues(alt)
    print("Excluded by duration, gap, near", lost["duration"], lost["short"], lost["near"])
    print("S01 alternative lines", *options)
    return list(options.values())


def candidate(path, rows, line):
    g = gaps(rows[line])
    times = cues(g)
    print("Clip", path.stem, "S01 line", line)
    alt = alternatives(rows, line)
    offsets = [j for j in range(-40, 41) if j]
    shifted = [[t+j*48 for t in times] for j in offsets]
    rng = np.random.default_rng(5223)
    permuted = [cues(rng.permutation(g)) for _ in range(2048)]
    grid = np.array([times, cues(reversed(g)), *alt, *shifted, *permuted])
    assert np.count_nonzero(grid[:, 0] != times[0]) == 80
    scores = ranks(path, grid)
    sums, hits, tests = report_tests(scores)
    denominator = 80*(len(times)-2)
    print("Interior denominator", denominator, "units per click 80")
    for ch, s in enumerate(sums):
        target = s[0]
        a, b, c = np.split(s[2:], [len(alt), len(alt)+80])
        print("Channel", ch+1, "ranks in units", *scores[ch, 0])
        print("Target, reverse", target, s[1], "hits", hits[ch], "gates", *tests[ch].astype(int))
        print("Other lines", *a, "at least target", sum(a >= target))
        print("Nonzero shifts at least target", sum(b >= target), "of", len(b), "max", max(b),
              "ms", *(d for d, val in zip(offsets, b) if val == max(b)))
        print("Permutations at least target", sum(c >= target), "of", len(c), "max", max(c))
    assert len(alt) < 100
    print("Decision abstain")


def roster(rows, fixes, folder, manifest):
    verify(manifest, PINS)
    pins = {k: h for h, k in (s.split() for s in manifest.read_text().splitlines())}
    by_rec = {}
    for line in range(2, 220):
        row = rows[line]
        assert row["Tag"] == "sw061b"
        by_rec.setdefault(row["REC"], []).append(line)
    order = [i for batch in by_rec.values() for i in sorted(batch, key=lambda i: int(rows[i]["Whale"]))]
    files = []
    for index in range(1204, 1423):
        path = folder/f"{index}.wav"
        verify(path, pins["S07/"+path.name])
        if index != 1390:
            files.append(path)
    flagged = {int(row["line"]) for row in fixes.values()}
    cuts = Counter()
    selected = []
    for line, path in zip(order, files, strict=True):
        r = rows[line]
        with wave.open(str(path), "rb") as w:
            assert (w.getframerate(), w.getnchannels(), w.getsampwidth()) == (120000, 2, 2)
            assert abs((1+F(r["Duration"]))*120000-w.getnframes()) <= 2
        f = int(F(r["Focal"]))
        if line in flagged:
            cuts[f, "repair"] += 1
        elif int(r["nClicks"]) < 5:
            cuts[f, "size"] += 1
        elif min(gaps(r)) < F(3, 100):
            cuts[f, "gap"] += 1
        else:
            selected.append((line, path, f, gaps(r)))
    return selected, cuts


def calibrate(rows, fixes, folder, manifest):
    selected, cuts = roster(rows, fixes, folder, manifest)
    votes = {0: [], 1: []}
    for line, path, f, g in selected:
        two = np.array([cues(g), cues(reversed(g))])
        scores = ranks(path, np.vstack((two, two+1440)))
        decisions = []
        for i in (0, 2):
            sums, hit, tests = report_tests(scores[:, i:i+2])
            decisions.append(tests.all(axis=0))
            if i == 0 and not tests.all():
                print("Missed line", line, "clip", path.stem, "raw sums", *sums[:, 0],
                      "of", 80*(len(g)-1), "hits", *hit, "of", len(g)+1)
        votes[f].append(decisions)
    print("Verified 219 hashes and 218 joins")
    for f, group in votes.items():
        print("Focal", f, "lost repair, size, gap", *(cuts[f, k] for k in ("repair", "size", "gap")))
        z = np.array(group)
        for i, name in enumerate(("zero", "plus30")):
            joint = z[:, i].all(axis=1)
            print(name, "n", len(z), "mean, hits, reverse, joint", *z[:, i].sum(axis=0), joint.sum())
            if f == 0 and i == 0:
                print("At least half nonfocal", bool(2*joint.sum() >= len(z)))


def run(s01, s19, repairs, wav, manifest, candidates):
    rows = table(s01, S01)
    for num, line, expected in TARGETS:
        wavfile = candidates/f"{num}.wav"
        verify(wavfile, expected)
        candidate(wavfile, rows, line)
    calibrate(table(s19, S19), table(repairs, FIX), wav, manifest)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    if len(sys.argv) != 7:
        sys.exit("independent.py S01.csv S19A.csv rows.csv S07 stereo-caller-label.sha256 candidates")
    run(*map(Path, sys.argv[1:]))
