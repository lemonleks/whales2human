"""Is the large male that we hear later the same one? Off Monterey, from the lengths of T-4622

    python3 stay.py try                                  on ../monterey-lengths/trains.csv, the years 2015 and 2017 to 2022, no download
    python3 stay.py plant                                made-up whales that are heard for half a day to six weeks, at the same moments: what does the program say?
    python3 stay.py pull TABLES OUT DAYS.txt             fetches the trains of these days, as ../monterey-lengths/lengths.py does
    python3 stay.py tell TABLES OUT                      the count, once, on all days of days-2016.txt and of ../monterey-sizes/new-days.txt

TABLES holds a table of finds for each day, named and made as those of github.com/woestreich/cachalot_seasonal, 2016 too with the settings of the other years. OUT gets one small file for each day.

The time between the pulses of a click tells the length of a whale. It is a weak name: two whales can have the same. So we look at the differences between two trains of clicks. Those of one whale are small. Those of two whales are as between trains that lie weeks apart. A mixture of both tells how many pairs fit one whale, by the hours between them.
"""

import pathlib
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
LARGE = 7  # ms from pulse to pulse
STEPS = [(0, 1 / 12), (0, 1), (1, 3), (3, 6), (6, 12), (12, 18), (18, 24), (24, 36), (36, 48), (48, 72), (72, 120)]  # hours between two trains
RULES, MORE, LESS = [(6, 18), (48, 120)], 0.5, 0.4  # hours, and the borders of the two rules
FAR = (240, 9600)  # hours: whales that have nothing to do with each other
APART = 5  # days without a measured train end a cluster, so all pairs of up to 120 hours lie within one
LEAST = 10  # clusters of days: with fewer a question stays open
HYDROPHONES = ["2017-06-13", "2024-08-07", "2025-04-10"]  # first day of the second, the third and the fourth
FINE, BAND = 0.005, 0.05  # ms: grid and smoothing of the differences between two whales
SHARE, OWN = np.linspace(0, 1, 101), np.linspace(0.02, 0.15, 14)  # the grid of the fit: share of one whale, spread of its differences in ms
DRAWS = 2000


def clusters(day):
    return np.cumsum(np.r_[True, np.diff(day) > APART]) - 1


def large(date, begin, spacing):
    """The trains with a large spacing, in order of time, and their clusters of days"""
    t = pd.DataFrame({"date": date, "begin": begin, "ms": spacing})
    t = t[t.ms >= LARGE]
    t["day"] = (pd.to_datetime(t.date) - pd.Timestamp("2015-01-01")).dt.days
    t["hour"] = 24 * t.day + t.begin / 3600
    t["hydrophone"] = np.searchsorted(HYDROPHONES, t.date.astype(str), "right")
    t = t.sort_values("hour", ignore_index=True)
    t["cluster"] = clusters(t.day)
    return t


class Pairs:
    """Differences between two trains, by the hours between them. Every pair of days weighs 1 in each step, however many trains it has"""

    def __init__(self, t):
        i, j = np.triu_indices(len(t), 1)
        day, hour, ms, c, h = (t[k].to_numpy() for k in ("day", "hour", "ms", "cluster", "hydrophone"))
        k = (hour[j] - hour[i] < FAR[1]) & (h[i] == h[j])
        i, j = i[k], j[k]
        gap, days, off, self.a, self.b, self.i, self.j = hour[j] - hour[i], day[i] * 10000 + day[j], np.abs(ms[i] - ms[j]), c[i], c[j], i, j
        self.clusters, self.steps = int(c.max()) + 1, {}
        for lo, hi in [*STEPS, *RULES, FAR]:
            k = np.flatnonzero((gap >= lo) & (gap < hi))
            one, of, n = np.unique(days[k], return_inverse=True, return_counts=True)
            self.steps[lo, hi] = k, off[k], 1 / n[of], len(one)
        if not self.steps[FAR][3]:
            raise SystemExit("no two trains lie weeks apart on one hydrophone")
        self.known = [len(set(self.a[self.steps[x][0]])) for x in RULES]  # clusters behind each rule
        self.size = round(off.max() / FINE) + 2

    def weights(self, step, times):
        k, _, w, _ = self.steps[step]
        return w * times[self.a[k]] * np.where(self.a[k] == self.b[k], 1, times[self.b[k]])

    def two(self, times):
        """Density of the differences between two whales, on the grid"""
        _, off, _, _ = self.steps[FAR]
        w = self.weights(FAR, times)
        if not w.sum():
            return None
        h = np.bincount(np.rint(off / FINE).astype(int), w, self.size)
        k = np.exp(-0.5 * (np.arange(-40, 41) * FINE / BAND) ** 2)
        y = np.convolve(np.r_[h[:0:-1], h], k, "same")[self.size - 1 :]
        return y / y.sum() / FINE

    def one(self, step, times, two):
        """Share of the pairs that fit one whale, and the spread of its differences: the most likely on the grid"""
        _, off, _, _ = self.steps[step]
        w = self.weights(step, times)
        off, w = off[w > 0], w[w > 0]
        if not len(w) or two is None:
            return np.nan, np.nan
        other = two[np.rint(off / FINE).astype(int)] + 1e-9
        best = max((((w @ np.log(np.outer(np.sqrt(2 / np.pi) / s * np.exp(-0.5 * (off / s) ** 2) - other, SHARE) + other[:, None]), s) for s in OWN)), key=lambda x: x[0].max())
        return SHARE[best[0].argmax()], best[1]

    def answer(self, steps, times=None):
        times = np.ones(self.clusters) if times is None else times
        two = self.two(times)
        return np.array([self.one(k, times, two) for k in steps])

    def limits(self, steps, draws):
        """95% limits from drawing whole clusters of days, everything worked out anew each time. None if more than 5% of the draws have no pair"""
        r = np.random.default_rng(1230)
        a = np.array([self.answer(steps, np.bincount(r.integers(0, self.clusters, self.clusters), minlength=self.clusters))[:, 0] for _ in range(draws)])
        return np.where(np.isnan(a).mean(axis=0) > 0.05, np.nan, np.nanquantile(a, [0.025, 0.975], axis=0))

    def rules(self, low, high):
        """Held or open"""
        return self.known[0] >= LEAST and low[0] > MORE, self.known[1] >= LEAST and high[1] < LESS


