"""Tried to break the shared pace of the second try inside the Gulf. After the score, no vote.    python3 again_pace_after.py"""
import sys

import numpy as np

import aeon as A
import pace as P

REPS = 4000


def read(paths):
    d = P.read(paths)
    d["season"] = np.array([a.split(".")[0] + b[:-8] for a, b in zip(d["recording"], d["station_day"])])
    return d


def score(name, d, y, p, how="day up to five", k=None):
    p = p if k is None else p[k]
    if len(p) < 5:
        return print(f"  {name:58s} {len(p)} pairs")
    a, b, day = y[p[:, 0]], y[p[:, 1]], d["station_day"][p[:, 0]]
    week = A.weeks(day)
    g = np.unique(week if how == "week" else day, return_inverse=True)[1]
    n = np.bincount(g)
    w = {"day up to five": np.minimum(n, A.FULL) / n, "pair": np.ones(len(n)), "day": 1 / n, "week": 1 / n}[how][g]
    u, i = np.unique(week, return_inverse=True)
    N, M = np.bincount(i, w * a * b), np.bincount(i, w * (a * a + b * b) / 2)
    r = np.random.default_rng(0).integers(len(u), size=(REPS, len(u)))
    q = np.percentile(N[r].sum(1) / M[r].sum(1), [2.5, 97.5])
    print(f"  {name:58s} {N.sum() / M.sum():+.2f} ({q[0]:+.2f} to {q[1]:+.2f}), {len(p)} pairs, {len(set(day))} days, {len(u)} weeks")
    return N, M


def ready(paths):
    d = read(paths)
    p = P.pairs(d)
    count = np.log([(d["recording"] == r).sum() for r in d["recording"]])
    return d, p, A.without(d, p, count), count


if __name__ == "__main__":
    d, p, y, count = ready(["again-pace.csv"])
    N, M = score("as planned", d, y, p)
    drop = [(N.sum() - a) / (M.sum() - b) for a, b in zip(N, M)]
    print(f"  without any one week: {min(drop):+.2f} to {max(drop):+.2f}. Share of the heaviest week {M.max() / M.sum():.0%}")
    for how in ("pair", "day", "week"):
        score(f"every {how} alike", d, y, p, how)
    gap = abs(P.turn(d["bearing"][p[:, 0]] - d["bearing"][p[:, 1]]))
    for lo in (20, 30, 60):
        score(f"{lo} degrees apart or more", d, y, p, k=gap >= lo)
    alone = np.array([(d["recording"] == d["recording"][i]).sum() == 2 for i in p[:, 0]])
    score("exactly two whales in the recording", d, y, p, k=alone)
    score("three or more", d, y, p, k=~alone)
    for lab, c in (("loudness and noise taken out too", (count, d["snr"], d["noise"])), ("bearing taken out too", (count, np.sin(np.radians(d["bearing"])), np.cos(np.radians(d["bearing"]))))):
        score(lab, d, A.without(d, p, *c), p)
    # the usual pace of the days around: is it only that some weeks are slow?
    z = np.log(d["pace"])
    h, s = d["hour"], d["season"]
    for lab, lo, hi in (("pace less that of whales 1 to 7 days away", 24, 168), ("pace less that of whales 2 to 24 hours away", 2, 24)):
        r = np.full(len(z), np.nan)
        for i in range(len(z)):
            k = (s == s[i]) & (abs(h - h[i]) > lo) & (abs(h - h[i]) < hi)
            if k.sum() >= 5:
                r[i] = z[i] - z[k].mean()
        k = np.isfinite(r[p]).all(1)
        m = np.nanmean(r[np.unique(p[k])])
        score(lab, d, np.clip(r - m, -P.CUT, P.CUT), p, k=k)
    print("EVERYTHING INSIDE THE GULF TOGETHER, each recorder with its own middle. No confirmation")
    d, p, y, _ = ready(["inner-pace.csv", "course-pace.csv", "again-pace.csv"])
    N, M = score("eleven recorders", d, y, p)
    drop = [(N.sum() - a) / (M.sum() - b) for a, b in zip(N, M)]
    print(f"  without any one week: {min(drop):+.2f} to {max(drop):+.2f}")
