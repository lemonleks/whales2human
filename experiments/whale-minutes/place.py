"""Where is a whale? From three things that one recorder hears: how high its clicks come in, how high their echoes off the surface come in, and the delay between the two.

  python3 place.py arms OUT [RECORDER ...]    from what listen.py kept: the lengths of the three arms, for the columns x_cm, y_cm and up_cm of recorders.csv
  python3 place.py lean OUT [RECORDER ...]    then: how far each recorder leans, for the columns lean and toward. One more line for each day from which it leaned another way (moved.csv)
  python3 place.py trial                      how far off are the places of made-up whales?

Depth and range are two unknowns, so one of the three things is left over to check the place. Trains of clicks with their echoes: lander.whales of @abarsegov. That echoes can be
checked by their height is his idea too (#2272), and so is a search for the day on which a recorder tilted (#2968)."""

import collections
import multiprocessing
import pathlib
import sys

import listen
import numpy as np
from listen import far, lander
from scipy import optimize

LEAST = 8  # echoes in a minute
LOWEST = 9.5  # degrees, middle height of clicks and echoes. Below it the whale is more than six times as far away as the recorder is deep, and its range would be a guess
DEEPEST = 1500  # m. Some recorders stand on a slope, and the whales beside them can be deeper than they are
MAST = np.array([0, 0, 1.0])


def fits(low, high, delay, bottom):
    """For heights (degrees) of clicks and echoes and delays (s): depth and range (m) that fit best, and by how much both heights are missed. Every depth has one distance
    that gives the delay, so only the depth is looked for."""
    z = np.arange(2.0, DEEPEST, 2.0)[None]
    low, high, s = (np.asarray(v, float)[:, None] for v in (low, high, np.asarray(delay) * lander.C))
    way = (4 * bottom * z - s**2) / (2 * s)  # straight to the whale, the echo needs s more
    sure = way > abs(bottom - z)
    way = np.where(sure, way, abs(bottom - z) + 1)
    miss = np.stack([np.arcsin((bottom - z) / way), np.arcsin(np.minimum((bottom + z) / (way + s), 1))])
    miss = np.degrees(miss) - np.stack([low, high])
    k = np.where(sure, (miss**2).sum(0), 1e9).argmin(1)
    r = np.arange(len(k))
    edge = (k == 0) | (k == z.shape[1] - 1) | ~sure[r, k]  # at the surface or on the bottom the best place may lie outside
    depth, way = np.where(edge, np.nan, z[0, k]), way[r, k]
    return depth, np.sqrt(np.maximum(way**2 - (bottom - z[0, k]) ** 2, 0)) + 0 * depth, miss[:, r, k]


def echoes(d, cal):
    """For every train of clicks with echoes: times of the clicks, directions of clicks and echoes, delays"""
    heard, u = lander.directions(d, cal, cal.get("snr", 11.8))
    t, height = heard[:, 0].astype(float), u @ cal["up"]
    for w in lander.whales(d, cal, cal["depth"])[0]:
        a = w["t"][w["paired"]]
        b = a + w["lag"][w["paired"]]
        i = np.searchsorted(t, a)
        j = np.clip(np.searchsorted(t, b), 1, len(t) - 1)
        j -= abs(t[j - 1] - b) < abs(t[j] - b)
        k = (abs(t[j] - b) < 0.004) & (height[j] > height[i])
        yield heard[i[k], 0], u[i[k]], u[j[k]], t[j[k]] - t[i[k]]


