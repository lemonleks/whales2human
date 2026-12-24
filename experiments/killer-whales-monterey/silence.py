"""Do sperm whales fall silent when killer whales call? The score of plan.md.

python3 silence.py pack LINES DAYS OUT.npz   minutes and alarms of all days in the list DAYS, from the lines of a scan. Stops if one of them is missing
python3 silence.py verdict FILE.npz          the rule, and what is only reported
"""

import datetime
import gzip
import json
import pathlib
import sys

import numpy as np

NAMES = ["dolphin_call", "humpback_song", "orca_call", "other", "ship_noise"]
LIMIT = {"orca_call": 231, "dolphin_call": 193, "ship_noise": 181}  # the authors' limits, in hundredths
LEAD = 200  # hundredths by which orca_call must exceed humpback_song
DAY, HOUR, GRID = 1440, 60, 5  # minutes; every fifth minute can serve as a yardstick
TICK = 12  # windows of 5 s in a minute. Alarms are counted in windows, the background in tenths of a dB, so that all limits are exact
LEAST = 3  # alarms within an hour make a call certain
FRESH = 12 * HOUR  # an encounter begins if no call was certain for so long. Yardsticks keep the same distance
PAST = 3 * HOUR
SINCE = (1, 2, 3, 4, 5, 6, 8, 11, 15, 20, 30, 45, 60, 90, 120)  # minutes since the last whale minute: where a new class begins
LOUDER = 3  # dB by which the background may change
ALIKE = 200  # yardsticks for each encounter, those most alike
QUESTIONS = {"after the call": (0, 60), "around the call": (-60, 120)}  # minutes from the certain call on, and for how long
VISIT = 3 * DAY  # encounters that begin less than this after the last one are drawn together
DRAWS, SEED = 20000, 20261224
SURE = 0.0125  # one-sided, for each of two questions
LEFT = 0.7  # they carry on if they keep more than this share of their clicking
ENOUGH = 12  # encounters without which there is no answer
HEARD = 0.8  # laid whales must be found so often after the call, against the three hours before, or a yes does not count


# ---------------------------------------------------------------- the scan


def pack(folder, days, out):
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
                    whale = np.array([bool(v) for v in r["whale"]], np.int8)
                    rows[at] = whale, np.array(r["laid"], np.int8), np.rint(np.array(r["noise"]) * 10).astype(np.int16), over
    if len(rows) != len(want) * DAY // 10 or not all(rows.values()):
        sys.exit(f"{sum(map(bool, rows.values()))} stretches of ten minutes, not {len(want) * DAY // 10}")
    first = min(rows) // DAY
    days = max(rows) // DAY - first + 1
    whale, laid = np.full((2, days * DAY), -1, np.int8)
    noise, alarms = np.zeros(days * DAY, np.int16), {k: [] for k in LIMIT}
    for at in sorted(rows):
        w, i = rows[at], at - first * DAY
        n = slice(i, i + len(w[0]))
        whale[n], laid[n], noise[n] = w[:3]
        for k in LIMIT:
            alarms[k].append(i * TICK + np.flatnonzero(w[3][k]))  # windows from the first midnight
    first = datetime.date.fromordinal(first)
    np.savez_compressed(out, first=str(first), whale=whale, laid=laid, noise=noise, **{k: np.concatenate(v) for k, v in alarms.items()})


# ---------------------------------------------------------------- when somebody calls


def certain(alarms, least=LEAST):
    """The alarms with which a call is certain: at least two others in the hour before."""
    a = np.asarray(alarms, np.int64)
    return a[least - 1 :][a[least - 1 :] - a[: len(a) - least + 1] <= HOUR * TICK] if len(a) >= least else a[:0]


