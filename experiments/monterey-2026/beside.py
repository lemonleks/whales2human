"""What is told beside the four counts off Monterey on days of 2016 and of 2023 to 2026. The rules of the four plans stay as they are. Why each of these is told stands in plan.md

    python3 beside.py settings SCAN TABLES DAYS.txt     is each table what ../monterey-2016/tables.py makes of the scan of this day? Before anything is counted. Writes the digests, DAYS.sha256, into the folder from which it is called
    python3 beside.py pace new-pace.csv                 winter over summer within each hydrophone and in each year, and without each single visit
    python3 beside.py lengths TABLES OUT                the first rule of the lengths with the hydrophones apart
    python3 beside.py quiet TABLES new-pace.csv         other loud sounds of each hydrophone, on days without even trains
    python3 beside.py stay TABLES OUT                   the two shares of the stay with other choices
    python3 beside.py drift                             made-up males that stay and whose time between pulses wanders from day to day
    python3 beside.py days SCAN                         2024 less 2023 without each four weeks, the noise of the pairs, and rows that keep the beat of a clock left out

TABLES, OUT and new-pace.csv as in ../monterey-lengths/lengths.py and ../monterey-sizes/pace.py, SCAN is a folder of ../monterey-2016/scan.py.
"""

import contextlib
import hashlib
import io
import os
import pathlib
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
for folder in ("monterey-sizes", "monterey-lengths", "monterey-stay", "monterey-2016", "monterey-days"):
    sys.path.insert(0, str(HERE.parent / folder))
SECOND = "2025"  # of the new days those before are from the hydrophone that was taken out in August 2024, the others from the one of April 2025
STRETCHES, ON_DAYS, WARN = 60, 20, 5  # the least that the control with other loud sounds needs, and from how many percent it warns


def silent(f, *a):
    with contextlib.redirect_stdout(io.StringIO()):
        return f(*a)


# ---- before anything is counted


def settings(scan, folder, days):
    import stay
    import tables

    out, lines = pathlib.Path.cwd() / f"{days.stem}.sha256", []
    if out.exists():
        raise SystemExit(f"{out} is there already")
    days = days.read_text().split()
    for d, f in zip(days, stay.tables(folder, days)):
        raw = f.read_bytes()
        with np.load(scan / f"{d}.npz") as z:
            if raw != tables.table(z).encode():
                raise SystemExit(f"the table of {d} is not what the scan of this day gives. Nothing may be counted")
        lines.append(f"{hashlib.sha256(raw).hexdigest()}  {f.relative_to(folder)}\n")
    out.write_text("".join(lines))
    print(f"{len(lines):,} tables, each byte for byte what tables.py makes of the scan of its day. Their digests are in {out.name}")


# ---- pace


def within(v, r, times=10000):
    """Winter over summer within each hydrophone, together: each weighs winter x summer / (winter + summer) visits, the same in every drawing. None if a hydrophone lacks a season"""
    now, drawn, weight = [], [], []
    for second in (False, True):
        x = v[(v["first"] > SECOND) == second]
        w, s = x.log[x.winter].to_numpy(), x.log[~x.winter].to_numpy()
        if not (len(w) and len(s)):
            return None
        now.append(w.mean() - s.mean())
        drawn.append(r.choice(w, (times, len(w))).mean(axis=1) - r.choice(s, (times, len(s))).mean(axis=1))
        weight.append(len(w) * len(s) / (len(w) + len(s)))
    weight = np.array(weight) / sum(weight)
    d = weight @ np.array(drawn)
    return np.exp(weight @ now), *np.exp(np.percentile(d, (2.5, 97.5))), int((d < 0).sum())


def pace(path):
    import pace as p

    v = p.visits(pd.read_csv(path))
    said, x = p.compare(v, "All, as in the count"), within(v, np.random.default_rng(1230))
    print(f"within each of the two hydrophones, together: {x[0]:.3f} (95% limits {x[1]:.3f} to {x[2]:.3f}), {x[3]:,} of 10,000 drawings below 1" if x else "one hydrophone has no visit in one season: no comparison within the hydrophones")
    for title, a, b in (("May 2023 to April 2024", "2023-05-01", "2024-05-01"), ("May 2025 to April 2026", "2025-05-01", "2026-05-01")):
        k = v[(v["first"] >= a) & (v["first"] < b)]
        p.compare(k, title) if k.winter.nunique() == 2 else print(f"{title}: one season has no visit")
    other = {v["first"][i]: k for i in v.index if (k := silent(p.compare, v.drop(i), "")) != said}
    days = pd.read_csv(path).query("trains > 0").sort_values("date")
    days["visit"] = np.cumsum(np.r_[True, np.diff((pd.to_datetime(days.date) - pd.Timestamp("2015-01-01")).dt.days) > 2])  # as in pace.py
    slow = days[days.visit.isin(v.index[v.log > np.log(1.2)])]
    print(f"the {slow.visit.nunique()} visits slower than 1.2 s have {slow.trains.sum()} trains on {len(slow)} days")
    print(f"by the rule: {said}. Without one of the {len(v)} visits it would be something else {len(other)} times: {other or 'never'}")


