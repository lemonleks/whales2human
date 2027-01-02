"""The score again, by a second program written from plan.md. It imports nothing of this folder or of ../forecast and reads the click lists and the published tables.

    python3 recount.py CLICKS

CLICKS as for both.py. Needs duckdb, pandas and numpy."""
import sys
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

X = Path(__file__).resolve().parent.parent
EPOCH = pd.Timestamp("2017-01-01", tz="UTC")
UPPER = {"side": 3.9, "rate": .1, "depth": 2.4, "pace": .7}
circle = lambda a: (a + 180) % 360 - 180


def when(s):
    return (pd.to_datetime(s, format="%Y%m%dT%H%M%SZ", utc=True) - EPOCH).dt.total_seconds()


# ------------------------------------------------ the two landers
def lander(folder, name):
    c = duckdb.sql(f"select recording, second::double s, whale, echo, bearing::double b, height::double h from '{folder}/{name}.parquet' where recording >= '20191028' and recording < '20191127' order by recording, s").df()
    c["t"] = c.s + when(c.recording)
    m = pd.read_csv(X / f"whale-minutes/minutes/{name}.csv.gz")
    m = m[m.range.notna() & (m.recording >= "20191028") & (m.recording < "20191127")].copy()
    m["t0"] = when(m.recording) + 60 * m.minute
    tracks = {k: g.reset_index(drop=True) for k, g in c[~c.echo & (c.whale >= 0)].groupby(["recording", "whale"])}
    return tracks, {k: g for k, g in c[c.echo].groupby("recording")}, {k: g for k, g in m.groupby(["recording", "whale"])}


def lead(a, b):
    """best 12 ms of differences between 49 and 53 s"""
    b = np.asarray(b)
    lo, hi = np.searchsorted(b, a - 53), np.searchsorted(b, a - 49)
    d = np.sort(np.concatenate([x - b[i:j] for x, i, j in zip(a, lo, hi)])) if (hi > lo).any() else np.array([])
    if len(d) < 12:
        return 0, 0.
    end = np.searchsorted(d, d + .012)
    n = end - np.arange(len(d))
    k = int(np.argmax(n))
    rest = n[np.abs(d - d[k]) > .1]
    return (int(n[k]), float(np.median(d[k:end[k]]))) if n[k] >= 12 and (len(rest) == 0 or n[k] >= 2 * rest.max()) else (0, 0.)


def robust(s, y, floor, least, extra=0.):
    keep = np.full(len(s), True)
    for _ in range(3):
        u, v = s[keep], y[keep]
        slope = ((u - u.mean()) * (v - v.mean())).sum() / ((u - u.mean()) ** 2).sum()
        cut = v.mean() - slope * u.mean()
        miss = np.abs(y - cut - slope * s)
        keep = miss < 3 * (1.48 * np.median(miss[keep]) + floor) + extra
        if keep.sum() < least:
            return np.nan, np.nan
    return slope, cut


def prepare(track, echoes, place):
    """time, smoothed bearing (rad), and depth by click where there is an echo"""
    t, b = track.t.to_numpy(), track.b.to_numpy()
    turned = np.concatenate([[b[0]], b[0] + np.cumsum(circle(np.diff(b)))])
    out = {"t": t, "b": np.radians(pd.Series(turned).rolling(15, center=True, min_periods=1).median().to_numpy()), "place": place, "zt": np.array([]), "z": np.array([]), "flat": np.nan}
    if place is None:
        return out
    out["flat"] = flat = place.range.median()
    mid, dep, rng = place.t0.to_numpy() + 30, place.depth.to_numpy(), place.range.to_numpy()
    wait = (np.sqrt(rng ** 2 + (868 + dep) ** 2) - np.sqrt(rng ** 2 + (868 - dep) ** 2)) / 1500
    got = []
    if echoes is not None:
        et, eb, eh = echoes.t.to_numpy(), echoes.b.to_numpy(), echoes.h.to_numpy()
        for x, side, high in zip(t, track.b, track.h):
            far = np.abs(mid - x)
            k = np.flatnonzero(far == far.min())
            k = k[0] if far.min() <= 90 else None
            if k is None:
                continue
            i, j = np.searchsorted(et, [max(x + wait[k] - .04, x + .003), x + wait[k] + .04])
            ok = [n for n in range(i, j) if abs(circle(eb[n] - side)) < 6 and eh[n] > high]
            if ok:
                got.append((x, et[min(ok, key=lambda n: abs(et[n] - x - wait[k]))] - x))
    if got:
        zt, lag = np.array(got).T
        half = 1500 * pd.Series(lag).rolling(5, center=True, min_periods=1).median().to_numpy() / 2          # half the detour: the whale lies on a hyperbola round the lander and its image
        half = np.minimum(half, 868 * np.sqrt(.99))
        out.update(zt=zt, z=half * np.sqrt(1 + flat ** 2 / (868 ** 2 - half ** 2)))
    return out


