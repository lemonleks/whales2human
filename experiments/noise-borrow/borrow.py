"""Borrow an earlier mean for fresh lag-one correlation. See plan.md."""
import sys

import numpy as np

FIRST, SIZE = 9280, 1024
DRAWS = 100_000
OLD, NEW = 125, 50
PAIRS = ((.5, .3), (.5, .5), (.5, .7), (0., 0.))
STEPS = np.array([0., .25, -.25, .5, -.5])
GROUPS = (slice(0, 1), slice(1, 3), slice(3, 5))
NAMES = ("D", "G0", "Retention90", "AgainstKnown", "G25", "G50",
         "Stable03", "Stable05", "White")
SCALE = .15


def innovations(seed, count):
    return np.stack([np.random.default_rng([seed, r, 25]).standard_normal((count, 3))
                     for r in range(FIRST, FIRST + SIZE)])


def ar1(u, h, last=None):
    """If present, the preceding state affects only the recursion."""
    x = np.empty_like(u)
    scale = np.sqrt(1 - h*h)
    x[:, 0] = u[:, 0] if last is None else h*last + scale*u[:, 0]
    for i in range(1, u.shape[1]):
        x[:, i] = h*x[:, i-1] + scale*u[:, i]
    return x


def estimate(x):
    if (x.ndim != 3 or not len(x) or x.shape[1] not in (OLD, NEW)
            or x.shape[2] != 3 or not np.isfinite(x).all()):
        raise ValueError("invalid segment")
    p, q = x[:, :-1], x[:, 1:]
    energy = (p*p).sum(axis=(1, 2)) + (q*q).sum(axis=(1, 2))
    if not np.isfinite(energy).all() or (energy <= 0).any():
        raise ValueError("invalid energy")
    r = 2*(p*q).sum(axis=(1, 2)) / energy
    if not np.isfinite(r).all() or (abs(r) >= 1).any():
        raise ValueError("invalid correlation")
    check = 1 - ((p-q)**2).sum(axis=(1, 2)) / energy
    if not np.allclose(r, check, atol=1e-12, rtol=0):
        raise ArithmeticError("adjacent differences disagree")
    return r


def estimates(x, y):
    """x precedes y. Add the signed steps to the fresh deviations here."""
    if x.shape != (len(x), OLD, 3) or y.shape != (len(x), NEW, 3):
        raise ValueError("wrong segment lengths or unmatched records")
    mean = x.mean(axis=1, keepdims=True)
    old = estimate(x - mean)
    # Subtracting either the actual fresh mean or the local sample mean
    # cancels an additive step. Only B and F require all signed steps.
    c = estimate(y - y.mean(axis=1, keepdims=True))
    z = estimate(y)
    b = np.column_stack([estimate(y + s - mean) for s in STEPS])
    f = np.column_stack([estimate(y + s) for s in STEPS])
    return old, c, z, b, f


def policies(old, r):
    d = r - old
    w = d**2 / (d**2 + SCALE**2)
    return old, (old+r)/2, np.where(abs(d) > SCALE, r, old), old + w*d


def losses(h, c, z, b):
    """Per record, in order C, Z, B0, B25, B50. Keep signs paired."""
    terms = [((b[:, g]-h)**2).mean(axis=1) for g in GROUPS]
    return np.column_stack([(c-h)**2, (z-h)**2, *terms])


def contrasts(mse):
    # Last two axes are correlation condition and method.
    rmse = np.sqrt(mse)
    c, z, b, b25, b50 = np.moveaxis(rmse[..., 2, :], -1, 0)
    d, g = c-z, c-b
    stable = rmse[..., :, 0] - rmse[..., :, 2]
    return np.stack([d, g, g - .9*d, z-b, c-b25, c-b50,
                     stable[..., 0], stable[..., 1], stable[..., 3]], axis=-1)


