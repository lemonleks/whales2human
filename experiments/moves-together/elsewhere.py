"""Do whales that swim the same way click more alike at other stations too?    python3 elsewhere.py whales-elsewhere.csv SET [--count | --plant]

Stations without distances. A whale's way across the line of sight is the sign of its change of bearing. Two whales of one recorder, at most 1.5 hours
apart, 12 degrees apart or more, within 60 degrees of one line through the recorder, both turning faster than half the usual rate of that recorder and
faster than twice the error of the rate. Click pace: logarithm, mean 0 and spread 1 for each recorder, at most 3 spreads. Likeness: 0 none, 1 the same.
Station-days are drawn with replacement, a day with n pairs has the weight root n.  --plant: the paces are shuffled among all whales, then each gets a part that is common to all
whales of its station-day and way across, so large that same way less opposite ways is about as at Blake Escarpment, +0.17."""
import csv
import sys

import numpy as np

HOURS, APART, LINE = 1.5, 12, .5


def read(path, part):
    r = [q for q in csv.DictReader(open(path)) if q["set"] in part.split("+")]
    x = {k: np.array([float(q[k]) for q in r]) for k in ("hour", "bearing", "rate", "error", "log_pace", "start", "end")}
    x |= {k: np.array([q[k] for q in r]) for k in ("recording", "station_day", "set")}
    x["unit"] = np.array([s[:3] + a.split(".")[0] for s, a in zip(x["station_day"], x["recording"])])
    y, x["clear"] = x["log_pace"].copy(), abs(x["rate"]) > 2 * x["error"]
    for u in np.unique(x["unit"]):
        k = x["unit"] == u
        y[k] = np.clip((y[k] - y[k].mean()) / y[k].std(), -3, 3)
        x["clear"][k] &= abs(x["rate"][k]) > .5 * np.median(abs(x["rate"][k]))
    return x | {"y": y}


def kinds(D):
    """rows of the two whales of every pair, hours apart, same recording, same way, both clearly moving"""
    turn = (D["bearing"][:, None] - D["bearing"] + 180) % 360 - 180
    line = np.cos(np.radians(turn))
    i, j = np.nonzero((D["unit"][:, None] == D["unit"]) & np.tri(len(turn), k=-1, dtype=bool) & (abs(turn) >= APART) & (abs(line) > LINE))
    return dict(i=i, j=j, gap=abs(D["hour"][i] - D["hour"][j]), one=D["recording"][i] == D["recording"][j], both=np.minimum(D["end"][i], D["end"][j]) - np.maximum(D["start"][i], D["start"][j]), along=D["rate"][i] * D["rate"][j] * line[i, j] > 0, clear=D["clear"][i] & D["clear"][j])


def likeness(D, T, keep, y=None, reps=10001):
    y = D["y"] if y is None else y
    day = np.unique(D["station_day"], return_inverse=True)[1]
    total = day.max() + 1
    r = np.random.default_rng(0).integers(total, size=(reps, total))
    r[0] = np.arange(total)
    v, count = [], []
    for way in (T["along"], ~T["along"]):
        i, j = T["i"][keep & way], T["j"][keep & way]
        n = np.bincount(day[i], minlength=total)
        w = 1 / np.sqrt(np.maximum(n, 1))
        with np.errstate(all="ignore"):
            v.append((w * np.bincount(day[i], y[i] * y[j], total))[r].sum(1) / (w * n)[r].sum(1))
        count.append(f"{n.sum()}/{(n > 0).sum()}")
    return [*v, v[0] - v[1]], count


def show(name, D, T, keep, count_only=False):
    v, n = likeness(D, T, keep, reps=2 if count_only else 10001)
    if count_only:
        print(f"{name:34s} pairs/station-days: same way {n[0]}, opposite ways {n[1]}")
    else:
        print(f"{name:34s}" + "  ".join("%s %+.2f (%+.2f to %+.2f)" % (w, x[0], *np.nanpercentile(x[1:], [2.5, 97.5])) for w, x in zip(("same way", "opposite ways", "same less opposite"), v)) + f"  {n[0]} and {n[1]}")


if __name__ == "__main__":
    D = read(*sys.argv[1:3])
    T = kinds(D)
    main = T["clear"] & (T["gap"] <= HOURS)
    if "--plant" in sys.argv:
        found = []
        for seed in range(100):
            rng = np.random.default_rng(seed)
            group = np.unique([f"{d}{(r * np.cos(np.radians(b)) > 0):d}" for d, r, b in zip(D["station_day"], D["rate"], D["bearing"])], return_inverse=True)[1]
            y = rng.permutation(D["y"])                                       # nothing of the real paces may show through
            v, _ = likeness(D, T, main, np.sqrt(.83) * y + np.sqrt(.17) * rng.normal(size=group.max() + 1)[group], 1001)
            found.append((v[2][0], np.nanpercentile(v[2][1:], 2.5) > 0))
        print(f"planted, 100 runs: same less opposite {np.mean(found, 0)[0]:+.2f} on average, 95% interval above 0 in {np.mean(found, 0)[1]:.0%}")
    else:
        c = "--count" in sys.argv
        for u in (None, *np.unique(D["set"])):
            show("all, up to 1.5 hours apart" if u is None else u, D, T, main & ((D["set"][T["i"]] == u) if u else True), c)
        show("one recording", D, T, T["clear"] & T["one"], c)
        show("two whales heard at once, 2 min", D, T, T["clear"] & T["one"] & (T["both"] >= 120), c)
        show("three days apart or more", D, T, T["clear"] & (T["gap"] >= 72), c)
