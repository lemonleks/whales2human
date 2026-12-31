"""Waveform challenge to the eleven one-sided T-3725 pairs. See plan.md."""

import csv
import hashlib
import sys
from datetime import datetime
from pathlib import Path
from statistics import median

import numpy as np
import pyarrow.parquet as pq
import soundfile as sf

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "ble-missing-middle"
sys.path.insert(0, str(BASE))
import score as ble

HZ = 16000
SITES = (384, 705)


def verified(folder):
    pins = (BASE / "plan.md").read_text().split("SHA-256\n\n")[1].splitlines()
    tables = [line.split() for line in pins if line.endswith(".parquet")]
    assert len(tables) == 2
    for digest, name in tables:
        assert hashlib.sha256((folder / name).read_bytes()).hexdigest() == digest
    days = HERE.parent / "whale-minutes/days.csv"
    assert (
        hashlib.sha256(days.read_bytes()).hexdigest()
        == "9a61e5c85bd87e064be5030c5e51b713e939624bb27d5ac643f7237a7854d308"
    )
    with days.open() as f:
        other = {
            (r["recorder"], r["day"]) for r in csv.DictReader(f) if r["kind"] == "other"
        }
    cuts = {}
    for line in (HERE / "pcm.txt").read_text().splitlines():
        digest, name, begin, end = line.split()
        lo, hi = int(begin), int(end)
        with sf.SoundFile(folder / name) as f:
            assert f.samplerate == HZ and f.channels == 4 and f.frames >= hi
            f.seek(lo)
            samples = f.read(hi - lo, dtype="int32")
            assert hashlib.sha256(samples.astype("<i4").tobytes()).hexdigest() == digest
        cuts[name] = (lo, samples)
    return cuts, other


def panel(folder):
    cuts, other = verified(folder)
    for i, line in enumerate((HERE / "panel.txt").read_text().splitlines()[1:], 1):
        a, b, m, x, y, u, v, miss = line.split()

        def stamp(t):
            return datetime.strptime(t, "%Y%m%dT%H%M%SZ")

        end = 60 * (1 + int(m))
        offsets = [end, end + int((stamp(a) - stamp(b)).total_seconds()) - 51]
        views = []
        for site, name, release, offset in zip(SITES, (a, b), ble.IDS, offsets):
            assert (release, name[:8]) not in other
            lo, raw = cuts[f"AMAR{site}.{name}.flac"]
            zero = HZ * offset
            samples = raw.astype(float) / 2**31
            rows = pq.read_table(
                folder / (release + ".parquet"),
                columns=["second", "bearing", "loud", "echo", "whale"],
                filters=[("recording", "=", name)],
            )
            t = np.rint(rows["second"].to_numpy().astype(float) * HZ).astype(int) - zero
            keep = (
                np.isfinite(rows["bearing"].to_numpy())
                & np.isfinite(rows["loud"].to_numpy())
                & ~rows["echo"].to_numpy()
            )
            w = np.where(keep, rows["whale"].to_numpy(), -1)
            views.append((zero, samples, zero - lo, t, w))
        for letter, left, right in (("x", (x, y), (u, v)), ("y", (y, x), (v, u))):
            yield (
                f"{i}{letter}",
                a,
                miss,
                tuple(map(int, (left[0], right[0]))),
                views,
                (left, right),
            )


def tracks(view, ids):
    *_, times, who = view
    return [
        np.sort(times[(who == int(k)) & (times >= -60 * HZ) & (times < 10 * HZ)])
        for k in ids
    ]


def forecast(b, a):
    before = b[b < 0]
    period = int(median(np.diff(before[-4:])))
    age = -before[-1]
    if not (4000 <= period <= 25600 and age < 1.5 * period):
        return "out"
    cue = a[a < 0][-1] > before[-1] and a[a < 0][-1] >= -4000
    return ("cue" if cue else "base") + ("-late" if age >= period else "")


def templates(view, paths, stop):
    _, data, z, *_ = view

    def past(path):
        anchors = path[path < stop][-6:]
        assert len(anchors) == 6
        return np.array(
            [np.diff(data[z + t - 24 : z + t + 24], axis=0) for t in anchors]
        )

    b, a = map(past, paths)
    return b[:3], b[3:], a[3:]


def similarity(cuts, bank):
    flat = cuts.reshape(len(cuts), -1)
    refs = bank.reshape(len(bank), -1)
    scale = np.linalg.norm(flat, axis=1)[:, None] * np.linalg.norm(refs, axis=1)
    return np.abs(flat @ refs.T) / np.where(scale > 0, scale, 1)


def pick(view, bank, centre, radius, mode="", add=None):
    _, data, z, *_ = view
    _, b, a = bank
    if mode == "swap":
        a, b = b, a
    raw = data[z + centre - radius - 24 : z + centre + radius + 24]
    assert len(raw) == 48 + 2 * radius
    delta = np.diff(raw, axis=0)
    if mode == "reverse":
        delta = delta[:, ::-1]
    if add is not None:
        delta[radius : radius + 47] += add
    cuts = np.lib.stride_tricks.sliding_window_view(delta, 47, axis=0).transpose(
        0, 2, 1
    )
    scores = similarity(cuts, b)
    i, j = np.unravel_index(scores.argmax(), scores.shape)
    match = cuts[i : i + 1]
    rival = similarity(match, a).max()
    channels = sum(
        similarity(match[:, :, c], b[j : j + 1, :, c])[0, 0] >= 0.5 for c in range(4)
    )
    clip = np.max(abs(raw[i : i + 48])) >= 0.999
    ratio = np.linalg.norm(match) / median(np.linalg.norm(b, axis=(1, 2)))
    db = 20 * np.log10(max(1e-12, ratio))
    ok = scores[i, j] >= 0.5 and scores[i, j] - rival >= 0.1 and not clip
    return (
        int(centre + i - radius),
        bool(ok),
        db,
        int(channels),
        float(scores[i, j]),
        float(rival),
        bool(clip),
    )


