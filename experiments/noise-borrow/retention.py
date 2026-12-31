"""Check the 90% margin at two correlations. See retention-plan.md."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from borrow import OLD, NEW, DRAWS, ar1, estimate, fmt, verdict


FIRST, SIZE = 14400, 4096
H = (.3, .5)
NAMES = ("D", "G", "Margin90")


def innovations(seed, length):
    return np.stack([np.random.default_rng([seed, r, 25]).standard_normal((length, 3))
                     for r in range(FIRST, FIRST + SIZE)])


def centered(x, y):
    if x.shape != (len(x), OLD, 3) or y.shape != (len(x), NEW, 3):
        raise ValueError("unmatched segments")
    return np.column_stack([estimate(y - y.mean(axis=1, keepdims=True)),
                            estimate(y),
                            estimate(y - x.mean(axis=1, keepdims=True))])


def contrasts(mse):
    """Last two axes are fresh correlation and method (C, Z, B)."""
    c, z, b = np.moveaxis(np.sqrt(mse), -1, 0)
    d, g = c-z, c-b
    return np.stack([d, g, g - .90*d], axis=-1)


def resample(rows, draws=DRAWS):
    rng = np.random.default_rng([5135, FIRST, 90])
    n = len(rows)
    result = np.empty((draws, len(H), len(NAMES)))
    for start in range(0, draws, 250):
        part = result[start:start+250]
        ids = rng.integers(n, size=(len(part), n), dtype=np.int64)
        # One multiplicity per record for all methods and both correlations.
        counts = np.stack([np.bincount(row, minlength=n) for row in ids])
        mse = counts @ rows.reshape(n, -1) / n
        part[:] = contrasts(mse.reshape(part.shape))
    return result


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
        print(h, "PracticalSubstitute", verdict(bounds[i]))
        d, g = point[i, :2]
        if d > 0 and bounds[i, 0, 0] > 0:
            print(h, "Fraction", fmt(g/d))
            if (draws[:, i, 0] > 0).all():
                ratio = draws[:, i, 1] / draws[:, i, 0]
                print(h, "Descriptive95", fmt(*np.quantile(ratio, [.025, .975])))


def main(records):
    x = ar1(innovations(5135, OLD), .5)
    v = innovations(5143, NEW)
    if records:
        print("ID boundary h C Z B")
    else:
        print("Boundary h method mean bias RMSE")
        print("Counts better equal worse worst_ID excess_squared_error C B")
    primary = []
    for boundary, last in (("continuous", x[:, -1]), ("restart", None)):
        for h in H:
            values = centered(x, ar1(v, h, last))
            if records:
                for r, row in enumerate(values, FIRST):
                    print(r, boundary, h, *(f"{z:.12f}" for z in row))
                continue
            loss = (values-h)**2
            if boundary == "continuous":
                primary.append(loss)
            for j, method in enumerate("CZB"):
                mean = values[:, j].mean()
                print(boundary, h, method, fmt(mean, mean-h, np.sqrt(loss[:, j].mean())))
            delta = loss[:, 2] - loss[:, 0]
            k = np.argmax(delta)
            print(boundary, h, "Counts", (delta < 0).sum(), (delta == 0).sum(),
                  (delta > 0).sum(), FIRST+k, fmt(delta[k], values[k, 0], values[k, 2]))
    if not records:
        inference(np.stack(primary, axis=1))


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["records"]):
        raise SystemExit("usage: retention.py [records]")
    main(len(sys.argv) > 1)
