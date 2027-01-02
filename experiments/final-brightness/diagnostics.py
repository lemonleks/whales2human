"""Exploratory after scoring. Check sign, shrinkage and synthetic cues."""

import sys
from collections import defaultdict
from pathlib import Path

import forecast as f
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler


def pulse_test():
    t = np.array([0.1, 0.2, 0.3, 0.4])
    for final in (4000, 8000):
        raw = np.zeros(30000)
        u = np.arange(-120, 120) / 60000
        for mark, hz in zip((6000, 12000, 18000, 24000), (4000, 4000, 4000, final)):
            raw[mark - 120 : mark + 120] = (
                0.25 * np.cos(2 * np.pi * hz * u) * np.exp(-((u / 0.0003) ** 2))
            )
        b = f.acoustic(raw, 60000, t)[2]
        assert abs(b - (final - 4000)) < 100
    assert f.acoustic(np.zeros(30000), 60000, t) is None


def describe(rows):
    y = np.array([x["switch"] for x in rows])
    for d in ["140", "143"]:
        test = np.array([x["date"] == d for x in rows])
        group = defaultdict(list)
        for x in np.array(rows)[test]:
            group[x["file"], x["r"], x["k"], x["base"][9]].append(
                (x["bright"], x["switch"])
            )
        diffs = []
        count = 0
        for pairs in group.values():
            b, s = np.array(pairs).T
            high = b > np.median(b)
            low = b < np.median(b)
            if high.any() and low.any():
                diffs.append(s[high].mean() - s[low].mean())
                count += sum(high | low)
        print(
            d,
            len({x["file"] for x in np.array(rows)[test]}),
            "files",
            len(diffs),
            "cells",
            count,
            "marks",
            round(np.mean(diffs), 4),
        )
        for c in (0.01, 0.1, 1):
            values = []
            for arm in ("base", "four", "full"):
                X = f.design(rows, np.where(~test)[0], arm)
                X = StandardScaler().fit(X[~test]).transform(X)
                model = LogisticRegression(C=c, tol=1e-8, max_iter=2000).fit(
                    X[~test], y[~test]
                )
                p = model.predict_proba(X[test])[:, 1]
                values.append(
                    round(float(-np.log(np.where(y[test], p, 1 - p)).mean()), 5)
                )
            print(d, c, values)


if __name__ == "__main__":
    pulse_test()
    rows = f.extract(Path(sys.argv[1]))
    describe(rows)
    describe([x for x in rows if not x["rail"]])
    # Remove the most represented file per day in training and testing together.
    from collections import Counter

    drop = {
        Counter(x["file"] for x in rows if x["date"] == day).most_common(1)[0][0]
        for day in ("140", "143")
    }
    print(sorted(drop))
    for r in f.evaluate(
        [x for x in rows if x["file"] not in drop], ["four", "full"], ("switch",), False
    ):
        print(r["date"], r["n"], r["arm"], round(r["loss"], 5))
