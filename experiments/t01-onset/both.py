"""Reconstruct local peaks independently, then check clock and prefix recovery."""

import argparse
import csv
from decimal import Decimal
import hashlib
from pathlib import Path
import sys

import numpy as np
from scipy.ndimage import maximum_filter1d
from scipy.signal import butter, correlate, sosfiltfilt
import soundfile as sf

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import audio  # noqa: E402

FS = audio.FS
PRIMARY = (3000, 1000)
SETTINGS = (PRIMARY, (3000, 100), (3000, 10000), (5000, 1000))
OFFSETS = (-4, -3, -2, -1, 1, 2, 3, 4)
PIN = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"


def envelope(x):
    d = np.abs(np.diff(x.astype(float)))
    v = np.log1p(d[: len(d) // 60 * 60].reshape(-1, 60).max(axis=1) / np.median(d))
    v -= v.mean()
    return v / np.linalg.norm(v)


def maxima(x, lo, hi):
    sos = butter(4, [lo, hi], btype="bandpass", fs=FS, output="sos")
    y = sosfiltfilt(sos, x)
    e = np.convolve(y * y, np.ones(15) / 15, "same")
    med = np.array([np.median(e[i : i + FS]) for i in range(0, len(x), FS)])
    p = np.flatnonzero(e == maximum_filter1d(e, 1799))
    p = p[(p >= 900) & (p < len(x) - 900) & (med[p // FS] > 0)]
    p = np.array([i for i in p if e[i] > e[i - 899 : i].max()], dtype=int)
    return p, e[p], med[p // FS]


def detect(root, name):
    f = audio.path(root, name, "flac")
    x, rate = sf.read(f, dtype="int16")
    if x.ndim != 1 or rate != FS or sf.info(f).subtype != "PCM_16":
        raise ValueError(f)
    picks = {}
    for lo, hi in [(3000, 20000), (5000, 15000)]:
        p, energy, bg = maxima(x, lo, hi)
        for low, ratio in SETTINGS:
            if lo == low:
                picks[lo, ratio] = p[energy >= ratio * bg]
    clipped = {
        i
        for i in picks[PRIMARY]
        if np.isin(x[i - 120 : i + 121], [-32768, 32767]).any()
    }
    return len(x), envelope(x), picks, clipped


def runs(p):
    if len(p) < 5:
        return np.empty((0, 5), dtype=int)
    w = np.lib.stride_tricks.sliding_window_view(p, 5)
    gaps = np.diff(w)
    return w[((gaps >= 900) & (gaps <= 45000)).all(axis=1)]


def join(a, b, delta):
    """Return mutually unique edges and an order-preserving disjoint subset."""
    edges = []
    na = np.zeros(len(a), dtype=int)
    nb = np.zeros(len(b), dtype=int)
    for i, t in enumerate(a):
        u = t[0] + delta
        left, right = np.searchsorted(b[:, 0], [u - 1800, u + 1801])
        for j in range(left, right):
            if (
                audio.fast(t) == audio.fast(b[j])
                and np.max(np.abs(np.diff(t) - np.diff(b[j]))) <= 120
            ):
                edges.append((i, j))
                na[i] += 1
                nb[j] += 1
    unique, disjoint = [], []
    end_a = end_b = -1
    for i, j in edges:
        if na[i] == nb[j] == 1:
            unique.append((i, j))
            if a[i, 0] > end_a and b[j, 0] > end_b:
                disjoint.append((i, j))
                end_a, end_b = a[i, -1], b[j, -1]
    return unique, disjoint


def isolated(p, t):
    return t >= 45000 and p.searchsorted(t - 45000) == p.searchsorted(t)


def waveforms(root, out):
    names = [name for a, b, _ in audio.PAIRS for name in (a, b)]
    frames, env, picks, clips = {}, {}, {}, {}
    with (out / "detections.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["file", "sample", "clipped"])
        for name in names:
            frames[name], env[name], picks[name], clips[name] = detect(root, name)
            p = picks[name][PRIMARY]
            writer.writerows((name, i, int(i in clips[name])) for i in p)
            print(name, "frames peaks clipped", frames[name], len(p), len(clips[name]))

    matches, lags = {}, {}
    print("controls (s)", [q / 4 for q in OFFSETS])
    with (out / "matches.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            ["A", "B"]
            + [s + str(i) for s in "AB" for i in range(1, 6)]
            + ["fast", "disjoint", "clip_A", "clip_B", "isolated_both"]
        )
        for a, b, prior in audio.PAIRS:
            corr = correlate(env[b], env[a], mode="full", method="fft")
            lag = int(np.argmax(corr)) - len(env[a]) + 1
            print(a, b, "lag_ms corr", lag, round(float(corr.max()), 8))
            if abs(lag * 60 - prior) > 1800:
                raise ValueError("untrusted alignment")
            lags[a, b] = lag
            for key in SETTINGS:
                pa, pb = picks[a][key], picks[b][key]
                x, y = runs(pa), runs(pb)
                unique, kept = join(x, y, lag * 60)
                controls = [len(join(x, y, lag * 60 + q * 15000)[1]) for q in OFFSETS]
                print(
                    *key,
                    "peaks",
                    len(pa),
                    len(pb),
                    "runs",
                    len(x),
                    len(y),
                    "unique kept",
                    len(unique),
                    len(kept),
                    "controls",
                    controls,
                    "above",
                    int(len(kept) > max(controls)),
                )
                if key != PRIMARY:
                    continue
                matches[a, b] = [(x[i], y[j]) for i, j in unique]
                stats = [0, 0, 0]
                for i, j in unique:
                    t, u = x[i], y[j]
                    use = (i, j) in kept
                    ca = bool(clips[a].intersection(t))
                    cb = bool(clips[b].intersection(u))
                    iso = isolated(pa, t[0]) and isolated(pb, u[0])
                    writer.writerow(
                        [
                            a,
                            b,
                            *t,
                            *u,
                            audio.fast(t),
                            int(use),
                            int(ca),
                            int(cb),
                            int(iso),
                        ]
                    )
                    if use:
                        stats[0] += audio.fast(t)
                        stats[1] += int(ca or cb)
                        stats[2] += int(iso)
                print("kept fast clipped_either isolated_both", *stats)
    return frames, {s: picks[s][PRIMARY] for s in names}, matches, lags


def click_list(root):
    by_tag = {"a": [], "b": []}
    h = hashlib.sha256()
    with (root / "S429C/clall.txt").open("rb") as f:
        header = next(f)
        h.update(header)
        if header.split() != [b'"sss"', b'"tag"', b'"z"']:
            raise ValueError("unexpected schema")
        for line in f:
            h.update(line)
            if b'"sw18_140' not in line:
                continue
            _, stamp, tag, z = line.split()
            if tag in (b'"sw18_140a"', b'"sw18_140b"'):
                tick = int(Decimal(stamp.decode()) * 200 // 1)
                by_tag[chr(tag[-2])].append((tick, float(z)))
    if h.hexdigest() != PIN:
        raise ValueError("S429C checksum")
    bins = {}
    for s, rows in by_tag.items():
        ticks, z = zip(*rows)
        z = np.asarray(z)
        finite = z[np.isfinite(z)]
        bins[s] = np.unique(ticks)
        print(
            "sw18_140" + s,
            "rows bins finite min_z shallow pitch",
            len(rows),
            len(bins[s]),
            len(finite),
            float(min(finite)),
            sum(finite <= 10),
            "absent",
        )
    return bins


def clock(p, n, ticks):
    train = np.unique(p[p * 2 < n] // 300)
    test = np.unique(p[p * 2 >= n] // 300)
    # Each difference is an exact match for one offset, no wraparound.
    score = np.zeros(ticks[-1] + 1, dtype=np.int32)
    for t in train:
        score[ticks[ticks.searchsorted(t) :] - t] += 1
    start = int(score.argmax())
    check = [int(np.isin(test + start + s * 200, ticks).sum()) for s in range(-20, 21)]
    hits = check.pop(20)
    print(
        "train test start_s best ties hits max_control",
        len(train),
        len(test),
        f"{start / 200:.3f}",
        score[start],
        int(np.count_nonzero(score == score[start])),
        hits,
        max(check),
    )
    return start, hits >= 10 and hits > max(check)


def timing(root, frames, peaks, lags):
    bins = click_list(root)
    for (a, b), lag in lags.items():
        print(a, end=" ")
        sa, ok_a = clock(peaks[a], frames[a], bins["a"])
        print(b, end=" ")
        sb, ok_b = clock(peaks[b], frames[b], bins["b"])
        residual_ms = (sb - sa) * 5 + lag + 2093460
        print(
            a,
            b,
            "signed_residual_ms timing_pass",
            residual_ms,
            int(ok_a and ok_b and abs(residual_ms) <= 100),
        )


def near(t, u):
    return bool(np.all(np.abs(t - u) <= 120))


def hits(p, marks):
    return sum(int(np.any(abs(p - t) <= 120)) for t in marks)


def references(root, peaks, matches):
    sheets = {}
    for s, p in peaks.items():
        labels, _ = audio.labels(root, s)
        sheets[s] = {i: t[:5] for i, t in labels.items()}
        recovered = [i for i, t in sheets[s].items() if hits(p, t) == 5]
        consecutive = [
            i for i in recovered if any(near(u, sheets[s][i]) for u in runs(p))
        ]
        print(
            s,
            "sheet n five run",
            len(labels),
            len(recovered),
            len(consecutive),
            "run_rows",
            consecutive,
        )
    print("A row B ref A_hits B_hits both_five matched")
    with (HERE / "peaks.csv").open() as f:
        for r in csv.DictReader(f):
            a, b, i = r["A"], r["B"], int(r["A_row"])
            if r["low_Hz"] != "3000":
                continue
            if r["references"] != "1" and (a, i) != ("a16", 7):
                continue
            t = sheets[a][i]
            u = np.array([int(r[f"peak{k}"]) for k in range(1, 6)])
            ha, hb = hits(peaks[a], t), hits(peaks[b], u)
            found = any(near(t, x) and near(u, y) for x, y in matches[a, b])
            print(a, i, b, r["references"], ha, hb, int(ha == hb == 5), int(found))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    frames, peaks, matches, lags = waveforms(args.root, args.out)
    timing(args.root, frames, peaks, lags)
    references(args.root, peaks, matches)


if __name__ == "__main__":
    main()
