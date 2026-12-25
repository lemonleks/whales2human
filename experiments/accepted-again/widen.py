"""After the score, no vote: our intervals widened for few and unequal days, by the method of @cheack in #2716.

    python widen.py          (from this folder; reads the tables of pairs and the committed tables of whales)

Drawing days again gives too narrow intervals when a few days carry the weight. In made-up worlds with our
real weights and a truth of 0 we look for the smallest factor on both arms that holds the truth in 95% of the
worst of six kinds of worlds: spread of the day itself, half and half, or falling with its weight; bell-shaped
or skewed. The factor depends on the weights only. Written again from the description in #2716.
"""
import csv, math, sys
import numpy as np
sys.path.insert(0, "hour")
import again


def drawn(values, w, draws, seed):
    pick = np.random.default_rng(seed).multinomial(len(w), np.full(len(w), 1 / len(w)), size=draws) * w
    return np.percentile((values @ pick.T) / pick.sum(1), [2.5, 97.5], axis=1)


def factor(w, seed, worlds=4000):
    rng, n, worst = np.random.default_rng(seed), len(w), 0
    inverse = np.minimum(w.mean() / w, 100); inverse = inverse / inverse.mean()
    for skewed in (False, True):
        for own in (1, .5, 0):
            e = rng.normal(size=(worlds, n))
            if skewed:
                e = (e * (.4 * e + math.sqrt(.84) * rng.normal(size=(worlds, n))) - .4) / math.sqrt(1.16)
            y = e * np.sqrt(own + (1 - own) * inverse); mean = y @ w / w.sum(); low, high = drawn(y, w, 2000, seed + 1)
            need = np.where(mean > 0, mean / np.maximum(mean - low, 1e-12), -mean / np.maximum(high - mean, 1e-12))
            worst = max(worst, np.quantile(need, .95))
    return worst


def show(name, top, w):
    top, w = top[w > 0], w[w > 0]; mean = top.sum() / w.sum(); low, high = drawn((top / w)[None], w, 20000, 1)
    ends = np.array([[mean - c * (mean - low[0]), mean + c * (high[0] - mean)] for c in (factor(w, 100 * s) for s in range(1, 6))])
    print(f"{name}: {mean:+.3f} ({low[0]:+.3f} to {high[0]:+.3f}); {len(w)} units, like {w.sum() ** 2 / (w * w).sum():.1f} equal ones; "
          f"widened ({ends[:, 0].mean():+.3f} to {ends[:, 1].mean():+.3f}), lower end over five seeds {ends[:, 0].min():+.3f} to {ends[:, 0].max():+.3f}")


def pairs(path):
    r = list(csv.DictReader(open(path))); z = lambda k: np.clip([float(x[f"drift_{k}"]) / float(x[f"error_{k}"]) for x in r], -3, 3)
    return np.array([x["station_day"] for x in r]), np.array([float(x["cosine"]) for x in r]), z(1) * z(2)


def grouped(unit, term, size):
    i = np.unique(unit, return_inverse=True)[1]
    return np.bincount(i, term), np.bincount(i, size)


def runs(day):
    """One number for each run of consecutive dates of a recorder."""
    names = sorted(set(day)); when = [np.datetime64(f"{d[-8:-4]}-{d[-4:-2]}-{d[-2:]}") for d in names]; k, out = 0, {}
    for i, d in enumerate(names):
        k += i > 0 and (d.split(".")[0] != names[i - 1].split(".")[0] or (when[i] - when[i - 1]).astype(int) > 1); out[d] = k
    return np.array([out[d] for d in day])


if __name__ == "__main__":
    r = list(csv.DictReader(open("../adeon/heading-days.csv"))); w = np.array([float(x["weight"]) for x in r]); v = np.array([float(x["common_velocity_m2_s2"] or 0) for x in r])
    show("check of this program, the published +0.173, in #2716 (-0.01 to 0.32)", v * w, w)
    for label, path in (("2019-2020", "course/pairs-amar705.csv"), ("2017-2018", "course/pairs-season.csv")):
        day, cos, z = pairs(path); term = cos * z; far = cos < -.5
        show(f"shared course {label}, days", *grouped(day, term, np.abs(term)))
        show(f"shared course {label}, runs of days", *grouped(runs(day), term, np.abs(term)))
        show(f"opposite sides {label}, days", *grouped(day[far], z[far], np.abs(z[far])))
    tables = {n: again.load(n) for n in again.SUMS}
    for far in (False, True):
        for m in ("course", "depth", "pace"):
            sides = [again.Side(tables[n], m, far) for n in ("development", "test")]
            r = again.steps(*sides, *(tables[n][m][s.rows][:, None] for n, s in zip(("development", "test"), sides)))["G2"]
            week = np.asarray(sides[1].t["week"])[sides[1].scored]
            show(f"forecast of {m}{', only whales too far to be the same' if far else ''}, G2, weeks", *grouped(week, (r["square"] - r["error"])[:, 0], r["square"][:, 0]))
