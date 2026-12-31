"""Is the share of marked recordings another one from December to May than from June to November? The count of plan.md

python3 season.py try OUT          how often each verdict comes on made-up whales, in the real noise of hours/. Reads no mark. Writes OUT.txt
python3 season.py tell OUT         the count, once. Writes OUT.txt, which must not exist
"""

import pathlib
import sys

import numpy as np
import pandas as pd

import read

HERE = pathlib.Path(__file__).resolve().parent
SCORE = 15  # a mark: the best row of clicks has this score
SEA, WIDE = 12, 1  # dB between 20 and 100 Hz that say that the instrument lies in the sea; width of a class of noise in dB
WARM = (12, 1, 2, 3, 4, 5)
TURNS = 4000  # of the calendar
UNLIKE = 0.10  # if the ear finds that much more in one half of the year at any height over the noise, there is no verdict
SEEN = [np.datetime64(d) for d in ("2009-03-14", "2009-03-16", "2009-05-14", "2009-05-16", "2009-06-14", "2009-06-16", "2010-12-31", "2011-01-02")]  # days beside the four with marks in the pilot
MORE, LESS = "more from December to May", "more from June to November"


def hours(marks=True):
    """One row for each hour that counts. Without `marks` the answers of the program are taken out"""
    q = read.check(HERE / "hours")
    q["day"] = q.hour.dt.floor("D")
    two = np.datetime64("2016-09-24")  # from here on there are two instruments, and the new one counts
    q = q[(q.low >= SEA) & ~q.day.dt.day.isin((1, 15)) & ~q.day.isin(SEEN) & ~((q.deployment == "3445") & (q.day >= two)) & ~((q.deployment == "3444") & (q.day < two))]
    q = q[q.groupby(["deployment", "day"]).hour.transform("nunique") >= 20]
    q["warm"] = q.day.dt.month.isin(WARM)
    halves = q.groupby(["deployment", "warm"]).day.nunique().unstack(fill_value=0).reindex(columns=[False, True], fill_value=0)
    q = q[q.deployment.isin(halves.index[halves.min(axis=1) >= 60])]
    q["mark"] = (q.score >= SCORE).astype(float)
    q = q.sort_values(["deployment", "begin"], ignore_index=True)
    return q if marks else q[["deployment", "begin", "day", "warm", "noise"]]


class Count:
    """Mantel and Haenszel's difference and ratio over strata of instrument and class of noise. For chance the calendar of each instrument is turned round as a ring, by whole days, so that visits stay together"""

    def __init__(self, q, wide=WIDE):
        self.parts, self.noise = [], []
        for _, g in q.groupby("deployment"):
            first = g.day.min()
            d = (g.day - first).dt.days.to_numpy()
            c = np.floor(g.noise.to_numpy() / wide + 1e-9).astype(int)
            c -= c.min()
            n = np.zeros((d.max() + 1, c.max() + 1))
            np.add.at(n, (d, c), 1)
            self.parts.append((d, c, n, pd.date_range(first, periods=len(n)).month.isin(WARM).astype(float)))
            self.noise.append(g.noise.to_numpy())

    def run(self, marks, turns, rng):
        """Difference in points and ratio: the true calendar first, then `turns` turned ones. And both for each instrument. marks: an array for each instrument"""
        top, own = np.zeros((3, turns + 1)), []
        for (d, c, n, w), y in zip(self.parts, marks):
            s = np.zeros(n.shape)
            np.add.at(s, (d, c), y)
            by = np.r_[0, rng.integers(0, len(w), turns)]
            W = w[(np.arange(len(w)) - by[:, None]) % len(w)]
            n1, a, t = W @ n, W @ s, np.maximum(n.sum(0), 1)
            n0, b = n.sum(0) - n1, s.sum(0) - a
            k = np.array([(a * n0 / t).sum(1), (b * n1 / t).sum(1), (n1 * n0 / t).sum(1)])
            top += k
            own.append((points(k)[0], ratio(k)[0]))
        return points(top), ratio(top), own

    def unlike(self):
        """Mean noise of December to May less that of June to November inside the classes, in dB, with the weights of the count"""
        up = down = 0.0
        for (d, c, n, w), x in zip(self.parts, self.noise):
            m = w[d] > 0
            for k in range(n.shape[1]):
                a, b = x[(c == k) & m], x[(c == k) & ~m]
                if len(a) and len(b):
                    v = len(a) * len(b) / (len(a) + len(b))
                    up, down = up + v * (a.mean() - b.mean()), down + v
        return up / down if down else np.nan


