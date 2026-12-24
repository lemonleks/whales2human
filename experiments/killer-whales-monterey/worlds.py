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
# The seven encounters of the development months: minutes from the first alarm in the three hours before a call was certain to the one that made it
# certain (at least 1), minutes from the first alarm to the last one, and how many there were
SHAPES = (1, 110, 218), (81, 164, 161), (3, 17, 29), (1, 440, 94), (41, 218, 143), (42, 48, 6), (4, 34, 13)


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

    past, recent = r.sum(t - 180, t), r.sum(t - 30, t)
    fading = t[(past >= 45) & (recent >= 1) & (recent <= 7) & (r.since[t] >= 5)]  # whales clicked a lot, and are about to stop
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
        "clicks hide 60% of the calls": {"hide": 0.6},
        "five calls each, clicks hide 5% of them": {"five": True, "hide": 0.05},
        "five calls each, clicks hide 10% of them": {"five": True, "hide": 0.1},
        "five calls each, clicks hide a fifth of them": {"five": True, "hide": 0.2},
        "five calls each, clicks hide 30% of them": {"five": True, "hide": 0.3},
        "five calls each, clicks hide half of them": {"five": True, "hide": 0.5},
        "humpback whales sing for days and hide a fifth of the clicks": {"song": 0.2},
        "killer whales in winter only, sperm whales heard half as well then": {"where": t[np.isin(month, (11, 12, 1, 2))], "winter": 0.5},
        "something hides a sixth of the clicks, real and laid": {"faint": 0.17},
        "something hides two thirds of the clicks, real and laid": {"faint": 0.65},
        "all encounters on 60 following days": {"days": 60},
        "all encounters on 60 following days, half as active": {"days": 60, "left": 0.5},
        "silent": {"left": 0.0},
        "silent from 45 min before the first call": {"left": 0.0, "lead": 45},
        "silent for one hour": {"left": 0.0, "only": 60},
        "silent for 15 min": {"left": 0.0, "only": 15},
        "silent for one hour, five calls 12 min apart": {"left": 0.0, "only": 60, "five": True},
        "half as active": {"left": 0.5},
        "half of them silent": {"left": 0.0, "react": 0.5},
        "half of them half as active": {"left": 0.5, "react": 0.5},
        "silent for one hour, humpback whales sing for days": {"left": 0.0, "only": 60, "song": 0.2},
        "alone, whales there": there,
        "alone, the sperm whales are about to stop": there | {"where": fading},
        "alone, the sperm whales were about to stop an hour before": there | {"where": fading + 60},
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


