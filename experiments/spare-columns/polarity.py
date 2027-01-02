"""Test a reversal of one pressure sign against smooth temporal changes."""

import csv
from itertools import product
from pathlib import Path
import runpy

import numpy as np
from scipy.optimize import linprog
from scipy.signal import butter, sosfiltfilt
import soundfile as sf

audit = runpy.run_path(str(Path(__file__).with_name("audit.py")))
timing = audit["timing"]
gcc = audit["direction"]["gcc"]
RATE = timing["RATE"]
FILES = timing["FILES"]
ROOT = timing["ROOT"]


def features(b):
    h = np.hypot(21.5, 30.29)
    d = np.array([[51.3, 0], [25.65, -h], [-25.65, -h]]) * RATE / 154100
    g = b @ np.linalg.pinv(d).T
    rem = 1 - (g * g).sum(1)
    return np.column_stack([np.ones(len(g)), g, np.sqrt(np.maximum(0, rem))]), rem >= 0


def fit(x, y, normal, absolute):
    z = x if normal else x[:, :3]
    if not absolute:
        return np.linalg.lstsq(z, y, rcond=None)[0]
    n, p = z.shape
    bound = -np.eye(n)
    res = linprog(
        np.r_[np.zeros(p), np.ones(n)],
        A_ub=np.block([[z, bound], [-z, bound]]),
        b_ub=np.r_[y, -y],
        bounds=[(None, None)] * p + [(0, None)] * n,
        method="highs",
    )
    assert res.success
    return res.x[:p]


def positive(a, b):
    s = np.fft.rfft(b) * np.fft.rfft(a).conj()
    assert np.all(abs(s) > 0)
    w = np.fft.irfft(s / np.sqrt(abs(s)))[:, np.arange(-256, 257)]
    return (w[np.arange(len(w)), abs(w).argmax(1)] > 0).sum()


def lag(a, b):
    return gcc(np.stack([a.ravel(), b.ravel()]), np.arange(len(a)) * 2048 + 500)


def cuts(file, start, table, models):
    loc, validation = timing["load_times"](file)
    test = (start == 2456) | (loc >= 32 * RATE)
    eligible = validation[(start == 2456) | (validation >= 32 * RATE)]
    distance = abs(eligible[:, None] - loc).min(1)
    more = np.sort(eligible[distance > 2048])
    near = np.sort(eligible[distance <= 128])
    print(
        file,
        "extra candidates, retained, close",
        len(eligible),
        len(more),
        sum(np.diff(more) <= 2048),
    )
    k = np.r_[loc, more, near]
    ids = np.array(
        [i for i, r in enumerate(table) if int(r["session_id"]) == int(file)]
    )
    assert np.array_equal(timing["ticks"]([table[i] for i in ids], "T_H0_loc"), loc)
    b = np.array(
        [
            [float(table[i][f"B{pair}_samples"]) for pair in ("01", "02", "12")]
            for i in ids
        ]
    )
    work, events = {}, []
    sos = butter(4, 3000, "highpass", fs=RATE, output="sos")
    with sf.SoundFile(ROOT / f"raw_audio/20230504_{file}UTC_V12.wav") as f:
        for ch in [2, 3, 0, 1, 4]:
            f.seek(0)
            raw = np.concatenate(
                [block[:, ch].copy() for block in f.blocks(blocksize=65536)]
            )
            y = sosfiltfilt(sos, raw)
            if ch in (2, 3):
                events.append(timing["edges"](raw))
            elif ch == 4:
                y *= -3
            work[ch] = y
    shifts = [timing["predict"](k, start, m) for m in np.array(models).T]
    mid = k + np.rint(np.mean(shifts, axis=0)).astype(int)
    hit = timing["joint"](k, events, shifts)

    def take(ch, t):
        ix = t[:, None] + np.arange(-500, 1548)
        assert ix.min() >= 0 and ix.max() < len(work[ch])
        return work[ch][ix]

    active = [take(ch, k) for ch in (0, 1, 4)]
    rebuilt = np.column_stack(
        [lag(active[i], active[j]) for i, j in [(0, 1), (0, 2), (1, 2)]]
    )
    assert abs(rebuilt[: len(loc)] - b).max() < 1e-6
    rebuilt[: len(loc)] = b
    a = take(2, mid)
    c = take(3, mid)
    main = np.flatnonzero(test & hit[: len(loc)])
    print(
        file,
        "4->2,4->3 positive",
        *[positive(active[2][main], v[main]) for v in (a, c)],
    )
    measures = [lag(a, c), lag(a, -c)]
    for ctr in (loc, mid[: len(loc)] - 8192, mid[: len(loc)] + 8192):
        measures.append(
            np.r_[lag(take(2, ctr), -take(3, ctr)), np.full(len(k) - len(loc), np.nan)]
        )
    x, disk = features(rebuilt)
    return dict(
        k=k,
        x=x,
        y=np.column_stack(measures),
        disk=disk,
        hit=hit,
        train=np.r_[~test, np.zeros(len(k) - len(loc), bool)],
        main=main,
        close=len(near),
        gap=len(eligible) - len(near) - len(more),
        quality=disk & (abs(rebuilt @ np.array([1, -1, 1])) * 154100 / RATE <= 10),
        ids=ids,
    )


