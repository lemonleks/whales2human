"""Change only the older thirty seconds. See stale-plan.md."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from borrow import DRAWS, NEW, OLD, ar1, estimate, fmt


FIRST, SIZE = 22592, 4096
LONG = 4 * OLD
H = (.3, .5)
MAG = np.arange(11) / 20
STEPS = [0.] + [s for m in MAG[1:] for s in (m, -m)]
TESTS = [("H", m) for m in MAG] + [("P", m) for m in MAG[1:]]


def innovations(seed, length):
    return np.stack([np.random.default_rng([seed, r, 25]).standard_normal((length, 3))
                     for r in range(FIRST, FIRST + SIZE)])


def references(x):
    if x.shape != (len(x), LONG, 3) or not np.isfinite(x).all():
        raise ValueError("invalid history")
    tail = x[:, -OLD:]
    short = tail.mean(1, keepdims=True)
    long = x.mean(1, keepdims=True)
    shifted = x.copy()
    means = []
    for step in STEPS:
        # Apply the step to finished samples, never to the driving noise.
        shifted[:, :-OLD] = x[:, :-OLD] + step
        ref = long + .75*step
        if (shifted[:, -OLD:].tobytes() != tail.tobytes() or
                not np.allclose(shifted.mean(1, keepdims=True), ref, rtol=0, atol=1e-12)):
            raise ArithmeticError("history check failed")
        means.append(ref)
    return short, means


def estimates(y, short, means):
    shape = (len(y), 1, 3)
    if (y.shape != (len(y), NEW, 3) or short.shape != shape or
            len(means) != len(STEPS) or any(m.shape != shape for m in means)):
        raise ValueError("unmatched windows")
    before = y.tobytes()
    fixed = [estimate(y-y.mean(1, keepdims=True)), estimate(y), estimate(y-short)]
    values = np.column_stack(fixed + [estimate(y-m) for m in means])
    if y.tobytes() != before:
        raise ArithmeticError("fresh segment changed")
    return values


def losses(values, h):
    # Keep one row per record. Average squared errors before taking roots.
    squared = (values-h)**2
    paired = squared[:, 4:].reshape(len(values), -1, 2).mean(axis=2)
    return np.column_stack((squared[:, 2:4], paired))


def contrasts(mse):
    error = np.sqrt(mse)
    ten, forty = error[..., :1], error[..., 1:]
    return np.concatenate((ten-forty, forty[..., 1:]-forty[..., :1]), axis=-1)


def resample(rows, draws=DRAWS):
    n = len(rows)
    rng = np.random.default_rng([5135, FIRST, 90])
    values = np.empty((draws, len(H), len(TESTS)))
    for start in range(0, draws, 250):
        part = values[start:start+250]
        ids = rng.integers(n, size=(len(part), n), dtype=np.int64)
        counts = np.stack([np.bincount(row, minlength=n) for row in ids])
        mse = counts @ rows.reshape(n, -1) / n
        part[:] = contrasts(mse.reshape(len(part), *rows.shape[1:]))
    return values


def sign(low, high):
    if low > 0:
        return "positive"
    return "negative" if high < 0 else "unresolved"


def inference(rows):
    point = contrasts(rows.mean(axis=0))
    omitted = contrasts((rows.sum(axis=0)-rows)/(len(rows)-1))
    tail = .025 / point.size
    low, high = np.quantile(resample(rows), [tail, 1-tail], axis=0)
    print("h contrast SD estimate low high omit_min omit_max influential_ID sign")
    for i, h in enumerate(H):
        for j, (name, m) in enumerate(TESTS):
            x = omitted[:, i, j]
            lo, hi = low[i, j], high[i, j]
            print(h, name, m, fmt(point[i, j], lo, hi, x.min(), x.max()),
                  FIRST + np.argmax(abs(x-point[i, j])), sign(lo, hi))


def describe(boundary, h, values, loss):
    c, z, ten, *signed = np.sqrt(((values-h)**2).mean(axis=0))

    def share(error):
        return fmt((c-error)/(c-z)) if c > z else "NA"

    print(boundary, h, "Base", fmt(c, z, ten), share(ten))
    for j, m in enumerate(MAG):
        err = np.sqrt(loss[:, j+1].mean())
        delta = loss[:, j+1] - loss[:, 0]
        k = np.argmax(delta)
        plus = signed[2*j-1] if j else signed[0]
        print(boundary, h, "B40", m, fmt(err, plus, signed[2*j]), share(err),
              (delta < 0).sum(), (delta == 0).sum(), (delta > 0).sum(),
              FIRST+k, fmt(delta[k]))


def main(records):
    x = ar1(innovations(5135, LONG), .5)
    short, means = references(x)
    v = innovations(5143, NEW)
    if records:
        print("ID boundary h C Z B10", *(f"B40{s:+.2f}" for s in STEPS))
    else:
        print("boundary h Base C Z B10 share10")
        print("boundary h B40 SD RMSE plus minus share40 better equal worse worst_ID excess_MSE")
    primary = []
    for boundary, last in (("continuous", x[:, -1]), ("restart", None)):
        for h in H:
            values = estimates(ar1(v, h, last), short, means)
            if records:
                for r, row in enumerate(values, FIRST):
                    print(r, boundary, h, *(f"{a:.12f}" for a in row))
                continue
            loss = losses(values, h)
            describe(boundary, h, values, loss)
            if boundary == "continuous":
                primary.append(loss)
    if not records:
        inference(np.stack(primary, axis=1))


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["records"]):
        raise SystemExit("usage: stale.py [records]")
    main(len(sys.argv) > 1)
