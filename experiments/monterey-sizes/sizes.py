"""Can the click pace of a day tell females from large males off Monterey, and would it tell whether both come in the same season?

    python3 sizes.py tags CLICKS                on tagged whales of known size and sex
    python3 sizes.py plant TABLES [PROCESSES]   single trains laid into every day: found as well in winter as in summer?
    python3 sizes.py try CLICKS                 made-up histories of seven and of eleven years: how often would the days tell the truth?

It looks at no train of the sound itself. CLICKS is clall.txt of S429C, every click of tagged whales, by Tiago A. Marques and the tag teams. It has no licence, so nothing of it is here but numbers for whole groups. TABLES is the folder data/BLED of github.com/woestreich/cachalot_seasonal, commit 3b83f194c4
"""

import csv
import pathlib
import sys
from multiprocessing import Pool

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import monterey_pace as m  # noqa: E402  the finder of trains of T-1651, unchanged

FAST, SLOW = 0.6, 0.8  # s, the borders of the paper
LEAST = 20  # trains: a day with fewer is not judged
FEMALE, MALE = 0.9, 0.5  # like a female if at least so many trains are fast, like a large male if at most so many
WINTER = (11, 12, 1, 2, 3, 4)
STEP = 0.025  # change of the distance from one laid click to the next
HOP = 0.001625  # s, the step of the authors' detector


def ticks(t):
    """Seconds as whole steps of the authors' detector, in the ticks of the finder"""
    return np.unique(np.rint(np.rint(np.asarray(t) / HOP) * HOP * m.TICK).astype(np.int64))


def found(t):
    """Trains that count: 20 clicks or more, even, alone, and no machine. Begin, end and median distance"""
    if len(t) < 20:
        return np.empty((0, 3))
    r = m.table(t, m.trains(t))
    return r[m.good(r) & ~m.machines(r)][:, [0, 1, 3]]


def kind(fast, n):
    """1 like a female, 2 like a large male, 3 neither, 0 too few trains"""
    share = np.asarray(fast) / np.maximum(n, 1)
    return np.where(np.asarray(n) < LEAST, 0, np.where(share >= FEMALE, 1, np.where(share <= MALE, 2, 3)))


def tagged(clicks):
    """For each tag its group and all its clicks. Groups as in T-4256: large males have 11 m or more, the small whales less, their sex is mostly unknown"""
    with open(HERE.parent / "pace-of-males/windows.csv") as f:
        group = {r["tag"]: r["group"].split(",")[0] for r in csv.DictReader(f) if r["group"] != "male, Norway, more"}
    times = {k: [] for k, g in group.items() if g in ("female", "male", "small")}
    for part in pd.read_csv(clicks, sep=" ", header=None, skiprows=1, names=["row", "t", "tag", "z"], usecols=["t", "tag"], chunksize=1000000):
        for k, v in part.groupby("tag").t:
            if k in times:
                times[k].append(v.to_numpy(copy=True))
    out = []
    for k, v in times.items():
        t = np.unique(np.concatenate(v))
        out.append((group[k], t - t[0]))
    return out


def rows(t):
    """The rule of the paper, presence.R: six or more intervals in a row that round to the same quarter of a second, 0.5 to 2 s. The intervals of each row"""
    g = np.diff(t)
    q = np.rint(np.where(g < 0.4, np.nan, g) / 0.25) * 0.25
    first = np.flatnonzero(np.r_[True, q[1:] != q[:-1]])
    return [g[a:z] for a, z in zip(first, np.r_[first[1:], len(q)]) if z - a >= 6 and 0.5 <= q[a] <= 2]


def both(x):
    return bool((x < FAST).any() and (x > SLOW).any())


def tags(clicks):
    whales = [(g, t[-1], found(ticks(t)), rows(t[t <= 3600])) for g, t in tagged(clicks)]
    for g in ("female", "male", "small"):
        pace = [r[:, 2] for k, _, r, _ in whales if k == g]
        print(
            f"{g}: {len(pace)} tags, fast {100 * np.mean([(x < FAST).mean() for x in pace]):.0f}% of the trains, between {100 * np.mean([((x >= FAST) & (x <= SLOW)).mean() for x in pace]):.0f}%, slow {100 * np.mean([(x > SLOW).mean() for x in pace]):.0f}%"
        )
        hour = [(both(r[r[:, 1] <= 3600][:, 2]), both(np.array([np.median(i) for i in x])), np.concatenate(x).mean()) for k, long, r, x in whales if k == g and long >= 3600]
        print(
            f"   first hour: fast and slow in {sum(x[1] for x in hour)} of {len(hour)} tags by the paper's rows of six, in {sum(x[0] for x in hour)} by trains of 20 clicks. Mean of all intervals in these rows under 0.6 s in {sum(x[2] < FAST for x in hour)}"
        )
        print(
            f"   pace of a tag, geometric mean of its trains: {np.mean([np.exp(np.log(x).mean()) for x in pace]):.2f} s, from {min(np.exp(np.log(x).mean()) for x in pace):.2f} to {max(np.exp(np.log(x).mean()) for x in pace):.2f}"
        )
        for n in (LEAST, 50):
            c = [np.r_[0, np.cumsum(x < FAST)] for x in pace if len(x) >= n]
            s = np.mean([np.bincount(kind(x[n:] - x[:-n], n), minlength=4)[1:] / (len(x) - n) for x in c], axis=0)
            print(f"   {n} trains in a row, {len(c)} tags: like a female {100 * s[0]:.0f}%, like a large male {100 * s[1]:.0f}%, neither {100 * s[2]:.0f}%")


