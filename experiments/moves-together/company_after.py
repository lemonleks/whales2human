"""Checks made after the test of company-plan.md was scored, 95% intervals.    python3 company_after.py"""
import numpy as np

from company import CLEAR, HOURS, LINE, sums
from review import M, pairs, read

REPS = 10001


def table(D):
    """all pairs of one station at most 1.5 hours apart, with what the checks need"""
    ok, gap = pairs(D, False)
    far, _ = pairs(D, True)
    n = len(gap)
    i, j = np.nonzero(ok & np.tri(n, k=-1, dtype=bool) & (abs(gap) <= HOURS))
    a = np.radians(D["bear"])
    at = np.stack([D["far"] * np.cos(a), D["far"] * np.sin(a)], 1) / 1000
    c = D["y"][0]
    return dict(i=i, j=j, gap=abs(gap[i, j]), one=D["file"][i] == D["file"][j], far=far[i, j], angle=np.cos(np.radians(D["bear"][i] - D["bear"][j])), km=np.hypot(*(at[i] - at[j]).T),
                product=c[i] * c[j] * np.cos(a[i] - a[j]), low=np.fmin(abs(c[i]), abs(c[j])))


def show(name, D, T, q, keep, clear=CLEAR, quiet=False):
    y = D["y"][q]
    day = np.unique(D["day"], return_inverse=True)[1]
    total = day.max() + 1
    k = keep & (abs(T["angle"]) > LINE) & (T["low"] > clear) & np.isfinite(y[T["i"]] * y[T["j"]])
    v, n = [], []
    r = np.random.default_rng(0).integers(total, size=(REPS, total))
    r[0] = np.arange(total)
    for m in (T["product"] > 0, T["product"] < 0):
        p = sums(y, T["i"][k & m], T["j"][k & m], day[T["i"][k & m]], np.ones((k & m).sum(), bool), total)
        with np.errstate(all="ignore"):
            v.append(p[0][r].sum(1) / p[1][r].sum(1))
        n.append(f"{p[2].sum()}/{(p[2] > 0).sum()}")
    v.append(v[0] - v[1])
    if not quiet:
        print(f"  {name:52s}" + "  ".join("%s %+.2f (%+.2f to %+.2f)" % (w, x[0], *np.nanpercentile(x[1:], [2.5, 97.5])) for w, x in zip(("same way", "opposite", "difference"), v)) + f"  {n[0]} and {n[1]}")
    return [x[0] for x in v]


def joined(A, B):
    """two seasons in one table, for checks only"""
    x = {k: np.concatenate([A[k], B[k]], -1) for k in ("y", "hour", "bear", "far", "n", "site", "day", "file", "whale")}
    return dict(x, no=A["no"] + B["no"])


def led(D, i):
    """whales with a companion of the same recording that clearly swims the same way as they do"""
    ok, _ = pairs(D, False)
    c = np.nan_to_num(D["y"][0])
    angle = np.cos(np.radians(D["bear"][:, None] - D["bear"]))
    k = ok & (D["file"][:, None] == D["file"]) & (abs(angle) > LINE) & (np.fmin(abs(c[:, None]), abs(c)) > CLEAR) & (c[:, None] * c * angle > 0)
    return k.any(1)[i]


def less_place(D):
    """the same table with the usual depth of the place taken out: whales three days away or more, same bearing within 20 degrees and range within 15%"""
    _, gap = pairs(D, False)
    y = D["y"].copy()
    near = (D["site"][:, None] == D["site"]) & (abs(gap) >= 72) & (abs((D["bear"][:, None] - D["bear"] + 180) % 360 - 180) <= 20) & (abs(np.log(D["far"][:, None] / D["far"])) <= np.log(1.15)) & np.isfinite(y[1])
    n = near.sum(1)
    usual = np.where(n >= 5, near @ np.nan_to_num(y[1]) / np.maximum(n, 1), np.nan)
    y[1] = y[1] - usual
    k = np.isfinite(y[1])
    y[1] /= y[1][k].std()
    print(f"  usual depth of the place known for {k.sum()} of {np.isfinite(D['y'][1]).sum()} whales, it carries {np.nanvar(usual[k]) / np.nanvar(D['y'][1][k]):.0%} of the spread")
    return dict(D, y=y)


if __name__ == "__main__":
    np.seterr(all="ignore")
    D = read("test-whales.csv")
    T = table(D)
    every = np.ones(len(T["i"]), bool)
    for q in (1, 3):
        print(M[q].upper())
        show("as planned", D, T, q, every)
        show("too far apart to be one whale at 2 m/s", D, T, q, T["far"])
        show("the same recording, so two whales for certain", D, T, q, T["one"])
        show("another recording", D, T, q, ~T["one"])
        show("both on one side of the recorder", D, T, q, T["angle"] > 0)
        show("on two sides of the recorder", D, T, q, T["angle"] < 0)
        show("closer than 2 km", D, T, q, T["km"] < 2)
        show("2 km apart or more", D, T, q, T["km"] >= 2)
        for c in (0, .25, .75, 1):
            show(f"both faster across than {c} of the usual spread", D, T, q, every, c)
        first = np.array([int(d[3:11]) < 20190101 for d in D["day"]])[T["i"]]
        show("2017-2018", D, T, q, first)
        show("2019-2020", D, T, q, ~first)
        show("both with a companion that swims their way", D, T, q, led(D, T["i"]) & led(D, T["j"]) & ~T["one"])
        days = np.unique(D["day"][T["i"]])
        x = np.array([show("", D, T, q, D["day"][T["i"]] != d, quiet=True) for d in days])
        print("  without any one station-day: " + ", ".join(f"{w} {a:+.2f} to {b:+.2f}" for w, a, b in zip(("same way", "opposite", "difference"), x.min(0), x.max(0))))
    D = joined(D, read("development-whales.csv"))
    T = table(D)
    every = np.ones(len(T["i"]), bool)
    for q in (1, 3):
        print(M[q].upper(), "all three seasons, 2018-2019 included")
        show("all pairs", D, T, q, every)
        if q == 1:
            show("less the usual depth at the same bearing and range", less_place(D), T, q, every)
        show("the same recording, so two whales for certain", D, T, q, T["one"])
        show("the same recording, any speed across", D, T, q, T["one"], 0)
        show("too far apart to be one whale at 2 m/s", D, T, q, T["far"])
        show("both of the last two rows, any speed across", D, T, q, T["one"] | T["far"], 0)
        show("both with a companion that swims their way", D, T, q, led(D, T["i"]) & led(D, T["j"]) & ~T["one"])
        for lo, hi in ((0, .1), (.1, .5), (.5, 1), (1, 1.5)):
            show(f"{lo} to {hi} hours apart", D, T, q, (T["gap"] >= lo) & (T["gap"] <= hi if hi == 1.5 else T["gap"] < hi))