def near(w, a):
    p = w["place"]
    r = p.range[(p.t0 + 60 > a - 60) & (p.t0 < a + 120)] if p is not None else []
    return float(np.median(r)) if len(r) else np.nan


def measure(w, a, rng):
    v = dict.fromkeys(("side", "rate", "depth", "pace"), np.nan)
    t = w["t"]
    k = (t >= a) & (t < a + 60)
    if k.sum() >= 12 and np.ptp(t[k]) > 42 and 250 < rng < 3500:
        s = robust(t[k] - a, w["b"][k], 1e-6, 8)[0] * rng
        v["side"] = s if abs(s) <= 3.5 else np.nan
    k = (w["zt"] >= a) & (w["zt"] < a + 60)
    if w["flat"] < 3500 and k.sum() >= 12 and np.ptp(w["zt"][k]) >= 36:
        s, c = robust(w["zt"][k] - a - 30, w["z"][k], 0., 10, 1.)
        if abs(s) < 2.5:
            v["rate"], v["depth"] = s, c
    gap = np.diff(t)
    fine = [g for g, last, x in zip(gap[1:], gap[:-1], t[2:]) if a <= x < a + 60 and .35 <= g <= 2 and .35 <= last <= 2 and abs(g - last) < .2 * last]
    if len(fine) >= 5:
        v["pace"] = np.log(np.median(fine))
    return v


def both(folder):
    A, B = lander(folder, "BLE2018-384"), lander(folder, "BLE2019-705")
    start = lambda q: {r: (pd.to_datetime(r, format="%Y%m%dT%H%M%SZ", utc=True) - EPOCH).total_seconds() for r in {k[0] for k in q}}
    sa, sb, found = start(A[0]), start(B[0]), []
    for i, a in A[0].items():
        for j, b in B[0].items():
            if abs(sa[i[0]] - sb[j[0]]) < 1200:
                n, s = lead(a.t.to_numpy(), b.t.to_numpy())
                if n:
                    found.append((n, i, j, s))
    ua, ub, rows, pairs = set(), set(), [], 0
    for n, i, j, s in sorted(found, key=lambda q: -q[0]):
        if (i, j[0]) in ua or (j, i[0]) in ub:
            continue
        ua.add((i, j[0])), ub.add((j, i[0]))
        pairs += 1
        a, b = prepare(A[0][i], A[1].get(i[0]), A[2].get(i)), prepare(B[0][j], B[1].get(j[0]), B[2].get(j))
        for m in range(20):
            x = sa[i[0]] + 60 * m
            ra, rb = near(a, x), near(b, x - s)
            ra, rb = ra if ra == ra else rb, rb if rb == rb else ra
            p, q = measure(a, x, ra), measure(b, x - s, rb)
            rows += [(f, i[0][:8], p[f], q[f], (ra ** 2 + rb ** 2) / 2e6) for f in p if p[f] == p[f] and q[f] == q[f]]
    return pairs, pd.DataFrame(rows, columns=["kind", "day", "a", "b", "r2"])


