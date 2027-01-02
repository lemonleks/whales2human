"""Locate spare-column transients using only the first 32 seconds in two files."""

import csv
from decimal import Decimal
from pathlib import Path
import hashlib
from math import exp, log, ceil
import numpy as np
from scipy.signal import butter, sosfiltfilt
import soundfile as sf

DIR = Path(__file__).parent
ROOT = Path("inputs/01_data")
RATE = 256000
FILES = ("081356", "085315", "085452")
START = (0, 2359, 2456)
DELAYS = np.array([0, 1, -1, 2, -2, 4, -4, 8, -8, 16, -16, 32, -32]) * 256


def check():
    for f in (DIR / "audio.sha256", DIR.parent / "sparring-raw.sha256"):
        for line in f.read_text().splitlines():
            h, s = line.split()
            if s.startswith("01_data/"):
                with (Path("inputs") / s).open("rb") as src:
                    assert hashlib.file_digest(src, "sha256").hexdigest() == h


def ticks(records, key):
    values = [Decimal(x[key]) * RATE for x in records]
    assert all(v == round(v) for v in values)
    return np.array([int(v) for v in values])


def load_times(file):
    with (ROOT / "ground_truth_optical/localization_optical_dataset.csv").open() as f:
        rows = [o for o in csv.DictReader(f) if int(o["session_id"]) == int(file)]
    with (
        ROOT / f"ground_truth_acoustic/20230504_{file}_validated_clicks.csv"
    ).open() as f:
        marks = list(csv.DictReader(f))
    return ticks(rows, "T_H0_loc"), ticks(marks, "T_H0")


def edges(x):
    sos = butter(4, 3000, "highpass", fs=RATE, output="sos")
    y = sosfiltfilt(sos, x)
    p = np.sqrt(np.maximum(0, y[1:-1] ** 2 - y[:-2] * y[2:]))
    a = np.flatnonzero(p / np.median(p) > 80)
    gap = ceil(log(0.01 / 256) / log(exp(log(0.01) / 256)))
    assert gap == 565
    return a[np.r_[a[0] > 0, np.diff(a) > gap]][1:] - 1


def inventory(file, i, x, k):
    keep = k[(k >= 25600) & (k + 31488 + 25856 <= len(x))]
    assert k.min() >= 2560 and k.max() + 2816 <= len(x)
    print(file, i, "common rows", len(keep))
    for hz in (3000, 5000):
        y = sosfiltfilt(butter(4, hz, "highpass", fs=RATE, output="sos"), x)
        if i == 4:
            y *= -3

        def power(t):
            return np.mean(y[t[..., None] + np.arange(256)] ** 2, axis=-1)

        ratio = np.sqrt(
            np.maximum(1e-16, power(k))
            / np.maximum(1e-16, (power(k - 2560) + power(k + 2560)) / 2)
        )
        print(
            file, i, hz, "ratio and count", f"{np.median(ratio):.4f}", sum(ratio >= 3)
        )
        if hz == 3000:
            offsets = np.arange(-100, 224)
            db = 10 * np.log10(
                np.maximum(
                    1e-16,
                    np.vstack(
                        [
                            power(t[:, None] + offsets * 256)
                            for t in np.array_split(keep, 32)
                        ]
                    ),
                )
            )
            for shift in (0, 50, 123):
                med = np.median(db[:, shift : shift + 201], axis=0)
                a = med.argmax()
                print(
                    file,
                    i,
                    "shift peak-ms dB",
                    shift,
                    a - 100,
                    f"{med[a] - np.median(med):.2f}",
                )


def candidates(file, keys):
    out = []
    with sf.SoundFile(ROOT / f"raw_audio/20230504_{file}UTC_V12.wav") as f:
        assert (f.samplerate, f.channels, f.subtype, len(f)) == (
            RATE,
            5,
            "PCM_16",
            24714720,
        )
        for i in range(5):
            f.seek(0)
            x = np.concatenate([z[:, i].copy() for z in f.blocks(blocksize=65536)])
            inventory(file, i, x, keys)
            if i not in (0, 2, 3):
                continue
            t = edges(x)
            print(file, "channel", i, "triggers", len(t))
            if i == 0:
                assert np.isin(keys, t).all()
            else:
                out.append(t)
    return out


