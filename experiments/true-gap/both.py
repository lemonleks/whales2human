"""One whale, one minute, two landers: sideways speed, speed up or down, depth and click pace of the same whale-minutes by AMAR384 and by AMAR705. See plan.md.

    python3 both.py CLICKS count               counts only, no value is printed or kept
    python3 both.py CLICKS layout layout.csv   which whale-minutes count, with day, track and range, and no value
    python3 both.py CLICKS make both.csv.gz    the table that score.py reads
    python3 both.py test                       the recipe on made-up clicks

CLICKS is a folder with BLE2018-384.parquet and BLE2019-705.parquet from https://github.com/lemonleks/whales2human/releases/tag/whale-minutes"""
import csv
import datetime as dt
import gzip
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
WM, FORECAST = HERE.parent / "whale-minutes", HERE.parent / "forecast"
ONE, TWO = "BLE2018-384", "BLE2019-705"
DAYS = "20191028", "20191127"                  # both landers listened, first day and the day after the last
WATER, SOUND = 868.0, 1500.0                    # m over both landers, m/s
LATE = 49.0, 53.0                               # s by which the clock of AMAR384 is ahead
FIELDS = ("side", "rate", "depth", "pace")


def begin(name):
    return dt.datetime.strptime(name + "+0000", "%Y%m%dT%H%M%SZ%z").timestamp()


def runmed(x, k):
    h = k // 2
    return np.array([np.median(x[max(0, i - h):i + h + 1]) for i in range(len(x))])


def sideways(t, bearing, a, rng):
    """m/s across the line of sight in the minute from a: the slope of a straight line through the bearings, as in ../adeon/heading.py, times the range"""
    k = (t >= a) & (t < a + 60)
    if k.sum() < 12 or np.ptp(t[k]) <= 42 or not 250 < rng < 3500:
        return np.nan
    s, y = t[k] - t[k].mean(), bearing[k]
    g = np.ones(len(s), bool)
    for _ in range(3):
        p = np.polyfit(s[g], y[g], 1)
        e = y - np.polyval(p, s)
        g = abs(e) < 3 * (1.48 * np.median(abs(e[g])) + 1e-6)
        if g.sum() < 8:
            return np.nan
    v = p[0] * rng
    return v if abs(v) <= 3.5 else np.nan


def deep(path, flat):
    """depth of a whale whose echo off the surface comes path m later, flat m away along the floor, as in ../adeon/vertical.py"""
    q = np.minimum(path ** 2 / 4, .99 * WATER ** 2)
    return np.sqrt(q * (flat ** 2 + WATER ** 2 - q) / (WATER ** 2 - q))


def delay(depth, flat):
    return (np.hypot(flat, WATER + depth) - np.hypot(flat, WATER - depth)) / SOUND


def up_or_down(t, z, a):
    """m/s (down is positive) and depth in the middle of the minute from a, as move() in ../adeon/vertical.py"""
    k = (t >= a) & (t < a + 60)
    if k.sum() < 12 or np.ptp(t[k]) < 36:
        return np.nan, np.nan
    s, y = t[k] - a - 30, z[k]
    g = np.ones(len(s), bool)
    for _ in range(3):
        p = np.polyfit(s[g], y[g], 1)
        e = y - np.polyval(p, s)
        g = abs(e) < 3 * 1.48 * np.median(abs(e[g])) + 1
        if g.sum() < 10:
            return np.nan, np.nan
    return tuple(p) if abs(p[0]) < 2.5 else (np.nan, np.nan)


def pace(t, a):
    """log of the middle steady interval that ends in the minute from a. Steady: it and the one before last 0.35 to 2 s and differ by less than 20% of the one before"""
    i = np.diff(t)
    ok = (i[1:] >= .35) & (i[1:] <= 2) & (i[:-1] >= .35) & (i[:-1] <= 2) & (abs(i[1:] / i[:-1] - 1) < .2)
    k = ok & (t[2:] >= a) & (t[2:] < a + 60)
    return np.log(np.median(i[1:][k])) if k.sum() >= 5 else np.nan


