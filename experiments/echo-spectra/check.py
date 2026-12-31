"""Independent T-5220 check, including the disjoint dates and predecessor veto.

At repository root: python3 -I -B experiments/echo-spectra/check.py FIRST OLDER
No main scoring or acquisition code is imported. Only the pinned selectors
are shared. Optional --rows prints all per-encounter counts and exact scores.
"""
from bisect import bisect_left, bisect_right
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
from statistics import mean
import argparse
import random
import runpy

import numpy as np
from scipy import signal
import soundfile as sf

RATE = 197368
HANN = signal.windows.hann(1973, sym=True)
FREQ = RATE * np.arange(1025)
BINS = [(FREQ >= a*2048) & (FREQ < (a+1000)*2048) for a in range(3000, 18000, 1000)]
SOS = signal.butter(4, [3000, 18000], btype="bandpass", fs=RATE, output="sos")


def read(root, meta):
    # Original frame IDs are retained. Decode from the beginning without seeking.
    with sf.SoundFile(root / f"{meta['encounter']:02d}.flac") as f:
        assert f.samplerate == RATE and f.channels == 1
        x = f.read(meta["samples"], dtype="float64")
    assert len(x) == meta["samples"] and np.isfinite(x).all()
    return signal.sosfilt(SOS, x)


def spectrum(y, i):
    energy = abs(np.fft.rfft(HANN * y[i-197:i+1776], n=2048))**2
    z = np.log([max(1e-30, sum(energy[b])) for b in BINS])
    if max(z) == min(z):
        return np.zeros(15)
    z -= z.mean()
    return z / np.linalg.norm(z)


def levels(y):
    # Direct 40-term convolution avoids subtracting long cumulative sums.
    energy = np.convolve(np.pad(np.square(y), (19, 20)), np.ones(40), "valid")
    np.maximum(energy, 1e-30, out=energy)
    db = energy.copy()
    for a in range(0, len(energy), RATE):
        block = db[a:a+RATE]
        block /= np.median(block[::40])
    np.log10(db, out=db)
    db *= 10
    return energy, db


def anchors(y, meta):
    energy, db = levels(y)
    local = np.flatnonzero((db[1:-1] >= 18) &
                           (energy[1:-1] > energy[:-2]) &
                           (energy[1:-1] >= energy[2:])) + 1
    t0 = F(meta["origin"])
    picks = []
    for i in map(int, local):
        t = F(meta["first_sample"] + i, RATE) - t0
        if meta["start"] <= t < meta["end"] and np.argmax(energy[i-789:i+790]) == 789:
            picks.append((i, t))
    return db, picks


def bounds(i, t, meta, name, sign, shift):
    ms = F(meta["y"+name]) + F(meta["v"+name])*(t-F(meta[name]))
    d = sign*ms + shift
    return tuple(round(i + RATE*(d+j)/1000) for j in (-3, 3))


def label(db, i, t, meta, sign=1, shift=0):
    def lit(name):
        def probe(c):
            lo, hi = bounds(i, t, meta, name, sign, shift+c)
            return db[lo:hi+1].max()
        z = probe(0)
        return z >= 10 and z - np.median([probe(x) for x in (-20, -10, 10, 20)]) >= 4
    return int(lit("a")) + 2*int(lit("b"))


def veto(picks, meta, shift):
    # Every original peak can be a predecessor, including vetoed ones.
    positions = [i for i, t in picks]
    rejected = set()
    for j, (i, t) in enumerate(picks):
        for name in "ab":
            lo, hi = bounds(i, t, meta, name, 1, shift)
            a = bisect_left(positions, lo, j+1)
            b = bisect_right(positions, hi, a)
            rejected.update(positions[a:b])
    return rejected


def pair(rows, cap):
    # Rows hold (sample, label, level, spectrum, previous spectrum).
    a = [r for r in rows if r[1] == 1]
    b = [r for r in rows if r[1] == 2]
    pairs = [(x, y) for x in a for y in b if RATE <= abs(x[0]-y[0])*20 <= RATE*100
             and abs(x[2]-y[2]) <= cap]
    n1, n2 = [len({p[k][0] for p in pairs}) for k in (0, 1)]
    return pairs, (n1, n2, len(pairs))


def accuracy(train, test):
    scores = []
    for index in (3, 2, 4):
        direction = sum(x[index]-y[index] for x, y in train)/len(train)
        plus = 0
        for x, y in test:
            v = np.dot(direction, x[index]-y[index])
            plus += 2 if v > 1e-12 else 0 if v < -1e-12 else 1
        scores.append(F(plus, 2*len(test)))
    return scores


def score(halves, cap, swap=False):
    (train, left), (test, right) = [pair(h, cap) for h in halves]
    if min(*left[:2], *right[:2]) < 3:
        return left + right, []
    values = accuracy(test, train) if swap else accuracy(train, test)
    return left + right, values