def error(d, kind):
    """squared error of one minute and its range"""
    x = d.a - d.b
    x = x - x.mean() if kind == "depth" else x
    g = pd.DataFrame({"n": x ** 2 / 2, "d": d.r2 if kind == "side" else 1.}).groupby(d.day.to_numpy()).sum()
    v, size = g.n.sum() / g.d.sum(), len(g)
    pick = np.random.default_rng(99).integers(size, size=(20000, size))
    drawn = g.n.to_numpy()[pick].sum(1) / g.d.to_numpy()[pick].sum(1)
    out = np.log((g.n.sum() - g.n) / (g.d.sum() - g.d))
    wide = {9: 2.2622, 11: 2.2010}[size - 1] * np.sqrt((size - 1) * out.var(ddof=0))
    return v, min(np.quantile(drawn, .025), v * np.exp(-wide)), max(np.quantile(drawn, .975), v * np.exp(wide))


def cap(kind):
    """half the mean squared change between neighbouring minutes of one whale, published table of AMAR384"""
    t = pd.read_csv(X / "forecast/2018-2019.csv.gz")
    t = t[t.recording.str.startswith("AMAR384.") & t[kind].notna()]
    m = t.merge(t.assign(minute=t.minute - 1), on=["recording", "whale", "minute"], suffixes=("", "_next"))
    return (m[kind] - m[kind + "_next"]).pow(2).sum() / 2 / ((m.range ** 2 + m.range_next ** 2).sum() / 2e6 if kind == "side" else len(m)), len(m)


