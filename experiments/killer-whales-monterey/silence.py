"""Do sperm whales fall silent when killer whales call? The score of plan.md.

python3 silence.py pack LINES DAYS OUT.npz   minutes and alarms of all days in the list DAYS, from the lines of a scan. Stops if one of them is missing
python3 silence.py verdict FILE.npz          the rule, and what is only reported
"""

import csv
import datetime
import gzip
import json
import pathlib
import sys
import zlib

import numpy as np

NAMES = ["dolphin_call", "humpback_song", "orca_call", "other", "ship_noise"]
LIMIT = {"orca_call": 231, "dolphin_call": 193, "ship_noise": 181}  # the authors' limits, in hundredths
LEAD = 200  # hundredths by which orca_call must exceed humpback_song
DAY, HOUR, GRID = 1440, 60, 5  # minutes; every fifth minute can serve as a yardstick
TICK = 12  # windows of 5 s in a minute. Alarms are counted in windows, sizes in tenths of a dB, so that all limits are exact
LEAST = 5  # alarms within an hour make a call certain
SONG, RARE = 79, 72  # the authors' limit for humpback_song, in hundredths; windows above it in an hour, from where on an alarm after it does not count
FRESH = 12 * HOUR  # an encounter begins if no call was certain for so long. Yardsticks keep the same distance
SINCE = (1, 2, 3, 4, 5, 6, 8, 11, 15, 20, 30, 45, 60, 90, 120)  # minutes since the last whale minute: where a new class begins
BACK = (5, 10, 30, 60, 90, 120, 150, 180)  # whale minutes in the last so many minutes, and the background in dB before and after, foretell what comes
PAST = BACK[-1]  # with no whale in these minutes, a moment does not count
LOUDER = 3  # dB by which the background may change
ALIKE = 200  # yardsticks for each encounter, those with the most similar forecast
QUESTIONS = {"after the call": (0, 60), "around the call": (-60, 120)}  # minutes from the certain call on, and for how long
SURE, ERRORS = 0.0125, 1.96  # one-sided chance for each of two questions; standard errors on both sides of an interval of 95%
LEFT = 0.7  # they carry on if they keep more than this share of their clicking
ENOUGH = 12  # encounters without which there is no answer
HEARD = 0.8  # laid whales must be found equally often before and after, up to this factor. So must calls over clicks and elsewhere
DRAWS, SEED = 2000, 20261224


# ---------------------------------------------------------------- the scan


def pack(folder, days, out):
    library = json.loads(pathlib.Path(__file__).with_name("library.json").read_text())
    library = [np.median(heights) * 10 for _, heights in library]
    want = {datetime.date.fromisoformat(d).toordinal() for d in pathlib.Path(days).read_text().split()}
    rows = {}  # by the minute at which the ten minutes begin
    for f in sorted(pathlib.Path(folder).rglob("*.jsonl*")):
        with (gzip.open if f.suffix == ".gz" else open)(f, "rt") as g:
            for r in map(json.loads, g):
                at = datetime.date.fromisoformat(r["day"]).toordinal() * DAY + r["start"] // 60
                if at // DAY not in want:
                    continue
                if at in rows:
                    sys.exit(f"a stretch comes twice: {r['day']} {r['start']}")
                rows[at] = ()
                if "calls" in r:
                    calls = np.rint(np.array(r["calls"]) * 100).astype(int)
                    over = {k: calls[:, NAMES.index(k)] > limit for k, limit in LIMIT.items()}
                    over["orca_call"] &= calls[:, NAMES.index("orca_call")] - calls[:, NAMES.index("humpback_song")] >= LEAD
                    noise = np.rint(np.array(r["noise"]) * 10).astype(np.int16)
                    seed = zlib.crc32(f"{r['day']} {r['start']}".encode()) % 2**31  # as in monterey.py, it says which whale was laid
                    level = [
                        n + np.median(w[1]) * 10 if w else library[np.random.default_rng([seed, i]).integers(len(library))]
                        for i, (w, n) in enumerate(zip(r["whale"], noise))
                    ]
                    song = (calls[:, NAMES.index("humpback_song")] > SONG).reshape(-1, TICK).sum(1)
                    rows[at] = (
                        np.array([bool(w) for w in r["whale"]], np.int8),
                        np.array(r["laid"], np.int8),
                        noise,
                        np.rint(level).astype(np.int16),
                        song,
                        over,
                    )
    if len(rows) != len(want) * DAY // 10 or not all(rows.values()):
        sys.exit(f"{sum(map(bool, rows.values()))} stretches of ten minutes, not {len(want) * DAY // 10}")
    first = min(rows) // DAY
    days = max(rows) // DAY - first + 1
    whale, laid = np.full((2, days * DAY), -1, np.int8)
    noise, level, song = np.zeros((3, days * DAY), np.int16)
    alarms = {k: [] for k in LIMIT}
    for at in sorted(rows):
        w, i = rows[at], at - first * DAY
        n = slice(i, i + len(w[0]))
        whale[n], laid[n], noise[n], level[n], song[n] = w[:5]
        for k in LIMIT:
            alarms[k].append(i * TICK + np.flatnonzero(w[5][k]))  # windows from the first midnight
    first = datetime.date.fromordinal(first)
    alarms = {k: np.concatenate(v) for k, v in alarms.items()}
    np.savez_compressed(out, first=str(first), whale=whale, laid=laid, noise=noise, level=level, song=song, **alarms)