def audit(meta, y):
    db, picks = anchors(y, meta)
    mid = F(meta["start"] + meta["end"], 2)
    trimmed = {i for i, t in picks if t - meta["start"] < F(7, 10)}
    spectrum_cache = {}
    stats = {}

    def evaluate(labels, omit=(), cap=6, swap=False):
        counts = Counter()
        halves = [[], []]
        for (i, t), k in zip(picks, labels):
            if i in omit:
                continue
            counts[k] += 1
            if abs(t-mid) < 1:
                continue
            counts["kept"] += 1
            if k in (1, 2):
                if i not in spectrum_cache:
                    spectrum_cache[i] = spectrum(y, i), spectrum(y, i-5921)
                halves[int(t >= mid)].append((i, k, db[i], *spectrum_cache[i]))
        tally = tuple(counts[k] for k in (1, 2, 3, 0, "kept"))
        pairs, values = score(halves, cap, swap)
        return tally + pairs, values

    main = [label(db, i, t, meta) for i, t in picks]
    stats["main"] = evaluate(main)
    stats["reverse"] = evaluate(main, swap=True)
    stats["narrow"] = evaluate(main, cap=3)
    stats["decoy"] = evaluate([label(db, i, t, meta, shift=35) for i, t in picks])
    stats["trim"] = evaluate(main, trimmed)
    stats["veto"] = evaluate(main, trimmed | veto(picks, meta, 0))
    stats["shift"] = evaluate(main, trimmed | veto(picks, meta, 35))
    mirrors = Counter(label(db, i, t, meta, sign=-1) for i, t in picks)
    stats["mirror"] = tuple(mirrors[k] for k in [1, 2, 3, 0]), []
    return stats


def bootstrap(vals):
    rng = random.Random(521819)
    a = [float(x) for x in vals]
    draws = [sum(a[rng.randrange(len(a))] for _ in a) / len(a) for _ in range(20000)]
    return np.quantile(draws, [.025, .975])


def omissions(values):
    n = len(values)
    total = sum(values)
    return (total-max(values))/(n-1), (total-min(values))/(n-1)


def show(values):
    return " ".join(f"{float(x):.9f}" for x in values)


def report(table, detail):
    columns = "A B both neither outside-gap earlyA earlyB earlyPairs lateA lateB latePairs"
    print("A and B count exclusive labels. Mirrored probes give label counts only.")
    if detail:
        print("id variant", columns, "spectrum level prior")
        for i, row in table.items():
            for variant, (counts, vals) in row.items():
                print(i, variant, *counts, *vals)
    print("variant anchors", columns, "n spectrum level prior")
    for name in next(iter(table.values())):
        rows = [r[name] for r in table.values()]
        scores = [v for _, v in rows if v]
        counts = list(map(sum, zip(*(c for c, _ in rows))))
        if name == "mirror":
            print(name, sum(counts), *counts)
            continue
        print(name, sum(counts[:4]), *counts, len(scores), show(map(mean, zip(*scores))) or "unscored")
        if name == "main" and scores:
            vals = [s[0] for s in scores]
            lo, hi = bootstrap(vals)
            avg, level, prior = map(mean, zip(*scores))
            print("interval", show([lo, hi]))
            if len(vals) > 1:
                print("omissions", show(omissions(vals)))
            if len(vals) < 8:
                print("INCONCLUSIVE")
            elif avg <= F(1, 2):
                print("FAIL")
            elif avg >= F(65, 100) and lo > .5 and min(omissions(vals)) > .5 and avg > max(level, prior):
                print("PASS")
            else:
                print("INCONCLUSIVE")
    differences = [r["veto"][1][0] - r["shift"][1][0] for r in table.values()
                   if r["veto"][1] and r["shift"][1]]
    if differences:
        print("veto minus shift", len(differences), show([mean(differences)]))
        if len(differences) > 1:
            print("difference omissions", show(omissions(differences)))


def sanity():
    y = np.zeros(4*RATE)
    y[RATE] = 2
    e, db = levels(y)
    assert e[RATE-21] == 1e-30 and e[RATE-20] == 4 and e[RATE+19] == 4 and e[RATE+20] == 1e-30
    assert not spectrum(y, 5000).any()
    a, b = np.array([0., 1.]), np.array([-1., 0.])
    r = [(i*20000, 1+i%2, float(i%2), a if i%2 else b, b) for i in range(6)]
    assert score([r, r], 6)[1] == [1, 1, F(1, 2)]
    assert score([r, r[:5]], 6)[1] == []
    assert score([r, [(i, 3-k, d, v, w) for i, k, d, v, w in r]], 6)[1] == [0, 0, F(1, 2)]
    meta = dict(start=0, end=3, first_sample=0, origin="0", a=0, b=0, va="0", vb="0", ya="100", yb="260")
    db, peaks = anchors(y, meta)
    assert peaks == [(RATE-20, F(RATE-20, RATE))]
    db[:] = 0
    db[RATE+round(RATE*.103)] = 10
    assert label(db, RATE, F(1), meta) == 1 and label(db, RATE, F(1), meta, -1) == 0
    step = round(RATE*.103)
    chain = [(k*step, F(k*step, RATE)) for k in range(3)]
    assert veto(chain, meta, 0) == {step, 2*step}
    assert not veto(chain, meta, 35)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("first", type=Path)
    parser.add_argument("older", type=Path)
    parser.add_argument("--rows", action="store_true")
    args = parser.parse_args()
    sanity()
    verify = runpy.run_path(str(Path(__file__).with_name("check_ranges.py")))["verify"]
    for panel, (root, items) in verify(args.first, args.older).items():
        print(panel)
        report({r["encounter"]: audit(r, read(root, r)) for r in items}, args.rows)