def points(k):
    return np.where(k[2] > 0, 100 * (k[0] - k[1]) / np.maximum(k[2], 1e-12), np.nan)


def ratio(k):
    return np.where(k[1] > 0, k[0] / np.maximum(k[1], 1e-12), np.where(k[0] > 0, np.inf, np.nan))


def verdict(diff, ratio):
    """p counts the true calendar and all turned ones that can be compared, ties too"""
    if not np.isfinite(diff[0]):
        return np.nan, "open, there are no hours to compare"
    if np.isnan(ratio[0]):
        return np.nan, "open, there is no mark to compare"
    can = diff[np.isfinite(diff)]
    p = float(np.mean(np.abs(can) >= abs(diff[0]) - 1e-9))
    if p < 0.05 and ratio[0] >= 1.5:
        return p, MORE
    if p < 0.05 and ratio[0] <= 1 / 1.5:
        return p, LESS
    return p, "open"


def alike():
    """Does the ear find the same clicks as often in both halves of the year? Largest difference in hearing.csv"""
    h = pd.read_csv(HERE / "hearing.csv")[["december_to_may", "june_to_november"]]
    if not len(h) or not np.isfinite(h.to_numpy()).all():
        raise SystemExit("hearing.csv has gaps")
    return round(float((h.december_to_may - h.june_to_november).abs().max()), 9)


def by(q, what="mark"):
    return [g[what].to_numpy() for _, g in q.groupby("deployment")]


# ---------------------------------------------------------------- made-up whales in the real noise


def found(over):
    """Chance that the ear marks a recording with a minute of clicks this far over the noise in dB, from hearing.csv"""
    h = pd.read_csv(HERE / "hearing.csv")
    return np.interp(over, h.over_db, h.found, left=0.0, right=float(h.found.iloc[-1]))


def world(q, warm_days, cool_days, stay, rng, loud=(24.0, 8.0), calling=0.35):
    """Visits of `stay` days in the mean, on so many of 100 days. In an hour of a visit a whale clicks near by with the chance `calling`. Its clicks reach the hydrophone with a level drawn from `loud`,
    mean and spread in dB of counts, about as the rows of the pilot do"""
    out = []
    for _, g in q.groupby("deployment"):
        first = g.day.min()
        d = (g.day - first).dt.days.to_numpy()
        w = pd.date_range(first, periods=d.max() + 1).month.isin(WARM)
        p = np.where(w, warm_days, cool_days) / 100
        u, on, here = rng.random(len(w)), rng.random() < p[0], np.zeros(len(w), bool)
        for i in range(len(w)):
            on = u[i] > 1 / stay if on else u[i] < p[i] / (stay * (1 - p[i]))
            here[i] = on
        over = rng.normal(*loud, len(g)) - g.noise.to_numpy()
        out.append((here[d] & (rng.random(len(g)) < calling) & (rng.random(len(g)) < found(over))).astype(float))
    return out


