"""How far away is each whale? The arrivals that steps.py finds, minute by minute, against the paths that rays.py finds for 164 distances and every 10 m of depth, in several waters
(water.py). python3 distance.py arrivals.csv.gz OUT.csv [PROCESSES]"""

import csv
import functools
import multiprocessing
import sys

import numpy as np
import rays
import steps
import water
from numba import njit

FAR = np.geomspace(300, 40000, 164)  # m, steps of 3%
MOST = 20  # paths
FIRST = 3  # the followed click can have come by any of the first three
SLACK, SHARE = 1.0, 0.012  # ms, share of the delay: how far an arrival may be off
TILT, LOW = 1.5, 12.0  # degrees. Below LOW the layers of water and the floor beside the recorder make a path seem lower than it is
STRAY, ABSENT = 0.15, 3.0  # share of arrivals that no path explains, and what a path costs that is not heard
SEEN = (-54.0, 440.0)  # ms, the part of the cut sound in which steps.py can find an arrival
HIDDEN = 25  # ms after a loud arrival in which a weaker one may go unnoticed
FLOOR = np.array(
    [[0, 6, 9, 12, 20, 28, 45, 90], [0, 1, 2.5, 4.4, 5.1, 7.4, 10, 10]]
)  # dB that each touch of the floor takes at these degrees, from 94 whales nearer than 9 km
UNEVEN = 3.5  # dB, by how much a path is louder or softer than that
FIRST_IS = 7.0  # dB, by so much the first arrival is louder than the others would be without the floor
FAINT = 3.0  # dB over the noise from which an arrival is not missed
SPEED = 2.0  # m/s, the fastest a whale comes nearer or goes away
AGREE = 0.08  # of the phases, for a new sound to count as one from the bearing of the whale
DROP = 4.0  # how much worse a distance may fit to be still given as possible


@functools.cache
def grid(speeds, floor, below=0):
    deep = np.arange(10, floor - 2, 10.0)
    return deep, paths(water.of(speeds, floor), FAR, deep, below)


def paths(w, far, deep, below=0):
    """For each distance and depth: how late (ms after the first) and how steeply (degrees) each path comes in, and how much of it the floor has taken (dB). Each touch of the floor costs
    the time down to a layer that lies below it, and back"""
    out = np.full((len(far), len(deep), MOST, 3), np.nan)
    for j, z in enumerate(deep):
        for i, p in enumerate(rays.many(w, z, far, most=10, steepest=60)):
            if len(p):
                p = p[:MOST]
                late = 1000 * p[:, 0] + p[:, 2] * 2000 * below * np.sin(np.radians(p[:, 1])) / 1490
                out[i, j, : len(p)] = np.column_stack([late - late[0], p[:, 1], p[:, 2] * np.interp(p[:, 1], *FLOOR)])
    return out


@njit(cache=True)
def likely(late, steep, t, h, slack, share):
    """Density (per ms and degree) of an arrival (late, steep) around a path (t, h)"""
    wide = slack + share * abs(t)
    x = (late - t) / wide
    if abs(x) > 5:
        return 0.0
    less = min(max(LOW - h, 0.0), 6.0)  # a low path can seem up to so much lower than it is
    y = max(steep - h, h - less - steep, 0.0) / TILT
    return np.exp(-x * x / 2) / (2.5066 * wide) * np.exp(-y * y / 2) / (less + 2.5066 * TILT)


