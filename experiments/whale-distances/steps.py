"""The arrivals of a click, read off what stack.py kept: when does the sound around the clicks of a whale grow louder at once, and from how steep does the new sound come?

python3 steps.py arrivals.csv.gz STACKED ... One line for each arrival in each minute of each whale: ms after the click that listen.py followed, degrees above the horizon, rise in dB (empty where
only the phases show it), loudness in dB over the noise, agreement of the phases (1 is best)"""

import collections
import csv
import gzip
import multiprocessing
import pathlib
import sys

import numpy as np
from stack import BEFORE, STEEP

QUIET = 0.35  # dB, the smallest rise that is taken
APART = 7  # ms
STEEP_ENOUGH, CLEAR = (
    8.0,
    6.0,
)  # degrees; standard deviations: a faint arrival that is not louder than what is there already still turns the phases, if it is steep


def arrivals(image, loud, image0, loud0):
    """Rows: ms after the click, degrees above the horizon, rise in dB, loudness in dB, agreement of the phases"""
    image, image0, loud, loud0 = (np.asarray(v, float) for v in (image, image0, loud, loud0))
    base = np.median(image0, 0)
    n, out = len(loud), []
    rise = lambda e: np.array([e[i + 1 : i + 4].mean() - e[max(0, i - 5) : i - 1].mean() if 6 <= i < n - 4 else 0.0 for i in range(n)])
    up, noise = rise(loud), rise(loud0)
    least = max(QUIET, 4.5 * 1.4826 * np.median(abs(noise)))
    left = up.copy()
    while left.max() >= least:
        i = int(left.argmax())
        left[max(0, i - APART + 1) : i + APART] = 0
        after, before = image[i + 1 : i + 7].mean(0) - base, image[max(0, i - 8) : i - 1].mean(0) - base
        share = min(1.0, 10 ** (-up[i] / 10))  # so much of the sound after the rise is still the old one
        new = after - share * before
        k = int(new.argmax())
        q = np.clip(k, 1, len(STEEP) - 2)
        a, b, c = new[q - 1 : q + 2]
        bend = a - 2 * b + c
        out.append(
            (i - BEFORE, STEEP[q] + 1.5 * np.clip(0.5 * (a - c) / bend, -1, 1) if bend < 0 and k == q else STEEP[k], up[i], loud[i + 1 : i + 4].mean(), new[k])
        )
    out += [f for f in faint(image - base, image0 - base) if all(abs(f[0] - o[0]) >= APART for o in out)]
    out.sort()
    return np.array(out).reshape(-1, 5), least


def faint(image, image0):
    """Arrivals that only the phases show. Their loudness is not known (NaN)"""
    h = np.flatnonzero(STEEP >= STEEP_ENOUGH)
    step = lambda v: np.array([v[i + 1 : i + 6].mean(0) - v[max(0, i - 7) : i - 1].mean(0) if 8 <= i < len(v) - 6 else 0 * v[0] for i in range(len(v))])[:, h]
    new, noise = step(image), step(image0)
    new = (new - np.median(noise)) / (1.4826 * np.median(abs(noise - np.median(noise))))
    out = []
    while new.max() >= CLEAR:
        i, k = np.unravel_index(new.argmax(), new.shape)
        at = image[i + 1 : i + 6].mean(0)[h]
        q = int(np.clip(at.argmax(), 1, len(h) - 2))
        a, b, c = at[q - 1 : q + 2]
        bend = a - 2 * b + c
        if i > BEFORE and abs(STEEP[h[q]] - STEEP[h[k]]) < 8:
            out.append((i - BEFORE, STEEP[h[q]] + (1.5 * np.clip(0.5 * (a - c) / bend, -1, 1) if bend < 0 else 0), np.nan, np.nan, at[q]))
        new[max(0, i - APART + 1) : i + APART] = 0
    return out


HEAD = ["recorder", "recording", "whale", "minute", "clicks", "ms", "steepness", "rise", "loudness", "agreement"]


def one(path):
    recorder, stamp, out = path.parent.name, path.name.split(".")[1], []
    with np.load(path) as z:
        for k in sorted((k for k in z.files if k.startswith("whale") and k.count(".") == 2), key=lambda k: [int(x) for x in k.split(".")[1:]]):
            other, (i, minute) = "chance" + k[5:], k.split(".")[1:]
            if other in z.files:
                rows = arrivals(z[k], z[k + ".loud"], z[other], z[other + ".loud"])[0]
                out += [
                    (recorder, stamp, i, minute, int(z[k + ".clicks"]), round(t), f"{h:.1f}", *("" if np.isnan(x) else f"{x:.2f}" for x in (r, e)), f"{g:.3f}")
                    for t, h, r, e, g in rows
                ]
    return out


def load(path):
    """{(recorder, recording): {whale: [(minute, arrivals, clicks), ...]}}"""
    out = collections.defaultdict(lambda: collections.defaultdict(dict))
    with gzip.open(path, "rt") as f:
        for r in csv.DictReader(f):
            m = out[r["recorder"], r["recording"]][int(r["whale"])].setdefault(int(r["minute"]), ([], int(r["clicks"])))
            m[0].append([float(r[k] or "nan") for k in HEAD[5:]])
    return {k: {i: [(m, np.array(a), n) for m, (a, n) in sorted(w.items())] for i, w in v.items()} for k, v in out.items()}


if __name__ == "__main__":
    paths = sorted(
        {(p.parent.name, p.name): p for f in sys.argv[:1:-1] for p in pathlib.Path(f).glob("*/*Z.npz")}.values(), key=lambda p: (p.parent.name, p.name)
    )  # once, if in two folders
    with multiprocessing.Pool(4) as pool:
        rows = [r for some in pool.imap(one, paths, chunksize=8) for r in some]
    with open(sys.argv[1], "wb") as f, gzip.GzipFile("", "wb", 9, f, 0) as z:
        z.write("\n".join([",".join(HEAD), *(",".join(map(str, r)) for r in rows)]).encode() + b"\n")
    print(len(paths), "recordings,", len({r[:3] for r in rows}), "whales,", len({r[:4] for r in rows}), "minutes,", len(rows), "arrivals")
