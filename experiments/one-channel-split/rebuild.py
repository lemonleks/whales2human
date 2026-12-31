"""Recompute the benchmark from the pinned 12 FLACs and Pacific CSV."""

import csv
import hashlib
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import ndimage, signal
from scipy.spatial import cKDTree
from scipy.special import gammaln
from scipy.stats import rankdata

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from check import methods, pairs, read, same, sector, splits

masks = np.array([same(s) for s in splits])
weights = masks / masks.sum(1, keepdims=True) - (~masks) / (~masks).sum(
    1, keepdims=True
)


def timing_bank(path):
    with path.open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    rng = np.random.default_rng(81428)
    bank = {}
    for n in (3, 4, 5):
        seq = []
        for r in rows:
            date = r["date"]
            if (
                len(date) != 10
                or date[:4] >= "2017"
                or "1992-06" <= date[:7] <= "1993-04"
            ):
                continue
            g = [float(r[f"ICI{i}"]) for i in range(1, int(r["nclicks"]))]
            for i in range(len(g) - n + 2):
                run = g[i : i + n - 1]
                if min(run) > 0:
                    seq.append(run)
        ids = rng.choice(len(seq), min(len(seq), 12000), replace=False)
        bank[n] = cKDTree(np.log(np.array(seq)[ids]))
    return bank


def timings(t, bank):
    def group(indices):
        z = np.log(np.diff(t[indices]) / 1e6)
        d = z.shape[1]
        tree = bank[d + 1]
        radius = np.maximum(tree.query(z, k=[32])[0][:, 0], 0.06 * np.sqrt(d))
        density = np.log(32 / tree.n) - d / 2 * np.log(np.pi) + gammaln(1 + d / 2)
        pacific = density - d * np.log(radius) - z.sum(1)
        smooth = -0.5 * np.sum(((z - np.log(0.2)) / 0.6) ** 2, axis=1)
        smooth -= 0.5 * np.sum((np.diff(z, axis=1) / 0.2) ** 2, axis=1)
        return np.column_stack((pacific, smooth))

    out = []
    for subset in (splits[:54], splits[54:]):
        a, b = [
            np.array([[i for i, x in enumerate(s) if x == c] for s in subset])
            for c in "AB"
        ]
        out.append(group(a) + group(b) - np.log(2 * len(subset)))
    return np.vstack(out)


def unit(x):
    return x / max(np.linalg.norm(x), 1e-12)


def cosine(template, window):
    dot = signal.correlate(window, unit(template), mode="valid", method="fft")
    power = np.r_[0.0, np.cumsum(window * window)]
    den = power[len(template) :] - power[: -len(template)]
    return np.clip(dot / np.sqrt(np.maximum(den, 1e-12)), -1, 1)


def lag(x, y, t):
    def search(a, b, u):
        scores = cosine(a[u - 400 : u + 400], b[u - 14150 : u + 14150])
        j = int(np.argmax(scores))
        rival = scores[abs(np.arange(len(scores)) - j) >= 250].max()
        return u + j - 13750, scores[j] >= 0.75 and scores[j] - rival >= 0.10

    power = ndimage.uniform_filter1d(x * x, 300)
    start = t - 500 + np.argmax(power[t - 500 : t + 501])
    at, ok = search(x, y, start)
    back, reverse = search(y, x, at)
    return 2 * (at - start), ok and reverse and abs(back - start) <= 20


def waveform(x, t):
    gates = [x[t - 400 : t + 400], x[t + 200 : t + 6200]]
    y = x[t - 500 : t + 8000]
    ac = signal.correlate(y, y, method="fft")[len(y) - 1 :]
    k = np.arange(1000, 4001, 5)
    return gates, unit((ac[k] + ac[2 * k]) / (2 * ac[0]))


def features(a, b):
    def aligned(x, y):
        return cosine(x[200:-200], y).max()

    return [(aligned(x, y) + aligned(y, x)) / 2 for x, y in zip(a[0], b[0])] + [
        a[1] @ b[1]
    ]


