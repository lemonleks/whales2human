"""T-4005. Recorded-list simulations. NumPy is the only dependency."""
import numpy as np

SIZE = 1000


def generate(rng, n, low, high, flip):
    last = None
    y = np.empty((n, SIZE), dtype=np.uint8)
    for j in range(n):
        prob = .5 if j == 0 else np.where(last, 1 - flip, flip)
        last = rng.random(SIZE) < prob
        u = rng.random(SIZE)
        y[j] = (u >= np.where(last, low, high)).astype(np.uint8) + (u >= .75)
    return y


def moments(y):
    n = len(y)
    w = y == 0
    count = w.sum(axis=0)
    m = count / n
    mm = np.stack([(y == i).mean(axis=0) for i in range(3)])
    # Integer numerator for each centered product, pooled means.
    lag = []
    for i in range(3):
        h = y == i
        num = ((h[:-1] & w[1:]).sum(0)*n*n
               - n*(h[:-1].sum(0)*count + w[1:].sum(0)*h.sum(0))
               + (n-1)*h.sum(0)*count)
        lag.append(num / ((n-1)*n*n))
    x, z, u = w[:-2], w[1:-1], w[2:]
    c2 = ((x & u).sum(0)*n*n - n*(x.sum(0)+u.sum(0))*count
          + (n-2)*count*count) / ((n-2)*n*n)
    triple = ((x & z & u).mean(0)
              - m*((x & z).mean(0)+(x & u).mean(0)+(z & u).mean(0))
              + m*m*(x.mean(0)+z.mean(0)+u.mean(0)) - m**3)
    return mm, np.stack(lag), c2, triple


def retain(row):
    return row[2] / (row[2] + row[0]*row[1])


def switches(p, k, e0, e1):
    a, b = p*(1-k), (1-p)*(1-k)
    x, y = a*retain(e0), b*retain(e1)
    den = k + x + y
    ok = (p > 0) & (p < 1) & (den > 0)
    for row in (e0, e1):
        ok &= ((row > 0) & (row < 1)).all(axis=0)
    for z in (a, b, x/den, y/den):
        ok &= (z > 0) & (z <= 1)
    return np.where(ok, 2*x*y/((x+y)*den), np.nan)


def invert(stats, known=None):
    mm, lag, c2, triple = stats
    c1 = lag[0]
    with np.errstate(invalid="ignore", divide="ignore"):
        if known is None:
            c2 = np.where((c2 > 0) & (c1 != 0), c2, np.nan)
            t = triple/c2
            gap = np.sqrt(t*t + 4*c1*c1/c2)
            p = (1 - t/gap)/2
            diff = lag*gap/c1
            e0 = mm - p*diff
            return switches(p, c2/c1, e0, e0 + diff)
        e0, e1 = known
        gap = e1[0]-e0[0]
        p = (mm[0]-e0[0])/gap
        k = c1/(p*(1-p)*gap**2)
        return switches(p, k, e0, e1)


def summary(rate, target):
    err = np.abs(rate-target)
    valid = np.isfinite(rate)
    def describe(num):
        f = num/SIZE
        return f"{num:4d}({np.sqrt(f*(1-f)/SIZE):.4f})"
    med = f"{np.median(err[valid]):.4f}" if valid.any() else "   n/a"
    return (describe((~valid).sum()) + " " +
            describe((err <= .10).sum()) + " " + med)


def main():
    rng = np.random.Generator(np.random.PCG64(3974))
    print("1000 lists per cell, counts (MC SE of fraction) and median absolute error when valid")
    print(" flip     low      n    truth   unknown: abstain     hit    median"
          "    known: abstain     hit    median")
    for flip, low in ((.6, .25), (.6, .3125), (.49, .25), (.50, .25)):
        high = .75-low
        rows = np.array([[low, high, .25], [high, low, .25]])
        r = retain(rows[0])
        target = flip*r/(1-2*flip+2*flip*r)
        for n in (500, 5000, 50000):
            stats = moments(generate(rng, n, low, high, flip))
            print(f"{flip:5.2f} {low:7.4f} {n:6} {target:8.5f}",
                  summary(invert(stats), target), "  ",
                  summary(invert(stats, rows), target), flush=True)


if __name__ == "__main__":
    main()