# ---------------------------------------------------------------- when somebody calls


def certain(alarms, least=LEAST):
    """The alarms with which a call is certain: at least four others in the hour before."""
    a = np.asarray(alarms, np.int64)
    return a[least - 1 :][a[least - 1 :] - a[: len(a) - least + 1] <= HOUR * TICK] if len(a) >= least else a[:0]


def begins(sure):
    """The minute in which each encounter begins: the first after a certain alarm that follows twelve hours without one."""
    return sure[np.diff(sure, prepend=-(10**9)) >= FRESH * TICK] // TICK + 1


def far(t, sure, reach):
    """Which minutes have no certain alarm within reach?"""
    s, at = np.r_[-(10**12), sure, 10**12], np.asarray(t) * TICK
    i = np.searchsorted(s, at)
    return np.minimum(at - s[i - 1], s[i] - at) > reach * TICK


def around(alarms, t):
    """The alarms of an encounter: from an hour before the one that made it certain to an hour after t."""
    return alarms[(alarms >= (t - HOUR - 1) * TICK) & (alarms < (t + HOUR) * TICK)]


def noticed(alarms, t, share):
    """The chance that a call is certain within an hour of t, if each alarm is found only with the chance `share`."""
    a = around(alarms, t)
    return np.mean([len(certain(a[k])) > 0 for k in np.random.default_rng(SEED).random((DRAWS, len(a))) < share])


# ---------------------------------------------------------------- what the sperm whales do