def votes(k, events, wide=False):
    diff = (events[None, :] - k[:, None]).ravel()
    diff = np.sort(diff[abs(diff) <= (7808 if wide else 7680)])
    d = np.arange(-7680, 7681)
    n = np.searchsorted(diff, d + 128, side="right") - np.searchsorted(diff, d - 128)
    return n


def winners(n):
    return np.flatnonzero(n == n.max()) - 7680


def peak(keys, events):
    k = keys[keys < 32 * RATE]
    n = votes(k, events)
    best = min(winners(n), key=lambda x: (abs(x), x))
    return int(best), len(k), int(n.max())


def predict(k, origin, model):
    a, b = model
    den = 2359 * RATE
    return np.rint((a * den + (b - a) * ((origin - 16) * RATE + k)) / den).astype(int)


def errors(target, t):
    j = np.searchsorted(t, target)
    lo = t[(j - 1).clip(0, len(t) - 1)]
    hi = t[j.clip(0, len(t) - 1)]
    err = np.where(abs(target - lo) <= abs(target - hi), lo, hi) - target
    ok = (target >= 0) & (target < 24714720)
    return err, ok


def joint(k, c, delta):
    return np.logical_and.reduce(
        [ok & (abs(r) <= 128) for t, v in zip(c, delta) for r, ok in [errors(k + v, t)]]
    )


def score(k, origin, c, models, label):
    if not len(k):
        return
    pred = [predict(k, origin, m) for m in models]
    for ch, (t, p) in enumerate(zip(c, pred), 2):
        target = k + p
        err, avail = errors(target, t)
        z = err[avail]
        print(
            label,
            ch,
            "outside extra rows on same trigger med medabs counts",
            sum(~avail),
            len(z) - len(np.unique((target + err)[avail])),
            np.median(z),
            np.median(abs(z)),
            *[sum(abs(z) <= lim) for lim in (32, 64, 128, 256, 512)],
        )
    common = [joint(k, c, [p + offset for p in pred]) for offset in DELAYS]
    counts = [int(sum(mask)) for mask in common]
    same = joint(k, c, [0, 0])
    base = joint(k, c, [m[0] for m in models])
    print(
        label,
        "n joint zero constant shifts",
        len(k),
        counts[0],
        sum(same),
        sum(base),
        *counts[1:],
    )
    for cond, name in [(common[0], "hit"), (~common[0], "miss")]:
        if cond.any():
            i = np.flatnonzero(cond)[0]
            print(
                label,
                name,
                int(k[i]),
                *[int(errors(k + p, t)[0][i]) for t, p in zip(c, pred)],
            )
    print(
        label,
        "pass",
        counts[0] * 2 >= len(k)
        and 20 * (counts[0] - max(int(sum(same)), *counts[1:])) >= 3 * len(k),
    )


def evaluate(data):
    models = []
    for ch in (0, 1):
        fit = [peak(loc, c[ch]) for loc, valid, c in data[:2]]
        print("channel", ch + 2, "peak n support", fit)
        models.append([v[0] for v in fit])
    for (loc, valid, c), s, origin in zip(data, FILES, START):
        for name, k in (("loc", loc), ("validated", valid)):
            for part, ix in (
                ("start", k < 32 * RATE),
                ("later", k >= 32 * RATE),
                ("all", np.ones(len(k), bool)),
            ):
                score(k[ix], origin, c, models, s + "-" + name + "-" + part)

    return models


def measure():
    check()
    data = []
    for file in FILES:
        loc, valid = load_times(file)
        c = candidates(file, loc)
        data.append((loc, valid, c))
    return data, evaluate(data)