def measure(audio, times, check_lags):
    taps = {
        f: signal.firwin(1001, (2, f), window="hann", pass_zero=False, fs=500)
        for f in (18, 8)
    }
    shapes, lower, delays, accepted = [], [], [], []
    for stamp in times:
        n = stamp // 2
        # The 80 ms margin contains the complete search and FIR support.
        audio.seek(n - 40000)
        raw = audio.read(80000, dtype="int16").astype(float)

        def band(channel, high=18, raw=raw):
            return signal.fftconvolve(raw[:, channel], taps[high], mode="same")

        shapes.append(waveform(band(5), 40000))
        lower.append(waveform(band(5, 8), 40000))
        if check_lags:
            delay, good = lag(band(4), band(1), 40000)
            delays.append(delay)
            accepted.append(good)
    ref = sector(delays) if delays else "-"
    return shapes, lower, ref, ref if delays and all(accepted) else "-"


def score(t, shapes, timed):
    a = np.array([features(shapes[i], shapes[j]) for i, j in pairs])
    raw = weights @ a
    # Keep double midranks as integers until after sorting. Common
    # positive scale factors cannot affect the order or split exact ties.
    acoustic = (2 * rankdata(raw[:, :3], axis=0)).astype(int).sum(1)
    p, s = (6 * rankdata(timed, axis=0)).astype(int).T
    # Proximity ties also have a common denominator. For 3+5 there
    # are 13 within pairs and 15 across. For 4+4 there are 12 and 16.
    gaps = np.array([t[i] - t[j] for i, j in pairs])
    within = masks.sum(1)
    across = len(gaps) - within
    scale = np.lcm(13 * 15, 12 * 16)
    proximity = (masks @ gaps) * (scale // within) - ((~masks) @ gaps) * (
        scale // across
    )
    return [
        *timed.T,
        *raw[:, :3].T,
        proximity,
        acoustic,
        p + acoustic,
        s + acoustic,
    ], raw[:, :3].mean(1).max()


def evaluate(row, folder, bank):
    t = np.array([int(x) for x in row["centres_us"].split()])
    ref = sector(list(map(int, row["lag05_us"].split())))
    with sf.SoundFile(folder / row["file"]) as f:
        assert (f.channels, f.samplerate, len(f)) == (6, 500000, 30000000)
        high, low, ungated, strict = measure(f, t, ref != "-")
    timed = timings(t, bank)
    scores, best = score(t, high, timed)
    scores.append(score(t, low, timed)[0][6])
    values = [ref, ungated, strict, f"{best:.6f}"]
    if ref != "-" and row["set"] == "jul16":
        acoustic = scores[6]
        if (acoustic == acoustic.max()).sum() > 1:
            print(
                "Co-leaders",
                row["file"],
                t[0],
                [(s, int(v)) for s, v in zip(splits, acoustic) if v == acoustic.max()],
            )
    for s in scores:
        winner = splits[int(s.argmax())]
        if ref == "-":
            values.append("-")
        else:
            target = s[next(i for i, v in enumerate(splits) if same(v) == same(ref))]
            values.append(f"{winner}/{1 + (s > target).sum()}/{(s == target).sum()}")
    return values


def rebuild(folder):
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        sha, name = line.split()
        with (folder / name).open("rb") as f:
            assert hashlib.file_digest(f, "sha256").hexdigest() == sha, name
    bank = timing_bank(folder / "pacific_coda_data.csv")
    yield ["id", "reference", "ungated14", "strict14", "contrast", *methods]
    for i, r in enumerate(read("windows.tsv"), 1):
        yield [str(i), *evaluate(r, folder, bank)]


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit("Use python3 -IB rebuild.py DIRECTORY")
    result = list(rebuild(Path(sys.argv[1])))
    with (HERE / "ranks.tsv").open() as f:
        expected = list(csv.reader(f, delimiter="\t"))
    for actual, want in zip(result, expected, strict=True):
        assert actual == want, (actual, want)
    print("All", len(result) - 1, "rows match")
