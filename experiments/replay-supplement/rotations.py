"""Refit all 20,000 forecasts per rotation using the derived #3636 design."""

import hashlib
import json
import os
from pathlib import Path

os.environ["OPENBLAS_NUM_THREADS"] = "1"
import numpy as np


def panel(label, digest, expected):
    raw = Path(__file__).with_name(f"rotation-{label}.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError(label)
    tags, x, m, signs, p, y = map(np.asarray, json.loads(raw))
    dates = np.array([t[:3] for t in tags])
    groups = [np.flatnonzero(tags == t) for t in np.unique(tags)]
    folds = [np.flatnonzero(dates == d) for d in np.unique(dates)]
    residual = y - p
    base = np.mean([abs(residual[i]).mean(0) for i in folds], axis=0)

    def score(a):
        products = (a[:, :, None] * m[:, None, :]).reshape(len(tags), 100)
        scores = []
        for sign in signs:
            z = products * sign[:, None]
            cross = [z[i].T @ residual[i] / len(i) for i in folds]
            norm = [(z[i] ** 2).mean(0)[:, None] for i in folds]
            errors = []
            for j, test in enumerate(folds):
                l, r = (j + 1) % 3, (j + 2) % 3
                den = norm[l] + norm[r]
                beta = np.divide(
                    0.8 * (cross[l] + cross[r]),
                    den,
                    out=np.zeros_like(cross[l]),
                    where=den > 2e-12,
                )
                pred = p[test, None, :] + z[test, :, None] * beta
                pred[:, :, :15] = np.maximum(pred[:, :, :15], 0)
                errors.append(abs(pred - y[test, None, :]).mean(0))
            scores.append(
                np.divide(
                    base - np.mean(errors, axis=0),
                    base,
                    out=np.zeros_like(errors[0]),
                    where=base > 1e-12,
                )
            )
        return np.ravel(scores)

    actual = score(x)
    rng = np.random.default_rng(3525)
    maxima = []
    for _ in range(999):
        a = x.copy()
        for i in groups:
            a[i] = np.roll(x[i], int(rng.integers(len(i))), axis=0)
        maxima.append(score(a).max())
    count = int(np.sum(np.asarray(maxima) >= actual.max() - 1e-10))
    print(
        label,
        len(tags),
        actual.argmax() + 1,
        actual.max(),
        count,
        (count + 1) / 1000,
        flush=True,
    )
    if actual.argmax() != 2728 or count != expected:
        raise ValueError(label)
    return maxima


if __name__ == "__main__":
    panel(
        "original",
        "83f9715e2288255debc94d93b28219650f267735489733069072683b02b661db",
        686,
    )
    panel(
        "repaired",
        "3a37bb7ea453a6c8c34f8cbc38b68dd16a5c78d9c5bef9ef6e3ba6eb4046bfb6",
        785,
    )