# ---- lengths


def apart(q, r, times=1000):
    """Rule 1 with a sharper chance: the spacings change places within the season AND the hydrophone. A false spacing that a hydrophone gives to all its trains would then be as common by chance. One that changes from day to day would not"""
    import lengths as l

    s = q[q.spacing >= l.LARGE]
    for title, k in (("winter", s.winter), ("summer", ~s.winter)):
        day, y, h = s.date[k].to_numpy(), s.spacing[k].to_numpy(), (s.date[k] > SECOND).to_numpy()
        same, n = l.alike(day, y)
        chance = []
        for _ in range(times):
            x = y.copy()
            for g in (h, ~h):
                x[g] = r.permutation(y[g])
            chance.append(l.alike(day, x)[0])
        top = np.percentile(chance, 97.5)
        print(f"{title}: two large spacings of one day alike in {100 * same:.0f}% ({n} days). If they change places within the hydrophone, too: {100 * np.mean(chance):.0f}%, at most {100 * top:.0f}%. {'Above it' if same > top else 'Not above it'}")
        for name, g in (("until August 2024", ~h), ("from April 2025", h)):
            print(f"   {name}: {g.sum()} trains with {l.LARGE} ms or more on {len(set(day[g]))} days, median {np.median(y[g]) if g.any() else np.nan:.2f} ms")


def lengths(folder, out):
    import lengths as l

    apart(l.read(l.listed(folder, "2023-01-01", "2026-12-01"), out), np.random.default_rng(1230))


def control(k, clicks, large):
    """What the control says. k: quiet.csv of one hydrophone"""
    k = k[k.loud_sounds >= clicks]
    days, big = k.date.nunique(), k.spacing_ms >= large
    if len(k) < STRETCHES or days < ON_DAYS:
        return f"{len(k)} stretches on {days} days are too few for a control ({STRETCHES} on {ON_DAYS} are asked)"
    return f"{big.sum()} of {len(k)} stretches, on {k.date[big].nunique()} of {days} days, have {large} ms or more: {'A WARNING, more than' if 100 * big.mean() > WARN else 'not more than'} {WARN}%"


def quiet(folder, path):
    import lengths as l

    q, folder = pd.read_csv(path), folder.resolve()
    for name, k in (("until-2024", q.date < SECOND), ("from-2025", q.date > SECOND)):
        here = pathlib.Path.cwd() / f"quiet-{name}"
        here.mkdir(exist_ok=True)
        q[k].assign(yn=(q.trains[k] > 0).astype(int))[["date", "yn"]].to_csv(here / "presence.csv", index=False)
        os.chdir(here)
        l.quiet(l.listed(folder, q.date[k].min(), q.date[k].max()), here)
        os.chdir(here.parent)
        print(f"{name.replace('-', ' ')}: {control(pd.read_csv(here / 'quiet.csv'), l.CLICKS, l.LARGE)}")


# ---- stay


def matched(t):
    """The pairs, with only those of one season for the differences between two whales. They are of one hydrophone already"""
    import stay as s

    p, winter = s.Pairs(t), t.date.str[5:7].astype(int).isin([11, 12, 1, 2, 3, 4]).to_numpy()
    k, off, w, n = p.steps[s.FAR]
    ok = winter[p.i[k]] == winter[p.j[k]]
    p.steps[s.FAR] = k[ok], off[ok], w[ok], n
    return p


def others(t, draws=2000):
    import stay as s

    def shares(title, p):
        now, (low, high) = p.answer(s.RULES), p.limits(s.RULES, draws)
        held = p.rules(low, high)
        print(f"   {title}: " + ", ".join(f"{100 * now[k][0]:.0f}% ({100 * low[k]:.0f} to {100 * high[k]:.0f}), {'held' if held[k] else 'open'}" for k in (0, 1)), flush=True)

    print("share that fits the narrow part of the model 6 to 18 hours and 48 to 120 hours apart (95% limits)")
    shares("as in the rule", s.Pairs(t))
    shares("two whales of one season only", matched(t))
    big = t.cluster.value_counts().idxmax()
    x = t[t.cluster != big].reset_index(drop=True)
    shares(f"without the largest cluster, {int((t.cluster == big).sum())} of {len(t)} trains", s.Pairs(x.assign(cluster=s.clusters(x.day))))
    before, s.OWN = s.OWN, np.linspace(0.02, 0.30, 29)
    shares("the narrow part up to 0.30 ms wide", s.Pairs(t))
    s.OWN = before


def stay(folder, out):
    import lengths as l
    import stay as s

    q = l.read(s.tables(folder, s.new()), out)
    others(s.large(q.date, q.begin, q.spacing))


