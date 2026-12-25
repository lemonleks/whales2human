"""Same way or opposite ways at the other stations, days weighed in other ways. Made after review, no vote.

    python3 elsewhere_weights.py whales-elsewhere.csv SET [whales-gulf.csv SET ...]

root n: as in elsewhere.py. Then every pair alike, every station-day alike, and the mean gap of the two paces, every pair alike, which no product of
scores can blow up. 95% intervals, station-days drawn again."""
import sys

import numpy as np

import elsewhere as E


def table(D, T, keep):
    y = D["y"]
    day = np.unique(D["station_day"], return_inverse=True)[1]
    total = day.max() + 1
    r = np.random.default_rng(0).integers(total, size=(10001, total))
    r[0] = np.arange(total)
    for name, root, gap in (("root n", .5, 0), ("every pair alike", 1, 0), ("every day alike", 0, 0), ("mean gap, every pair alike", 1, 1)):
        v, count = [], []
        for way in (T["along"], ~T["along"]):
            i, j = T["i"][keep & way], T["j"][keep & way]
            n = np.bincount(day[i], minlength=total)
            w = np.maximum(n, 1.0) ** (root - 1)
            x = abs(y[i] - y[j]) if gap else y[i] * y[j]
            with np.errstate(all="ignore"):
                v.append((w * np.bincount(day[i], x, total))[r].sum(1) / (w * n)[r].sum(1))
            count.append(len(i))
        v.append(v[0] - v[1])
        print(f"    {name:28s}" + "   ".join("%+.2f (%+.2f to %+.2f)" % (x[0], *np.nanpercentile(x[1:], [2.5, 97.5])) for x in v) + f"   {count[0]} and {count[1]} pairs")


print("same way, opposite ways, same less opposite")
for path, part in zip(sys.argv[1::2], sys.argv[2::2]):
    D = E.read(path, part)
    T = E.kinds(D)
    print(part)
    for name, keep in (("up to 1.5 hours apart", T["gap"] <= E.HOURS), ("one recording", T["one"])):
        print("  " + name)
        table(D, T, T["clear"] & keep)