def tell(t, draws=DRAWS):
    p, steps = Pairs(t), [*RULES, *STEPS]
    now, (low, high) = p.answer(steps), p.limits(steps, draws)
    print(f"{len(t)} trains of {LARGE} ms and more on {t.day.nunique()} days in {p.clusters} clusters")
    print("hours between two trains, pairs of days, share that fits one whale (95% limits), spread of the differences of one whale, alike within 0.15 ms")
    for k, step in enumerate(steps):
        _, off, w, n = p.steps[step]
        name = f"{step[0]} to {step[1]} hours" if step[1] >= 1 else "less than 5 minutes"
        spread = f"{now[k][1]:.2f} ms" if now[k][0] > 0 else "not estimated"
        text = f"{name:>20}: {n:3d}, {100 * now[k][0]:3.0f}% ({100 * low[k]:.0f} to {100 * high[k]:.0f}), {spread}, {100 * (w @ (off < 0.15)) / w.sum():.0f}%"
        if k < 2:
            text += f". From {p.known[k]} clusters. {(f'Lower limit over {MORE:.0%}', f'Upper limit under {LESS:.0%}')[k]}: {'held' if p.rules(low, high)[k] else 'open'}"
        print(text)
    _, off, w, n = p.steps[FAR]
    print(f"{'10 to 400 days':>20}: {n:,}, alike within 0.15 ms {100 * (w @ (off < 0.15)) / w.sum():.0f}%")


def choices(t):
    """The two shares of the rules with other choices, without limits"""
    friends = np.array([((t.ms[t.day == d] - x).abs() < 0.15).sum() for d, x in zip(t.day, t.ms)])
    winter = t.date.str[5:7].astype(int).isin([11, 12, 1, 2, 3, 4])
    print("with other choices: share that fits one whale 6 to 18 hours and 48 to 120 hours apart, pairs of days")
    for title, k in (
        *((f"hydrophone {h + 1} alone, also for the differences between two whales", t.hydrophone == h) for h in sorted(set(t.hydrophone))),
        ("November to April", winter),
        ("May to October", ~winter),
        ("every second train of a day", t.groupby("day").cumcount() % 2 == 0),
        ("only trains that two others of the day agree with", friends > 2),
        ("7.5 ms and more", t.ms >= 7.5),
    ):
        x = t[k].reset_index(drop=True)
        p = Pairs(x.assign(cluster=clusters(x.day)))
        n = [p.steps[r][3] for r in RULES]
        print(f"   {title}: " + ", ".join(f"{100 * a:.0f}% ({m})" if m else "none" for a, m in zip(p.answer(RULES)[:, 0], n)))


