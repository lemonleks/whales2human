"""Do hunting sperm whales share a depth, and does a neighbour's depth tell where a whale swims next?

    python3 vertical.py tracks.pkl [tracks.pkl ...]          score with the frozen coefficients
    python3 vertical.py tracks.pkl [...] --fit               development only, prints new coefficients

Depth comes from the delay of the surface echo, which is precise, and the range, which is not. The range is therefore a robust straight
line over the whole track. A constant error in it stretches the depth of a whale. A wrong slope adds
false movement, and the line also uses clicks after the forecast time. depth_checks.py repeats the forecast without either."""
import argparse

import numpy as np

from formation import DEPTH
from heading import STEP, boot, line, read

SOUND = 1500.0
PAST, NEXT = 60.0, 120.0     # s, windows for the last and the next movement
# frozen forecast of the next rate: 1, own last rate, own rate before, depth / 500, min(depth, 300) / 300, (depth / 500)^2
OWN = (0.29, 0.332, 0.189, -0.125, -0.087, -0.066)
NEIGHBOUR = (0.215, 0.323, 0.187, -0.035, -0.069, -0.083, 0.01, 0.128)  # the same, then neighbours' rate and relative depth


def deep(path, flat, lander):
    """Depth in m of a source whose surface echo comes `path` m later than the direct sound, at horizontal range `flat`."""
    q = np.minimum(path ** 2 / 4, .99 * lander ** 2)
    return np.sqrt(q * (np.asarray(flat) ** 2 + lander ** 2 - q) / (lander ** 2 - q))


def depths(x, lander):
    """Depth in m per click, from echo delay and smoothed range. Also the median range."""
    t, r = x["t"], x["r"]
    s, good, slope = t - t.mean(), np.ones(len(t), bool), 0.0
    for _ in range(4):
        if np.ptp(t) >= 90:
            slope = np.clip(np.polyfit(s[good], r[good], 1)[0], -2, 2)
        e = r - slope * s
        base = np.median(e[good])
        good = abs(e - base) < 2.5 * 1.48 * np.median(abs(e[good] - base)) + 1
    return deep(SOUND * x["lag"], slope * s + base, lander), base


def move(x, a, b):
    """Vertical speed in m/s (positive is down) and depth between a and b seconds, or NaN."""
    m = (x["t"] >= a) & (x["t"] < b) & x["paired"]
    if m.sum() < 12 or np.ptp(x["t"][m]) < 0.6 * (b - a) or x["far"] > 3500:
        return np.nan, np.nan
    s, y = x["t"][m] - (a + b) / 2, x["z"][m]
    good = np.ones(len(s), bool)
    for _ in range(3):
        p = np.polyfit(s[good], y[good], 1)
        e = y - np.polyval(p, s)
        good = abs(e) < 3 * 1.48 * np.median(abs(e[good])) + 1
        if good.sum() < 10:
            return np.nan, np.nan
    return tuple(p) if abs(p[0]) < 2.5 else (np.nan, np.nan)


def load(paths):
    files = []
    for path in paths:
        for f in read(path):
            if not f["whales"]:
                continue
            for x in f["whales"]:
                x["z"], x["far"] = depths(x, DEPTH[f["station"]])
            f["minutes"] = [[move(x, a, a + 60) for a in np.arange(0, STEP * len(f["v"][0]), 60)] for x in f["whales"]]
            files.append(f)
    return files


def standard(files):
    """Mean and sd of the depth of whale-minutes, per deployment site."""
    out = {}
    for s in {f["station"] for f in files}:
        d = np.array([m[1] for f in files if f["station"] == s for w in f["minutes"] for m in w])
        out[s] = np.nanmean(d), np.nanstd(d)
    return out


def without_range(files):
    """Remove from every depth what a parabola in log range explains at its site. Whales of a group are often equally far away,
    and an error in range would then shift both depths alike."""
    out = []
    for f in files:
        out.append(dict(f, minutes=[[(m[0], m[1]) for m in w] for w in f["minutes"]]))
    for s in {f["station"] for f in files}:
        w = [(w, np.log(x["far"])) for f in out if f["station"] == s for w, x in zip(f["minutes"], f["whales"]) if x["far"] > 0]
        d = np.array([(r, m[1]) for q, r in w for m in q if np.isfinite(m[1])])
        p = np.polyfit(d[:, 0], d[:, 1], 2)
        for q, r in w:
            q[:] = [(m[0], m[1] - np.polyval(p, r)) for m in q]
    return out


def together(files, scale):
    """Products of standardised depth, two whales in the same minute."""
    rows = []
    for f in files:
        mean, sd = scale[f["station"]]
        for i, j in np.argwhere(np.triu(f["apart"])):
            for p, q in zip(f["minutes"][i], f["minutes"][j]):
                if np.isfinite(p[1]) and np.isfinite(q[1]):
                    rows.append((f["day"], (p[1] - mean) * (q[1] - mean) / sd ** 2, abs(p[1] - q[1])))
    return np.array([r[0] for r in rows]), np.array([r[1:] for r in rows], float).reshape(-1, 2)


def apart_in_time(files, scale):
    """The same for mean depths of whales in different recordings, with the hours between them."""
    rows = []
    mean = [[np.nanmean([m[1] for m in w]) for w in f["minutes"] if np.isfinite([m[1] for m in w]).any()] for f in files]
    for i, f in enumerate(files):
        for j in range(i + 1, len(files)):
            gap = abs(f["hour"] - files[j]["hour"])
            if f["station"] == files[j]["station"] and gap <= 12:
                m, sd = scale[f["station"]]
                rows += [(f["day"], gap, (a - m) * (b - m) / sd ** 2) for a in mean[i] for b in mean[j]]
    return np.array([r[0] for r in rows]), np.array([r[1:] for r in rows], float).reshape(-1, 2)


