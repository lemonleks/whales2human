"""Paired comparison of nested reference windows. See longer-plan.md."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from borrow import DRAWS, NEW, OLD, ar1, estimate, fmt, verdict


FIRST, SIZE = 18496, 4096
LONG = 4 * OLD
H = (.3, .5)
METHODS = ("C", "Z", "B10", "B40")
NAMES = ("D", "G10", "G40", "H", "M10", "M40")


def innovations(seed, length):
    return np.stack([np.random.default_rng([seed, r, 25]).standard_normal((length, 3))
                     for r in range(FIRST, FIRST + SIZE)])


def references(x):
    if x.shape != (len(x), LONG, 3) or not np.isfinite(x).all():
        raise ValueError("invalid history")
    return x[:, -OLD:].mean(1, keepdims=True), x.mean(1, keepdims=True)


def estimates(y, short, long):
    if y.shape != (len(y), NEW, 3) or short.shape != long.shape or short.shape != (len(y), 1, 3):
        raise ValueError("unmatched windows")
    return np.column_stack([estimate(y-y.mean(1, keepdims=True)), estimate(y),
                            estimate(y-short), estimate(y-long)])


def contrasts(mse):
    c, z, ten, forty = np.moveaxis(np.sqrt(mse), -1, 0)
    d, g10, g40 = c-z, c-ten, c-forty
    return np.stack([d, g10, g40, ten-forty, g10-.9*d, g40-.9*d], axis=-1)


def resample(rows, draws=DRAWS):
    """Index complete records, retaining both correlations and all four methods."""
    rng = np.random.default_rng([5135, FIRST, 90])
    result = np.empty((draws, len(H), len(NAMES)))
    for start in range(0, draws, 128):
        part = result[start:start+128]
        ids = rng.integers(len(rows), size=(len(part), len(rows)), dtype=np.int64)
        part[:] = contrasts(rows[ids].mean(axis=1))
    return result


def decisions(bounds):
    ten, forty = [0, 1, 4], [0, 2, 5]
    return verdict(bounds[ten]), verdict(bounds[forty]), verdict(bounds[forty + [3]])


def inference(rows):
    point = contrasts(rows.mean(axis=0))
    omitted = contrasts((rows.sum(axis=0)-rows)/(len(rows)-1))
    draws = resample(rows)
    tail = .025 / point.size
    bounds = np.moveaxis(np.quantile(draws, [tail, 1-tail], axis=0), 0, -1)
    print("h contrast estimate low high omit_min omit_max influential_ID positive_claim")
    for i, h in enumerate(H):
        for j, name in enumerate(NAMES):
            x = omitted[:, i, j]
            print(h, name, fmt(point[i, j], *bounds[i, j], x.min(), x.max()),
                  FIRST + np.argmax(abs(x-point[i, j])), verdict(bounds[i, j:j+1]))
        print(h, "Retention10_Retention40_Prefer40", *decisions(bounds[i]))
        if point[i, 0] > 0 and bounds[i, 0, 0] > 0:
            for j, name in enumerate(("Share10", "Share40"), 1):
                print(h, name, fmt(point[i, j]/point[i, 0]))
                if (draws[:, i, 0] > 0).all():
                    ratio = draws[:, i, j] / draws[:, i, 0]
                    print(h, name+"Descriptive95", fmt(*np.quantile(ratio, [.025, .975])))


def main(records):
    x = ar1(innovations(5135, LONG), .5)
    short, long = references(x)
    v = innovations(5143, NEW)
    if records:
        print("ID boundary h C Z B10 B40")
    else:
        print("Reference_RMS_10_40", fmt(np.sqrt((short**2).mean()), np.sqrt((long**2).mean())))
        print("Boundary h method mean bias RMSE")
        print("Counts better equal worse worst_ID excess_squared_error B10 B40")
    primary = []
    for boundary, last in (("continuous", x[:, -1]), ("restart", None)):
        for h in H:
            values = estimates(ar1(v, h, last), short, long)
            if records:
                for r, row in enumerate(values, FIRST):
                    print(r, boundary, h, *(f"{z:.12f}" for z in row))
                continue
            loss = (values-h)**2
            if boundary == "continuous":
                primary.append(loss)
            for j, method in enumerate(METHODS):
                mean = values[:, j].mean()
                print(boundary, h, method, fmt(mean, mean-h, np.sqrt(loss[:, j].mean())))
            delta = loss[:, 3] - loss[:, 2]
            k = np.argmax(delta)
            print(boundary, h, "Counts", (delta < 0).sum(), (delta == 0).sum(),
                  (delta > 0).sum(), FIRST+k, fmt(delta[k], *values[k, 2:]))
    if not records:
        inference(np.stack(primary, axis=1))


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["records"]):
        raise SystemExit("usage: longer.py [records]")
    main(len(sys.argv) > 1)
