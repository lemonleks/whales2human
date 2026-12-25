"""Do foraging sperm whales share a heading at depth, and does it tell where a neighbour goes next?

    python3 heading.py tracks.pkl [tracks.pkl ...]           score with the frozen coefficients
    python3 heading.py tracks.pkl [...] --fit                development only, prints new coefficients

Inputs are written by scan.py. One lander measures bearing far better than range, so only the sideways speed is
used: bearing rate x horizontal range. A group moving with velocity U shows sideways speed U.q for a whale at bearing a,
q = (-sin a, cos a). Two whales on the same side then drift the same way, on opposite sides opposite ways."""
import argparse
import datetime as dt

import numpy as np

from neighbours import copy_share, separation, sperm, tracks

STEP = 30.0                 # s, window for one speed estimate
SPREAD = 0.7                # m/s, individual wandering added to the measurement error in every weight
PRIOR = 2.16                # weight of "no common movement" in the forecast, in units of one neighbour
OWN = (0.042, 0.431)          # frozen forecast from own last window and own mean
FULL = (0.515, 0.026, 0.382)  # frozen forecast from neighbours, own last window, own mean


def sideways(x, depth, dur):
    """Per 30 s window: sideways speed m/s, its standard error, bearing rad, horizontal range m. NaN when not usable."""
    t, a = x["t"], np.unwrap(np.radians(x["az"]))
    h = x["r"]                                                              # lander.locate gives the horizontal range
    v = np.full((int(dur // STEP), 4), np.nan)
    for k in range(len(v)):
        m = (t >= k * STEP) & (t < (k + 1) * STEP)
        if m.sum() < 12 or np.ptp(t[m]) <= 0.7 * STEP:
            continue
        rng = np.median(h[(t > k * STEP - 60) & (t < (k + 1) * STEP + 60)])
        if not 250 < rng < 3500:
            continue
        s, y = t[m] - t[m].mean(), a[m]
        g = np.ones(len(s), bool)
        for _ in range(3):                                                  # line through bearings, 3 sigma clipping
            p = np.polyfit(s[g], y[g], 1)
            e = y - np.polyval(p, s)
            sd = 1.48 * np.median(abs(e[g])) + 1e-6
            g = abs(e) < 3 * sd
            if g.sum() < 8:
                break
        if g.sum() >= 8 and abs(p[0] * rng) <= 3.5:
            v[k] = p[0] * rng, sd / np.sqrt(((s[g] - s[g].mean()) ** 2).sum()) * rng, p[1], rng
    return v


def axis(a):
    return np.stack([-np.sin(a), np.cos(a)], -1)


def weight(v):
    return 1 / (v[..., 1] ** 2 + SPREAD ** 2)


def evidence(v):
    """Least-squares sums for a two-dimensional velocity seen only sideways."""
    v = v[np.isfinite(v[:, 0])]
    q, w = axis(v[:, 2]), weight(v)
    return (q * w[:, None]).T @ q, (q * (w * v[:, 0])[:, None]).sum(0), len(v)


def read(path):
    d = tracks(path)
    station = d["station"].split("/")[0]
    out = []
    for name, (whales, _, noise) in sorted(d["files"].items()):
        w = [x for x in whales if sperm(x)]
        stamp = name.split(".")[-2][:15]
        hour = (dt.datetime.strptime(stamp, "%Y%m%dT%H%M%S") - dt.datetime(2018, 1, 1)).total_seconds() / 3600
        n = len(w)
        apart = np.zeros((n, n), bool)
        for i in range(n):
            for j in range(i):
                apart[i, j] = apart[j, i] = (separation(w[i], w[j]) >= 5 and max(
                    copy_share(w[i]["t"], w[j]["t"]), copy_share(w[j]["t"], w[i]["t"])) < 0.25)
        out.append(dict(name=name, station=station, day=station + stamp[:8], hour=hour, whales=w, apart=apart,
                        v=[sideways(x, d["depth"], len(noise) - 1) for x in w]))
    return out


def boot(day, num, den, seed=0, reps=2000):
    """Ratio of sums with a 95% interval from resampling whole station-days."""
    u, i = np.unique(day, return_inverse=True)
    n, d = np.bincount(i, num), np.bincount(i, den)
    k = np.random.default_rng(seed).integers(len(u), size=(reps, len(u)))
    return n.sum() / d.sum(), np.percentile(n[k].sum(1) / d[k].sum(1), [2.5, 97.5]), len(u), n / d, d / d.sum(), u


# ------------------------------------------------------------------ 1. a common velocity
def pair_windows(files, lags=(0,), centred=False):
    """Rows: day, cos of bearing difference, product of sideways speeds, weight, lag, depth of each whale."""
    out = []
    for f in files:
        v = [x.copy() for x in f["v"]]
        if centred:                                                         # leave only changes of heading within the file
            for x in v:
                if np.isfinite(x[:, 0]).any():
                    x[:, 0] -= np.nanmean(x[:, 0])
        for i, j in np.argwhere(np.triu(f["apart"])):
            for lag in lags:
                a, b = (v[i][:len(v[i]) - lag], v[j][lag:]) if lag >= 0 else (v[i][-lag:], v[j][:lag])
                g = np.flatnonzero(np.isfinite(a[:, 0]) & np.isfinite(b[:, 0]))
                for k in g:
                    s = (np.r_[k, k + lag] - min(lag, 0) + 0.5) * STEP
                    out.append((f["day"], np.cos(a[k, 2] - b[k, 2]), a[k, 0] * b[k, 0], weight(a[k]) * weight(b[k]), lag,
                                np.interp(s[0], f["whales"][i]["t"], f["whales"][i]["dep"]),
                                np.interp(s[1], f["whales"][j]["t"], f["whales"][j]["dep"])))
    day = np.array([r[0] for r in out])
    return day, np.array([r[1:] for r in out], float).reshape(-1, 6)


# ------------------------------------------------------------------ 2. forecast of the next two minutes
def forecasts(files, decoy=None):
    """Rows: day, neighbours' velocity seen from B's bearing, B's last window, B's mean, B's next 2 min (all sideways, m/s).
    History is the previous 4 min. With decoy (a random generator) the neighbours come from another station-day."""
    out = []
    for f in files:
        near = f
        if decoy is not None:
            other = [g for g in files if g["station"] == f["station"] and abs(g["hour"] - f["hour"]) > 72 and len(g["v"]) > 1]
            if not other:
                continue
            near = other[decoy.integers(len(other))]
        for j, vj in enumerate(f["v"]):
            for k in range(4, len(vj) - 3, 4):
                past, nxt = vj[max(0, k - 8):k, 0], vj[k:k + 4]
                past = past[np.isfinite(past)]
                if len(past) < 2 or np.isfinite(nxt[:, 0]).sum() < 2:
                    continue
                m, b, c = np.eye(2) * PRIOR, np.zeros(2), 0
                for i, vi in enumerate(near["v"]):
                    if decoy is not None or f["apart"][i, j]:
                        mi, bi, n = evidence(vi[max(0, k - 8):k])
                        if n >= 2:
                            m, b, c = m + mi / n, b + bi / n, c + 1
                if c:
                    # the bearing is the last one known at the forecast time
                    known = vj[max(0, k - 8):k, 2]
                    q = axis(known[np.isfinite(known)][-1])
                    out.append((f["day"], np.linalg.solve(m, b) @ q, past[-1], past.mean(), np.nanmean(nxt[:, 0]), c))
    day = np.array([r[0] for r in out])
    return day, np.clip(np.array([r[1:5] for r in out], float).reshape(-1, 4), -2.5, 2.5)


# ------------------------------------------------------------------ 3. how long the heading lasts
def between_files(files):
    """Pairs of whales in different files of one deployment: day, hours apart, product term, weight term."""
    rows = []
    for st in sorted({f["station"] for f in files}):
        w = [(f["hour"], f["name"], f["day"], *evidence(v)) for f in files if f["station"] == st for v in f["v"]]
        w = [x for x in w if x[5] >= 2]
        for i, a in enumerate(w):
            for b in w[i + 1:]:
                if a[1] != b[1] and abs(b[0] - a[0]) < 48:
                    rows.append((a[2], abs(b[0] - a[0]), a[4] @ b[4], np.trace(a[3] @ b[3])))
    return np.array([r[0] for r in rows]), np.array([r[1:] for r in rows], float)


def line(label, day, num, den, extra=""):
    if len(set(day)) < 3:
        print(f"  {label:26s} too few days ({len(set(day))})")
        return None
    s, ci, n, *_ = boot(day, num, den)
    print(f"  {label:26s} {s:+.4f}  95% [{ci[0]:+.4f}, {ci[1]:+.4f}]  {len(day)} rows, {n} station-days {extra}")
    return s, ci


def main():
    p = argparse.ArgumentParser()
    p.add_argument("tracks", nargs="+")
    p.add_argument("--fit", action="store_true")
    a = p.parse_args()
    files = [f for path in a.tracks for f in read(path)]
    v = np.concatenate([x for f in files for x in f["v"]])
    v = v[np.isfinite(v[:, 0])]
    print(f"{len(files)} files, {sum(len(f['v']) for f in files)} whales, {len(v)} windows, "
          f"sideways speed rms {np.sqrt((v[:, 0] ** 2).mean()):.2f} m/s, median error {np.median(v[:, 1]):.2f} m/s")

    print("1 common velocity, m2/s2 per component (rms speed of the group = sqrt(2 x))")
    day, z = pair_windows(files)
    c, y, w = z[:, 0], z[:, 1], z[:, 2]
    r = line("all pairs", day, w * c * y, w * c * c)
    print(f"  {'':26s} rms group speed {np.sqrt(2 * max(r[0], 0)):.2f} m/s")
    for name, m in (("same side, cos > 0.5", c > .5), ("across, |cos| < 0.5", abs(c) <= .5), ("opposite, cos < -0.5", c < -.5)):
        line("product, " + name, day[m], (w * y)[m], w[m])
    for name, m in (("both below 300 m", (z[:, 4] > 300) & (z[:, 5] > 300)), ("both above 300 m", (z[:, 4] < 300) & (z[:, 5] < 300))):
        line(name, day[m], (w * c * y)[m], (w * c * c)[m])
    for st in sorted({f["station"] for f in files}):
        m = np.char.startswith(day, st)
        line(st, day[m], (w * c * y)[m], (w * c * c)[m])
    s, ci, n, each, share, u = boot(day, w * c * y, w * c * c)
    print(f"  {(each > 0).sum()} of {n} station-days positive. Largest weights:",
          ", ".join(f"{u[k]} {each[k]:+.2f} ({share[k]:.0%})" for k in np.argsort(-share)[:6]))
    k = np.argmax(share)
    m = day != u[k]
    line(f"without {u[k]}", day[m], (w * c * y)[m], (w * c * c)[m])

    print("2 forecast of the next 2 min of sideways movement from the previous 4 min")
    for label, gen in (("neighbours", None), ("decoys from other days", np.random.default_rng(1))):
        day, x = forecasts(files, gen)
        own, full = np.array(OWN), np.array(FULL)
        if a.fit:
            own = np.linalg.lstsq(x[:, 1:3], x[:, 3], rcond=None)[0]
            full = np.linalg.lstsq(x[:, :3], x[:, 3], rcond=None)[0]
            print("  fitted", own.round(3), full.round(3))
        e0, e1 = (x[:, 3] - x[:, 1:3] @ own) ** 2, (x[:, 3] - x[:, :3] @ full) ** 2
        line(f"{label}, gain", day, e0 - e1, e0, f"MSE {e0.mean():.3f} -> {e1.mean():.3f}")
        m = abs(x[:, 0]) > 0.3
        line("  same direction, |U| > 0.3", day[m], (np.sign(x[m, 0]) == np.sign(x[m, 3])).astype(float), np.ones(m.sum()))
        if gen is None:
            print("   correlation with the next 2 min: neighbours %.3f, own last window %.3f, own mean %.3f"
                  % tuple(np.corrcoef(x[:, k], x[:, 3])[0, 1] for k in range(3)))

    print("3 whales in different recordings, by time apart")
    day, z = between_files(files)
    for lo, hi in ((0, 1.5), (1.5, 4), (4, 12), (12, 24), (24, 48)):
        m = (z[:, 0] >= lo) & (z[:, 0] < hi)
        line(f"{lo}-{hi} h", day[m], z[m, 1], z[m, 2])

    print("4 changes of heading within a recording (each whale's mean removed)")
    lags = (0, 1, 2, 3, 4, -1, -2, -3, -4)
    day, z = pair_windows(files, lags, centred=True)
    for name, m in (("same 30 s", z[:, 3] == 0), ("30-120 s apart", z[:, 3] != 0)):
        line(name, day[m], (z[:, 2] * z[:, 0] * z[:, 1])[m], (z[:, 2] * z[:, 0] ** 2)[m])


if __name__ == "__main__":
    main()