# ------------------------------------------------ the forecasts of T-2331
def forecasts(kind):
    if kind == "pace":
        parts = []
        for n in ("adeon-2018-2020", "northeast-2022"):
            s, w = pd.read_csv(X / f"leaders/series-{n}.csv.gz"), pd.read_csv(X / f"leaders/whales-{n}.csv.gz")
            s = s[(s.n >= 5) & (s.bin < 60)].assign(value=lambda q: np.log(q.interval), minute=lambda q: q.bin // 2)
            s = s.groupby(["recording", "whale", "minute"]).value.mean().reset_index().merge(w[["recording", "whale", "bearing", "station_day"]], on=["recording", "whale"])
            parts.append(s.assign(name=n, site=s.station_day.str[:-8], range=1000.))
        t = pd.concat(parts)
    else:
        t = pd.read_csv(X / "forecast/2018-2019.csv.gz")
        t = t[t[kind].notna() & (t.minute < 30)].assign(value=lambda q: q[kind], name="2018-2019")
        every = pd.read_csv(X / "forecast/2018-2019.csv.gz")
    t["place"] = t["name"] + t.site + t.recording.str.split(".").str[0]
    t["hour"] = when(t.recording.str.split(".").str[1]) / 3600
    t["id"] = t.groupby(["name", "recording", "whale"]).ngroup()
    w = t.groupby("id").agg(place=("place", "first"), hour=("hour", "first"), recording=("recording", "first"), name=("name", "first"), mean=("value", "mean"))
    if kind in ("depth", "pace"):
        usual = {}
        for p, g in w.groupby("place"):
            h, m = g.hour.to_numpy(), g["mean"].to_numpy()
            for i, x in zip(g.index, h):
                k = (h < x - 1e-6) & (h >= x - 720)
                usual[i] = m[k].mean() if k.sum() >= 5 else np.nan
        t["value"] = t.value - t.id.map(usual)
        if kind == "pace":
            t["value"] = t.value.clip(-.7, .7)
        t = t[t.value.notna()]
    # the middle direction of a whale: cut the circle in its largest gap
    def straight(b):
        b = np.asarray(b, float)
        if np.ptp(b) <= 180:
            return b
        s = np.sort(b)
        cut = s[int(np.argmax(np.append(np.diff(s), s[0] + 360 - s[-1])))]
        return np.where(b <= cut, b + 360, b) if cut < s[-1] else b
    t = t.sort_values(["id", "minute"])
    t["bearing"] = np.concatenate([straight(g.bearing) for _, g in t.groupby("id")])
    rows = []
    for rec, g in t.groupby(["name", "recording"]):
        whale = {}
        for i, q in g.groupby("id"):
            whale[i] = {int(m): (v, b, r) for m, v, b, r in zip(q.minute, q.value, q.bearing, q.range)}, np.median(q.bearing)
        def part(i, ms):
            z = [whale[i][0][m] for m in ms if m in whale[i][0]]
            return None if not z else (np.mean([q[0] for q in z]), np.mean([q[1] for q in z]), len(z), sum((q[2] / 1000) ** 2 for q in z))
        for i in whale:
            for m in range(30):
                own, came = part(i, (m - 2, m - 1)), part(i, [q for q in (m + 1, m + 2) if q < 30])
                if own is None or came is None:
                    continue
                mates = [q for j in whale if j != i and abs(circle(whale[j][1] - whale[i][1])) >= 15 for q in [part(j, (m - 2, m - 1))] if q]
                for q in mates:
                    c = np.cos(np.radians(q[1] - came[1])) if kind == "side" else 1.
                    size = (lambda z: z[3] / z[2] ** 2) if kind == "side" else (lambda z: 1 / z[2])
                    rows.append((rec[0] + str(int(w.hour[i] // 168)), rec[1], 1 / len(mates), c * q[0], own[0], came[0], c * c * size(q), size(own)))
    c = pd.DataFrame(rows, columns=["week", "rec", "w", "x", "o", "y", "ex", "eo"])
    c["w"] /= c.groupby("rec").w.transform("sum")
    return c


def planted(c, share, V):
    """percent of the error of the usual that the companion adds, if the whale closes this share of the true gap"""
    z, w = c[["x", "o", "y"]].to_numpy(), c.w.to_numpy()
    V = min(V, (w @ z[:, 0] ** 2) / (w @ c.ex), (w @ z[:, 1] ** 2) / (w @ c.eo))
    week = pd.factorize(c.week)[0]
    seen = np.stack([(z[week == k] * w[week == k, None]).T @ z[week == k] for k in range(week.max() + 1)])
    true = seen.copy()
    true[:, 0, 0] -= V * np.bincount(week, w * c.ex)
    true[:, 1, 1] -= V * np.bincount(week, w * c.eo)
    gap = share * np.array([1., -1.])
    cross = seen[:, :2, 2] + true[:, :2, :2] @ gap
    power = seen[:, 2, 2] + 2 * seen[:, :2, 2] @ gap + np.einsum("i,kij,j", gap, true[:, :2, :2], gap)
    less = 0.
    for k in range(len(seen)):
        rest = np.arange(len(seen)) != k
        S, r = seen[rest][:, :2, :2].sum(0), cross[rest].sum(0)
        full, own = np.linalg.solve(S, r), np.array([0, r[1] / S[1, 1]])
        miss = lambda q: power[k] - 2 * q @ cross[k] + q @ seen[k, :2, :2] @ q
        less += miss(own) - miss(full)
    return 100 * less / power.sum()


if __name__ == "__main__":
    pairs, d = both(sys.argv[1])
    print(f"{pairs} tracks on both landers")
    for kind in UPPER:
        q = d[d.kind == kind]
        v, lo, hi = error(q, kind)
        c, f = forecasts(kind), 2. if kind == "side" else 1.
        print(f"{kind:5s} {len(q)} whale-minutes on {q.day.nunique()} days, one minute wrong by {f * np.sqrt(v):.3g} ({f * np.sqrt(lo):.3g} to {f * np.sqrt(hi):.3g}), {len(c)} forecasts")
        top, n = cap(kind) if kind != "pace" else (np.inf, 0)
        if n:
            print(f"      cap {f * np.sqrt(top):.3g} from {n} pairs of minutes" + (", BROKEN: below the lower end" if top < lo else ""))
        for share, word in ((.2, "a fifth"), (.1, "a tenth")):
            b, say = planted(c, share, lo), []
            for name, q in (("without the cap", hi), ("with the cap", max(lo, min(hi, top))))[:2 if n else 1]:
                a = planted(c, share, q)
                say.append(f"{name} {a:.1f} to {b:.1f}% " + ("STILL EXCLUDED" if a > UPPER[kind] else "COULD HAVE HIDDEN" if b <= UPPER[kind] else "CANNOT TELL"))
            print(f"      {word}: measured gap {planted(c, share, 0.):.1f}%, true gap {planted(c, share, v):.1f}%, found at most {UPPER[kind]}%: " + " | ".join(say))
