"""Are the whales of Blake Escarpment heard to buzz more by night than by day? plan-night.md

    python3 night.py hours     minutes of whales by day and by night. Looks at no buzz
    python3 night.py try       made-up buzzes put into these minutes: does the count find what was put in?
    python3 night.py count     the answer, once, after the plan is public

Night: the sun is under the horizon. The two are compared only among like minutes, and the range of error comes from whole dates: the two recorders there lay some 280 m apart and hear the same whales"""

import collections
import datetime as dt
import sys

import numpy as np

import far
import far_depth
from far import HERE, table

KM, DEPTHS = (0, 1.5, 2.5, 9), (0, 400, 600, 9000)
TWICE = 1 / 2, 2
TABLES = HERE.parent / "whale-minutes"
FIT = 70  # %: below it the array does not fit, as in ../../tools/whale-minutes.md


def sun(when, lat, lon):
    """Height of the sun, degrees, to about a quarter of a degree (Astronomical Almanac, low precision)"""
    n = (when - dt.datetime(2000, 1, 1, 12)).total_seconds() / 86400
    g = np.radians(357.528 + .9856003 * n)
    lam = np.radians(280.46 + .9856474 * n + 1.915 * np.sin(g) + .02 * np.sin(2 * g))
    tilt = np.radians(23.439 - 4e-7 * n)
    ra, dec = np.arctan2(np.cos(tilt) * np.sin(lam), np.cos(lam)), np.arcsin(np.sin(tilt) * np.sin(lam))
    turn = np.radians((18.697374558 + 24.06570982441908 * n) * 15 % 360 + lon) - ra
    return np.degrees(np.arcsin(np.sin(np.radians(lat)) * np.sin(dec) + np.cos(np.radians(lat)) * np.cos(dec) * np.cos(turn)))


def start(stamp):
    return dt.datetime.strptime(stamp, "%Y%m%dT%H%M%SZ")


