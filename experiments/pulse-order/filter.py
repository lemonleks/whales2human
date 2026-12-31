"""Exploratory waveform checks after the raw S07 order test. See filter.md."""
from fractions import Fraction as F
from pathlib import Path
import runpy
import sys
import wave

import numpy as np
from scipy.signal import butter, hilbert, sosfiltfilt

BAND = butter(4, (2000, 40000), btype="bandpass", fs=120000, output="sos")


class Window:
    """Use direct products. Verify the same lags and choices by zero-padded FFT."""
    tested = 0

    def __init__(self, x):
        power = (x*x).sum(axis=1)
        assert np.isfinite(power).all() and min(power[:2]) > 0
        self.size = 4 if min(power[2:]) > 0 else 2
        self.x = x[:self.size]
        self.power = power[:self.size]
        ac = abs(np.fft.irfft(abs(np.fft.rfft(self.x, n=4096))**2, n=4096))
        self.fft = ac[:, :1081]/ac[:, :1]
        self.cache = {}

    def at(self, k):
        if k not in self.cache:
            direct = abs((self.x[:, :-k]*self.x[:, k:]).sum(axis=1))/self.power
            assert max(abs(direct-self.fft[:, k])) < 1e-11
            Window.tested += len(direct)
            self.cache[k] = np.stack([direct, self.fft[:, k]])
        return self.cache[k]


def windows(samples, cue):
    assert 7200 <= cue <= len(samples)-3600
    x = np.vstack([samples[t-3600:t+3600].T for t in (cue, cue-3600)])
    y = sosfiltfilt(BAND, x)
    e = abs(hilbert(y))
    floor = np.median(e[:, 1920:2760], axis=1, keepdims=True).clip(min=1e-12)
    ratio = e[:, 3240:5160].max(axis=1)/floor[:, 0]
    a, b, c = [v[:, 3240:5160] for v in (x, y, e)]

    def center(v):
        return v-v.mean(axis=1, keepdims=True)

    centered = center(a)
    stats = np.stack([a.mean(axis=1), abs(a).max(axis=1), abs(centered).max(axis=1),
                      np.sqrt((centered**2).mean(axis=1))])
    return [Window(center(b)), Window(center(c)), Window((c-floor).clip(min=0))], stats, ratio


def decide(difference):
    joint = np.where(abs(difference) <= 1e-10, 1, 2*(difference > 0))
    assert np.array_equal(joint[0], joint[1])
    return tuple(F(int(x), 2) for x in joint[0])


def order(a, b, k, l):
    n = min(a.size, b.size)
    return decide(a.at(k)[:, :n]+b.at(l)[:, :n]-a.at(l)[:, :n]-b.at(k)[:, :n])


def run(program, table, repairs, wav, manifest):
    api = runpy.run_path(str(program))
    rows, groups, pairs, low, _ = api["inputs"](table, repairs, wav, manifest)
    mapping, _ = api["roster"](wav, manifest, rows)
    near = api["crowded"](rows)

    def report(name, scores):
        lost = sum(len(x) < 4 for _, x in scores)
        for value in range(2 if lost else 1):
            label = f"{name} {lost} missing earlier as {value}" if lost else name
            data = [(i, (*x, F(value), F(value)) if len(x) == 2 else x) for i, x in scores]
            api["report"](label, data, groups)

    for f in (0, 1):
        print("Focal", f)
        targets = {(p.line, j) for p in pairs[f] for j in (p.index, p.index+1)}
        needed = targets | {(i, j) for i, j, _ in low[f]}
        profiles, erased, ratios, stats = {}, set(), [], []
        for i in sorted({i for i, j in needed}):
            with wave.open(str(mapping[i]), "rb") as fp:
                samples = np.frombuffer(fp.readframes(fp.getnframes()), dtype="<i2").reshape(-1, 2)/32768
            for j, t in enumerate(api["offsets"](rows[i]), 1):
                if (i, j) not in needed:
                    continue
                w, data, r = windows(samples, round(120000*(F(1, 2)+t)))
                assert w[0].size == w[1].size == 4
                profiles[i, j] = w
                if (i, j) in targets:
                    stats.append(data)
                if w[2].size == 2:
                    assert all(data[1, r <= 1] > 0)
                    erased.add((i, j))
                    ratios.extend(r[r <= 1])

        stats = np.array(stats)
        print("Marks in main pairs", len(stats), "columns current1 current2 earlier1 earlier2")
        for label, v in zip(("mean", "peak", "centered peak", "centered RMS"), np.median(stats, axis=0)):
            print("Median", label, api["numbers"](v))
        print("Negative means", *(stats[:, 0] < 0).sum(axis=0))
        print("Absolute mean >= 90% of peak", *(abs(stats[:, 0]) >= .9*stats[:, 1]).sum(axis=0))
        print("Main and low marks, erased, erased first, erased crowded", len(needed), len(erased),
              sum(j == 1 for i, j in erased), len(near & erased))
        if ratios:
            print("Erased windows with nonzero raw peak, min/median/max envelope peak over floor",
                  len(ratios), api["numbers"]([min(ratios), np.median(ratios), max(ratios)]))

        for method, name in enumerate(("band", "envelope", "floor")):
            print(name)
            main, clean, donor, short = [], [], [], []
            for p in pairs[f]:
                a = profiles[p.line, p.index][method]
                b = profiles[p.line, p.index+1][method]
                x = order(a, b, p.u.k, p.v.k)
                main.append((p.line, x))
                if not (p.clipped or p.near):
                    clean.append((p.line, x))
                alt = [order(a, b, q.u.k, q.v.k)[:2] for q in pairs[f]
                       if p.cell == q.cell and groups[p.line] != groups[q.line]]
                if alt:
                    donor.append((p.line, (*x[:2], *api["average"](alt))))
            for i, j, m in low[f]:
                u = profiles[i, j][method]
                short.append((i, decide(u.at(m.k)-u.at(2*m.k))))
            for label, values in (("main", main), ("isolated", clean), ("donors", donor), ("low", short)):
                report(label, values)
    print("Direct values checked against FFT with error <1e-11", Window.tested)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    if len(sys.argv) != 6:
        sys.exit("filter.py order.py S19A.csv rows.csv S07 stereo-caller-label.sha256")
    run(*map(Path, sys.argv[1:]))
