"""Refit the seven development dates in the frozen two-back model. Args: run.py retag.csv."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
import collections
import csv
import hashlib
import io
import json
import runpy
import sys
from pathlib import Path

import numpy as np
from scipy.special import log_softmax

code, raw, *output = sys.argv[1:]
detail = io.StringIO(newline="")
writer = csv.writer(detail)
writer.writerow(
    [
        "penalty",
        "tight",
        "day",
        "test_index",
        "rec",
        "row",
        "target",
        "train_count",
        "base",
        "cue",
        "bits",
    ]
)
if (
    hashlib.sha256(Path(code).read_bytes()).hexdigest()
    != "a6471233952b5c84c3a12c582c030d53efa417194bb0b03a4d1b26987e04c1ed"
):
    raise ValueError("use the pinned two-back script")
s = runpy.run_path(code)
rows = s["load_retag"](raw)
dev = [
    c
    for c in s["build_cases"](
        rows,
        s["dispute_flags"](rows, lambda c: c["rec"]),
        True,
        True,
        collections.Counter(),
    )
    if c["date"] in s["DEV"]
]


def counts(d):
    return np.bincount([c["y"] for c in d], minlength=s["K"])


def tight(*args, **kw):
    kw["options"].update(ftol=1e-14, gtol=1e-9)
    return s["minimize"](*args, **kw)


if output:
    pi = counts(dev) + 0.5
    pi /= pi.sum()
    yd = np.array([c["y"] for c in dev])
    a, b = [s["fit"](s["design"](dev, pi, True, k), yd) for k in (None, "t2")]
    names = [f"{prefix}{c}" for prefix in ("b", "g") for c in s["CLASSES"][1:]] + [
        "x1_repeat",
        "x2_repeat_x_z",
        "x3_repertoire",
        "x4_recent5",
        "theta_t2",
    ]
    model = json.dumps(
        {
            "classes": s["CLASSES"],
            "pi": list(pi),
            "R": list(a),
            "C": list(b),
            "names": names,
        },
        indent=1,
    ).encode()
print("intercepts tolerance prior N pooled supported886 unseen4 dateMean march19")
for penalized in [False, True]:
    for high in [False, True]:
        for prior in ["train"] if penalized else ["train", "all"]:
            env = s["fit"].__globals__
            env["minimize"] = tight if high else s["minimize"]
            env["n_icpt"] = (lambda: 0) if penalized else s["n_icpt"]
            gains = []
            valid = []
            for d in s["DEV"]:
                tr = [c for c in dev if c["date"] != d]
                te = [c for c in dev if c["date"] == d]
                pi = counts(tr if prior == "train" else dev) + 0.5
                pi /= pi.sum()
                g, r, w = s["gains"](tr, te, pi, True)
                if output and prior == "train":
                    y = np.array([c["y"] for c in te])
                    probs = [
                        np.exp2(s["logp2"](s["design"](te, pi, True, key), y, weight))
                        for key, weight in [(None, r), ("t2", w)]
                    ]
                    for j, c in enumerate(te):
                        writer.writerow(
                            [
                                int(penalized),
                                int(high),
                                d,
                                j,
                                c.get("rec", ""),
                                c.get("row", ""),
                                s["CLASSES"][c["y"]],
                                int(counts(tr)[c["y"]]),
                                probs[0][j],
                                probs[1][j],
                                g[j],
                            ]
                        )
                mask = counts(tr)[[c["y"] for c in te]] > 0
                gains.append(g)
                valid.extend(mask)
                if d == "2015-03-19":
                    march = g.mean()
                    if (len(tr), len(te), counts(tr)[0], sum(~mask)) != (807, 83, 0, 4):
                        raise ValueError(d)
                    if not penalized and high and prior == "train":
                        for shift in (-1, 1):
                            vals = []
                            for key, weights, delta in [
                                (None, r, 80),
                                ("t2", w, 80 + shift * 83 * np.log(2) / 4),
                            ]:
                                other = weights.copy()
                                other[:8] += delta
                                for data in (tr, te):
                                    X = s["design"](data, pi, True, key)
                                    y = np.array([c["y"] for c in data])
                                    lp = log_softmax(X @ other, axis=1)
                                    if data is tr:
                                        if np.sum(
                                            lp[np.arange(len(y)), y]
                                        ) + 1e-9 < np.log(2) * sum(
                                            s["logp2"](X, y, weights)
                                        ):
                                            raise ValueError("training fit")
                                    else:
                                        vals.append(
                                            lp[np.arange(len(y)), y] / np.log(2)
                                        )
                            print("shift", shift, np.mean(vals[1] - vals[0]))
            a = np.concatenate(gains)
            print(
                "L2" if penalized else "free",
                "tight" if high else "default",
                prior,
                len(a),
                a.mean(),
                a[valid].mean(),
                a[~np.array(valid)].mean(),
                np.mean([g.mean() for g in gains]),
                march,
            )

if output:
    for name, payload in [
        ("weights.json", model),
        ("cases.csv", detail.getvalue().encode()),
    ]:
        print(name, hashlib.sha256(payload).hexdigest())
        if output[0] != "-":
            with (Path(output[0]) / name).open("xb") as file:
                file.write(payload)