def score(err):
    a = abs(err)
    return f"{a.mean():.3f}/{np.median(a):.3f}/{sum(a <= 3)}"


def wins(err, other):
    d = abs(other) - abs(err)
    return f"{(abs(other).mean() - abs(err).mean()):.3f}/{sum(d > 1e-9) + 0.5 * sum(abs(d) <= 1e-9):.1f}"


def compare(d, groups, coef, median, label):
    rows = np.concatenate(groups)
    if not len(rows):
        return
    y = d["y"][:, 1]
    pred = d["x"] @ coef
    err = y - pred
    prev, nxt = (np.concatenate([np.roll(g, step) for g in groups]) for step in (1, -1))
    big = rows[abs(err[rows]) > 10]
    miss = "none" if not len(big) else f"{d['k'][big[0]]}/{err[big[0]]:.2f}"
    print(
        label,
        len(rows),
        "model median previous next prior first-bad-k/error",
        *[
            score(z)
            for z in (
                err[rows],
                y[rows] - median,
                y[prev] - pred[rows],
                y[nxt] - pred[rows],
                y[rows] - y[prev],
            )
        ],
        miss,
    )
    return pred


def persistence(d, groups, pred):
    curr = np.concatenate([g[1:] for g in groups])
    last = np.concatenate([g[:-1] for g in groups])
    y = d["y"][:, 1]
    change = y[curr] - y[last]
    err = y - pred
    print(
        "pairs",
        len(curr),
        "no-change",
        score(change),
        "level",
        score(err[curr]),
        wins(err[curr], change),
        "change",
        score(err[curr] - err[last]),
        wins(err[curr] - err[last], change),
    )


def run():
    timing["check"]()
    with (ROOT / "ground_truth_optical/localization_optical_dataset.csv").open() as src:
        table = list(csv.DictReader(src))
    models = []
    for file in FILES[:2]:
        k, _ = timing["load_times"](file)
        with sf.SoundFile(ROOT / f"raw_audio/20230504_{file}UTC_V12.wav") as f:
            peaks = []
            for ch in (2, 3):
                f.seek(0)
                events = timing["edges"](
                    np.concatenate([z[:, ch].copy() for z in f.blocks(blocksize=65536)])
                )
                peaks.append(timing["peak"](k, events)[0])
        models.append(peaks)
    print("timing", models)
    data = [cuts(f, s, table, models) for f, s in zip(FILES, timing["START"])]
    x, y = [
        np.concatenate([d[name][d["hit"] & d["train"]] for d in data])
        for name in ("x", "y")
    ]
    print("n train", len(y))
    for j, normal, absolute in product(range(5), (False, True), (False, True)):
        if j >= 2 and not (normal and absolute):
            continue
        coeff = fit(x, y[:, j], normal, absolute)
        if (j, normal, absolute) == (1, True, True):
            chosen = coeff
        out = []
        for d in data:
            i = d["main"]
            out.append(score(d["y"][i, j] - d["x"][i, : len(coeff)] @ coeff))
        print(
            j,
            "normal",
            int(normal),
            "absolute",
            int(absolute),
            audit["num"](coeff),
            *out,
        )
    for j in (0, 1):
        median = np.median(y[:, j])
        print(
            "median",
            j,
            audit["num"]([median]),
            *[score(d["y"][d["main"], j] - median) for d in data],
        )
    median = np.median(y[:, 1])
    for f, d in zip(FILES, data):
        base = d["main"]
        length = len(d["ids"])
        extra = np.arange(length, len(d["k"]) - d["close"])
        miss = np.flatnonzero(~d["train"][:length] & ~d["hit"][:length])
        print(f, "hits, outside", len(base), sum(~d["disk"][base]))
        pred = compare(d, [base], chosen, median, "joint")
        order = base[np.argsort(d["k"][base])]
        persistence(d, [order], pred)
        compare(d, [base[d["disk"][base]]], chosen, median, "disk")
        compare(d, [miss], chosen, median, "miss")
        compare(d, [extra], chosen, median, "additional")
        compare(d, [extra[d["hit"][extra]]], chosen, median, "additional joint")
        groups = [
            order[g]
            for g in audit["grouped"]([table[i] for i in d["ids"][order]], True)
        ]
        if groups:
            compare(d, groups, chosen, median, "named")
            persistence(d, groups, pred)

    for f, d in zip(FILES, data):
        end = len(d["k"]) - d["close"]
        print(f, "near, gap", d["close"], d["gap"])
        for label, indices in [
            ("original", d["main"]),
            ("near", np.arange(end, len(d["k"]))),
            ("far", np.arange(len(d["ids"]), end)),
        ]:
            rows = indices[d["hit"][indices]]
            rows = rows[np.argsort(d["k"][rows])]
            print(
                label,
                "joint disk both",
                len(rows),
                d["disk"][rows].sum(),
                d["quality"][rows].sum(),
            )
            if label == "near":
                compare(d, [rows], chosen, median, "near joint")
            compare(d, [rows[d["quality"][rows]]], chosen, median, label + " screened")


if __name__ == "__main__":
    run()