def made(lengths, stay, r, males=65, trains=6, days=1460):
    """Four made-up years, and who made each train. Males come at random moments, each is heard for `stay` days, a fifth more or less, and gives six trains on average at random moments. The time between his pulses wanders from hour to hour, and 7% of the trains are measured wrong"""
    n = r.poisson(trains, r.poisson(males))
    who = np.repeat(np.arange(len(n)), n)
    come, long = r.uniform(0, days, len(n)), stay * r.uniform(0.8, 1.2, len(n))
    hour = 24 * (come[who] + long[who] * r.random(len(who)))
    order = np.argsort(hour)
    who, hour = who[order], hour[order]
    own, drift = r.choice(lengths, len(n)), {}
    ms = own[who] + np.array([drift.setdefault((x, int(h)), r.normal(0, 0.075)) for x, h in zip(who, hour)])
    ms = np.maximum(ms + np.where(r.random(len(ms)) < 0.93, r.normal(0, 0.035, len(ms)), r.uniform(-1, 1, len(ms))), LARGE)
    day = (hour // 24).astype(int)
    return pd.DataFrame({"day": day, "hour": hour, "ms": ms, "cluster": clusters(day), "hydrophone": 0}), who


def plant():
    """Made-up males, of which we know which trains are from one. What does the program find, and how often do the rules hold?"""
    t = known()
    lengths = t.ms[np.r_[True, np.diff(t.day) > 0]].to_numpy()
    r = np.random.default_rng(1230)
    print("share of pairs from one male, in truth and as found (95% of 60 histories), and how often the rule holds", flush=True)
    for stay in (0.25, 0.5, 1, 1.5, 2, 3, 4, 7, 14):
        a = np.empty((60, 2, 3))
        for n in range(len(a)):
            x, who = made(lengths, stay, r)
            p = Pairs(x)
            found, held = p.answer(RULES)[:, 0], p.rules(*p.limits(RULES, 200))
            for k, step in enumerate(RULES):
                q, _, w, _ = p.steps[step]
                a[n, k] = w @ (who[p.i[q]] == who[p.j[q]]) / w.sum(), found[k], held[k]
        text = []
        for k, name in enumerate(("6 to 18 hours apart", "2 to 5 days apart")):
            lo, hi = np.nanquantile(a[:, k, 1], [0.025, 0.975])
            text.append(f"{name} {np.nanmean(a[:, k, 0]):.0%} in truth, {np.nanmean(a[:, k, 1]):.0%} found ({100 * lo:.0f} to {100 * hi:.0f}), rule {k + 1} holds in {a[:, k, 2].mean():.0%}")
        print(f"each heard for {stay} days: " + "; ".join(text) + f"; both rules in {(a[:, 0, 2] * a[:, 1, 2]).mean():.0%}", flush=True)


def tables(folder, days):
    """The table of each day. None may be missing or be there twice"""
    import lengths as l

    f = {}
    for x in sorted(folder.rglob("MARS-*.txt")):
        if l.name(x) in f:
            raise SystemExit(f"two tables of {l.name(x)}")
        f[l.name(x)] = x
    gone = [d for d in days if d not in f]
    if gone or len(set(days)) != len(days):
        raise SystemExit(f"{len(gone)} of {len(days)} days have no table, {len(days) - len(set(days))} are named twice")
    return [f[d] for d in days]


def pull(folder, out, days):
    import lengths as l

    out.mkdir(exist_ok=True)
    print(sum(l.pull((f, out)) for f in tables(folder, days)), "trains of", len(days), "days")


def new():
    """All days of the plan, 347 and 1,159"""
    a, b = ((HERE / f).read_text().split() for f in ("days-2016.txt", "../monterey-sizes/new-days.txt"))
    assert (len(a), len(b), len(set(a + b))) == (347, 1159, 1506)
    return a + b


def known():
    t = pd.read_csv(HERE.parent / "monterey-lengths" / "trains.csv")
    return large(t.date, t.begin_s, t.spacing_ms)


if __name__ == "__main__":
    if sys.argv[1] == "try":
        t = known()
        for title, k in (("all", t.date > ""), ("2015, 2017 and 2018", t.date < "2019"), ("2019 to 2022", t.date > "2019")):
            print(f"\n---- {title}")
            x = t[k].reset_index(drop=True)
            tell(x.assign(cluster=clusters(x.day)))
        choices(t)
    elif sys.argv[1] == "plant":
        plant()
    else:
        sys.path.insert(0, str(HERE.parent / "monterey-lengths"))
        folder, out = map(pathlib.Path, sys.argv[2:4])
        if sys.argv[1] == "pull":
            pull(folder, out, pathlib.Path(sys.argv[4]).read_text().split())
        elif sys.argv[1] == "tell":
            import lengths as l

            days = new()
            gone = [d for d in days if not (out / f"{d}.npz").exists()]
            if gone:
                raise SystemExit(f"{len(gone)} of {len(days)} days are not fetched. Nothing is told")
            q = l.read(tables(folder, days), out)
            t = large(q.date, q.begin, q.spacing)
            tell(t)
            choices(t)
