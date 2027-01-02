"""Second reader, pulse-by-pulse direct Fourier sum and independent switch fit."""

import itertools
import sys
from pathlib import Path

import forecast as f
import numpy as np
import soundfile
import xlrd
from scipy.optimize import minimize
from scipy.signal import butter, filtfilt
from scipy.special import expit


def measure(raw, t):
    start = round((t[0] - 0.025) * 60000)
    end = round((t[-1] + 0.012) * 60000)
    if start < 0 or end > len(raw) or min(np.diff(t)) < 0.025:
        return
    a, b = butter(3, [2000, 10000], fs=60000, btype="bandpass")
    y = filtfilt(a, b, raw[start:end])
    transform = np.exp(-2j * np.pi * np.outer(np.arange(4, 21), np.arange(120)) / 120)
    levels = []
    hz = []
    rail = False
    for v in t:
        pos = round(v * 60000)
        rail = rail or max(abs(raw[pos - 240 : pos + 240])) >= 0.99
        k = pos - start
        p = k - 180 + np.argmax(abs(y[k - 180 : k + 180]))
        pulse = y[p - 60 : p + 60]
        power = pulse @ pulse
        if power < 4 * np.median(
            [sum(y[k - m - 60 : k - m + 60] ** 2) for m in (480, 660, 840, 1020)]
        ):
            return
        levels.append(power)
        s = abs(transform @ (pulse * np.hanning(120))) ** 2
        hz.append(np.average(np.arange(2000, 10001, 500), weights=s))
    return (
        rail,
        10 * np.log10(levels[-1] / np.median(levels[:-1])),
        hz[-1] - np.median(hz[:-1]),
    )


def recount(root):
    for p in f.inputs(root):
        raw, rate = soundfile.read(p.with_suffix(".flac"))
        assert rate == 60000 and raw.ndim == 1
        sheet = xlrd.open_workbook(p).sheet_by_index(0)
        calls = sorted(
            (row[4 : 4 + int(row[0])], row[1])
            for row in [sheet.row_values(i) for i in range(1, sheet.nrows)]
        )
        for (t, r), (u, s) in itertools.pairwise(calls):
            if "" in (r, s) or len(t) < 4 or not t[-1] + 0.15 <= u[0] <= t[0] + 5:
                continue
            m = measure(raw, t)
            if m is not None:
                yield p.stem, r, r != s, u[0] - t[-1], *m


def audit(rows):
    for d in ("140", "143"):
        test = np.array([x["date"] == d for x in rows])
        y = np.array([x["switch"] for x in rows])
        for arm in ("base", "four", "full"):
            X = f.design(rows, np.where(~test)[0], arm)
            sd = X[~test].std(0)
            X = (X - X[~test].mean(0)) / np.where(sd < 1e-12, 1, sd)
            X = np.column_stack((np.ones(len(y)), X))

            def objective(w, X=X, test=test, y=y):
                z = X[~test] @ w
                penalty = w.copy()
                penalty[0] = 0
                return (
                    sum(np.logaddexp(0, z) - y[~test] * z) + 0.5 * w @ penalty,
                    X[~test].T @ (expit(z) - y[~test]) + penalty,
                )

            fit = minimize(objective, np.zeros(X.shape[1]), jac=True, method="BFGS")
            assert max(abs(fit.jac)) < 1e-4
            p = expit(X[test] @ fit.x)
            loss = -np.log(np.maximum(np.where(y[test], p, 1 - p), 1e-6))
            ref, _pred = f.score(
                rows, "switch", np.where(~test)[0], np.where(test)[0], arm
            )
            assert abs(loss.mean() - ref.mean()) < 0.0001
            if arm == "full":
                i = loss.argmax()
                x = np.array(rows)[test][i]
                print(
                    d,
                    len(p),
                    sum(y[test]),
                    "worst miss",
                    x["file"],
                    x["r"],
                    round(p[i], 5),
                    y[test][i],
                    round(x["bright"]),
                )


if __name__ == "__main__":
    root = Path(sys.argv[1])
    rows = f.extract(root)
    other = list(recount(root))
    assert len(other) == len(rows) == 291
    for x, (file, r, s, delay, rail, level, hz) in zip(rows, other):
        assert (file, r, s, rail) == (x["file"], x["r"], x["switch"], x["rail"])
        np.testing.assert_allclose(
            [delay, level, hz], [x["delay"], x["level"], x["bright"]], atol=1e-6, rtol=0
        )
    for group in (rows, [x for x in rows if not x["rail"]]):
        audit(group)
        results = list(f.evaluate(group, ["full"]))
        for target in ("switch", "delay", "rhythm"):
            parts = [r for r in results if r["role"] == "all" and r["target"] == target]
            assert len(parts) == 2 and sum(r["n"] for r in parts) == sum(
                target == "switch" or x["switch"] for x in group
            )
    print("OK")