def minutes(job):
    """When a recording begins, and for each train and minute in it the same in the middle: 3 numbers for the direction of the clicks, 3 for the echoes, the delay"""
    path, cal = job
    d, out = clicks(path), []
    for t, a, b, delay in echoes(d, cal) if len(d) else ():
        for m in np.unique(t // 60):
            k = t // 60 == m
            if k.sum() >= LEAST:
                out.append([*np.median(a[k], 0), *np.median(b[k], 0), np.median(delay[k])])
    return begins(path), out


def directions(job):
    """The direction of every whale that is followed in a recording, by the half minute"""
    path, cal = job
    with np.load(path) as z:
        found = listen.whales(z["d"], cal, len(z["noise"]))
    return np.concatenate([np.zeros((0, 3)), *(g for _, g, _ in found)])


def clicks(path):
    """Those that can be a sperm whale's. None if there are too few or too many"""
    with np.load(path) as z:
        d = z["d"]
    return d[d[:, 8] < far.KHZ] if 60 <= len(d) <= listen.MOST else d[:0]


def apart(a, b):
    return np.degrees(np.arccos(np.clip(a @ b, -1, 1)))


def upright(side, w):
    """The true vertical, and how badly the planes miss it. A click and its echo off the surface come down in one upright plane, so the vertical is what their cross products
    (side, in degrees) lack. Layers of water bend sound up and down, but not out of its plane"""
    v = MAST
    for wide in 30, 15, 8, 4, 2, 2, 2, 2, 2, 2:  # degrees. Wrong echoes lose their say little by little
        k = w / (1 + (side @ v / wide) ** 2)
        v = np.linalg.eigh((side * k[:, None]).T @ side + np.diag([30, 30, 0]))[1][:, 0]  # the mast has one weak vote
        v = v * np.sign(v[2])
    return v, (w * np.minimum(abs(side @ v), 6) ** 2).sum()


def planes(rows, stamps):
    """The cross product for each minute, and its weight. A recording counts as much as five minutes at most"""
    a, b = (v / np.linalg.norm(v, axis=1)[:, None] for v in (rows[:, :3], rows[:, 3:6]))
    n = collections.Counter(stamps)
    return np.degrees(np.cross(a, b)), np.array([min(1, 5 / n[k]) for k in stamps])


def step(side, w, day, order):
    """Two verticals in place of one: the largest gain, and before which of the days"""
    whole, gains = upright(side, w)[1], [(0, 0)]
    for i in range(1, len(order)):
        k = np.isin(day, order[:i])
        if min(w[k].sum(), w[~k].sum()) >= 40:  # as much as 8 recordings with 5 minutes
            gains.append((whole - upright(side[k], w[k])[1] - upright(side[~k], w[~k])[1], i))
    return max(gains)


def moved(rows, stamps):
    """The first day with echoes on which a recorder leaned another way, if there is one. Two verticals must gain more than they do in any of 40 random orders of the days"""
    side, w = planes(rows, stamps)
    day, rng = stamps.astype("U8"), np.random.default_rng(0)
    days = sorted(set(day))
    gain, i = step(side, w, day, days)
    return days[i] if i and gain > max(step(side, w, day, rng.permutation(days))[0] for _ in range(40)) else ""


def settled(pool, paths, cal):
    """The vertical of these recordings, their minutes with echoes, and when the recording of each begins. Which sound passes for an echo depends on the vertical, and with the mast
    alone a lean comes out too small. So the echoes are looked for again with the vertical that came out, until it stays within 0.3 degrees"""
    up = MAST
    for _ in range(9):
        found = pool.map(minutes, [(p, cal | {"up": up}) for p in paths], chunksize=4)
        rows = np.array([r for _, some in found for r in some]).reshape(-1, 7)
        stamps = np.array([stamp for stamp, some in found for _ in some], dtype="U16")
        if len(rows) < 20:
            break
        last, up = up, upright(*planes(rows, stamps))[0]
        if apart(up, last) < 0.3:
            break
    return up, rows, stamps


def times(pool, paths, cal, first=""):
    """The times in which a recorder leaned the same way: the day on which each began, its recordings, and what settled() says of them"""
    found = settled(pool, paths, cal)
    day = moved(*found[1:]) if len(found[1]) >= 20 else ""
    if not day:
        return [(first, paths, *found)]
    early = [p for p in paths if begins(p) < day]
    return times(pool, early, cal, first) + times(pool, paths[len(early) :], cal, day)


def leaning(pool, folder, name):
    """One line for a recorder, and one more for each day from which it leaned another way. A lean of 1 degree or more counts if there are 20 minutes with echoes in 8 recordings or
    more, if two halves, every second recording and the others, each worked out alone, lie nearer to each other than this lean to the mast, and if the horizon does not speak
    against it: whales more than 5 degrees below it may not become more, by more than 1 in 100, than with the mast"""
    cal = listen.ARRAYS[name]
    say = lambda v: f"{np.degrees(np.arccos(v[2])):.1f} toward {round(np.degrees(np.arctan2(v[1], v[0])))}"
    for day, paths, up, rows, stamps in times(pool, kept(folder, name), cal):
        many, use, text = len(set(stamps)), False, say(up)
        if apart(up, MAST) >= 1 and many >= 8:
            a, b = (settled(pool, paths[i::2], cal)[0] for i in (0, 1))
            seen = np.concatenate(pool.map(directions, [(p, cal | {"up": up}) for p in paths], chunksize=4))
            before, now = (100 * np.mean(seen @ v < np.sin(np.radians(-5))) for v in (MAST, up))
            use = apart(a, b) < apart(up, MAST) and now <= before + 1
            text += f", halves {say(a)} and {say(b)}, below the horizon {before:.0f}% with the mast and {now:.0f}% with the lean"
        yield f"{f'{name}+{day}' if day else name:20s} {say(up) if use else 'the mast'}: {text}; {len(rows)} minutes with echoes in {many} recordings"


def fit_arms(tables, shape):
    """Lengths of the arms (m) for which most loud clicks are waves of 1500 m/s. Every part of the sky counts the same, and 50 cm have a vote where the clicks say little"""
    v = np.concatenate(tables) @ shape.T / 0.5  # 1 is a wave along an arm of 50 cm
    size = np.linalg.norm(v, axis=1)
    v = v[abs(size - 1) < 0.25]
    u = v / np.linalg.norm(v, axis=1)[:, None]
    cell = np.c_[np.floor(np.degrees(np.arctan2(u[:, 1], u[:, 0])) / 15), np.floor(u[:, 2] * 8)]
    _, which, many = np.unique(cell, axis=0, return_inverse=True, return_counts=True)
    n = many[which.ravel()]
    w = np.sqrt((n >= 5) / n)
    w *= np.sqrt(len(many) / (w**2).sum())
    miss = lambda a: np.r_[2 * w * np.tanh((np.linalg.norm(v * 0.5 / a, axis=1) - 1) / 0.06), (a - 0.5) / 0.015]
    return optimize.least_squares(miss, np.full(3, 0.5), x_scale=0.01).x


def arms(job):
    folder, name = job
    shape, tables = listen.shape(name), []
    for n, p in enumerate(kept(folder, name)):
        with np.load(p) as z:
            d = z["d"]
        d = d[(d[:, 6] < 0.2) & (d[:, 7] > 0.6) & (d[:, 1] > 16) & (d[:, 8] < 4.8)][:, 2:5].astype(float)
        if len(d) >= 15:
            tables.append(d[np.random.default_rng(n).permutation(len(d))[:150]])
    if len(tables) < 8:
        return f"{name:12s} 50.0 50.0 50.0: only {len(tables)} recordings with loud clicks"
    size = lambda d, a: np.median(abs(np.linalg.norm(d @ shape.T / a, axis=1) - 1))
    miss = lambda some, a: 100 * np.median([size(d, a) for d in some])
    a, odd, even = (fit_arms(x, shape) for x in (tables, tables[1::2], tables[::2]))
    say = lambda a: " ".join(f"{100 * x:.1f}" for x in a)
    before = (miss(tables[::2], 0.5) + miss(tables[1::2], 0.5)) / 2
    now = (miss(tables[::2], odd) + miss(tables[1::2], even)) / 2
    return f"{name:12s} {say(a)}: halves {say(odd)} and {say(even)}; loud clicks of the other half miss the speed of sound by {before:.1f}% with 50 cm, {now:.1f}% now; {len(tables)} recordings"


def trial(bottom):
    """Straight rays, heights wrong by 1.5 degrees together (bent rays, lean) and by 0.7 each, delays by 0.3 ms"""
    g = np.random.default_rng(0)
    print(f"recorder at {bottom:.0f} m")
    for near, far_away in ((0.5, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 8), (8, 12)):
        away, z = bottom * g.uniform(near, far_away, 1000), bottom * g.uniform(0.15, 0.95, 1000)
        way, echo = np.hypot(away, bottom - z), np.hypot(away, bottom + z)
        low, high = (np.degrees(np.arcsin(v)) + g.normal(0, 0.7, 1000) for v in ((bottom - z) / way, (bottom + z) / echo))
        both = g.normal(0, 1.5, 1000)
        depth, distance, _ = fits(low + both, high + both, (echo - way) / lander.C + g.normal(0, 3e-4, 1000), bottom)
        a, b = 100 * abs(distance / away - 1), abs(depth - z)
        middle, worst = np.nanmedian([a, b], 1), np.nanpercentile([a, b], 90, axis=1)
        print(
            f"  {near} to {far_away} times its depth away: range within {middle[0]:.0f}% (nine in ten {worst[0]:.0f}%), depth within {middle[1]:.0f} m ({worst[1]:.0f} m)"
        )


def kept(folder, name):
    return sorted((pathlib.Path(folder) / name).glob("*Z.npz"))


def begins(path):
    return path.stem.split(".")[1]


if __name__ == "__main__":
    what, *rest = sys.argv[1:] or [""]
    if what == "trial" and not rest:
        for bottom in (868.0, 460.0, 240.0):
            trial(bottom)
    elif what in ("arms", "lean") and rest:
        folder, names = rest[0], rest[1:] or listen.ARRAYS
        with multiprocessing.Pool(listen.JOBS) as pool:
            for line in pool.imap(arms, [(folder, r) for r in names]) if what == "arms" else (line for r in names for line in leaning(pool, folder, r)):
                print(line, flush=True)
    else:
        sys.exit(__doc__)
