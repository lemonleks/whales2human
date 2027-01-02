"""Estimate lags between columns 2 and 3 on a common shifted time base."""

from pathlib import Path
import csv
import runpy
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfiltfilt

m = runpy.run_path(str(Path(__file__).with_name("timing.py")))
R = m["RATE"]
FILES = m["FILES"]


def gcc(x, k):
    ix = k[:, None] + np.arange(-500, 1548)
    assert ix.min() >= 0 and ix.max() < x.shape[1]
    z = np.fft.rfft(x[:, ix])
    p = z[1] * z[0].conj()
    assert np.all(abs(p) > 0)
    y = np.fft.irfft(p / np.sqrt(abs(p)))
    j = (y[:, np.arange(-100, 100)].argmax(1) - 100).clip(-99, 98)
    a, b, c = [y[np.arange(len(j)), j + v] for v in (-1, 0, 1)]
    return j + (a - c) / (2 * (a + c - 2 * b))


def extract(data, models):
    output = []
    print("fits", models)
    with (
        m["ROOT"] / "ground_truth_optical/localization_optical_dataset.csv"
    ).open() as f:
        table = list(csv.DictReader(f))
    for file, origin, (loc, _, c) in zip(FILES, m["START"], data):
        idx = np.array(
            [i for i, r in enumerate(table) if int(r["session_id"]) == int(file)]
        )
        k = m["ticks"]([table[i] for i in idx], "T_H0_loc")
        assert np.array_equal(loc, k)
        p = [m["predict"](k, origin, model) for model in models]
        delta = np.rint(np.mean(p, axis=0)).astype(int)
        hit = m["joint"](k, c, p)
        base = np.array(
            [
                [float(table[i][f"B{j}_samples"]) for j in ("01", "02", "12")]
                for i in idx
            ]
        )
        x = np.empty((2, 24714720))
        with sf.SoundFile(m["ROOT"] / f"raw_audio/20230504_{file}UTC_V12.wav") as f:
            offset = 0
            for block in f.blocks(blocksize=65536):
                x[:, offset : offset + len(block)] = block[:, 2:4].T
                offset += len(block)
            assert offset == x.shape[1]
        for channel in x:
            channel[:] = sosfiltfilt(
                butter(4, 3000, "highpass", fs=R, output="sos"), channel
            )
        keys = np.array([k + delta, k, k + delta - 8192, k + delta + 8192])
        good = ((keys >= 500) & (keys + 1548 <= x.shape[1])).all(0)
        result = np.column_stack([gcc(x, z[good]) for z in keys])
        print(
            file,
            "total complete hit complete_hit",
            len(k),
            good.sum(),
            hit.sum(),
            sum(hit & good),
        )
        output.append(
            dict(k=k[good], idx=idx[good] + 1, hit=hit[good], x=base[good], y=result)
        )
        del x
    return output


def num(x):
    return " ".join(f"{float(v):.4f}" for v in np.ravel(x))


def feature(x):
    return np.column_stack((np.ones(len(x)), x[:, :2]))


def errors(x):
    return np.array([abs(x).mean(), np.median(abs(x)), np.mean(abs(x) <= 3)])


def alternatives(x):
    return np.stack([x[:, 0], -x[:, 0], x[:, 1], -x[:, 1], x[:, 2], -x[:, 2]], axis=1)


def evaluate(data, support):
    train = []
    tests = []
    for i, d in enumerate(data):
        valid = d["hit"] if support else np.ones(len(d["k"]), bool)
        keep = valid & (i < 2) & (d["k"] < 32 * R)
        pick = valid & ~keep
        train.append((d["x"][keep], d["y"][keep]))
        tests.append((d["x"][pick], d["y"][pick], d["idx"][pick]))
    print("support", support)
    x, y = [np.concatenate(v) for v in zip(*train)]
    coef = np.linalg.lstsq(feature(x), y, rcond=None)[0]
    const = np.median(y, axis=0)
    baselines = alternatives(x)
    offset = np.median(y[:, 0, None] - baselines, axis=0)
    best = abs(y[:, 0, None] - baselines - offset).mean(0).argmin()
    print("train", len(x), "best", best, num(offset[best]))
    for i in range(4):
        print("fit", i, num(coef[:, i]), "const", num(const[i]))
    for file, (x, y, ids) in zip(
        (*FILES, "pooled"), [*tests, tuple(np.concatenate(z) for z in zip(*tests[:2]))]
    ):
        print(file, "test", len(x))
        predict = feature(x) @ coef
        mae = []
        for i in range(4):
            v = y[:, i]
            change = alternatives(x)
            print(
                "lag",
                i,
                "q05 50 95 count near zero",
                num(np.percentile(v, [5, 50, 95])),
                sum(abs(v) <= 1),
            )
            print(
                "raw correlations, median absolute deltas",
                num(np.corrcoef(v, change.T)[0, 1:]),
                num(np.median(abs(v[:, None] - change), axis=0)),
            )
            metric = errors(v - predict[:, i])
            mae.append(metric)
            print(
                "ols min max mae med le3",
                num([min(predict[:, i]), max(predict[:, i])]),
                num(metric),
                "over10",
                sum(abs(v - predict[:, i]) > 10),
            )
        v = y[:, 0]
        fitted = predict[:, 0]
        base = errors(v - const[0])

        def rotated(step):
            if file == "pooled":
                return np.concatenate(
                    [np.roll(section[1][:, 0], step) for section in tests[:2]]
                )
            return np.roll(v, step)

        plus = errors(rotated(-1) - fitted)
        minus = errors(rotated(1) - fitted)
        print(
            "median",
            num(base),
            "copy",
            num(errors(v - alternatives(x)[:, best] - offset[best])),
            "previous",
            num(errors(v - rotated(1))),
        )
        print("plus minus", num(plus), num(minus))
        missed = np.flatnonzero(abs(v - fitted) > 10)
        if len(missed):
            i = missed[0]
            print("first miss", ids[i], num([v[i], fitted[i]]))
        passed = (
            len(v) >= 50
            and mae[0][0] <= 0.8 * base[0]
            and mae[0][0] <= 0.9 * min(plus[0], minus[0])
            and mae[0][2] > max(a[2] for a in mae[1:])
        )
        print("passed", passed, "half", mae[0][2] >= 0.5)
    return coef[:, 0]
