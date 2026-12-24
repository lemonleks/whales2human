"""What does the rule say when sperm whales react, and when they do not? Made-up encounters in real sperm whale minutes.

python3 worlds.py TABLE NAME ENCOUNTERS REPEATS   one line, as in worlds.txt
python3 worlds.py TABLE names                     the worlds

TABLE is clicks_soldeg.csv (S470O), the sperm whale clicks off Monterey from 2015 to 2022. It is used on its own: no real killer whales come in.
"""

import csv
import datetime
import sys

import numpy as np

import silence as s

DAY = 1440


class Record:
    """The minutes in which sperm whales clicked: three clicks or more, and two minutes on either side."""

    def __init__(self, table):
        with open(table) as f:
            times = [datetime.datetime.fromisoformat(r["time"]).replace(tzinfo=datetime.UTC).timestamp() for r in csv.DictReader(f)]
        minute = np.floor(np.array(times) / 60).astype(np.int64)
        self.first = minute.min() // DAY * DAY
        count = np.bincount(minute - self.first)
        self.n = len(count) // DAY * DAY
        self.on = np.convolve(count[: self.n] >= 3, np.ones(5), "same") > 0
        self.run = np.r_[0, np.cumsum(self.on)]
        self.all = np.arange(20 * DAY, self.n - 20 * DAY)  # where encounters may begin
        last = np.maximum.accumulate(np.where(self.on, np.arange(self.n), -(10**9)))
        self.since = np.arange(self.n) - 1 - np.r_[-(10**9), last[:-1]]  # minutes since the last whale minute
        self.here = self.sum(self.all - 180, self.all) > 0  # sperm whales in the last three hours

    def sum(self, a, b):
        return self.run[np.clip(b, 0, self.n)] - self.run[np.clip(a, 0, self.n)]


