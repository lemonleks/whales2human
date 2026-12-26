"""Is a ship as far away as the echoes of its noise say? python3 ships_echo.py PASSES IMAGES OUT.csv [PICTURE.png] [--floor]

PASSES: ships.json.gz, the way of each ship by AIS. IMAGES: what ships_near.py kept of the sound. For each pass one question: by what number must all distances of AIS be multiplied so
that the echoes come when the ray model says? Right would be 1. This tests depth, water and rays along a known way. It is not the same as finding an unknown distance.

Depth and water are measured. For each pass three numbers are looked for: the one above; by how many seconds clock and propeller lag behind AIS, within narrow limits that come from the
bearings of the ship and not from its echoes; and the distance at which the direct sound ends, if the water model has it wrong (ENDS). For all passes together, from the first 45 of them:
a score of 6 or more means that an echo is heard (HEARD), the floor is as deep along each bearing as in GEBCO (where.py), and in Jordan Basin the sound comes back as if from 9 m below
the floor (water.BELOW; --floor leaves this out). An answer at the edge of what was tried is none.

These rules were fixed on 26 December 2026, 16:58 UTC, before the program had seen the other 110 passes. For comparison each image also gets the ways of twenty other ships"""

import csv
import datetime
import functools
import gzip
import json
import pathlib
import sys

import numpy as np

import rays
import water
import where
from places import listen, ships

FAR = np.geomspace(100, 12000, 241)  # m, steps of 2%
MOST = 4  # touches of the floor
USED = range(MOST)  # after.py leaves the first out
LAGS = np.arange(-60, 181, 2.0)
CLOCK, UNSURE = 45, 40  # s. The clocks of these recorders lag by 16 to 76 s (tools/whale-north.md)
SCALE = np.exp(np.arange(-0.5, 0.501, 0.01))
# m. In warm water the direct sound of a ship bends down and ends after one to three kilometres. The water model says where, but not exactly
ENDS = (np.inf, 1000, 1400, 2000, 2800)
HEARD = 6.0
BELOW = water.BELOW if "--floor" not in sys.argv else {}
FIRST = 45  # passes seen before all rules were fixed, by their order in ships.json


@functools.cache
def table(speeds, floor, below=0, source=6):
    """For each distance: delay after the first path (ms) and steepness (degrees) of the paths that touch the floor once, twice ... A ship and its mirror image above the water make a pair,
    this is its middle"""
    w = rays.prepare([0, *water.DEPTHS], [speeds[0], *speeds], floor)
    out = np.full((len(FAR), MOST, 2), np.nan)
    for i, r in enumerate(FAR):
        p = rays.paths(w, source, r, most=MOST + 1, steepest=88)
        for n in range(1, MOST + 1):
            pair = [x for x in p if x[3] == n]
            if len(pair) == 2:
                steep = np.mean([x[1] for x in pair])
                out[i, n - 1] = 1000 * (np.mean([x[0] for x in pair]) - p[0][0] + n * 2 * below * np.sin(np.radians(steep)) / 1490), steep
    return out


def mean(sums, a, b):
    """Of what lies a to b steps after each step"""
    last = sums.shape[1] - 1
    i = np.arange(last)
    return (sums[:, (i + b).clip(0, last)] - sums[:, (i + a).clip(0, last)]) / (b - a)


def ridge(z):
    """How much a delay stands out from those around it, in standard deviations, for each ten seconds, delay and steepness. Both bands together"""
    out = 0
    for band in ("low", "high"):
        s = z[band].astype(float)
        m = np.median(s[:, 100:], 1, keepdims=True)
        q = np.clip((s - m) / (1.4826 * np.median(abs(s[:, 100:] - m), 1, keepdims=True) + 1e-9), -5, 15)
        c = np.cumsum(np.pad(q, ((0, 0), (1, 0), (0, 0))), 1)
        g = mean(c, -1, 2) - (mean(c, -9, -3) + mean(c, 4, 10)) / 2
        g[:, :, 1:-1] = (g[:, :, :-2] + g[:, :, 1:-1] + g[:, :, 2:]) / 3
        out = out + g / (1.4826 * np.median(abs(g[:, 60:])))
    return out / np.sqrt(2)


def score(g, high, r, tab, ends=np.inf):
    """What the image shows at the foretold delays and steepnesses. By chance about 0 with a standard deviation of 1. Paths less than 7 degrees above the ship cannot be told from it. ends:
    from this distance on (m) the direct sound is gone, and all is later than the sound that touched the floor once"""
    total, many, gone, once = 0.0, 0, r >= ends, np.interp(r, FAR, tab[:, 0, 0])
    for n in USED:
        t, h = np.interp(r, FAR, tab[:, n, 0]) - gone * once, np.interp(r, FAR, tab[:, n, 1])
        i = np.flatnonzero(np.isfinite(t) & (t > 20) & (t < 445) & (h < 58) & (h > np.maximum(high, 0) + 7) & (r > FAR[0]) & (r < FAR[-1]))
        total += np.clip(g[i, np.round(t[i]).astype(int), np.round((h[i] - 6) / 3).astype(int).clip(1, g.shape[2] - 2)], -3, 8).sum()
        many += len(i)
    return total / np.sqrt(max(many, 1))


