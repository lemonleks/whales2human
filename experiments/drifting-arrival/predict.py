"""Forecast a second arrival on one recording with past evidence from either tag."""

from pathlib import Path
import sys
from hashlib import sha256
import csv

import numpy as np
from scipy.signal import sosfilt
import soundfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import two_tag_labels as tag  # noqa: E402

HZ = 60000
SHIFT = 71400
START = 45 * HZ
END = 125 * HZ
SPLIT = 97 * HZ
METHODS = ["line", "own", "other", "older", "mean"]
FILES = ["sw140a_Coda_15.flac", "sw140b_Coda_19.flac"]


def read(folder):
    assert (
        sha256(Path(tag.__file__).read_bytes()).hexdigest()
        == "c3382b65a69363acd74ac2813b3f96dbbbb11f895b40df38b62002a71ad8680d"
    )
    manifest = ROOT / "sensor-shape.sha256"
    assert (
        sha256(manifest.read_bytes()).hexdigest()
        == "bf967176bb164c1a0a5417f8783483c2d13f7b7dca2a13dedde3c06201a6baac"
    )
    expected = {n: h for h, n in map(str.split, manifest.read_text().splitlines())}
    for name in FILES:
        path = folder / name
        assert sha256(path.read_bytes()).hexdigest() == expected[name]
        x, fs = soundfile.read(path)
        assert fs == HZ and x.ndim == 1
        yield x


def pairing(x, y):
    pairs = [
        (i, j)
        for i, s in enumerate(x)
        for j, t in enumerate(y)
        if x[0, 0] <= t[0] <= x[-1, 0] and min(t - s) >= 0.0005 and max(t - s) <= 0.300
    ]
    paths = []
    for k, (i, j) in enumerate(pairs):
        best = []
        for m, (a, b) in enumerate(pairs[:k]):
            if i <= a or j <= b or len(paths[m]) <= len(best):
                continue
            shift = (y[j] - x[i]) - (y[b] - x[a])
            if max(abs(shift)) <= 0.001 + 0.010 * (x[i, 0] - x[a, 0]):
                best = paths[m]
        paths.append(best + [(i, j)])
    return max(paths, key=len, default=[])


def calibrate(raw):
    a, b = [
        tag.detect(x[: START + delta], HZ)
        for x, delta in zip(raw, [0, SHIFT], strict=True)
    ]
    acc, chains = tag.match(a, b, SHIFT / HZ)
    chains, _ = tag.echo_screen(acc, chains, a, b)
    large = sorted(chains, key=len, reverse=True)[:2]
    assert len(large) == 2 and len(large[-1]) >= 30
    x, y = [
        np.array([[a["onset"][acc[i][0]], b["onset"][acc[i][1]]] for i in chain])
        for chain in large
    ]
    direct, reverse = pairing(x, y), pairing(y, x)
    if len(reverse) > len(direct):
        x, y, direct = y, x, reverse
    assert len(direct) == 46
    p, q = np.array(direct).T
    return np.array(
        [
            np.polynomial.polynomial.polyfit(s, t - s, 1)
            for s, t in zip(x[p].T, y[q].T, strict=True)
        ]
    )