def read(folder, lander):
    """tracks of one lander: times of the direct clicks (s of the recording), their bearings, the echoes of the recording, depth and range by the minute"""
    import pyarrow.parquet as pq

    x = pq.read_table(Path(folder) / f"{lander}.parquet", columns=["recording", "second", "whale", "echo", "bearing", "height"],
                      filters=[("recording", ">=", DAYS[0]), ("recording", "<", DAYS[1])])
    rec, sec, whale, echo, bear, high = (x[c].to_numpy(zero_copy_only=False) for c in ("recording", "second", "whale", "echo", "bearing", "height"))
    far = {}
    for r in csv.DictReader(gzip.open(WM / "minutes" / f"{lander}.csv.gz", "rt")):
        if r["range"]:
            far.setdefault((r["recording"], int(r["whale"])), {})[int(r["minute"])] = float(r["depth"]), float(r["range"])
    out = {}
    for n in np.unique(rec):
        k = rec == n
        e = k & echo
        o = np.argsort(sec[e])
        echoes = sec[e][o].astype(float), bear[e][o].astype(float), high[e][o].astype(float)
        for w in np.unique(whale[k & ~echo & (whale >= 0)]):
            m = np.flatnonzero(k & ~echo & (whale == w))
            m = m[np.argsort(sec[m])]
            out[str(n), int(w)] = dict(t=sec[m].astype(float), b=bear[m].astype(float), h=high[m].astype(float), echoes=echoes, far=far.get((str(n), int(w)), {}))
    return out


def one_delay(a, b):
    """how many clicks of both fall within 12 ms at the best delay between 49 and 53 s, and that delay. None if another delay, more than 0.1 s off, has over half as many"""
    d = (a[:, None] - b[None]).ravel()
    d = np.sort(d[(d > LATE[0]) & (d < LATE[1])])
    if len(d) < 12:
        return None
    n = np.searchsorted(d, d + .012) - np.arange(len(d))
    i = n.argmax()
    other = n[abs(d - d[i]) > .1].max(initial=0)
    return (int(n[i]), float(np.median(d[i:i + n[i]]))) if n[i] >= 12 and n[i] >= 2 * other else None


def same_whales(A, B):
    """pairs of tracks that are one whale. Most common clicks first, each track once"""
    out = []
    for a in sorted({k[0] for k in A}):
        for b in sorted({k[0] for k in B}):
            if abs(begin(a) - begin(b)) >= 1200:
                continue
            found = []
            for i in [k for k in A if k[0] == a]:
                for j in [k for k in B if k[0] == b]:
                    q = one_delay(A[i]["t"] + begin(a), B[j]["t"] + begin(b))
                    if q:
                        found.append((q[0], i, j, q[1]))
            used = set()
            for n, i, j, s in sorted(found, reverse=True):
                if i not in used and j not in used:
                    used |= {i, j}
                    out.append((i, j, s))
    return out


def ready(x):
    """smoothed bearings, and the depth of each click that has an echo"""
    b = np.degrees(np.unwrap(np.radians(x["b"])))
    x["smooth"] = np.radians(runmed(b, 15))
    x["flat"] = np.median([v[1] for v in x["far"].values()]) if x["far"] else np.nan
    t, lag = [], []
    te, be, he = x["echoes"]
    for c, q, h in zip(x["t"], x["b"], x["h"]):
        near = [(abs(m - (c - 30) / 60), v) for m, v in x["far"].items()]
        if not near or min(near)[0] > 1.5:
            continue
        want = delay(*min(near)[1])
        i, j = np.searchsorted(te, [c + want - .04, c + want + .04])
        i = max(i, np.searchsorted(te, c + .003))
        k = [n for n in range(i, j) if abs((be[n] - q + 180) % 360 - 180) < 6 and he[n] > h]
        if k:
            n = min(k, key=lambda n: abs(te[n] - c - want))
            t.append(c), lag.append(te[n] - c)
    x["te"] = np.array(t)
    x["z"] = deep(SOUND * runmed(np.array(lag), 5), x["flat"]) if len(lag) else np.array([])
    return x


def reach(x, a):
    """range in the minute from a: the middle of the minutes of T-2986 that lie at most a minute away from it"""
    r = [v[1] for m, v in x["far"].items() if 60 * m + 60 > a - 60 and 60 * m < a + 120]
    return np.median(r) if r else np.nan