def seconds(p):
    return datetime.datetime.strptime(p["recording"], "%Y%m%dT%H%M%SZ").replace(tzinfo=datetime.UTC).timestamp()


def track(p):
    v = np.array(p["track"])
    return v[:, 0] - seconds(p), 1000 * v[:, 1], 1000 * v[:, 2]


def lag(p, z):
    """By how many seconds the sound comes after AIS, from bearings alone: best, lowest, highest, and by how many degrees the directions miss. North may be off by a degree or two"""
    ok = z["whence"][:, 4] > 0.65
    if ok.sum() < 12:
        return None
    t, b, north, (s, e, n) = z["whence"][ok, 0], z["sides"][ok], float(listen.recorders()[p["recorder"]]["north"]), track(p)
    off, cost, miss = np.arange(-4, 4.1, 0.5), [], []
    for late in LAGS:
        d = ships.turn(b - north - np.degrees(np.arctan2(np.interp(t - late, s, e), np.interp(t - late, s, n))))
        c = [np.minimum(((d - o) / 3) ** 2, 9).mean() * 12 + (o / 1.5) ** 2 for o in off]
        cost.append(min(c))
        miss.append(np.median(abs(d - off[int(np.argmin(c))])))
    cost = np.array(cost) + ((LAGS - CLOCK) / UNSURE) ** 2
    i = int(cost.argmin())
    good = LAGS[cost < cost[i] + 1]
    return LAGS[i], good[0], good[-1], miss[i]


def level(recorder, r, compass):
    """How far away the ship would be if the floor were as deep everywhere as at the recorder, and the echoes the same: the depths along its bearing from GEBCO (where.py). r: metres, one
    row for each scale, one column for each ten seconds"""
    way = where.SEA[where.SITE[recorder]][np.round(np.asarray(compass) / 5).astype(int) % 72]
    x = np.clip(r / 100, 0, way.shape[1] - 1.001)
    i, k = x.astype(int), np.arange(way.shape[0])
    return way[k, i] + (x - i) * (way[k, i + 1] - way[k, i])


def best(g, pick, p, tab, lags):
    """Highest score, the number that belongs to it, the lag, and the distances by AIS (m). An answer at the edge of what was tried is none"""
    t, e, n = track(p)
    found = (-9.0, 1.0, 0.0, None, 0)
    for late in lags:
        east, north = np.interp(pick[:, 0] - late, t, e), np.interp(pick[:, 0] - late, t, n)
        r = np.hypot(east, north)
        flat = level(p["recorder"], SCALE[:, None] * r, np.degrees(np.arctan2(east, north)))
        for ends in ENDS:
            if ends < np.inf and not r.min() / 1.3 < ends < r.max() * 1.3:
                continue
            s = np.array([score(g, pick[:, 2], v, tab, ends) for v in flat])
            top = np.flatnonzero((s[1:-1] >= s[:-2]) & (s[1:-1] >= s[2:])) + 1
            if len(top) and s[top].max() > found[0]:
                k = top[s[top].argmax()]
                found = (float(s[k]), float(SCALE[k]), float(late), r, ends)
    return found


def read(path):
    return json.loads(gzip.open(path, "rt").read() if path.endswith(".gz") else pathlib.Path(path).read_text())