def resample(rows, draws=DRAWS):
    """Weight each record's entire vector of squared errors by its frequency."""
    rng = np.random.default_rng([5135, FIRST, 90])
    n = len(rows)
    values = np.empty((draws, len(NAMES)))
    for start in range(0, draws, 250):
        part = values[start:start+250]
        ids = rng.integers(n, size=(len(part), n), dtype=np.int64)
        counts = np.stack([np.bincount(row, minlength=n) for row in ids])
        mse = counts @ rows.reshape(n, -1) / n
        part[:] = contrasts(mse.reshape(len(part), *rows.shape[1:]))
    return values


def verdict(bounds):
    if (bounds[:, 0] > 0).all():
        return "supported"
    if (bounds[:, 1] < 0).any():
        return "contradicted"
    return "unresolved"


def fmt(*values):
    return " ".join(f"{x:.10f}" for x in values)


def inference(rows):
    point = contrasts(rows.mean(axis=0))
    omitted = contrasts((rows.sum(axis=0)-rows)/(len(rows)-1))
    draws = resample(rows)
    tail = .025/len(NAMES)
    bounds = np.quantile(draws, [tail, 1-tail], axis=0).T
    print("Contrast estimate low high omit_min omit_max influential_ID positive_claim")
    for j, name in enumerate(NAMES):
        x = omitted[:, j]
        print(name, fmt(point[j], *bounds[j], x.min(), x.max()),
              FIRST + np.argmax(abs(x-point[j])), verdict(bounds[j:j+1]))
    print("PracticalSubstitute", verdict(bounds[:3]))
    if bounds[0, 0] > 0 and point[0] > 0:
        print("Fraction", fmt(point[1]/point[0]))
        if (draws[:, 0] > 0).all():
            print("Descriptive95", fmt(*np.quantile(draws[:, 1]/draws[:, 0],
                                                     [.025, .975])))


def rmse(x, h):
    return np.sqrt(((x-h)**2).mean())


def describe(boundary, h, old, c, z, b, f):
    for g in GROUPS:
        label = f"{boundary} {h} {STEPS[g.start]}"
        for name, r in (("C", c[:, None]), ("Z", z[:, None]), ("B", b[:, g]), ("F", f[:, g])):
            scores = [r.mean(), r.mean()-h, rmse(r, h)]
            if boundary == "continuous":
                scores.extend(rmse(x, h) for x in policies(old[:, None], r))
            print(label, name, fmt(*scores))
        excess = ((b[:, g]-h)**2).mean(axis=1) - (c-h)**2
        i = np.argmax(excess)
        print(label, "Counts", (excess < 0).sum(), (excess == 0).sum(),
              (excess > 0).sum(), FIRST + i, fmt(excess[i]))
    if h == .7:
        for step, r in zip(STEPS, b.T):
            print("Signed", boundary, step, fmt(r.mean(), r.mean()-h, rmse(r, h)))


def main(mode):
    u, v = innovations(5135, OLD), innovations(5143, NEW)
    if mode:
        print("ID h old C Z B0 B+25 B-25 B+50 B-50 F0 F+25 F-25 F+50 F-50")
    else:
        print("Boundary h magnitude method mean bias RMSE [Keep Half Switch Mix RMSE]")
        print("Counts better equal worse worst_ID worst_excess_MSE | Signed boundary step mean bias RMSE")
    primary = []
    for boundary in ("continuous", "restart"):
        if mode and mode != boundary:
            continue
        for a, h in PAIRS:
            x = ar1(u, a)
            y = ar1(v, h, x[:, -1] if boundary == "continuous" else None)
            old, c, z, b, f = estimates(x, y)
            if mode:
                for i, row in enumerate(np.column_stack((old, c, z, b, f)), FIRST):
                    print(i, h, *(f"{r:.12f}" for r in row))
            else:
                describe(boundary, h, old, c, z, b, f)
                if boundary == "continuous":
                    primary.append(losses(h, c, z, b))
    if not mode:
        inference(np.stack(primary, axis=1))


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["continuous"], ["restart"]):
        raise SystemExit("usage: borrow.py [continuous|restart]")
    main(sys.argv[1] if len(sys.argv) > 1 else None)
