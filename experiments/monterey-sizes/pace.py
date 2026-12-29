"""Are the trains of clicks off Monterey faster in winter than in summer?

    python3 pace.py old TABLES pace-days.csv [PROCESSES]   the years 2015 to 2022 without 2016, which was made with other settings
    python3 pace.py new TABLES new-pace.csv [PROCESSES]    the test on the days of new-days.txt, once. The rule is in plan-pace.md
    python3 pace.py power                                  how often the rule would say what, if the new years are like the old ones, from pace-days.csv

TABLES is the folder data/BLED of github.com/woestreich/cachalot_seasonal, commit 3b83f194c4, or a folder with tables of the new days made with the same settings. The pace is the time from click to click: the median within a train of 20 even clicks or more, then geometric means of the trains of a day, of the days of a visit and of the visits of a season, each with one vote. Days with trains at most two days apart are one visit. It belongs to winter if most of its days with trains lie in November to April.
"""

import pathlib
import sys
from multiprocessing import Pool

import numpy as np
import pandas as pd

import sizes as z

HERE = pathlib.Path(__file__).resolve().parent


def one(f):
    p = z.found(z.m.load(f))[:, 2]
    return f"{f.name[5:9]}-{f.name[9:11]}-{f.name[11:13]}", len(p), round(float(np.exp(np.log(p).mean())), 3) if len(p) else None


def visits(q):
    """One row for each visit: its first day, log pace, winter"""
    here = q[q.trains > 0].sort_values("date")
    day = (pd.to_datetime(here.date) - pd.Timestamp("2015-01-01")).dt.days
    here = here.assign(visit=np.cumsum(np.r_[True, np.diff(day) > 2]), winter=here.date.str[5:7].astype(int).isin(z.WINTER), log=np.log(here.pace))
    v = here.groupby("visit").agg(first=("date", "first"), days=("date", "size"), log=("log", "mean"), winter=("winter", "mean"))
    return v.assign(winter=v.winter > 0.5)


def compare(v, title, times=10000):
    """Winter over summer, and how many of 10,000 drawings of the visits, within each season, are below 1"""
    w, s = v.log[v.winter].to_numpy(), v.log[~v.winter].to_numpy()
    r = np.random.default_rng(1230)
    d = r.choice(w, (times, len(w))).mean(axis=1) - r.choice(s, (times, len(s))).mean(axis=1)
    x = np.exp(w.mean() - s.mean())
    below = int((d < 0).sum())
    print(
        f"{title}: {len(w)} visits in winter and {len(s)} in summer, {np.exp(w.mean()):.2f} and {np.exp(s.mean()):.2f} s, winter over summer {x:.3f} (95% limits {np.exp(np.percentile(d, 2.5)):.3f} to {np.exp(np.percentile(d, 97.5)):.3f}), {below:,} of {times:,} drawings below 1"
    )
    return "held" if x < 1 and below >= 9500 else "not held" if x >= 1 else "open"


def slow_visits(v):
    slow = v.log > np.log(1.2)
    print(f"visits slower than 1.2 s: {(slow & v.winter).sum()} in winter, {(slow & ~v.winter).sum()} in summer")
    compare(v[~slow], "Without them")


def power(times=2000):
    """Visits drawn from the old ones, as many as the new days would bring, and the rule with 1,000 drawings each. Then the same with the old difference taken out of the summer"""
    q = pd.read_csv(HERE / "pace-days.csv")
    v, new = visits(q), pd.Series((HERE / "new-days.txt").read_text().split())
    r = np.random.default_rng(1230)
    old = [v.log[v.winter].to_numpy(), v.log[~v.winter].to_numpy()]
    share = [k.mean() for k in (q.date.str[5:7].astype(int).isin(z.WINTER), new.str[5:7].astype(int).isin(z.WINTER))]
    n = [round(len(x) * len(new) * b / (len(q) * a)) for x, a, b in zip(old, (share[0], 1 - share[0]), (share[1], 1 - share[1]))]
    print(f"visits to expect: {n[0]} in winter and {n[1]} in summer")
    for title, move in (("like the old years", 0), ("no difference between the seasons", old[0].mean() - old[1].mean())):
        said = {"held": 0, "open": 0, "not held": 0}
        for _ in range(times):
            w, s = r.choice(old[0], n[0]), r.choice(old[1] + move, n[1])
            below = (r.choice(w, (1000, n[0])).mean(axis=1) < r.choice(s, (1000, n[1])).mean(axis=1)).mean()
            x = w.mean() - s.mean()
            said["held" if x < 0 and below >= 0.95 else "not held" if x >= 0 else "open"] += 1
        print(f"{title}: " + ", ".join(f"{k} {100 * c / times:.0f}%" for k, c in said.items()))


if __name__ == "__main__":
    if sys.argv[1] == "power":
        sys.exit(power())
    files = z.tables(pathlib.Path(sys.argv[2]))
    if sys.argv[1] == "new":
        days = sorted((HERE / "new-days.txt").read_text().split())
        files = [f for f in files if f"{f.name[5:9]}-{f.name[9:11]}-{f.name[11:13]}" in set(days)]
        have = sorted(f"{f.name[5:9]}-{f.name[9:11]}-{f.name[11:13]}" for f in files)
        if have != days:  # every day once
            raise SystemExit(f"{len(set(have))} of {len(days)} days are there in {len(have)} tables, nothing is told")
    with Pool(int(sys.argv[4]) if len(sys.argv) > 4 else 4) as pool:
        q = pd.DataFrame(pool.imap(one, files, chunksize=10), columns=["date", "trains", "pace"])
    q.to_csv(sys.argv[3], index=False)
    v = visits(q)
    winter = q.date.str[5:7].astype(int).isin(z.WINTER)
    print(f"{len(q):,} days, {int(q.trains.sum()):,} trains. Days with trains: {100 * (q.trains[winter] > 0).mean():.0f}% in winter, {100 * (q.trains[~winter] > 0).mean():.0f}% in summer")
    said = compare(v, "All")
    if sys.argv[1] == "new":
        print("BY THE RULE:", said)
        compare(v[v["first"] < "2025"], "Instrument until August 2024")
        compare(v[v["first"] > "2025"], "Instrument from April 2025")
        compare(pd.concat([visits(pd.read_csv(HERE / "pace-days.csv")), v]), "Old and new years together")
        slow_visits(v)
    else:
        compare(v[v["first"] < "2017-06-13"], "First hydrophone")
        compare(v[v["first"] >= "2017-06-13"], "Second hydrophone")
        slow_visits(v)
        year = v["first"].str[:4].astype(int) - (v["first"].str[5:7].astype(int) < 5)
        for y in range(2017, 2022):
            x = v[year == y]
            print(f"   May {y} to April {y + 1}: {np.exp(x.log[x.winter].mean() - x.log[~x.winter].mean()):.2f}")
