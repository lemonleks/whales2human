"""Where is a whale? From three things that one recorder hears: how high its clicks come in, how high their echoes off the surface come in, and the delay between the two.

  python3 place.py arms OUT [RECORDER ...]    from what listen.py kept: the lengths of the three arms, for the columns x_cm, y_cm and up_cm of recorders.csv
  python3 place.py lean OUT [RECORDER ...]    then: how far each recorder leans, for the columns lean and toward
  python3 place.py trial                      how far off are the places of made-up whales?

Depth and range are two unknowns, so one of the three things is left over to check the place. The lean is the one with which click, echo and delay fit best over all whales
of a recorder. Trains of clicks with their echoes: lander.whales of @abarsegov. That echoes can be checked by their height is his idea too (#2272)."""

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


def minutes(d, cal):
    """The same in the middle for each train and minute: 3 numbers for the direction of the clicks, 3 for the echoes, the delay"""
    out = []
    for t, a, b, delay in echoes(d, cal):
        for m in np.unique(t // 60):
            k = t // 60 == m
            if k.sum() >= LEAST:
                out.append([*np.median(a[k], 0), *np.median(b[k], 0), np.median(delay[k])])
    return out


def misses(up, x, bottom):
    """Degrees by which heights and planes are missed. A click and its echo come in one upright plane"""
    a, b = (v / np.linalg.norm(v, axis=1)[:, None] for v in (x[:, :3], x[:, 3:6]))
    low, high = (np.degrees(np.arcsin(np.clip(v @ up, -1, 1))) for v in (a, b))
    side = np.cross(a, b)
    return np.concatenate([np.clip(fits(low, high, x[:, 6], bottom)[2], -60, 60).ravel(), np.degrees(side @ up)])


def upright(p):
    return np.array([*p, 1]) / np.sqrt(1 + p[0] ** 2 + p[1] ** 2)


def lean(x, recording, bottom, start=None):
    """The vertical that fits best. A recording counts as much as five minutes at most, and the mast has one weak vote. With a start only the planes count, near that start:
    layers of water bend a ray up or down, but not out of its plane"""
    n = collections.Counter(recording)
    w = np.tile([min(1, (5 / n[k]) ** 0.5) for k in recording], 3) * np.repeat([start is None, start is None, True], len(x))
    miss = lambda p: np.r_[misses(upright(p), x, bottom) * w, np.degrees(np.arctan(p)) / 10]
    starts = ((0, 0), (0.2, 0), (-0.2, 0), (0, 0.2), (0, -0.2)) if start is None else (start[:2] / start[2],)
    return upright(min((optimize.least_squares(miss, s, loss="soft_l1", f_scale=2, diff_step=0.01) for s in starts), key=lambda f: f.cost).x)


def apart(a, b):
    return np.degrees(np.arccos(np.clip(a @ b, -1, 1)))


def leaning(job):
    folder, name = job
    cal, rows = listen.ARRAYS[name], []
    for n, p in enumerate(kept(folder, name)):
        with np.load(p) as z:
            d = z["d"]
        if 60 <= len(d) <= listen.MOST:
            rows += [[n, *m] for m in minutes(d[d[:, 8] < far.KHZ], cal)]
    many = len({r[0] for r in rows})
    if many < 8 or len(rows) < 20:
        return f"{name:12s} the mast: only {len(rows)} minutes with echoes in {many} recordings"
    rows = np.array(rows)
    say = lambda v: f"{np.degrees(np.arccos(v[2])):.1f} toward {np.degrees(np.arctan2(v[1], v[0])):.0f}"
    of = lambda k, **more: lean(rows[k, 1:], rows[k, 0], cal["depth"], **more)
    mast, every, odd = np.array([0, 0, 1.0]), np.ones(len(rows), bool), np.unique(rows[:, 0], return_inverse=True)[1] % 2 == 1
    v, a, b = of(every), of(odd), of(~odd)
    plane = of(every, start=v)
    use = apart(v, mast) >= 3 and apart(a, b) <= 4 and apart(v, plane) <= 4
    off = [np.median(abs(misses(u, rows[:, 1:], cal["depth"])[: 2 * len(rows)])) for u in (mast, v)]
    return (
        f"{name:12s} {say(v) if use else 'the mast'}: all {say(v)}, halves {say(a)} and {say(b)}, planes alone {say(plane)}; "
        f"heights missed by {off[0]:.1f} with the mast, {off[1]:.1f} with the lean; {len(rows)} minutes, {many} recordings"
    )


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


if __name__ == "__main__":
    if sys.argv[1:] == ["trial"]:
        for bottom in (868.0, 460.0, 240.0):
            trial(bottom)
        sys.exit()
    step = {"arms": arms, "lean": leaning}.get((sys.argv[1:] or [""])[0])
    if not step or len(sys.argv) < 3:
        sys.exit(__doc__)
    with multiprocessing.Pool(listen.JOBS) as pool:
        for line in pool.imap(step, [(sys.argv[2], r) for r in sys.argv[3:] or listen.ARRAYS]):
            print(line, flush=True)