def starts(r, rng, k, where, alone, days):
    """k minutes out of `where`: in visits of one to three encounters on following days, or each at least a day from the others, or one on each of so many days."""
    out = []
    if days:
        first = rng.integers(20, r.n // DAY - 20 - days)
        return [int((first + d) * DAY + rng.integers(0, DAY)) for d in range(days)]
    if alone:
        for t in rng.permutation(where):
            if all(abs(t - u) >= DAY for u in out):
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


def world(
    r,
    rng,
    k,
    where=None,
    alone=False,
    days=None,
    sharp=False,
    five=False,
    left=1.0,
    lead=0,
    only=None,
    react=1.0,
    noise=0.0,
    noisy=0.5,
    brief=None,
    hide=0.0,
    faint=0.0,
    song=None,
    winter=1.0,
):
    """The arrays of silence.py for a record with k encounters.

    where, alone   where encounters may begin, and whether each stands alone
    days           one encounter on each of so many following days, instead of k
    sharp          the first five alarms come at once, just before the encounter. Otherwise they come as in one of SHAPES
    five           only five alarms, 12 minutes apart
    left           share of the whale minutes that stay when sperm whales react, in a share `react` of the encounters
    lead, only     the reaction begins so many minutes before the first call, and lasts so many minutes instead of the encounter and half an hour
    noise          dB more during a share `noisy` of the encounters, for `brief` minutes or as long as they last. 3 dB more hide 30% of the whale minutes, here and everywhere
    hide           share of the calls that a whale minute swallows
    faint          share of the whale minutes that something hides during the encounter, and of the laid whales that are not louder than the real ones. Of the louder ones a sixth of it
    song           humpback whales sing 40% of the time, for three days in the middle, and hide such a share of the whale minutes and the laid whales
    winter         share of the whale minutes and the laid whales that can be heard from November to February
    """
    background = np.repeat(rng.normal(0, 1.2, r.n // 180 + 1), 180)[: r.n] + rng.normal(0, 0.5, r.n)
    alarms, silent, hidden = [], [], []
    for t in starts(r, rng, k, r.all if where is None else where, alone, days):
        late, long, count = (48, 48, 5) if five else SHAPES[rng.integers(len(SHAPES))]  # minutes from the first alarm to the last
        if five:
            first = np.arange(0, 49, 12.0)
        elif sharp:
            first, late = np.arange(-4, 1) / s.TICK, 0
        else:  # late means: one alarm alone, and then all of them together
            first = np.sort(np.r_[0, late, rng.uniform(0 if late <= 60 else late - 1, late, 3)])
        alarms.append((t + np.r_[first, rng.uniform(late, long, count - 5)]) * s.TICK)
        if left < 1 and rng.random() < react:
            silent.append(slice(max(0, t - lead), int(t + (only or long + 30))))
        if noise and rng.random() < noisy:
            background[t - 10 : int(t + (brief or long + 30))] += noise
        if faint:
            hidden.append(slice(t, int(t + long + 30)))
    hear, sung = 0.7 ** (background / 3), np.zeros(r.n, bool)
    if song is not None:
        turns = np.cumsum(rng.exponential([3 * DAY, 4.5 * DAY], (r.n // DAY, 2)))  # it begins, it ends, it begins ...
        sung = np.searchsorted(turns, np.arange(r.n)) % 2 == 0
        hear = np.where(sung, 1 - song, 1.0) * hear
    if winter < 1:
        month = (np.datetime64("1970-01-01") + ((np.arange(r.n) + r.first) // DAY).astype("timedelta64[D]")).astype("datetime64[M]").astype(int) % 12
        hear = np.where(np.isin(month, (10, 11, 0, 1)), winter, 1.0) * hear
    whale = r.on & (rng.random(r.n) < np.clip(0.8 * hear, 0, 1))
    louder = rng.random(r.n) < 0.5  # laid whales that are louder than the real ones, and found more often
    laid = rng.random(r.n) < np.clip(np.where(louder, 0.8, 0.32) * hear, 0, 1)
    for w in hidden:
        gone = rng.random(len(whale[w]))
        whale[w] &= gone >= faint
        laid[w] &= gone >= np.where(louder[w], faint / 6, faint)
    for w in silent:
        whale[w] &= rng.random(len(whale[w])) < left
    alarms = np.unique(np.concatenate(alarms).astype(np.int64))
    if hide:
        alarms = alarms[~(r.on[alarms // s.TICK] & (rng.random(len(alarms)) < hide))]
    nobody = np.zeros(0, int)
    return {
        "whale": whale.astype(np.int8),
        "laid": laid.astype(np.int8),
        "level": np.where(louder & ~whale, 100, 0).astype(np.int16),
        "noise": np.rint((background - 100) * 10).astype(np.int16),
        "song": np.where(sung, 6, 0),
        "orca_call": alarms,
        "dolphin_call": nobody,
        "ship_noise": nobody,
    }


def check(r, m, hide, i):
    """Does the check of a yes let it pass? Clicks hide a share of the calls. hidden.py measures it on eight windows for each alarm."""
    a, rng = m.alarms["orca_call"], np.random.default_rng([i, 1])
    windows = [8 * min(24, len(s.around(a, t))) for t in r["when"]]
    over = [s.noticed(a, t, rng.binomial(n, 1 - hide) / n) for t, n in zip(r["when"], windows)]
    rest = [s.noticed(a, t, 1.0) for t in r["when"]]
    return not s.hides(over, rest, len(windows)), sum(over) / sum(rest)


if __name__ == "__main__":
    if len(sys.argv) not in (3, 5):
        sys.exit(__doc__)
    record = Record(sys.argv[1])
    if len(sys.argv) == 3:
        print("\n".join(worlds(record)))
        sys.exit()
    name, k, repeats = sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    settings, got, answers, unchecked, ratio = worlds(record)[name], [], [], 0, []
    hide = settings.get("hide", 0)
    for i in range(repeats):
        m = s.Minutes(world(record, np.random.default_rng([i, k]), k, **settings))
        got.append(s.verdict(m, say=lambda x: None))
        answers.append({q: s.answer(got[-1][q]).split(",")[0] for q in s.QUESTIONS})
        second = got[-1]["around the call"]
        if hide and answers[-1]["around the call"] == "yes":
            unchecked += 1
            passed, share = check(second, m, hide, i)
            ratio.append(share)
            if not passed:
                answers[-1]["around the call"] = "undecided"
    line = f"{name}, {k} encounters:"
    for q in s.QUESTIONS:
        said, ok = [a[q] for a in answers], [g[q] for g in got if g[q]]
        count, kept = (np.median([x[v] for x in ok]) if ok else np.nan for v in ("encounters", "ratio"))
        line += f" | {q}: {count:.0f}, ratio {kept:.2f}, " + ", ".join(f"{word} {said.count(word)}" for word in ("yes", "no", "undecided", "too few"))
    line += f" of {repeats} | yes to one of them or both {sum('yes' in a.values() for a in answers)}"
    if hide:
        line += f" | without the check yes {unchecked}, and then noticed over clicks {np.mean(ratio) if ratio else np.nan:.2f} times as often"
    print(line, flush=True)