def tried(name, worlds=300):
    q, rng = hours(marks=False), np.random.default_rng(2017)
    c, plain = Count(q), Count(q, wide=1000)
    lines = [f"{len(q)} recordings on {q.groupby('deployment').day.nunique().sum()} days of {q.deployment.nunique()} instruments"]
    lines += ["noise in the middle, December to May and June to November: " + "; ".join(f"{d} {g[g.warm].noise.median():.1f} and {g[~g.warm].noise.median():.1f}" for d, g in q.groupby("deployment"))]
    lines += [
        f"inside the classes of {WIDE} dB the noise from December to May is {c.unlike():+.3f} dB higher",
        f"largest difference in hearing between the halves: {100 * alike():.1f} points",
        f"{worlds} worlds of each kind, {TURNS // 10} turns of the calendars in each",
    ]
    for a, b in ((12, 12), (30, 30), (15, 8), (20, 8), (8, 20)):
        for stay in (1.5, 3, 6):
            say, share = [], []
            for _ in range(worlds):
                m = world(q, a, b, stay, rng)
                share.append(np.concatenate(m).mean())
                say.append([verdict(*k.run(m, TURNS // 10, rng)[:2])[1] for k in (c, plain)])
            told = [", ".join(f"{k} {100 * np.mean([x[i] == k for x in say]):.0f}%" for k in (MORE, LESS)) for i in (0, 1)]
            lines.append(f"whales on {a} and {b} of 100 days, visits of {stay} days, {100 * np.mean(share):.1f}% marked: {told[0]} | without classes of noise: {told[1]}")
            print(lines[-1], flush=True)
    write(name, lines)


def write(name, lines):
    path = pathlib.Path(name).resolve().with_suffix(".txt")
    read.outside(path.parent)
    if path.exists():
        raise SystemExit(f"{path} is there already")
    path.write_text("\n".join(lines) + "\n")


def tell(name):
    q, rng = hours(), np.random.default_rng(20261230)
    c = Count(q)
    diff, times, own = c.run(by(q), TURNS, rng)
    p, say = verdict(diff, times)
    if alike() >= UNLIKE:
        say = f"open, the ear does not hear alike in both halves ({say} without this rule)"
    row = lambda x, r: f"{x[0]:+.2f} points, ratio {r[0]:.2f}, p = {verdict(x, r)[0]:.4f}"
    lines = [f"{len(q)} recordings on {q.groupby('deployment').day.nunique().sum()} days of {q.deployment.nunique()} instruments, {int(q.mark.sum())} marked, {100 * q.mark.mean():.2f}%"]
    lines += [f"VERDICT: {say}. December to May less June to November in the same classes of noise: {row(diff, times)} from {TURNS} turns of the calendars"]
    lines += [f"plain shares: {100 * q[q.warm].mark.mean():.2f}% and {100 * q[~q.warm].mark.mean():.2f}%; inside the classes the noise from December to May is {c.unlike():+.3f} dB higher"]
    for (d, g), (x, r) in zip(q.groupby("deployment"), own):
        w, k = g[g.warm], g[~g.warm]
        lines.append(f"{d}: {int(w.mark.sum())} of {len(w)} on {w.day.nunique()} days ({100 * w.mark.mean():.2f}%), {int(k.mark.sum())} of {len(k)} on {k.day.nunique()} days ({100 * k.mark.mean():.2f}%), in the same classes {x:+.2f} points, ratio {r:.2f}")
    for wide in (2, 3, 1000):
        lines.append(f"classes of {wide} dB: {row(*Count(q, wide).run(by(q), TURNS, rng)[:2])}")
    for d in q.deployment.unique():
        z = q[q.deployment != d]
        lines.append(f"without {d}: {row(*Count(z).run(by(z), TURNS, rng)[:2])}")
    for t in (12, 20, 30):
        z = q.assign(mark=(q.score >= t).astype(float))
        lines.append(f"score of {t} or more, {100 * z.mark.mean():.2f}% marked: {row(*c.run(by(z), TURNS, rng)[:2])}")
    write(name, lines)
    print("\n".join(lines))


if __name__ == "__main__":
    {"try": tried, "tell": tell}[sys.argv[1]](sys.argv[2])