@njit(cache=True)
def cost(seen, vote, zero, table, slack=SLACK, share=SHARE):
    """seen: ms after the click, steepness and loudness (dB over the noise) of each arrival, the click itself first. zero: at which ms of the cut sound the click stands. -2 log likelihood of
    the best way to explain them, for each distance and depth"""
    n, m, most = table.shape[:3]
    out = np.full((n, m), 1e6)
    last = 0.0
    for q in range(1, len(seen)):
        if vote[q] > 0.5:
            last = max(last, seen[q, 0])
    heard, level = np.zeros(most), np.zeros(len(seen))
    for i in range(n):
        for j in range(m):
            for ref in range(FIRST):
                start = table[i, j, ref, 0]
                if np.isnan(start):
                    continue
                heard[:] = 0
                many, before = (
                    0,
                    -1e9,
                )  # how many paths can be told apart? An arrival can have come by any of them, so the more there are the less each explains
                for k in range(most):
                    t = table[i, j, k, 0] - start
                    if np.isnan(t) or t > last + 10:
                        break
                    if k != ref and t - before > 5 and abs(t) > 5:
                        many += 1
                        before = t
                total, known = 0.0, 1
                level[0] = seen[0, 2] + table[i, j, ref, 2]
                for q in range(1, len(seen)):
                    best, which = 0.0, -1
                    for k in range(most):
                        if np.isnan(table[i, j, k, 0]):
                            break
                        if k != ref:
                            e = likely(seen[q, 0], seen[q, 1], table[i, j, k, 0] - start, table[i, j, k, 1], slack, share)
                            if e > best:
                                best, which = e, k
                    total -= 2 * vote[q] * np.log(STRAY / (480.0 * 70.0) + (1 - STRAY) * best / max(many, 1))
                    if which >= 0 and best > 1e-4:
                        heard[which] = 1
                        if not np.isnan(seen[q, 2]):
                            level[known] = seen[q, 2] + table[i, j, which, 2]  # how loud the whale would be without the floor
                            known += 1
                loud = np.median(level[1:known]) if known > 1 else level[0] - FIRST_IS
                for q in range(1, known):
                    total += min(((level[q] - loud) / UNEVEN) ** 2, 9.0)
                total += min(((level[0] - loud - FIRST_IS) / FIRST_IS) ** 2, 9.0)
                for k in range(most):  # paths that should have been heard before the last arrival that was
                    if np.isnan(table[i, j, k, 0]):
                        break
                    t = table[i, j, k, 0] - start
                    if k == ref or heard[k] or not SEEN[0] < t + zero < SEEN[1] or 0 <= t < HIDDEN or loud - table[i, j, k, 2] < FAINT + UNEVEN:
                        continue
                    covered = False
                    for q in range(1, len(seen)):
                        if -3 <= t - seen[q, 0] < HIDDEN:
                            covered = True
                            break
                    if not covered:
                        total += ABSENT
                out[i, j] = min(out[i, j], total)
    return out


REACH = np.maximum(1, np.ceil(60 * SPEED / (FAR * (FAR[1] / FAR[0] - 1)))).astype(int)  # steps of FAR that a whale can go in a minute


@functools.cache
def price(minutes):
    """What it costs to come from each of the neighbouring distances in so many minutes: nothing up to SPEED, then more and more"""
    w = int(REACH.max() * minutes)
    move = np.arange(-w, w + 1)
    i = np.arange(len(FAR))[:, None]
    off = i + move
    there = FAR[off.clip(0, len(FAR) - 1)]
    fast = abs(there - FAR[:, None]) / (60 * SPEED * minutes)
    return off.clip(0, len(FAR) - 1), np.where((off < 0) | (off >= len(FAR)) | (fast > 6), 1e6, 2 * np.maximum(fast**2 - 1, 0))


def carry(total, minutes):
    """The least cost so far for each distance, some minutes later"""
    where, cost_ = price(int(minutes))
    return (total[where] + cost_).min(1)


def together(minutes, by):
    """by: for each minute and water the cost at each distance. For each of them the cost of the best way through all minutes that passes there"""
    n, waters, _ = by.shape
    ahead, behind = by.copy(), by.copy()
    for w in range(waters):
        for i in range(1, n):
            ahead[i, w] += carry(ahead[i - 1, w], minutes[i] - minutes[i - 1])
            j = n - 1 - i
            behind[j, w] += carry(behind[j + 1, w], minutes[j + 1] - minutes[j])
    return ahead + behind - by


def clean(rows):
    """The arrivals, their votes, and at which ms the click stands. The arrival with the strongest rise is taken for the click itself, and comes first. What comes with a rise of 3 dB or more
    has a whole vote. Later pulses of the click itself, which come from where it came, and rises in which the phases do not agree are left out"""
    t, h, rise, loud = rows[:, 0], rows[:, 1], rows[:, 2], rows[:, 3]
    me = np.flatnonzero((abs(t) <= 45) & (rows[:, 4] > AGREE) & np.isfinite(rise))
    if not len(me):
        return None
    me = me[rise[me].argmax()]
    late = t - t[me]
    level = 10 * np.log10(np.maximum(10 ** (loud / 10) - 10 ** ((loud - rise) / 10), 0.01))
    keep = (np.arange(len(t)) != me) & (h > -8) & ((rows[:, 4] > AGREE) | np.isnan(rise)) & ~((abs(late) < 16) & (abs(h - h[me]) < 2.5))
    keep = np.r_[me, np.flatnonzero(keep)]
    return np.column_stack([late, h, level])[keep].astype(float), np.where(np.isnan(rise), 0.6, np.clip(rise / 3, 0.3, 1.0))[keep], float(t[me])