class Minutes:
    def __init__(self, z, least=LEAST, rare=RARE):
        self.is_whale, there = z["whale"] == 1, z["whale"] >= 0
        self.n, self.days = len(there), len(there) // DAY
        rows = self.is_whale, there, np.where(there, z["noise"], 0), z["song"]
        self.whale, self.there, self.noise, self.song = (np.r_[0, np.cumsum(v, dtype=np.int64)] for v in rows)
        self.last = np.maximum.accumulate(np.where(self.is_whale, np.arange(self.n), -(10**9)))  # the last whale minute up to each minute
        self.free, self.laid, self.level = there & ~self.is_whale, z["laid"] == 1, z["level"]
        self.alarms, self.rare = {k: np.asarray(z[k], np.int64) for k in LIMIT}, rare
        self.alarms["orca_call"] = (a := self.alarms["orca_call"])[self.calm(a // TICK + 1)]
        self.orca = certain(self.alarms["orca_call"], least)

    def sum(self, row, a, b):
        return row[np.clip(b, 0, self.n)] - row[np.clip(a, 0, self.n)]

    def calm(self, t):
        """Were humpback whales rare in the hour before the minute t - 1? In this minute lies the alarm that makes a call certain at t."""
        return self.sum(self.song, t - HOUR - 1, t - 1) < self.rare

    def look(self, t, long, noise=True, shift=0):
        """Of moments t: may it count, its class, what its forecast is made from, whale minutes from t to t + long. A call was certain at t - shift."""
        pasts = [self.sum(self.whale, t - b, t) for b in BACK]
        ok = (pasts[-1] > 0) & (t >= FRESH) & (t + long <= self.n) & (self.sum(self.there, t - FRESH, t + long) == FRESH + long)
        ok &= self.calm(t - shift)
        before, after = self.sum(self.noise, t - PAST, t), self.sum(self.noise, t, t + long)  # tenths of a dB in every minute
        if noise:
            ok &= np.abs(after * PAST - before * long) <= LOUDER * 10 * PAST * long
        kind = np.digitize(t - 1 - self.last[np.clip(t - 1, 0, self.n - 1)], SINCE)
        x = np.stack([np.ones(len(t)), *pasts, noise * before / (10 * PAST), noise * after / (10 * long)], 1)
        return ok, kind, x, self.sum(self.whale, t, t + long)

    def heard(self, moments, long, weight):
        """How often laid whales are found from the moments on, and in the three hours before. Only whales not louder than those that were heard there.
        Each counts with the weight of its moment: what matters is how we hear where whales are expected."""
        found = np.zeros((2, 2))
        for t, w in zip(moments, weight):
            own = slice(t - PAST, t)
            loud = np.median(self.level[own][self.is_whale[own]])
            for k, at in enumerate((slice(t, t + long), own)):
                quiet = self.free[at] & (self.level[at] <= loud)
                found[k] += w * self.laid[at][quiet].sum(), w * quiet.sum()
        return found[:, 0] / np.where(found[:, 1] > 0, found[:, 1], 1)


def forecast(x, fit):
    """In whole hundredths of a whale minute, so that equal forecasts are equal."""
    return np.rint(100 * (x @ fit)).astype(np.int64)


class Yardsticks:
    """What to expect: what followed at the moments far from any call for which the forecast is most similar."""

    def __init__(self, m, long, reach=FRESH, sure=None, noise=True, shift=0):
        self.m, self.how, self.long, self.have = m, (long, noise, shift), long, {}
        t = np.arange(0, m.n, GRID)
        ok, kind, x, y = m.look(t[far(t, m.orca if sure is None else sure, reach)], *self.how)
        for k in np.unique(kind[ok]):
            i = np.flatnonzero(ok & (kind == k))
            if len(i) >= ALIKE:
                fit = np.linalg.lstsq(x[i], y[i], rcond=None)[0]
                f = forecast(x[i], fit)
                i, f = i[np.argsort(f, kind="stable")], np.sort(f)
                self.have[k] = fit, f, y[i], np.r_[0, np.cumsum(y[i])], np.r_[0, np.cumsum(y[i] ** 2)]

    def __call__(self, t):
        """Of moments t: may it count, whale minutes that followed, their mean and variance at its yardsticks, and which these are."""
        ok, kind, x, y = self.m.look(t, *self.how)
        mean, var, which = np.zeros(len(t)), np.zeros(len(t)), np.zeros((len(t), 3), np.int64)
        for k, (fit, f, _, sums, squares) in self.have.items():
            i = np.flatnonzero(ok & (kind == k))
            at = forecast(x[i], fit)
            low, high = np.zeros(len(i), np.int64), np.maximum(np.abs(at - f[0]), np.abs(at - f[-1]))
            while (low < high).any():  # the smallest difference that holds enough of them
                d = (low + high) // 2
                enough = np.searchsorted(f, at + d, "right") - np.searchsorted(f, at - d, "left") >= ALIKE
                low, high = np.where(enough, low, d + 1), np.where(enough, d, high)
            a, b = np.searchsorted(f, at - low, "left"), np.searchsorted(f, at + low, "right")
            mean[i] = (sums[b] - sums[a]) / (b - a)
            var[i] = (squares[b] - squares[a]) / (b - a) - mean[i] ** 2
            which[i] = np.stack([np.full(len(i), k), a, b], 1)
        return ok & (which[:, 2] > 0), y, mean, var, which

    def row(self, k, a, b):
        """How often 0, 1, 2 ... whale minutes follow at the yardsticks a to b of class k."""
        return np.bincount(self.have[k][2][a:b], minlength=self.long + 1) / (b - a)


# ---------------------------------------------------------------- the score


def chance(rows, got):
    """The chance that one yardstick for each encounter gives so few whale minutes in all, or fewer."""
    d = np.ones(1)
    for r in rows:
        d = np.convolve(d, r)[: got + 1]
    return min(float(d.sum()), 1.0)


def thin(rows, share):
    """How often 0, 1, 2 ... whale minutes are heard, if each of them is heard only with the chance `share`."""
    table = np.zeros((rows.shape[1], rows.shape[1]))
    table[0, 0] = 1
    for y in range(1, len(table)):
        table[y] = (1 - share) * table[y - 1]
        table[y, 1:] += share * table[y - 1, :-1]
    return rows @ table


def compare(m, starts, shift, long, sticks):
    """Whale minutes in all encounters against what was expected, and the same with all encounters moved by every number of days."""
    t = starts + shift
    ok, got, want, var, which = sticks(t)
    t, got, each, var = t[ok], int(got[ok].sum()), want[ok], var[ok].sum()
    want = each.sum()
    if not want or not var:
        return None
    now, before = heard = m.heard(t, long, each)
    rows = thin(np.array([sticks.row(*w) for w in which[ok]]), min(now / before, 1) if before else 1)  # a yes must be clear even if we hear worse than before
    n = np.arange(long + 1)
    fair = rows @ n
    off = (got - fair.sum()) / np.sqrt(max((rows @ n**2 - fair**2).sum(), 1e-12))
    days = np.arange(4, m.days - 3)
    moved = ((starts + days[:, None] * DAY) % (m.days * DAY)).ravel()
    ok, *sums = sticks(moved + shift)
    ok &= far(moved, m.orca, DAY)
    y, mean, v = (np.bincount(np.repeat(np.arange(len(days)), len(starts))[ok], x[ok], len(days)) for x in sums[:3])
    z = (y - mean)[v > 0] / np.sqrt(v[v > 0])  # how many standard errors each move is off
    error = np.sqrt(var)
    spread = max(1.0, np.sqrt(np.mean(z**2))) if len(z) else 1.0
    ratio, wide = got / want, ERRORS * spread * error / want
    return {
        "encounters": len(t),
        "got": got / len(t) / long,
        "want": want / len(t) / long,
        "ratio": ratio,
        "low": ratio - wide,
        "high": ratio + wide,
        "p": chance(rows, got),
        "moved": (1 + np.sum(z <= off + 1e-9)) / (1 + len(z)),
        "moves": len(z),
        "spread": spread,
        "heard": heard,
        "when": t - shift,
    }


def answer(r):
    if r is None or r["encounters"] < ENOUGH:
        return "too few"
    word = "yes" if max(r["p"], r["moved"]) <= SURE else "no" if r["low"] > LEFT else ""
    if word and not min(r["heard"]) >= HEARD * max(r["heard"]) > 0:
        return "undecided, because whales could not be heard equally well before and after"
    return word or "undecided"


def hides(over, rest, count):
    """Do clicks hide the calls? From the chance that each encounter is noticed over clicks and over the rest. Also if fewer than half of them can be checked."""
    return len(over) < count / 2 or not sum(over) >= HEARD * sum(rest) > 0


def line(r):
    if r is None:
        return "no encounter with sperm whales"
    return (
        f"{r['encounters']} encounters, whales in {r['got']:.1%} of the minutes, {r['want']:.1%} expected, ratio {r['ratio']:.2f} ({r['low']:.2f} to {r['high']:.2f}), "
        f"chance {r['p']:.5f}, as low in {r['moved']:.2%} of {r['moves']} moves, which spread {r['spread']:.2f} times as much as expected, "
        f"laid whales found {r['heard'][0]:.0%}, before {r['heard'][1]:.0%}"
    )


def verdict(m, say=print):
    starts, out = begins(m.orca), {}
    say(f"{len(starts)} encounters with killer whales in {m.days} days")
    for q, (shift, long) in QUESTIONS.items():
        out[q] = compare(m, starts, shift, long, Yardsticks(m, long, shift=shift))
        say(
            f"{q}: {line(out[q])}: {answer(out[q])}"
            + (", if hidden.py finds that clicks do not hide the calls" if shift < 0 and answer(out[q]) == "yes" else "")
        )
    return out


def reserved(m, starts):
    """Which encounters touch a day that #1670 has set aside for later plans, from four hours before the call to an hour after it?"""
    with (pathlib.Path(__file__).parents[1] / "monterey-accuracy-reserved.csv").open() as f:
        days = [datetime.date.fromisoformat(d).toordinal() - m.first for r in csv.DictReader(f) for d in r["dates"].split()]
    return np.isin((starts - PAST - HOUR) // DAY, days) | np.isin((starts + HOUR) // DAY, days)


def report(m, old, say=print):
    """Not part of the verdict. `old` is the same record under the first published rule for a certain call."""
    starts, (shift, long) = begins(m.orca), QUESTIONS["after the call"]
    hour = Yardsticks(m, long)
    say("\nWithout encounters on the days that #1670 has set aside:")
    for q, (s, n) in QUESTIONS.items():
        r = compare(m, starts[~reserved(m, starts)], s, n, Yardsticks(m, n, shift=s))
        say(f"  {q}: {line(r)}: {answer(r)}")
    say("\nThe hour that begins so many hours after the call became certain:")
    for h in range(-6, 7):
        say(f"  {h:+d}: {line(compare(m, starts, h * HOUR, long, hour))}")
    say("\nThe first question in other ways:")
    alarms, sure = m.alarms["orca_call"], m.orca[np.diff(m.orca, prepend=-(10**9)) >= FRESH * TICK]
    early = alarms[np.searchsorted(alarms, sure) - LEAST + 1] // TICK + 1
    say(f"  from the first of the five alarms on: {line(compare(m, early, shift, long, hour))}")
    say(f"  whatever the background does: {line(compare(m, starts, shift, long, Yardsticks(m, long, noise=False)))}")
    for h in (6, 24, 48):
        say(f"  yardsticks {h} hours away from any call: {line(compare(m, starts, shift, long, Yardsticks(m, long, h * HOUR)))}")
    for k in (1, 3, 10):
        s = certain(m.alarms["orca_call"], k)
        say(f"  a call is certain with alarm number {k}: {line(compare(m, begins(s), shift, long, Yardsticks(m, long, sure=s)))}")
    say(
        f"  as first published, with alarm number 3 and whatever the humpback whales do: {line(compare(old, begins(old.orca), shift, long, Yardsticks(old, long)))}"
    )
    r = compare(m, starts, shift, long, hour)
    if r:
        far_off = np.arange(0, m.n, GRID)
        far_off = far_off[far(far_off, m.orca, FRESH)]
        far_off = far_off[m.look(far_off, long)[0]]
        ship = np.r_[0, np.cumsum(np.bincount(m.alarms["ship_noise"] // TICK, minlength=m.n)[: m.n] > 0)]
        after, always = (m.sum(ship, w, w + long).sum() / (len(w) * long) for w in (r["when"], far_off))
        say(
            f"\nMinutes with a ship alarm: {after:.1%} in the hour after the call, {always:.1%} in the same hour at all moments far from calls with sperm whales before"
        )
    d = begins(certain(m.alarms["dolphin_call"]))
    d = d[far(d, m.orca, DAY)]
    say(f"\nDolphins, at least a day away from killer whales, {len(d)} encounters:")
    for q, (shift, long) in QUESTIONS.items():
        r = compare(m, d, shift, long, Yardsticks(m, long, shift=shift))
        say(f"  {q}: {line(r)}: {answer(r)}")


if __name__ == "__main__":
    step, *rest = sys.argv[1:] or [""]
    if step == "pack" and len(rest) == 3:
        pack(*rest)
    elif step == "verdict" and len(rest) == 1:
        with np.load(rest[0]) as f:
            m, old = Minutes(f), Minutes(f, 3, HOUR * TICK + 1)
            m.first = datetime.date.fromisoformat(str(f["first"])).toordinal()
        verdict(m)
        report(m, old)
    else:
        sys.exit(__doc__)
