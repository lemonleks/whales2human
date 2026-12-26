"""Does distance.py find made-up whales? python3 made_up.py NUMBER OUT.csv [PROCESSES] [SEED]

Each whale is at a known distance, 0.6 to 25 km, comes nearer or goes away, and dives. Its clicks go through the water of one single day of the buoy, changed by up to 2 m/s at each
depth, while distance.py knows only the months. Directions, loudness and times of the arrivals are off as they are in the recordings, and some arrivals come from elsewhere."""

import csv
import multiprocessing
import sys

import distance
import numpy as np
import rays
import water


def days():
    d = water.speeds()
    t = d.assign(day=d.time.dt.strftime("%Y%m%d")).pivot_table(index="day", columns="depth", values="c")
    return t.interpolate(limit=20, limit_direction="both").dropna()


DAYS = days()


def click(rng, w, far, z, loud, loss, floor):
    """The arrivals of the clicks of a minute, in the form that steps.py gives"""
    every = []
    for t, h, _, touched, _ in rays.paths(w, z, far, most=10, steepest=60):
        along = h == 0  # the path along the floor
        level = loud - touched * loss * np.interp(h, *distance.FLOOR) + rng.normal(0, 3.5) + (rng.uniform(0, 14) if along else 0)
        seen = h - min(max(12 - h, 0), 6) * rng.uniform() + rng.normal(0, 1.2)
        every.append((1000 * t, seen, level))
    every.sort()
    start = every[0][0]
    heard, last = [], []
    for t, h, level in every:
        t -= start
        before = sum(10 ** ((v - 0.25 * (t - s)) / 10) for s, v in last) + 1  # the sound that is there already, fading by 0.25 dB a ms, and the noise
        rise = 10 * np.log10((before + 10 ** (level / 10)) / before)
        if heard and t - heard[-1][0] < 7:
            if level > heard[-1][5]:
                heard[-1][1] = h
        elif rise > 1.2 and t < 440:
            heard.append([t, h, rise, 10 * np.log10(before + 10 ** (level / 10)), 0.3, level])
        last.append((t, level))
    if not heard:
        return None
    for _ in range(rng.poisson(0.2)):
        heard.append([rng.uniform(20, 440), rng.uniform(-5, 30), 1.5, 3.0, 0.1, 0])
    first = heard[0][0]
    out = np.array([[round(x[0] - first + (rng.normal(0, 0.7) if i else 0)) - 2, *x[1:5]] for i, x in enumerate(heard)])
    return out[out[:, 0].argsort()]


def one(seed):
    rng = np.random.default_rng([7, seed])
    floor, day = 236, DAYS.index[rng.integers(len(DAYS))]
    c = DAYS.loc[day].to_numpy() + rng.uniform(-2, 2, 5)
    w = rays.prepare([0, *water.DEPTHS], [c[0], *c], floor)
    far, toward, minutes = np.exp(rng.uniform(np.log(600), np.log(25000))), rng.uniform(-1.5, 1.5), rng.integers(3, 8)
    z, loud, loss = rng.uniform(20, 230), 20 - 12 * np.log10(far / 1000) + rng.normal(0, 5), rng.uniform(0.7, 1.4)
    rows, where = [], []
    for m in range(minutes):
        r = far + 60 * toward * m
        z = float(np.clip(z + rng.normal(0, 25), 10, 230))
        got = click(rng, w, max(r, 400), z, loud + rng.normal(0, 2), loss, floor)
        where.append(max(r, 400))
        if got is not None:
            rows.append((m, got))
    got = distance.measure(rows, water.several(day[:6]), floor) if rows else None
    return {"seed": seed, "day": day, "true": round(where[len(where) // 2]), "toward": round(toward, 2), "loud": round(loud, 1), "arrivals": 0} | (got or {})


if __name__ == "__main__":
    n, first = int(sys.argv[1]), int((sys.argv[4:] or [0])[0])
    with multiprocessing.Pool(int((sys.argv[3:] or [1])[0])) as pool, open(sys.argv[2], "w", newline="") as f:
        out = csv.DictWriter(
            f,
            [
                "seed",
                "day",
                "true",
                "toward",
                "loud",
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
            ],
            lineterminator="\n",
            restval="",
        )
        out.writeheader()
        for r in pool.imap(one, range(first, first + n)):
            out.writerow(r)