def triggers(y, ready, end):
    rms = np.sqrt(np.convolve(y * y, np.full(12, 1 / 12), "full")[: len(y)])
    events = []
    for sec in range(ready // HZ, (end - 1) // HZ + 1):
        a = sec * HZ
        limit = 8 * np.median(rms[a - HZ : a])
        candidates = a + np.flatnonzero(rms[a : min(end, a + HZ)] >= limit)
        while (i := np.searchsorted(candidates, ready)) < len(candidates):
            events.append(candidates[i])
            ready = candidates[i] + HZ // 4
    return np.array(events, dtype=int)


def feedback(y, k):
    shifts = np.arange(-480, 481, 15)
    power = (y[k + shifts[:, None] + np.arange(-60, 60)] ** 2).sum(1)
    inc = 0.0
    if power.max() > 0 and power.max() >= 2 * np.median(power):
        inc = 0.25 * np.clip(shifts[power.argmax()], -240, 240)
    return inc


def track(raw, delta, fit):
    y = sosfilt(tag.bandpass(HZ), raw)
    ticks = triggers(y, START + delta, END + delta)
    line = ticks * (1 + fit[1]) + HZ * fit[0]
    corrections = [0.0]
    complete = [-10 * HZ]
    for t, estimate in zip(ticks, line, strict=True):
        assert complete[-1] < t
        k = round(estimate + corrections[-1])
        assert 600 <= k - t <= 13200 and k + 540 <= len(y)
        inc = feedback(y, k)
        corrections.append(np.clip(corrections[-1] + inc, -3600, 3600))
        complete.append(k + 539)
    return y, ticks, line, np.array(complete), np.array(corrections)


def forecast(raw, fit):
    _, _, _, completed, adjust = track(raw[0], 0, fit[0])
    y, t, line, _, own = track(raw[1], SHIFT, fit[1])
    own = own[:-1]
    other, older = [
        adjust[np.searchsorted(completed, t - SHIFT - g * HZ) - 1] for g in [1, 2]
    ]
    correction = np.stack([np.zeros_like(own), own, other, older, (own + other) / 2])
    k = np.rint(line + correction).astype(int)
    assert ((k - t >= 600) & (k - t <= 13200)).all()
    return y, t, k


def measure(y, indices):
    assert indices.min() >= 5040 and indices.max() + 5040 <= len(y)
    shifts = np.arange(-8, 9) * 600
    values = y[indices[:, None, None] + shifts[:, None] + np.arange(-240, 240)]
    db = 10 * np.log10(np.sum(values**2, axis=2) + 1e-24)
    return np.column_stack(
        [db[:, j] >= 3 + np.median(np.delete(db, j, axis=1), axis=1) for j in range(17)]
    )


def report(raw, y, t, predicted, out):
    rel = t - SHIFT
    intervals = np.diff(t)
    regular = (intervals >= 15000) & (intervals <= 36000)
    mid = np.zeros(len(t))
    mid[1:-1] = (intervals[1:] - intervals[:-1]) / 2
    eligible = (abs(mid) >= 480) & np.r_[False, regular] & np.r_[regular, False]
    bin_id = (rel - START) // (10 * HZ)
    allhits = []
    print(
        "triggers",
        len(t),
        "gap",
        sum(rel < SPLIT),
        "tail",
        sum(rel >= SPLIT),
        "midpoint",
        sum(eligible),
    )
    for name, k in zip(METHODS, predicted, strict=True):
        print(name)
        h = measure(y, k)
        yes = h[:, 8]
        allhits.append(yes)
        clipped = (abs(raw[1][k[:, None] + np.arange(-240, 240)]) >= 0.999).any(1)
        shifts = np.column_stack([measure(y, k + q)[:, 8] for q in [-24000, 24000]])
        for label, mask in [
            ("gap", rel < SPLIT),
            ("tail", rel >= SPLIT),
            ("all", rel >= START),
        ]:
            total = h[mask].sum(0)
            uncut = mask & ~clipped
            print(
                label,
                sum(mask),
                "hits",
                total[8],
                "shifts",
                *np.delete(total, 8),
                "cycle",
                *shifts[mask].sum(0),
                "unclipped",
                sum(yes & uncut),
                sum(uncut),
            )
        actual = yes[eligible]
        displaced = measure(y, k[eligible] + np.rint(mid[eligible]).astype(int))[:, 8]
        print(
            "midpoint",
            sum(actual),
            sum(displaced),
            "wins losses",
            sum(actual & ~displaced),
            sum(~actual & displaced),
        )
        print("bins", *np.bincount(bin_id, weights=yes, minlength=8).astype(int))
        gain = yes.astype(int) - allhits[0]
        low = min(gain[bin_id != z].mean() for z in range(8))
        print(
            "vs line",
            sum(gain > 0),
            sum(gain < 0),
            "min leave-bin-out gain",
            round(low, 5),
        )
    print(
        "own only / other only",
        sum(allhits[1] & ~allhits[2]),
        sum(~allhits[1] & allhits[2]),
    )
    print("bin sizes", *np.bincount(bin_id, minlength=8))
    if out:
        with Path(out).open("x", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(["B_sample"] + [s + "_sample" for s in METHODS] + METHODS)
            writer.writerows(
                zip(t, *predicted, *np.array(allhits, dtype=int), strict=True)
            )


def check_cuts(raw, fit, t, k):
    for stop in (65, 95, 115):
        modified = []
        for sig, off in zip(raw, [0, SHIFT], strict=True):
            x = sig.copy()
            x[stop * HZ + off + 1 :] = 0.0
            modified.append(x)
        assert np.array_equal(calibrate(modified), fit)
        _, test, p = forecast(modified, fit)
        a = t <= stop * HZ + SHIFT
        b = test <= stop * HZ + SHIFT
        assert np.array_equal(test[b], t[a]) and np.array_equal(p[:, b], k[:, a])
        print("unchanged through", stop, sum(a))


def main():
    raw = list(read(Path(sys.argv[1])))
    fit = calibrate(raw)
    print("prefix 46 intercept and slope", *(f"{z:.10f}" for z in fit.flat))
    y, t, k = forecast(raw, fit)
    report(raw, y, t, k, sys.argv[2] if len(sys.argv) > 2 else None)
    check_cuts(raw, fit, t, k)


if __name__ == "__main__":
    main()
