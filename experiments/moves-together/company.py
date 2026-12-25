"""Are whales that swim opposite ways as alike in depth and pace as whales that swim the same way?    python3 company.py whales.csv [--count | --plant]

From the tables of hour.py. Two whales of one station at most 1.5 hours apart, 15 degrees apart or more. Only the course across the line of sight is
known, so both must lie within 60 degrees of one line through the recorder, and both must move across it by more than half the usual spread.
Likeness: 0 no relation, 1 the same. Station-days are drawn with replacement, a day with n pairs has the weight root n.
--count: only the number of pairs.  --plant: each station-day gets two companies with a depth and a pace of their own that swim opposite ways."""
import sys

import numpy as np

from review import M, pairs, read

HOURS, CLEAR, LINE = 1.5, .5, .5                                              # hours apart, spreads of course, cosine of the angle between the lines


def sums(y, i, j, day, k, total):
    n = np.bincount(day[k], minlength=total)
    w = 1 / np.sqrt(np.maximum(n, 1))
    return w * np.bincount(day[k], y[i[k]] * y[j[k]], total), w * n, n


def main(path, how="", seed=1, reps=10001):
    D, found = read(path), []
    day = np.unique(D["day"], return_inverse=True)[1]
    total = day.max() + 1
    ok, gap = pairs(D, False)
    angle = np.cos(np.radians(D["bear"][:, None] - D["bear"]))
    c, one = D["y"][0], np.tri(len(gap), k=-1, dtype=bool)
    clear = np.nan_to_num(abs(c)) > CLEAR
    if how == "--plant":
        rng = np.random.default_rng(seed)
        for q in (1, 3):
            y, g = D["y"][q], np.isfinite(D["y"][q])
            side = np.nan_to_num(c) * np.cos(np.radians(D["bear"])) > 0                       # the company a whale swims with
            own = rng.normal(size=(total, 2))[day, side.astype(int)]
            y[g] = np.sqrt(.6) * rng.permutation(y[g]) + np.sqrt(.4) * own[g]
    r = np.random.default_rng(0).integers(total, size=(reps, total))
    r[0] = np.arange(total)
    for q in (1, 3):
        y = D["y"][q]
        g = np.isfinite(y) & clear
        for name, step in (("at most 1.5 hours apart", abs(gap) <= HOURS), ("three days apart or more", abs(gap) >= 72)):
            i, j = np.nonzero(ok & one & step & g[None] & g[:, None] & (abs(angle) > LINE))
            along = c[i] * c[j] * angle[i, j] > 0
            both = [sums(y, i, j, day[i], k, total) for k in (along, ~along)]
            count = ["%d pairs, %d station-days" % (p[2].sum(), (p[2] > 0).sum()) for p in both]
            if how == "--count":
                print(f"{M[q]:6s} {name:25s} same way {count[0]} · opposite ways {count[1]}")
                continue
            v = [p[0][r].sum(1) / p[1][r].sum(1) for p in both]
            v.append(v[0] - v[1])
            if how == "--plant":
                found += [v[2][0], np.nanpercentile(v[2][1:], 1.25) > 0] if name.startswith("at") else []
                continue
            s = ["%+.2f (%+.2f to %+.2f)" % (x[0], *np.nanpercentile(x[1:], [1.25, 98.75])) for x in v]
            print(f"{M[q]:6s} {name:25s} same way {s[0]} {count[0]} · opposite ways {s[1]} {count[1]} · same less opposite {s[2]}  97.5%")
    return found


if __name__ == "__main__":
    if "--plant" in sys.argv:
        x = np.array([main(sys.argv[1], "--plant", seed, 1001) for seed in range(100)], float)
        for q, k in ((1, 0), (3, 2)):
            print(f"{M[q]:6s} planted, 100 runs: same less opposite {x[:, k].mean():+.2f} on average, 97.5% interval above 0 in {x[:, k + 1].mean():.0%}")
    else:
        main(sys.argv[1], *sys.argv[2:])
