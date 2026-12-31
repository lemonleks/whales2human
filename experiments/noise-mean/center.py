"""Paired four-second calibration check. See plan.md for the fixed design."""
import numpy as np

FIRST, SIZE = 8256, 1024
DRAWS = 100_000
SHORT, LONG = 50, 125
SCALE = 0.15
TARGET = 0.7
CONDITIONS = (0.3, 0.5, TARGET, 0.)
NAMES = ("D", "G", "M", "Remainder", "Accuracy")


def innovations(seed):
    return np.stack([np.random.default_rng([seed, r, 25]).standard_normal((LONG, 3))
                     for r in range(FIRST, FIRST + SIZE)])


def ar1(u, h):
    """Stationary from the first row. Records and axes remain separate."""
    x = np.empty_like(u)
    x[:, 0] = u[:, 0]
    scale = np.sqrt(1 - h*h)
    for i in range(1, u.shape[1]):
        x[:, i] = h*x[:, i-1] + scale*u[:, i]
    return x


def estimate(x, center):
    """Return one lag-one estimate and adjacent-pair energy per record."""
    if (x.ndim != 3 or not len(x) or x.shape[1] not in (SHORT, LONG)
            or x.shape[2] != 3 or not np.isfinite(x).all()):
        raise ValueError("invalid calibration segment")
    if center:
        x = x - x.mean(axis=1, keepdims=True)
    p, q = x[:, :-1], x[:, 1:]
    b = (p*p).sum(axis=(1, 2)) + (q*q).sum(axis=(1, 2))
    if not np.isfinite(b).all() or (b <= 0).any():
        raise ValueError("invalid calibration energy")
    r = 2*(p*q).sum(axis=(1, 2)) / b
    if not np.isfinite(r).all() or (abs(r) >= 1).any():
        raise ValueError("invalid correlation estimate")
    return r, b


def paired(x):
    c, bc = estimate(x, True)
    z, bz = estimate(x, False)
    # Subtracting one constant per axis cannot change consecutive differences.
    a = (np.diff(x, axis=1)**2).sum(axis=(1, 2))
    for r, b in ((c, bc), (z, bz)):
        if not np.allclose(r, 1 - a/b, atol=1e-12, rtol=0):
            raise ArithmeticError("adjacent-difference check failed")
    return c, z, a, bc, bz


def policies(old, fresh):
    d = fresh - old
    w = d**2 / (d**2 + SCALE**2)
    switch = abs(d) > SCALE
    return {"Keep": old, "Fresh": fresh, "Half": (old + fresh)/2,
            "Switch": np.where(switch, fresh, old), "Mix": old + w*d}, w, switch


def margins(c, z):
    d = TARGET - c
    g = z - c
    return np.column_stack((d, g, g - d/2, TARGET - z, d**2 - (z - TARGET)**2))


def resample(rows, draws=DRAWS):
    """Record multiplicities keep every contrast paired on each draw."""
    n = len(rows)
    rng = np.random.default_rng([5135, FIRST, 90])
    out = np.empty((draws, rows.shape[1]))
    for start in range(0, draws, 250):
        part = out[start:start+250]
        ids = rng.integers(n, size=(len(part), n), dtype=np.int64)
        counts = np.stack([np.bincount(row, minlength=n) for row in ids])
        part[:] = counts @ rows / n
    return out


def verdict(bounds):
    if (bounds[:, 0] > 0).all():
        return "supported"
    if (bounds[:, 1] < 0).any():
        return "contradicted"
    return "unresolved"


def inference(c, z):
    rows = margins(c, z)
    point = rows.mean(axis=0)
    draws = resample(rows)
    bounds = np.quantile(draws, [0.005, 0.995], axis=0).T
    omitted = (rows.sum(axis=0) - rows)/(len(rows) - 1)
    print("Margin mean low high omit_min omit_max most_influential")
    for i, name in enumerate(NAMES):
        x = omitted[:, i]
        print(name, fmt(point[i], *bounds[i], x.min(), x.max()),
              FIRST + np.argmax(abs(x - point[i])))
    for name, cols in (("Majority", slice(0, 3)), ("Contribution", slice(0, 2)),
                       ("Remainder", [3]), ("Accuracy", [4])):
        print(name, verdict(bounds[cols]))
    if bounds[0, 0] > 0 and point[0] > 0:
        print("Fraction", fmt(point[1]/point[0]))
        if (draws[:, 0] > 0).all():
            print("Descriptive95", fmt(*np.quantile(draws[:, 1]/draws[:, 0],
                                                     [0.025, 0.975])))


def fmt(*values):
    return " ".join(f"{v:.10f}" for v in values)


def summary(x, h):
    return fmt(x.mean(), x.mean() - h, np.sqrt(np.mean((x-h)**2)))


def compare(label, h, pair, old=None):
    c, z, a, bc, bz = pair
    for arm, r, b in (("C", c, bc), ("Z", z, bz)):
        pooled = 1 - a.sum()/b.sum()
        print(label, arm, "Pooled", fmt(pooled, h - pooled, pooled - r.mean()))
        if old is None:
            print(label, arm, "Fresh", summary(r, h))
        else:
            estimates, weights, switches = policies(old, r)
            print(label, arm, "WeightSwitch", fmt(weights.mean()), switches.sum())
            for name, values in estimates.items():
                print(label, arm, name, summary(values, h))

    for name, benefit in (("Increase", z - c), ("Closer", abs(c - h) - abs(z - h))):
        i = np.argmin(benefit)
        print(label, name, (benefit > 0).sum(), (benefit == 0).sum(),
              (benefit < 0).sum(), FIRST + i, fmt(benefit[i], c[i], z[i]))


def main():
    previous = innovations(5135)
    old = {h: estimate(ar1(previous, h), True)[0] for h in (0.5, 0.)}
    fresh = innovations(5143)
    short = {h: paired(ar1(fresh[:, :SHORT], h)) for h in CONDITIONS}
    long = paired(ar1(fresh, TARGET))
    c, z = short[TARGET][:2]
    inference(c, z)
    print("Policy columns mean bias RMSE | Pooled value h-value value-mean")
    print("WeightSwitch mean_weight count | Increase/Closer positive tie negative worst_id benefit C Z")
    for h, pair in short.items():
        compare(f"4s_{h}", h, pair, old[0. if h == 0 else 0.5])
    compare("10s_0.7", TARGET, long)
    print("G_4s_minus_10s", fmt(((z - c) - (long[1] - long[0])).mean()))

    labels = [f"4s_{h}" for h in CONDITIONS] + ["10s_0.7"]
    print("ID old_0.5 old_0", *(f"{label}_{key}" for label in labels
                               for key in ("C", "Z", "A", "BC", "BZ")))
    columns = list(old.values())
    for pair in (*short.values(), long):
        columns.extend(pair)
    table = np.column_stack(columns)
    for r, row in enumerate(table, FIRST):
        print(r, *(f"{x:.17g}" for x in row))


if __name__ == "__main__":
    main()