def tables(folder):
    """Every day but those of 2016, which were made with other settings"""
    return [f for f in sorted(folder.rglob("MARS-*.txt")) if f.name[5:9] != "2016"]


def one_plant(f):
    """Four trains each: fast and slow with 30 clicks, fast and slow of 25 s. One at a time, one click in twenty lost. Found: a train that counts, at this time, within 5% of the pace"""
    t = m.load(f)
    r = np.random.default_rng([1224, int(f.name[5:13])])
    out = [int(f.name[9:11]) in WINTER]
    for low, high, long in ((0.45, FAST, 0), (SLOW, 1.2, 0), (0.45, FAST, 25), (SLOW, 1.2, 25)):
        seen = 0
        for _ in range(4):
            pace = r.uniform(low, high)
            n = int(long / pace) if long else 30
            x = r.uniform(0, 86300) + np.cumsum(pace * np.exp(r.normal(0, STEP, n)))
            near = t[(t >= (x[0] - 60) * m.TICK) & (t <= (x[-1] + 60) * m.TICK)]
            c = found(np.unique(np.r_[near, ticks(x[r.random(n) >= 0.05])]))
            seen += bool(((c[:, 0] < x[-1]) & (c[:, 1] > x[0]) & (np.abs(np.log(c[:, 2] / pace)) < 0.05)).any())
        out.append(seen / 4)
    return out


def made_up(pace, r, females, males, days):
    """Visits of females and of large males at random, each two to five days long. females, males: share of days in winter and in summer. A day has a stretch of 5 to 100 trains of one tag. For each day: its visit, winter, kind"""
    winter = np.arange(days) % 365 < 182
    n, fast = np.zeros(days, int), np.zeros(days, int)
    for g, share in (("female", females), ("male", males)):
        d = 0
        while d < days:
            long = r.integers(2, 6)
            if r.random() >= share[0 if winter[d] else 1] / 3.5:  # a visit has 3.5 days on average
                d += 1
                continue
            x = pace[g][r.integers(len(pace[g]))]
            for i in range(d, min(days, d + long)):
                k = min(len(x), int(np.exp(r.uniform(np.log(5), np.log(100)))))
                a = r.integers(0, len(x) - k + 1)
                n[i], fast[i] = n[i] + k, fast[i] + (x[a : a + k] < FAST).sum()
            d += long
    here = np.flatnonzero(n)
    return np.cumsum(np.r_[True, np.diff(here) > 2]) - 1, winter[here], kind(fast, n)[here], winter.mean()


def verdict(visit, winter, kinds, share, r, times=1000):
    """How many times as often do days like a female come in winter, with 95% limits from drawing visits anew"""
    n = np.zeros((visit.max() + 1, 2))
    np.add.at(n, (visit[kinds == 1], winter[kinds == 1].astype(int)), 1)
    x = r.multinomial(len(n), np.full(len(n), 1 / len(n)), times) @ n
    with np.errstate(divide="ignore", invalid="ignore"):
        low, high = np.nanpercentile(x[:, 1] / x[:, 0] * (1 - share) / share, (2.5, 97.5))
    return "more often in winter" if low > 1.05 else "not more often in winter" if high < 1.2 else "open"


def attempt(clicks, times=300):
    pace = {"female": [], "male": []}
    for g, t in tagged(clicks):
        if g in pace and len(x := found(ticks(t))[:, 2]) >= LEAST:
            pace[g].append(x)
    for years, days in (("seven", 2293), ("eleven", 3799)):
        for title, females, males in (
            ("only males come twice as often in winter", (0.12, 0.12), (0.45, 0.22)),
            ("females do too", (0.18, 0.09), (0.36, 0.18)),
            ("females do too, half as many of them", (0.09, 0.045), (0.45, 0.22)),
        ):
            r = np.random.default_rng(1224)
            said = [verdict(*made_up(pace, r, females, males, days), r) for _ in range(times)]
            print(f"{years} years, {title}: days like a female come", ", ".join(f"{v} {100 * said.count(v) / times:.0f}%" for v in ("more often in winter", "not more often in winter", "open")))


if __name__ == "__main__":
    step, first = sys.argv[1], pathlib.Path(sys.argv[2])
    if step == "tags":
        tags(first)
    elif step == "try":
        attempt(first)
    elif step == "plant":
        with Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 4) as pool:
            q = pd.DataFrame(pool.imap(one_plant, tables(first), chunksize=10), columns=["winter", "fast, 30 clicks", "slow, 30 clicks", "fast, 25 s", "slow, 25 s"])
        q = q.groupby("winter").mean()
        print(pd.DataFrame({"winter": q.loc[True], "summer": q.loc[False], "winter over summer": q.loc[True] / q.loc[False]}).round(3).to_string())