def forecasts(files):
    """own features, next rate, mean rate and mean depth of the neighbours in the last minute"""
    rows = []
    for f, layer in zip(files, earlier_depth(files)):
        for t in np.arange(2 * PAST, STEP * len(f["v"][0]) - NEXT + 1, 60):
            last = [move(x, t - PAST, t) for x in f["whales"]]
            for b, x in enumerate(f["whales"]):
                near = [last[a] for a in range(len(last)) if f["apart"][a, b] and np.isfinite(last[a][0])]
                before, after = move(x, t - 2 * PAST, t - PAST), move(x, t, t + NEXT)
                if near and np.isfinite([last[b][0], before[0], after[0]]).all():
                    d = last[b][1]
                    rows.append((f["day"], 1, last[b][0], before[0], d / 500, min(d, 300) / 300, (d / 500) ** 2, after[0],
                                 np.mean([q[0] for q in near]), (np.mean([q[1] for q in near]) - d) / 500, (layer - d) / 500))
    return np.array([r[0] for r in rows]), np.array([r[1:] for r in rows], float).reshape(-1, 10)


def earlier_depth(files):
    """For each file, the mean depth of whales in recordings of the same site up to 1.5 h before. Never later ones, which hold the same whale after its move."""
    mean = [np.nanmean(d) if np.isfinite(d := [m[1] for w in f["minutes"] for m in w]).any() else np.nan for f in files]
    out = []
    for f in files:
        d = [m for m, g in zip(mean, files) if g["station"] == f["station"] and 0 < f["hour"] - g["hour"] <= 1.5 and np.isfinite(m)]
        out.append(np.mean(d) if d else np.nan)
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("tracks", nargs="+")
    p.add_argument("--fit", action="store_true")
    a = p.parse_args()
    files = load(a.tracks)
    scale = standard(files)
    print("mean depth and sd", {s: tuple(round(float(q)) for q in v) for s, v in sorted(scale.items())})
    print("1 depth of two whales, correlation (mean product of standardised depths)")
    day, z = together(files, scale)
    line("same minute", day, z[:, 0], np.ones(len(z)))
    print(f"    median difference {np.median(z[:, 1]):.0f} m")
    for s in sorted({d[:3] for d in day}):
        m = np.array([d[:3] == s for d in day])
        line(s, day[m], z[m, 0], np.ones(m.sum()))
    each = {d: (day == d).sum() for d in set(day)}
    top = max(each, key=each.get)
    line(f"without {top}", day[day != top], z[day != top, 0], np.ones((day != top).sum()))
    level = without_range(files)
    dday, dz = together(level, standard(level))
    line("range removed", dday, dz[:, 0], np.ones(len(dz)))
    near = [dict(f, minutes=[w if x["far"] < 1800 else [(np.nan, np.nan)] * len(w) for w, x in zip(f["minutes"], f["whales"])]) for f in files]
    dday, dz = together(near, standard(near))
    line("both within 1,800 m", dday, dz[:, 0], np.ones(len(dz)))
    print("2 the same for whales in different recordings")
    day, z = apart_in_time(files, scale)
    for lo, hi in ((0, 1), (1, 2), (2, 4), (4, 12)):
        m = (z[:, 0] >= lo) & (z[:, 0] < hi)
        line(f"{lo}-{hi} h", day[m], z[m, 1], np.ones(m.sum()))
    print("3 forecast of the next 2 min of vertical movement")
    day, z = forecasts(files)
    x, y, extra, layer = z[:, :6], z[:, 6], z[:, 7:9], z[:, 9]
    own, full = OWN, NEIGHBOUR
    if a.fit:
        own = np.linalg.lstsq(x, y, rcond=None)[0]
        full = np.linalg.lstsq(np.c_[x, extra], y, rcond=None)[0]
        print("  OWN =", tuple(own.round(3)), "\n  NEIGHBOUR =", tuple(full.round(3)))
    e0, e1 = (y - x @ np.array(own)) ** 2, (y - np.c_[x, extra] @ np.array(full)) ** 2
    print(f"  own history explains {1 - e0.sum() / ((y - y.mean()) ** 2).sum():.3f} of the variance")
    line("neighbours, gain", day, e0 - e1, e0)
    rest = y - x @ np.linalg.lstsq(x, y, rcond=None)[0]
    for name, q in zip(("neighbours' rate", "neighbours' relative depth"), extra.T):
        q = q - x @ np.linalg.lstsq(x, q, rcond=None)[0]
        line(f"partial r, {name}", day, rest * q, np.full(len(q), rest.std() * q.std()))
    print("4 the same with the depth of whales in earlier recordings, up to 1.5 h before")
    m = np.isfinite(layer)
    for name, base, q in (("earlier depth", x, layer), ("neighbours' depth, given earlier", np.c_[x, np.where(m, layer, 0)], extra[:, 1])):
        a, b, c = base[m], y[m], q[m]
        r, q = (v - a @ np.linalg.lstsq(a, v, rcond=None)[0] for v in (b, c))
        line(f"partial r, {name}", day[m], r * q, np.full(m.sum(), r.std() * q.std()))


if __name__ == "__main__":
    main()