def values(x, a, other=np.nan):
    """the four numbers of a minute that begins a s into the recording, and the range. Without a range of its own the lander takes that of the other"""
    r = reach(x, a)
    r = r if np.isfinite(r) else other
    up, z = up_or_down(x["te"], x["z"], a) if x["flat"] < 3500 and len(x["te"]) else (np.nan, np.nan)
    return dict(side=sideways(x["t"], x["smooth"], a, r), rate=up, depth=z, pace=pace(x["t"], a), range=r)


def table(folder):
    A, B = read(folder, ONE), read(folder, TWO)
    both, rows = same_whales(A, B), []
    for i, j, s in both:
        x, y = ready(A[i]), ready(B[j])
        for m in range(20):
            a, b = 60. * m, 60 * m + begin(i[0]) - s - begin(j[0])
            p, q = values(x, a, reach(y, b)), values(y, b, reach(x, a))
            if any(np.isfinite(p[f]) and np.isfinite(q[f]) for f in FIELDS):
                rows.append([i[0], i[1], j[0], j[1], m] + [v[f] for f in (*FIELDS, "range") for v in (p, q)])
    return both, rows


NAMES = ["recording_384", "whale_384", "recording_705", "whale_705", "minute"] + [f"{f}_{n}" for f in (*FIELDS, "range") for n in (384, 705)]


def test():
    """a made-up whale with known moves, heard with errors"""
    r = np.random.default_rng(0)
    t = np.cumsum(r.normal(.8, .02, 400))
    far, depth, v, up = 2000., 500., .9, .4
    z = depth + up * (t - 150)
    x = dict(t=t, b=40 + np.degrees(v * t / far) + r.normal(0, .3, 400), h=np.full(400, 10.), echoes=(t + delay(z, far) + r.normal(0, 1e-4, 400), 40 + np.degrees(v * t / far), np.full(400, 30.)),
             far={m: (depth + up * (60 * m + 30 - 150), far) for m in range(5)})
    w = values(ready(x), 120.)
    print({k: round(float(u), 3) for k, u in w.items()}, "expected side 0.9, rate 0.4, depth 500, pace", round(np.log(.8), 3))
    assert abs(w["side"] - .9) < .15 and abs(w["rate"] - .4) < .05 and abs(w["depth"] - 500) < 5 and abs(w["pace"] - np.log(.8)) < .01


if __name__ == "__main__":
    if sys.argv[1] == "test":
        test()
        sys.exit()
    both, rows = table(sys.argv[1])
    print(f"{len(both)} tracks on both landers, {len({i[0][:8] for i, _, _ in both})} days by the clock of AMAR384")
    for n, f in enumerate(FIELDS):
        k = [q for q in rows if np.isfinite(q[5 + 2 * n]) and np.isfinite(q[6 + 2 * n])]
        days = {}
        for q in k:
            days[q[0][:8]] = days.get(q[0][:8], 0) + 1
        print(f"  {f:5s} {len(k)} whale-minutes with a value on both, {len({tuple(q[:2]) for q in k})} tracks, {len(days)} days: {days}")
    if sys.argv[2] == "layout":
        track, out = {}, []
        for q in rows:
            for n, f in enumerate(FIELDS):
                if np.isfinite(q[5 + 2 * n]) and np.isfinite(q[6 + 2 * n]):
                    km = np.sqrt((q[13] ** 2 + q[14] ** 2) / 2) / 1000
                    out.append((f, q[0][:8], track.setdefault(tuple(q[:2]), len(track)), q[4], f"{km:.2f}" if np.isfinite(km) else ""))
        Path(sys.argv[3]).write_text("kind,day,track,minute,km\n" + "".join(",".join(map(str, o)) + "\n" for o in sorted(out, key=lambda o: (o[0], o[2], o[3]))))
    if sys.argv[2] == "make":
        with gzip.GzipFile(sys.argv[3], "wb", mtime=0) as f:
            f.write(("\n".join([",".join(NAMES)] + [",".join(str(v) if isinstance(v, (str, int)) else f"{v:.4f}" if np.isfinite(v) else "" for v in q) for q in rows]) + "\n").encode())