def measure(rows, waters, floor, below=0):
    """rows: for each minute its number and its arrivals. Distance of the whale in the middle minute with what else is possible, first and last distance, depth, cost, arrivals used"""
    some = [(m, *c) for m, r in rows if (c := clean(r)) is not None]
    many = [len(v) - 1 for _, _, v, _ in some]
    if not some or max(many) < 1:
        return None
    grids = [grid(v, floor, below) for v in waters]
    fits = [[cost(seen, vote, zero, table) for _, table in grids] for _, seen, vote, zero in some]
    by = np.array([[c.min(1) for c in row] for row in fits])
    deep = np.array([[depths[c.argmin(1)] for (depths, _), c in zip(grids, row)] for row in fits])
    every = together([m for m, *_ in some], by)
    middle = len(some) // 2
    every_water = every[middle] / np.sqrt(len(some))  # minutes share the errors of the water, so they do not count as if each were a new measurement
    # the distance comes from the water of the month alone, the limits from all waters: free to choose, a whale with few arrivals would pick the water that suits chance
    here = every_water[0]
    best, w = int(here.argmin()), 0
    way = every[:, w].argmin(1)
    near = FAR[every_water.min(0) < here.min() + DROP]
    return {
        "minutes": len(some), "arrivals": max(many), "distance": round(FAR[best]), "low": round(near.min()), "high": round(near.max()), "first": round(FAR[way[0]]), "last": round(FAR[way[-1]]),
        "depth": round(float(np.median([deep[i, w, way[i]] for i in range(len(some))]))), "cost": round(float(every[middle, 0].min() / len(some)), 1), "water": int(every[middle].min(1).argmin()),
    } | moving(some, waters[w], floor, below, FAR[way], [deep[i, w, way[i]] for i in range(len(some))])  # fmt: skip


def moving(some, speeds, floor, below, way, deep):
    """How fast the whale comes nearer (-) or goes away, m/s, with its error: a straight way that fits all minutes best, on a finer grid around the way that was found"""
    if len(some) < 3 or some[-1][0] - some[0][0] < 2:
        return {}
    w, at = water.of(speeds, floor), np.array([m for m, *_ in some], float)
    at -= at.mean()
    middle = float(np.exp(np.log(way).mean()))
    fine = middle * np.exp(np.arange(-0.16, 0.1601, 0.005))
    by = []
    for (_, seen, vote, zero), z in zip(some, deep):
        depths = np.unique(np.clip(z + np.arange(-25, 26, 5), 5, floor - 3))
        by.append(cost(seen, vote, zero, paths(w, fine, depths, below), 0.8, 0.004).min(1))
    by = np.array(by)
    speeds_, far = np.arange(-2.5, 2.51, 0.05), middle * np.exp(np.arange(-0.08, 0.0801, 0.005))
    total = np.array([[sum(np.interp(r + 60 * v * t, fine, b) for t, b in zip(at, by)) for v in speeds_] for r in far]).min(0)
    share = np.exp(-(total - total.min()) / 2)
    share /= share.sum()
    v = float(speeds_ @ share)
    return {"away": round(v, 2), "away_error": round(float(np.sqrt(((speeds_ - v) ** 2) @ share)), 2)}


def one(job):
    (recorder, stamp), whales = job
    out = []
    for i, rows in sorted(whales.items()):
        got = measure([r[:2] for r in rows], water.several(stamp[:6], recorder), water.FLOOR[recorder], water.BELOW.get(recorder, 0))
        out.append({"recorder": recorder, "recording": stamp, "whale": i, "clicks": sum(r[2] for r in rows)} | (got or {}))
    return out


HEAD = [
    "recorder",
    "recording",
    "whale",
    "clicks",
    "minutes",
    "arrivals",
    "distance",
    "low",
    "high",
    "first",
    "last",
    "depth",
    "cost",
    "water",
    "away",
    "away_error",
]

if __name__ == "__main__":
    jobs = sorted(steps.load(sys.argv[1]).items())
    with multiprocessing.Pool(int((sys.argv[3:] or [1])[0])) as pool, open(sys.argv[2], "w", newline="") as f:
        table = csv.DictWriter(f, HEAD, lineterminator="\n", restval="")
        table.writeheader()
        for rows in pool.imap(one, jobs, chunksize=16):
            table.writerows(rows)
    print(len(jobs), "recordings")