def wander(x, who, step, r):
    """The time between the pulses of each male makes a step at every midnight, up or down. A train that comes under 7 ms is lost, as it would be in the count"""
    import stay as s

    walk = {w: np.r_[0, np.cumsum(r.normal(0, step, 60))] for w in np.unique(who)}
    ms = x.ms + [walk[w][d - x.day[who == w].min()] for w, d in zip(who, x.day)]
    x, who = x.assign(ms=ms)[ms >= s.LARGE].reset_index(drop=True), who[ms >= s.LARGE]
    return x.assign(cluster=s.clusters(x.day)), who


def drift(histories=40, draws=200):
    """Made-up males as in stay.py, each heard for one or two weeks. How often do the rules hold although it is one male?"""
    import stay as s

    t, r = s.known(), np.random.default_rng(1230)
    lengths = t.ms[np.r_[True, np.diff(t.day) > 0]].to_numpy()
    for days in (7, 14):
        for step in (0, 0.05, 0.1, 0.2, 0.3):
            found, held, true = (np.empty((histories, 2)) for _ in range(3))
            for n in range(histories):
                x, who = wander(*s.made(lengths, days, r, lift=False), step, r)
                p = s.Pairs(x)
                found[n], held[n] = p.answer(s.RULES)[:, 0], p.rules(*p.limits(s.RULES, draws))
                true[n] = [w @ (who[p.i[k]] == who[p.j[k]]) / w.sum() if len(k) else np.nan for k, _, w, _ in (p.steps[q] for q in s.RULES)]
            a, b, c = np.nanmean(found, axis=0), held.mean(axis=0), np.nanmean(true, axis=0)
            print(
                f"heard for {days} days, step of {step} ms a day: 6 to 18 hours {c[0]:.0%} in truth, {a[0]:.0%} found, rule 1 holds in {b[0]:.0%}; 2 to 5 days {c[1]:.0%} in truth, {a[1]:.0%} found, rule 2 holds in {b[1]:.0%}; both in {held.all(axis=1).mean():.0%}",
                flush=True,
            )


# ---- days


def fewer(up, dates):
    """Points for 2024 over 2023 without each row of 28 days of the calendar from 1 February to 31 July, whether all its dates count or not: the lowest and the highest, and the first day of the row"""
    n = pd.to_datetime("2023-" + pd.Series(dates)).dt.dayofyear.to_numpy()
    p = [(100 * up[k].mean(), (pd.Timestamp("2022-12-31") + pd.Timedelta(days=a)).strftime("%d %B")) for a in range(32, 186) if (k := (n < a) | (n >= a + 28)).any()]
    return min(p), max(p)


def days(scan):
    import clocks
    import days as y
    import detector as d

    n = pd.read_csv(y.HERE / "effort.csv", index_col="date").stretches
    dates = [x for x in y.DATES if min(n[f"2023-{x}"], n[f"2024-{x}"]) >= y.FULL]
    month = np.array([x[:2] for x in dates])
    if y.verdict([0] * len(y.MONTHS), [(month == m).sum() for m in y.MONTHS]) is None:
        raise SystemExit("too few pairs, as in the count. No finds were opened")
    rows = []
    for x in dates:
        two = []
        for year in (2023, 2024):
            q = np.load(scan / f"{year}-{x}.npz")
            t = d.begin(np.sort(q["NEW_start"]), d.NEW)
            r, ticks = clocks.judge(t)[:2]
            two.append((int(d.whales(t) > 0), int(r > ticks), float(np.median(q["NEW_noise"][q["NEW_noise"] > -29]))))
        rows.append(np.subtract(two[1], two[0]))
    a = np.array(rows, float)
    up = [int(a[month == m, 0].sum()) for m in y.MONTHS]
    print(f"{len(dates)} pairs: 2024 less 2023 {100 * a[:, 0].mean():+.2f} points, asked are +{y.LINE}. Higher in {sum(x > 0 for x in up)} months, asked are {y.MONTHS_UP}")
    low, high = fewer(a[:, 0], dates)
    print(f"points without any 28 days in a row: lowest {low[0]:+.2f}, without those from {low[1]}, highest {high[0]:+.2f}, without those from {high[1]}")
    print(f"rows that keep the beat of a clock left out: {100 * a[:, 1].mean():+.2f} points")
    print("noise of 2024 less 2023, median of the day, mean of the month in dB: " + ", ".join(f"{m} {a[month == m, 2].mean():+.1f}" for m in y.MONTHS))
    for title, k in (("quieter", a[:, 2] < 0), ("noisier", a[:, 2] > 0), ("as noisy", a[:, 2] == 0)):
        print(f"   pairs on which 2024 was {title}: {k.sum()}, {100 * a[k, 0].mean() if k.any() else np.nan:+.1f} points")


if __name__ == "__main__":
    {f.__name__: f for f in (settings, pace, lengths, quiet, stay, drift, days)}[sys.argv[1]](*map(pathlib.Path, sys.argv[2:]))
