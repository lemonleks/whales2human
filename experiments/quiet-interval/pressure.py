"""Rebuild timing envelopes and compare pressure at every possible gate centre."""

from pathlib import Path
from itertools import permutations
import csv
import hashlib
import sys
import numpy as np
from scipy import signal
import soundfile as sf

HERE = Path(__file__).resolve().parent
FS = 500000
DIGEST = "d6aa4d1a59d6a85b56dd614fe906b9cfc8798fae9b5cea145563c48f79a0dbda"
START = 54_000_000  # microseconds
LO, HI = 55_140_000, 55_265_000


def extract(path):
    with path.open("rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == DIGEST
    with sf.SoundFile(path) as f:
        assert (f.channels, f.samplerate, f.subtype) == (6, FS, "PCM_16")
        f.seek(START // 2 - 500)
        return f.read(2 * FS + 1000, dtype="int16").T.astype(float)


def check_boxes(y, rows):
    with (HERE / "seventh.tsv").open() as f:
        islands = list(csv.DictReader(f, delimiter="\t"))
    for m in range(1, 9):
        group = [r for r in rows if int(r["mark"]) == m]
        assert [int(r["phone"]) for r in group] == list(range(6))

        def index(r, key):
            u = int(r[key]) - START
            assert u % 2 == 0
            return u // 2

        t = [index(r, "pick") for r in group]
        span = [
            [c - int(r["radius"]) // 2, c + int(r["radius"]) // 2]
            for c, r in zip(t, group)
        ]
        peaks = {1: [], 2: []}
        for i, j in permutations(range(6), 2):
            across = (i < 3) != (j < 3)
            radius = 15000 if across else 370 * abs(i - j)
            a = t[i]
            w = y[i, a - 400 : a + 400]
            x = y[j, a - 400 - radius : a + 400 + radius]
            s = np.r_[0, np.cumsum(x * x)]
            r = np.correlate(x, w, "valid") / np.sqrt(
                np.maximum(1e-20, (w @ w) * (s[800:] - s[:-800]))
            )
            if across:
                r = np.abs(r)
            keep = np.flatnonzero(r >= max(0.50, r.max() - 0.10))
            if m == 7 and j in peaks and len(keep):
                for block in np.split(keep, np.flatnonzero(np.diff(keep) > 8) + 1):
                    peaks[j].append((a - radius + block[0], a - radius + block[-1]))
            if len(keep):
                span[j].extend([a - radius + keep[0], a - radius + keep[-1]])
        for r, v in zip(group, span):
            if r["alternate"] != "-":
                v.append(index(r, "alternate"))
            assert (min(v), max(v)) == (index(r, "lo"), index(r, "hi")), (m, r["phone"])
        if m == 7:
            for j in peaks:
                peaks[j].extend([(k, k) for k in (t[j], index(group[j], "alternate"))])
                merged = []
                for l, u in sorted(peaks[j]):
                    if merged and l <= merged[-1][1]:
                        merged[-1] = (merged[-1][0], max(merged[-1][1], u))
                    else:
                        merged.append((l, u))
                assert merged == [
                    (index(row, "lo"), index(row, "hi"))
                    for row in islands
                    if int(row["phone"]) == j
                ]
    print("All 48 timing envelopes and both separated peak sets agree")


def run(path):
    raw = extract(path)
    with (HERE / "anchors.tsv").open() as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    assert len(rows) == 48
    print(
        "kHz, gate us, phone, centres, peak us, vs mark 7, vs alternate, vs weakest other"
    )
    for band, widths in [
        ((2, 18), (600, 300, 1200, 1600)),
        ((2, 8), (600,)),
        ((9, 18), (600,)),
    ]:
        fir = signal.firwin(
            1001, np.array(band) * 1000, window="hann", fs=FS, pass_zero=False
        )
        y = signal.oaconvolve(raw, fir[None, :], axes=-1, mode="valid")
        if band == (2, 18):
            check_boxes(y, rows)
        for width in widths:
            n = width // 4
            for h in (3, 4, 5):
                group = [r for r in rows if int(r["phone"]) == h]

                def rms(t):
                    k = (int(t) - START) // 2
                    return np.sqrt(np.mean(y[h, k - n : k + n] ** 2))

                a, b = (LO - START) // 2, (HI - START) // 2
                # One direct sum per centre. No peak detector or background subtraction.
                windows = np.lib.stride_tricks.sliding_window_view(
                    y[h, a - n : b + n] ** 2, 2 * n
                )
                energy = windows.mean(axis=1)
                assert len(energy) == 62501
                peak = np.sqrt(energy.max())
                levels = [rms(r["pick"]) for r in group]
                seventh = levels.pop(6)
                ratios = [
                    peak / seventh,
                    peak / rms(group[6]["alternate"]),
                    peak / min(levels),
                ]
                print(
                    "%d-%d" % band,
                    width,
                    h,
                    len(energy),
                    LO + 2 * energy.argmax(),
                    *(f"{q:.9f}" for q in ratios),
                )
                if band == (2, 18) and width == 600:
                    assert max(ratios) < 0.5


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    run(Path(sys.argv[1]))