def seven(views, paths):
    for site, view, p, a, b in zip(
        SITES, views, paths, [2250069, 7512418], [2250878, 7512314]
    ):
        z = view[0]
        picks = []
        for t, order in ((a, p[::-1]), (b, p)):
            bank = templates(view, order, min(a, b) - 64 - z)
            when, ok, db, n, score, rival, clip = pick(view, bank, t - z, 16)
            print(
                "seven",
                site,
                t,
                z + when,
                ok,
                f"{score:.4f} vs {rival:.4f}",
                n,
                f"{db:.2f}",
                clip,
            )
            picks.append(when)
        print("B-A", picks[1] - picks[0])
        if site == 705:
            hist = p[0][p[0] < a - z][-4:] + z
            period = median(np.diff(hist))
            print(
                "history",
                *hist,
                "deadline",
                hist[-1] + 1.5 * period,
                "next",
                p[0][p[0] >= a - z][0] + z,
            )


# Track-level controls. A new copy of the background is used on every call.
PLANTS = {
    "blank": (0, 0),
    "one": (1, 0),
    "full": (1, 1),
    "half": (1, 0.5),
    "quarter": (1, 0.25),
    "two": (1, np.array([1, 1, 0, 0])),
}


def series(views, banks, beats, lag, mode):
    pairs = []
    seen = set()
    n384 = 0
    shift = {"early": -1920, "late": 1920}.get(mode, 0)
    for k, t in enumerate(beats):
        start = t + (3840 if mode in PLANTS else 0)
        hits = []
        for i, centre in enumerate([start, start + lag + shift]):
            add = None
            if mode in PLANTS:
                add = banks[i][0][k % 3] * PLANTS[mode][i]
            hits.append(
                pick(views[i], banks[i], centre, (16, 480)[i], mode if i else "", add)
            )
        x, y = hits
        n384 += x[1]
        if x[1] and y[1] and y[0] not in seen:
            pairs.append((y[0] - x[0] - lag - shift, x, y))
            seen.add(y[0])
    groups = [
        [p for p in pairs if r <= p[0] <= r + 160]
        for r in sorted({p[0] for p in pairs})
    ]
    return max(groups, key=len, default=[]), n384


def run(folder):
    seen = set()
    rows = []
    modes = ["real", "early", "late", "swap", "reverse", *PLANTS]
    print(
        "id date listMiss B384/705 n384/705 lag decision outcome | cluster sizes",
        *modes,
        "| 384 blank/full | dB705 difference",
    )
    for key, file, miss, ids, views, order in panel(folder):
        day = file[:8]
        paths = [tracks(v, k) for v, k in zip(views, order)]
        if key == "5y":
            seven(views, paths)
        token = (file, views[0][0], ids[0])
        if token in seen:
            print(key, "duplicate", ids)
            continue
        seen.add(token)
        b, a = paths[0]
        beats = b[b >= 0]
        second = paths[1][0]
        count = sum(second >= 0)
        f = forecast(b, a)
        assert f == forecast(b[b < 0], a[a < 0])
        assert f == forecast(np.append(b[b < 0], 0), np.append(a[a < 0], 0))
        prior = b[b < 0]
        skip = beats[0] > prior[-1] + 1.5 * median(np.diff(prior[-4:]))
        lag = ble.clock(prior, second[second < 0])
        if lag is None or min(sum(p < 0) for pair in paths for p in pair) < 6:
            raise ValueError(f"{key} abstention, retain denominator")
        lag = round(lag)
        banks = [templates(v, p, 0) for v, p in zip(views, paths)]
        result = {m: series(views, banks, beats, lag, m) for m in modes}
        sizes = [len(result[m][0]) for m in modes]
        chosen = result["real"][0]
        success = len(chosen) >= 3
        level = median(y[2] for _, x, y in chosen) if success else None
        change = median(y[2] - x[2] for _, x, y in chosen) if success else None
        print(
            key,
            day,
            miss,
            "{}/{}".format(*ids),
            f"{len(beats)}/{count}",
            lag,
            f,
            "skip" if skip else "continue",
            "|",
            *sizes,
            "|",
            result["blank"][1],
            result["full"][1],
            "|",
            f"{level:.2f} {change:.2f}" if success else "-",
        )
        rows.append((day, count < 3, sizes))
        for r, x, y in chosen:
            close = abs(views[1][3] - y[0]) <= 32
            label = (
                "own"
                if ids[1] in views[1][4][close]
                else "other"
                if close.any()
                else "none"
            )
            print(
                " beat",
                key,
                x[0] + views[0][0],
                y[0] + views[1][0],
                r,
                label,
                x[3],
                y[3],
                f"{x[2]:.2f} {y[2]:.2f} {y[4]:.3f} {y[5]:.3f}",
            )
    for day in ["all", "positive", *sorted({row[0] for row in rows})]:
        batch = [
            s
            for d, lost, s in rows
            if (not lost if day == "positive" else lost and day in ("all", d))
        ]
        print(day, len(batch), *(sum(n >= 3 for n in group) for group in zip(*batch)))


if __name__ == "__main__":
    run(Path(sys.argv[1]))