def begins(sure):
    """The minute in which each encounter begins: a certain alarm, rounded up, after twelve hours without one."""
    s = sure[np.diff(sure, prepend=-(10**9)) >= FRESH * TICK]
    return -(-s // TICK)


def far(t, sure, reach):
    """Which minutes have no certain alarm within reach?"""
    s, at = np.r_[-(10**12), sure, 10**12], np.asarray(t) * TICK
    i = np.searchsorted(s, at)
    return np.minimum(at - s[i - 1], s[i] - at) > reach * TICK


# ---------------------------------------------------------------- what the sperm whales do


class Minutes:
    def __init__(self, z):
        whale, there = z["whale"] == 1, z["whale"] >= 0
        self.n, self.days = len(whale), len(whale) // DAY
        self.whale, self.there, self.noise = (np.r_[0, np.cumsum(v, dtype=np.int64)] for v in (whale, there, np.where(there, z["noise"], 0)))
        self.last = np.maximum.accumulate(np.where(whale, np.arange(self.n), -(10**9)))  # the last whale minute up to each minute
        self.free, self.laid = (np.r_[0, np.cumsum(v, dtype=np.int64)] for v in (there & ~whale, there & ~whale & (z["laid"] == 1)))
        self.alarms = {k: np.asarray(z[k], np.int64) for k in LIMIT}
        self.orca = certain(self.alarms["orca_call"])

    def sum(self, row, a, b):
        return row[np.clip(b, 0, self.n)] - row[np.clip(a, 0, self.n)]

    def look(self, t, long):
        """Of moments t: may it count, class of the time since the last whale minute, change of the background in dB, whale minutes in the last three hours, whale minutes from t to t + long."""
        ok = (t >= PAST) & (t + long <= self.n) & (self.sum(self.there, t - PAST, t + long) == PAST + long)
        past = self.sum(self.whale, t - PAST, t)
        since = np.digitize(t - 1 - self.last[np.clip(t - 1, 0, self.n - 1)], SINCE)
        unit = 10 * PAST * long
        louder = (2 * (self.sum(self.noise, t, t + long) * PAST - self.sum(self.noise, t - PAST, t) * long) + unit) // (2 * unit)  # to whole dB, a half up
        return ok & (past > 0), since, louder, past, self.sum(self.whale, t, t + long)


class Yardsticks:
    """What to expect: how often 0, 1, 2 ... whale minutes follow at the most similar moments far from any call."""

    def __init__(self, m, long, reach=FRESH, sure=None, noise=True):
        grid = np.arange(0, m.n, GRID)
        grid = grid[far(grid, m.orca if sure is None else sure, reach)]
        ok, since, louder, past, y = m.look(grid, long)
        self.long, self.noise, self.table = long, noise, {}
        ok &= np.abs(louder) <= LOUDER if noise else True
        key = since * 100 + (louder if noise else 0)
        for k in np.unique(key[ok]):
            i = np.flatnonzero(ok & (key == k))
            i = i[np.argsort(past[i], kind="stable")]
            if len(i) < ALIKE:
                continue
            count = np.zeros((len(i) + 1, long + 1), np.int32)
            count[np.arange(1, len(i) + 1), y[i]] = 1
            count = np.cumsum(count, axis=0)
            row = np.full((PAST + 1, long + 1), np.nan)
            for x in range(1, PAST + 1):
                low, high = 0, PAST  # the smallest distance in whale minutes that holds enough of them
                while low < high:
                    d = (low + high) // 2
                    if np.searchsorted(past[i], x + d, "right") - np.searchsorted(past[i], x - d, "left") >= ALIKE:
                        high = d
                    else:
                        low = d + 1
                a, b = np.searchsorted(past[i], x - low, "left"), np.searchsorted(past[i], x + low, "right")
                row[x] = (count[b] - count[a]) / (b - a)
            self.table[int(k)] = row

    def __call__(self, since, louder, past):
        """One row for each moment, nothing but NaN where there are no yardsticks."""
        out = np.full((len(since), self.long + 1), np.nan)
        key = since * 100 + (louder if self.noise else 0)
        good = np.abs(louder) <= LOUDER if self.noise else np.ones(len(since), bool)
        for k in np.unique(key[good]):
            if int(k) in self.table:
                i = good & (key == k)
                out[i] = self.table[int(k)][np.clip(past[i], 0, PAST)]
        return out


# ---------------------------------------------------------------- the score


def chance(rows, got):
    """The chance that one yardstick for each encounter gives so few whale minutes in all, or fewer."""
    d = np.ones(1)
    for r in rows:
        d = np.convolve(d, r)[: got + 1]
    return min(float(d.sum()), 1.0)


def compare(m, starts, shift, long, sticks, moves=True):
    """Whale minutes in all encounters against what was expected, and the same with all encounters moved by every number of days."""

    def one(t):
        ok, since, louder, past, y = m.look(t, long)
        rows = sticks(since, louder, past)
        return ok & np.isfinite(rows[:, 0]), y, rows

    ok, y, rows = one(starts + shift)
    if not ok.any():
        return None
    got, want, s = y[ok], rows[ok] @ np.arange(long + 1), starts[ok]
    now, before = (m.sum(m.laid, *w).sum() / max(m.sum(m.free, *w).sum(), 1) for w in ((s + shift, s + shift + long), (s + shift - PAST, s + shift)))
    p = chance(rows[ok], int(got.sum()))
    moved, as_small = 0, 0
    for d in range(4, m.days - 3) if moves else ():
        t = np.sort((starts + d * DAY) % (m.days * DAY))
        ok2, y2, rows2 = one(t[far(t, m.orca, DAY)] + shift)
        if ok2.any():
            moved += 1
            as_small += chance(rows2[ok2], int(y2[ok2].sum())) <= p + 1e-12
    visit = np.cumsum(np.r_[0, np.diff(s) >= VISIT])
    a, b = np.bincount(visit, got), np.bincount(visit, want)
    pick = np.random.default_rng(SEED).integers(0, len(a), (DRAWS, len(a)))
    low, high = np.quantile(a[pick].sum(1) / np.maximum(b[pick].sum(1), 1e-9), (0.025, 0.975))
    return {
        "encounters": len(got),
        "visits": len(a),
        "got": got.mean() / long,
        "want": want.mean() / long,
        "ratio": got.sum() / want.sum(),
        "low": low,
        "high": high,
        "p": p,
        "moved": (1 + as_small) / (1 + moved),
        "moves": moved,
        "none": int(np.sum(got == 0)),
        "heard": (now, before),
        "when": s,
    }


def answer(r):
    if r is None or r["encounters"] < ENOUGH:
        return "too few"
    if max(r["p"], r["moved"]) <= SURE:
        return "yes" if r["heard"][0] >= HEARD * r["heard"][1] else "undecided, because clicks could not be heard as well as before"
    return "no" if r["low"] > LEFT else "undecided"


def line(r):
    if r is None:
        return "no encounter with sperm whales"
    return (
        f"{r['encounters']} encounters in {r['visits']} visits, whales in {r['got']:.1%} of the minutes, {r['want']:.1%} expected, "
        f"ratio {r['ratio']:.2f} ({r['low']:.2f} to {r['high']:.2f}), chance {r['p']:.5f}, as small in {r['moved']:.2%} of {r['moves']} moves, none at all in {r['none']}, "
        f"laid whales found {r['heard'][0]:.0%}, before {r['heard'][1]:.0%}"
    )


def verdict(m, say=print):
    starts, out = begins(m.orca), {}
    say(f"{len(starts)} encounters with killer whales in {m.days} days")
    for q, (shift, long) in QUESTIONS.items():
        out[q] = compare(m, starts, shift, long, Yardsticks(m, long))
        say(f"{q}: {line(out[q])}: {answer(out[q])}")
    return out


def report(m, say=print):
    """Not part of the verdict."""
    starts, (shift, long) = begins(m.orca), QUESTIONS["after the call"]
    hour = Yardsticks(m, long)
    say("\nThe hour that begins so many hours after the call became certain:")
    for h in range(-6, 7):
        say(f"  {h:+d}: {line(compare(m, starts, h * HOUR, long, hour))}")
    say("\nThe first question in other ways:")
    say(f"  whatever the background does: {line(compare(m, starts, shift, long, Yardsticks(m, long, noise=False)))}")
    for h in (6, 24, 48):
        say(f"  yardsticks {h} hours away from any call: {line(compare(m, starts, shift, long, Yardsticks(m, long, h * HOUR)))}")
    for k in (1, 2, 5):
        s = certain(m.alarms["orca_call"], k)
        say(f"  a call is certain with alarm number {k}: {line(compare(m, begins(s), shift, long, Yardsticks(m, long, sure=s)))}")
    r = compare(m, starts, shift, long, hour)
    if r:
        t = r["when"]
        far_off = np.arange(0, m.n, GRID)
        far_off = far_off[far(far_off, m.orca, FRESH)]
        far_off = far_off[m.look(far_off, long)[0]]
        ship = np.r_[0, np.cumsum(np.bincount(m.alarms["ship_noise"] // TICK, minlength=m.n)[: m.n] > 0)]
        say("\nThe hour after the call, and the same hour at all moments far from calls with sperm whales before:")
        for name, top, bottom in (("laid whales found", m.laid, m.free), ("minutes with a ship alarm", ship, m.there)):
            x, y = (m.sum(top, w, w + long).sum() / max(m.sum(bottom, w, w + long).sum(), 1) for w in (t, far_off))
            say(f"  {name}: {x:.1%}, {y:.1%}")
    d = begins(certain(m.alarms["dolphin_call"]))
    d = d[far(d, m.orca, DAY)]
    say(f"\nDolphins, at least a day away from killer whales, {len(d)} encounters:")
    for q, (shift, long) in QUESTIONS.items():
        say(f"  {q}: {line(compare(m, d, shift, long, Yardsticks(m, long)))}")


if __name__ == "__main__":
    step, *rest = sys.argv[1:] or [""]
    if step == "pack" and len(rest) == 3:
        pack(*rest)
    elif step == "verdict" and len(rest) == 1:
        with np.load(rest[0]) as f:
            m = Minutes(f)
        verdict(m)
        report(m)
    else:
        sys.exit(__doc__)