def worlds(r):
    """Name and settings of every world, see `world`."""
    t = r.all
    month = (np.datetime64("1970-01-01") + ((t + r.first) // DAY).astype("timedelta64[D]")).astype("datetime64[M]").astype(int) % 12 + 1

    def pause(gap, before):  # no whale minute for `gap` minutes, but some in the time before that
        return t[(r.sum(t - gap - 1, t) == 0) & (r.sum(t - gap - before, t - gap) > 0)]

    there = {"where": t[r.here], "alone": True, "sharp": True}
    return {
        "nothing": {},
        "killer whales in April, May, September and October only": {"where": t[np.isin(month, (4, 5, 9, 10))]},
        "calls after 3 silent hours": {"where": pause(180, 10**6)},
        "calls after 30 silent minutes, clicking before": {"where": pause(30, 60)},
        "calls after 10 silent minutes, clicking before": {"where": pause(10, 30)},
        "weeks with few whales": {"where": t[r.sum(t - 3 * DAY, t + 4 * DAY) / (7 * DAY) < 0.01]},
        "a day with whales turns quiet": {"where": t[(r.sum(t - DAY, t) >= 60) & (r.sum(t, t + DAY) < 20)]},
        "half the encounters 6 dB louder": {"noise": 6.0},
        "half the encounters 2.5 dB louder": {"noise": 2.5},
        "clicks hide a fifth of the calls": {"hide": 0.2},
        "clicks hide half of the calls": {"hide": 0.5},
        "clicks hide all calls": {"hide": 1.0},
        "silent": {"left": 0.0},
        "silent from 45 min before the first call": {"left": 0.0, "lead": 45},
        "silent for one hour": {"left": 0.0, "only": 60},
        "silent for 15 min": {"left": 0.0, "only": 15},
        "half as active": {"left": 0.5},
        "half of them silent": {"left": 0.0, "react": 0.5},
        "alone, whales there": there,
        "alone, calls 2 minutes after the last click": there | {"where": t[(r.since[t] == 2) & r.here]},
        "alone, calls 30 minutes after the last click": there | {"where": t[(r.since[t] == 30) & r.here]},
        "alone, whales there, always 2.5 dB louder": there | {"noise": 2.5, "noisy": 1.0},
        "alone, whales there, always 6 dB louder for 29 minutes": there | {"noise": 6.0, "noisy": 1.0, "brief": 29},
        "alone, whales there, half of them silent for an hour": there | {"left": 0.0, "only": 60, "react": 0.5},
        "alone, whales there, a fifth of them silent for an hour": there | {"left": 0.0, "only": 60, "react": 0.2},
        "alone, silent for 5 minutes": there | {"left": 0.0, "only": 5},
        "alone, whales there, clicks hide a fifth of the calls": {"where": t[r.here], "alone": True, "hide": 0.2},
        "alone, whales there, clicks hide half of the calls": {"where": t[r.here], "alone": True, "hide": 0.5},
    }


def starts(r, rng, k, where, alone):
    """k minutes out of `where`: in visits of one to three encounters on following days, or each at least four days from the others."""
    out = []
    if alone:
        for t in rng.permutation(where[::7]):
            if all(abs(t - u) >= 4 * DAY for u in out):
                out.append(int(t))
            if len(out) == k:
                break
        return out
    while len(out) < k:
        t = int(rng.choice(where))
        out.append(t)
        for j in range(rng.integers(0, 3)):
            u = t + (j + 1) * DAY + int(rng.integers(-300, 300))
            if len(out) < k and u < r.n - 20 * DAY:
                out.append(u if where is r.all else int(where[np.argmin(np.abs(where - u))]))
    return out


def world(r, rng, k, where=None, alone=False, sharp=False, left=1.0, lead=0, only=None, react=1.0, noise=0.0, noisy=0.5, brief=None, hide=0.0):
    """The arrays of silence.py for a record with k encounters.

    where, alone   where encounters may begin, and whether each stands alone
    sharp          the third alarm comes 10 s after the first
    left           share of the whale minutes that stay when sperm whales react, in a share `react` of the encounters
    lead, only     the reaction begins so many minutes before the first call, and lasts so many minutes instead of the encounter and half an hour
    noise          dB more during a share `noisy` of the encounters, for `brief` minutes or as long as they last. 3 dB more hide 30% of the whale minutes, here and everywhere
    hide           share of the calls that a whale minute swallows
    """
    background = np.repeat(rng.normal(0, 1.2, r.n // 180 + 1), 180)[: r.n] + rng.normal(0, 0.5, r.n)
    alarms, silent = [], []
    for t in starts(r, rng, k, r.all if where is None else where, alone):
        long = np.exp(rng.uniform(np.log(17), np.log(430)))  # minutes from the first alarm to the last
        end = int(long * s.TICK)
        others = rng.integers(0, end, rng.integers(3, 40))
        alarms.append(t * s.TICK + np.sort(np.r_[0, end, [1, 2] if sharp else [], others]).astype(int))
        if left < 1 and rng.random() < react:
            silent.append(slice(max(0, t - lead), int(t + (only or long + 30))))
        if noise and rng.random() < noisy:
            background[t - 10 : int(t + (brief or long + 30))] += noise
    whale = r.on & (rng.random(r.n) < np.clip(0.8 * 0.7 ** (background / 3), 0, 1))
    for w in silent:
        whale[w] &= rng.random(len(whale[w])) < left
    alarms = np.unique(np.concatenate(alarms))
    if hide:
        alarms = alarms[~(r.on[alarms // s.TICK] & (rng.random(len(alarms)) < hide))]
    nobody = np.zeros(0, int)
    return {
        "whale": whale.astype(np.int8),
        "laid": np.ones(r.n, np.int8),
        "noise": np.rint((background - 100) * 10).astype(np.int16),
        "orca_call": alarms,
        "dolphin_call": nobody,
        "ship_noise": nobody,
    }


if __name__ == "__main__":
    if len(sys.argv) not in (3, 5):
        sys.exit(__doc__)
    record = Record(sys.argv[1])
    if sys.argv[2] == "names":
        sys.exit("\n".join(worlds(record)))
    name, k, repeats = sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    got = [s.verdict(s.Minutes(world(record, np.random.default_rng([i, k]), k, **worlds(record)[name])), say=lambda x: None) for i in range(repeats)]
    line = f"{name}, {k} encounters:"
    for q in s.QUESTIONS:
        said, ok = [s.answer(g[q]) for g in got], [g[q] for g in got if g[q]]
        count, ratio = (np.median([x[v] for x in ok]) if ok else np.nan for v in ("encounters", "ratio"))
        line += f" | {q}: {count:.0f}, ratio {ratio:.2f}, " + ", ".join(f"{word} {said.count(word)}" for word in ("yes", "no", "undecided", "too few"))
    print(line + f" of {repeats}", flush=True)