def load():
    """One dictionary of arrays, a value for each minute in which a whale clicks"""
    site = {r["recorder"]: (float(r["latitude"]), float(r["longitude"])) for r in table(TABLES / "recorders.csv") if r["recorder"].startswith("BLE") and r["latitude"]}
    placed = {x[:4]: x[4:] for x in far_depth.minutes(alone=False)}
    others = {(r["recorder"], r["day"]) for r in table(TABLES / "days.csv") if r["kind"] == "other"}
    there = collections.defaultdict(list)
    for r in table(HERE / "tracks.csv"):
        if r["recorder"] in site and not r["same_whale_as"] and (r["recorder"], r["recording"][:8]) not in others:
            there[r["recorder"], r["recording"]].append(r["bearing"])
    out = collections.defaultdict(list)
    where = {}
    for rec in sorted({k[0] for k in there}):
        heard = {r["recording"]: r for r in table(TABLES / "recordings" / f"{rec}.csv.gz")}
        names = {(r["recording"], r["whale"]): r["bearing"] for r in table(TABLES / "whales" / f"{rec}.csv.gz")}
        rows = [(r, names[r["recording"], r["whale"]]) for r in table(TABLES / "minutes" / f"{rec}.csv.gz") if int(r["clicks"]) and r["loud"]]
        rows = [(r, side) for r, side in rows if side in there.get((rec, r["recording"]), ()) and float(heard[r["recording"]]["fit"] or 0) >= FIT]
        loud, noise = np.array([float(r["loud"]) for r, _ in rows]), np.array([float(heard[r["recording"]]["noise"]) for r, _ in rows])
        thirds = [np.searchsorted(np.quantile(v, (1 / 3, 2 / 3)), v) for v in (loud, noise)]
        for q, (r, side) in enumerate(rows):
            stamp, minute = r["recording"], int(r["minute"])
            where[rec, stamp, side, minute] = len(out["recorder"])
            km, depth = placed.get((rec, stamp, side, minute), (np.nan, np.nan))
            alone = all(far.turn(side, x) >= far.ALONE for x in there[rec, stamp] if x != side)
            month = f"{rec} {stamp[:6]}"
            when = start(stamp) + dt.timedelta(minutes=minute + .5)
            for name, value in dict(
                    recorder=rec, recording=stamp, when=when, date=f"{when:%Y%m%d}", whale=f"{rec}_{stamp}_{side}", height=sun(when, *site[rec]), hour=(when.hour + when.minute / 60 + site[rec][1] / 15) % 24, km=km, depth=depth, noise=noise[q], db=loud[q],
                    month=month, loud=f"{month} {thirds[0][q]}", quiet=f"{month} {thirds[1][q]}", nights=f"{rec} {stamp[:8]}",
                    place=f"{month} {thirds[0][q]} {alone} " + ("none" if np.isnan(km) else f"{np.searchsorted(KM, km, side='right')} {np.searchsorted(DEPTHS, depth, side='right')}")).items():
                out[name].append(value)
    out = {k: np.array(v) for k, v in out.items()}
    counted = set()
    out["n"], out["firm"] = np.zeros(len(out["km"])), np.zeros(len(out["km"]))
    for r in table(HERE / "buzzes.csv"):
        i = where.get((r["recorder"], r["buzz"].split("_")[1], r["same_whale_as"] or r["whale"], int(float(r["second_in_recording"]) // 60)))
        if i is not None and r["both_say_buzz"] == "yes" and not set(r["same_sound"].split()) & counted:
            counted.add(r["buzz"])
            out["n"][i] += 1
            out["firm"][i] += r["firm"] == "yes"
    out["night"], out["h"] = out["height"] < 0, np.full(len(out["km"]), 1 / 60)
    first = [start(s) for s in sorted(set(out["recording"][out["recorder"] == "BLE2018-384"]))]
    out["twice"] = np.array([r == "BLE2019-705" and any(abs((start(s) - f).total_seconds()) < 600 for f in first) for r, s in zip(out["recorder"], out["recording"])])
    return out


def draws(date, seed, number):
    names, at = np.unique(date, return_inverse=True)
    rng = np.random.default_rng(seed)
    return len(names), at, np.c_[np.ones(len(names)), np.stack([np.bincount(rng.integers(0, len(names), len(names)), minlength=len(names)) for _ in range(number)], 1)]


def ratio(night, h, n, date, group, seed=5, number=2000):
    """Buzzes in an hour by night for one by day among like minutes, with 95% from whole dates. Each class has a rate of its own, the ratio is the same in all: the one at which as many night buzzes
    are hoped for as were seen"""
    days, at, take = draws(date, seed, number)
    kinds, k = np.unique(group, return_inverse=True)

    def sums(v, some):
        out = np.zeros((len(kinds), days))
        np.add.at(out, (k[some], at[some]), v[some])
        return out @ take
    hn, hd, bn, bd = sums(h, night), sums(h, ~night), sums(n, night), sums(n, ~night)
    both = (hn > 0) & (hd > 0)
    low, high, seen = np.full(number + 1, -6.), np.full(number + 1, 6.), np.where(both, bn, 0).sum(0)
    for _ in range(40):
        q = np.exp((low + high) / 2)
        with np.errstate(divide="ignore", invalid="ignore"):
            hoped = np.where(both, (bn + bd) * q * hn / (q * hn + hd), 0).sum(0)
        low, high = np.where(hoped < seen, (low + high) / 2, low), np.where(hoped < seen, high, (low + high) / 2)
    q = np.exp((low + high) / 2)
    return q[0], *np.percentile(q[1:], (2.5, 97.5))


def verdict(low, high):
    return "more by night" if low > 1 else "more by day" if high < 1 else "neither twice as often" if low > TWICE[0] and high < TWICE[1] else "open"


def hours():
    d = load()
    night, h = d["night"], d["h"]
    print(f"{h.sum():.1f} hours of {len(set(d['whale']))} whales on {len(set(d['date']))} dates: {h[night].sum():.1f} by night, {h[~night].sum():.1f} by day. Dates with both: {len(set(d['date'][night]) & set(d['date'][~night]))}")
    for name, text in (("month", "recorder and month"), ("loud", "and third of the loudness over the noise"), ("place", "and class of distance and depth, alone or not"), ("quiet", "recorder, month and third of the noise"), ("nights", "recorder and date")):
        g = d[name]
        both = np.isin(g, [x for x in set(g) if len(set(night[g == x])) == 2])
        print(f"   {text}: {len(set(g))} classes, {h[both].sum():.1f} h in those with night and day")
    print(f"   minutes with a depth: {np.isfinite(d['depth']).sum()} of {len(h)}. Noise, middle: night {np.median(d['noise'][night]):.1f}, day {np.median(d['noise'][~night]):.1f} dB. In recordings that both recorders made at once: {h[d['twice']].sum():.1f} h of the second")
    print("   by month, night/day:", ", ".join(f"{m[3:]} {h[night & (d['month'] == m)].sum():.1f}/{h[~night & (d['month'] == m)].sum():.1f}" for m in sorted(set(d["month"]))))


def try_():
    d = load()
    night, h, total, rng = d["night"], d["h"], d["n"].sum(), np.random.default_rng(1)  # of the real buzzes only their number is used
    _, at = np.unique(d["date"], return_inverse=True)
    animals, who = np.unique(d["whale"], return_inverse=True)
    good = (d["km"] < 1.5) & (d["depth"] >= 600)
    for true in (1, 1.5, 2, 3):
        said, inside = collections.Counter(), 0
        for k in range(200):
            rate = h * np.where(night, true, 1) * np.where(good, 4.5, 1) * rng.gamma(2, .5, at.max() + 1)[at] * rng.gamma(1, 1, len(animals))[who]
            n = rng.poisson(rate * total / rate.sum()).astype(float)
            _, low, high = ratio(night, h, n, d["date"], d["loud"], k, 300)
            said[verdict(low, high)] += 1
            inside += low <= true <= high
        print(f"{total:.0f} buzzes, by night {true} times as many: " + ", ".join(f"{q} {v}" for q, v in sorted(said.items())) + f" of 200. The range holds the truth in {inside}")


def count():
    d = load()
    night, h, n, date = d["night"], d["h"], d["n"], d["date"]
    every = np.ones(len(h), bool)

    def tell(text, group, k=every, of=n):
        q = ratio(night[k], h[k], of[k], date[k], d[group][k])
        g = d[group]
        both = k & np.isin(g, [x for x in set(g[k]) if len(set(night[k & (g == x)])) == 2])
        print(f"   {text}: {q[0]:.2f} ({q[1]:.2f} to {q[2]:.2f}), {of[both & night].sum():.0f} buzzes in {h[both & night].sum():.0f} h by night, {of[both & ~night].sum():.0f} in {h[both & ~night].sum():.0f} h by day")
        return q
    print("Buzzes heard in an hour by night for each one by day")
    print("VERDICT:", verdict(*tell("PLANNED, like recorder, month and loudness over the noise", "loud")[1:]))
    tell("like recorder and month only", "month")
    tell("like loudness, distance and depth, alone or not", "place")
    print("Checks")
    tell("like noise", "quiet")
    tell("firm buzzes only", "loud", of=d["firm"])
    tell("same recorder and date", "nights")
    tell("without the second recorder where both recorded at once", "loud", ~d["twice"])
    tell("without twilight, the sun within 6 degrees of the horizon", "loud", np.abs(d["height"]) > 6)
    v = np.where(night, "night", "day")
    by = {x: n[(date == x)].sum() for x in set(date)}
    tell("without the date with the most", "loud", date != max(by, key=by.get))
    print("Depth of the whales, middle of the minutes with a depth, difference by night within recorder and month, m")
    days, at, take = draws(date, 5, 500)
    placed = np.isfinite(d["depth"])
    out = []
    for j in range(take.shape[1]):
        w, diff, weight = take[at, j] * placed, 0, 0
        for m in set(d["month"]):
            a, b = ((d["month"] == m) & s & (w > 0) for s in (night, ~night))
            if a.sum() and b.sum():
                size = min(w[a].sum(), w[b].sum())
                diff, weight = diff + size * (middle(d["depth"][a], w[a]) - middle(d["depth"][b], w[b])), weight + size
        out.append(diff / weight)
    print(f"   {out[0]:+.0f} m ({np.percentile(out[1:], 2.5):+.0f} to {np.percentile(out[1:], 97.5):+.0f}); all minutes together: " + ", ".join(f"{x} {np.median(d['depth'][placed & (v == x)]):.0f} m" for x in ("night", "day")))
    print("By the hour of the sun, no vote: hours of following, buzzes, in an hour")
    for a in range(0, 24, 3):
        k = (d["hour"] >= a) & (d["hour"] < a + 3)
        print(f"   {a:02d} to {a + 3:02d}: {h[k].sum():.1f} h, {n[k].sum():.0f}, {n[k].sum() / h[k].sum():.1f}")


def middle(x, w):
    o = np.argsort(x)
    return x[o][np.searchsorted(np.cumsum(w[o]), w.sum() / 2)]


if __name__ == "__main__":
    {"hours": hours, "try": try_, "count": count}[sys.argv[1]]()