def main(passes, images, target, picture=None):
    passes, out, chance, show = {(p["recorder"], p["recording"]): p for p in read(passes)}, [], [], []
    order = {k: i for i, k in enumerate(passes)}
    files = [f for f in sorted(pathlib.Path(images).glob("*Z.npz")) if tuple(f.name.split(".")[:2]) in passes]
    rng, mine = np.random.default_rng(0), [passes[tuple(f.name.split(".")[:2])] for f in files]
    for f, p in zip(files, mine):
        z = dict(np.load(f))
        late = lag(p, z)
        if late is None or late[3] > 8:  # nothing heard from where the ship was
            out.append({"recorder": p["recorder"], "recording": p["recording"]})
            continue
        g, tab = ridge(z), table(water.several(p["recording"][:6], p["recorder"])[0], water.FLOOR[p["recorder"]], BELOW.get(p["recorder"], 0))
        lags = np.arange(late[1] - 6, late[2] + 7, 4.0)
        s, q, l, r, ends = best(g, z["pick"], p, tab, lags)
        others = [o for o in mine if o["ship"] != p["ship"]]
        for k in rng.choice(len(others), min(20, len(others)), replace=False):
            o = others[k]
            begin = seconds(o) - seconds(p)
            chance.append(best(g, z["pick"], p | {"track": [[a - begin, b, c] for a, b, c in o["track"]]}, tab, lags)[:2])
        row = {
            "nearest": round(r.min()),
            "farthest": round(r.max()),
            "score": round(s, 2),
            "times": round(q, 2),
            "lag": l,
            "lag_by_bearings": late[0],
            "lag_low": late[1],
            "lag_high": late[2],
            "miss": round(late[3], 1),
            "direct_ends": "" if ends == np.inf else ends,
        }
        out.append({"recorder": p["recorder"], "recording": p["recording"], "length": round(p["length"]), "knots": p["knots"]} | row)
        t, e, n = track(p)
        east, north = np.interp(z["pick"][:, 0] - l, t, e), np.interp(z["pick"][:, 0] - l, t, n)
        show.append((s, q, p, g, z["pick"], r, level(p["recorder"], r[None], np.degrees(np.arctan2(east, north)))[0], tab, ends))
    with open(target, "w", newline="") as f:
        w = csv.DictWriter(
            f,
            [
                "recorder",
                "recording",
                "length",
                "knots",
                "nearest",
                "farthest",
                "score",
                "times",
                "lag",
                "lag_by_bearings",
                "lag_low",
                "lag_high",
                "miss",
                "direct_ends",
            ],
            lineterminator="\n",
            restval="",
        )
        w.writeheader()
        w.writerows(out)
    good = [r for r in out if r.get("score", 0) >= HEARD]
    q = np.array([r["times"] for r in good])
    print(len(files), "passes,", len(show), "with the ship heard from its side,", len(good), "with an echo")
    say = lambda v: (
        f"{np.median(v):.2f} in the middle, {v.min():.2f} to {v.max():.2f} in all, within 5, 10, 15%: "
        + " ".join(f"{(abs(np.log(v)) < np.log(1 + a)).mean():.0%}" for a in (0.05, 0.1, 0.15))
    )
    print("distance by echoes / by AIS:", say(q))
    begun = {passes[k]["ship"] for k in list(passes)[:FIRST]}
    kind = np.array([0 if order[k := (r["recorder"], r["recording"])] < FIRST else 1 if passes[k]["ship"] in begun else 2 for r in good])
    for k, name in enumerate(("the first ones, seen before the rules", "later passes of the same ships", "ships never seen before")):
        if (kind == k).any():
            print(
                f"  {name}: {(kind == k).sum()} passes, {len({passes[r['recorder'], r['recording']]['ship'] for r, x in zip(good, kind) if x == k})} ships,",
                say(q[kind == k]),
            )
    wrong = np.array([c[1] for c in chance if round(c[0], 2) >= HEARD])
    print("with the ways of other ships", len(chance), "tries,", len(wrong), "score as much:", say(wrong) if len(wrong) else "")
    for name in sorted({r["recorder"] for r in good}):
        v = np.array([r["times"] for r in good if r["recorder"] == name])
        print(
            f"  {name:13s} depth {water.FLOOR[name]} m, {len(v)} passes, times {np.median(v):.2f} ({v.min():.2f} to {v.max():.2f}); from {min(r['nearest'] for r in good if r['recorder'] == name)} to {max(r['farthest'] for r in good if r['recorder'] == name)} m"
        )
    if picture:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        show = sorted(show, key=lambda v: -v[0])[:6]
        fig, axes = plt.subplots(2, 3, figsize=(15, 7.5), sharey=True)
        for a, (s, q, p, g, pick, r, flat, tab, ends) in zip(axes.flat, show):
            h = 6 + 3 * np.arange(g.shape[2])
            seen = np.where(h[None, None] > np.maximum(pick[:, 2], 0)[:, None, None] + 7, g, -9).max(2)
            a.imshow(seen.T, aspect="auto", origin="lower", extent=[0, len(g) / 6, 0, 460], vmin=1, vmax=8, cmap="Greys")
            once = (flat >= ends) * np.interp(flat, FAR, tab[:, 0, 0])
            for n in range(MOST):
                a.plot(pick[:, 0] / 60, np.interp(flat, FAR, tab[:, n, 0]) - once, color="#d1495b", lw=1, ls=(0, (2, 3)))
            a.set(
                title=f"{p['recorder']}, {p['recording'][:4]}-{p['recording'][4:6]}-{p['recording'][6:8]} {p['recording'][9:11]}:{p['recording'][11:13]}, {r.min():.0f} to {r.max():.0f} m",
                ylim=(0, 460),
            )
            a.title.set_fontsize(10)
        for a in axes[:, 0]:
            a.set_ylabel("ms after the first sound")
        for a in axes[1]:
            a.set_xlabel("minutes")
        fig.tight_layout()
        fig.savefig(picture, dpi=110)


if __name__ == "__main__":
    main(*[a for a in sys.argv[1:] if a != "--floor"])
