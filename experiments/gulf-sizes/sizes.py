"""Are the pulse spacings of large sperm whales at the entrance of the Gulf of Maine shorter from August to October? See plan.md

python3 sizes.py seen      the season of 2022, with which the question was made
python3 sizes.py power     how often the whole rule passes in made-up seasons, 5 minutes
python3 sizes.py count     the seasons of 2023 and 2024, by the plan. Then what stands beside it
"""

import pathlib
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "whale-minutes"))

import spacings

SEASONS = {"2022": "February 2022 to February 2023", "2023": "February 2023 to January 2024", "2024": "April 2024 to April 2025"}
READINGS = {"tallest": "the tallest good peak from 4.3 ms on", "by_2310": "the rule of T-2310"}
WINDOW = 92  # August to October has 92 days
LEAST, SIDE = 3, 3  # tracks that a week needs, and weeks on each side
TURNS = 52


def tracks():
    w = spacings.table()
    w = w[w.recorder.isin(SEASONS)].reset_index(drop=True)
    return w.assign(day=(w.t // 24).astype(int), again=spacings.back(w, "by_2310")[0])


def inside(day, turn=0):
    """Whether a day, counted from 1 January 1970, lies in August to October of its year, or in the 92 days that begin so many weeks after 1 August"""
    first = np.array([np.datetime64(f"{y}-08-01").astype(int) for y in range(2020, 2027)])
    since = np.asarray(day)[..., None] - first - 7 * np.asarray(turn)[..., None]
    return ((since >= 0) & (since < WINDOW)).any(-1)


def weeks(day, ms, start):
    """The middle spacing of each week with enough tracks, and the middle day of the week. A week begins at one of seven days"""
    week = (day - start) // 7
    order = np.lexsort((ms, week))
    week, ms = week[order], ms[order]
    at = np.flatnonzero(np.r_[True, week[1:] != week[:-1], True])
    n = np.diff(at)
    middle = np.array([(ms[a + (m - 1) // 2] + ms[a + m // 2]) / 2 for a, m in zip(at, n)])
    return middle[n >= LEAST], week[at[:-1]][n >= LEAST] * 7 + start + 3


def turned(day, ms):
    """For each turn of the calendar by a week the mean of the weeks in the window less the mean of the others, the mean of the seven ways to begin a week. The first is no turn.
    The window moves over the real dates, so that weeks without tracks stay where they are. Nothing where in one of the seven ways a side has too few weeks"""
    out = np.full((7, TURNS), np.nan)
    for start in range(7):
        v, middle = weeks(day, ms, start)
        late = inside(middle[:, None], np.arange(TURNS)[None])
        a, b = late.sum(0), (~late).sum(0)
        with np.errstate(invalid="ignore", divide="ignore"):
            d = (v[:, None] * late).sum(0) / a - (v[:, None] * ~late).sum(0) / b
        out[start] = np.where((a >= SIDE) & (b >= SIDE), d, np.nan)
    return out.mean(0)


def check():
    """The window by dates, also in a leap year and over New Year, and seasons that must not pass"""
    n = lambda date: np.datetime64(date).astype(int)
    for y in (2022, 2023, 2024):
        assert [bool(inside(n(f"{y}-{d}"))) for d in ("07-31", "08-01", "10-31", "11-01")] == [False, True, True, False], y
        assert [bool(inside(n(d), 13)) for d in (f"{y}-10-30", f"{y}-10-31", f"{y}-12-31", f"{y + 1}-01-01", f"{y + 1}-01-30", f"{y + 1}-01-31")] == [False, True, True, True, True, False], y
        assert sum(inside(np.arange(n(f"{y}-01-01"), n(f"{y + 1}-01-01")), 30)) == WINDOW, y
    day = np.repeat(np.arange(n("2023-05-01"), n("2023-12-20")), 3)
    late = inside(day)
    short, flat = turned(day, np.where(late, 5.0, 6.5)), turned(day, np.full(len(day), 6.0))
    assert abs(short[0] + 1.5) < 0.2 and verdict([[short, short]] * 2) == "shorter from August to October" and verdict([[-short, -short]] * 2) == "longer from August to October"
    assert verdict([[flat, flat]] * 2) == verdict([[short, short], [flat, flat]]) == verdict([[short], [short]]) == verdict([[], []]) == verdict([[short, short], [short, short * np.nan]]) == "not shown"


def together(turns):
    """The mean of the seasons, the share of all turns, each season by itself, that give as little, and the share that give as much"""
    if not turns:
        return np.nan, 1.0, 1.0
    every = turns[0] if len(turns) == 1 else np.add.outer(turns[0], turns[1]) / 2
    every, real = every[np.isfinite(every)], every.flat[0]
    return (real, np.mean(every <= real + 1e-9), np.mean(every >= real - 1e-9)) if np.isfinite(real) else (np.nan, 1.0, 1.0)


def passes(turns, sign=-1):
    """A reading passes if both seasons have it, the spacings are shorter in each (longer with the other sign), and the mean of the two is as low (as high) in 5% of the turns or fewer"""
    return len(turns) == 2 and together(turns)[1 if sign < 0 else 2] <= 0.05 and all(sign * t[0] > 0 for t in turns)


def verdict(readings):
    return "shorter from August to October" if all(passes(v) for v in readings) else "longer from August to October" if all(passes(v, 1) for v in readings) else "not shown"


def read(k, column):
    k = k.dropna(subset=[column])
    return [turned(g.day.to_numpy(), g[column].to_numpy()) for _, g in k.groupby("recorder")]


def say(title, k, column):
    turns = read(k, column)
    if not turns:
        return print(f"  {title}: no tracks") or turns
    d, low, high = together(turns)
    text = f"  {title}: {k[column].notna().sum():,} tracks, {d:+.2f} ms ({', '.join(f'{t[0]:+.2f}' for t in turns)}), {100 * low:.1f}% of the turns give as little, {100 * high:.1f}% as much"
    if len(turns) == 2 and np.isfinite(d):
        alike = turns[0] + turns[1]
        alike = alike[np.isfinite(alike)]
        text += f". With both seasons turned alike {100 * np.mean(alike <= alike[0] + 1e-9):.1f}% as little"
    print(text)
    return turns


def beside(k):
    noise = pd.concat([pd.read_csv(HERE.parent / "whale-minutes/recordings" / f"{r}.csv.gz", dtype=dict(recording=str)).assign(recorder=r) for r in k.recorder.unique()])
    k = k.merge(noise[["recorder", "recording", "noise"]], on=["recorder", "recording"], how="left")
    middle = k.recorder.map(k.dropna(subset=["tallest"]).drop_duplicates(["recorder", "recording"]).groupby("recorder").noise.median())  # one vote for each recording that has a peak
    print("Without a vote:")
    for title, q in (("the quieter half of the recordings", k[k.noise <= middle]), ("the louder half", k[k.noise > middle]), ("18 dB over the noise or more", k[k.loud >= 18]), ("a click every 0.55 s or more", k[k.interval >= 0.55])):
        for column in READINGS:
            say(f"{title}, {READINGS[column]}", q, column)
    say("found again within 3 hours, the rule of T-2310", k[k.again > 0], "by_2310")
    late = pd.Series(inside(k.day.to_numpy()), k.index)
    for r, g in k.groupby("recorder"):
        for title, q in (("August to October", g[late[g.index]]), ("the other months", g[~late[g.index]])):
            size = pd.cut(q.tallest, [spacings.LONG, 5, 6.5, 9])
            days = {str(c): q.day[size == c].nunique() for c in size.cat.categories}
            took = {str(c): f"{q.by_2310[size == c].notna().sum()} of {(size == c).sum()}" for c in size.cat.categories}
            print(f"  {r}, {title}: {q.day.nunique()} days with tracks. Days with a tallest good peak of {', '.join(f'{c} ms {n}' for c, n in days.items())}. The rule takes {', '.join(took.values())}")
        month = pd.to_datetime(g.day, unit="D").dt.month
        print(f"  {r}, middle by month: " + ", ".join(f"{m}: {v:.1f} ({n})" for m, v, n in g.groupby(month).tallest.agg(["median", "count"]).itertuples() if n))


def rival(k, hours):
    """What the made-up seasons need of 2022: when its tracks were, which belong together, and how often the rule takes a peak of each size in and out of the window"""
    g = k[(k.recorder == "2022") & k.tallest.notna()].sort_values("t")
    s, t = spacings.hundredths(g.tallest), g.t.to_numpy()
    group, n = np.arange(len(g)), 0
    for i in range(len(g)):  # a track belongs to the last one within so many hours that has its spacing
        near = np.flatnonzero((t[i] - t[:i] <= hours) & (np.abs(s[:i] - s[i]) < spacings.SAME))
        group[i] = group[near[-1]] if len(near) else (n := n + 1)
    late = inside(g.day.to_numpy())
    size, takes = np.digitize(g.tallest, [5, 6.5]), g.by_2310.notna().to_numpy()
    rate = np.array([[takes[(late == x) & (size == c)].mean() for c in range(3)] for x in (False, True)])
    return g.day.to_numpy(), g.tallest.to_numpy(), group, late, rate


def power(k, draws=1000):
    rng = np.random.default_rng(0)

    def tell(title, seasons):
        n, apart = np.zeros(4), []
        for _ in range(draws):
            pair = seasons()
            both = [[turned(*season[c]) for season in pair] for c in range(2)]
            v = verdict(both)
            n += [passes(both[0]), passes(both[1]), v.startswith("shorter"), v.startswith("longer")]
            apart.append([together(x)[0] for x in both])
        n = 100 * n / draws
        print(f"  {title}: {n[2]:.1f}% shorter, {n[3]:.1f}% longer. One reading alone gives shorter in {n[0]:.0f}% and {n[1]:.0f}%. In the mean {' and '.join(f'{x:+.2f}' for x in np.nanmean(apart, 0))} ms", flush=True)

    for hours, stay in ((3, "A whale stays as long as its spacing comes back within 3 hours"), (168, "A whale stays as long as its spacing comes back within a week")):
        day, ms, group, late, rate = rival(k, hours)
        last = max(np.ptp(day[group == g]) for g in np.unique(group))
        print(f"{stay}: {len(ms):,} tracks of {len(np.unique(group)):,} whales, one of up to {np.bincount(group).max()} tracks, one over {last} days. {draws:,} pairs of seasons")

        def made(share, by):
            out = []
            for _ in range(2):
                own = rng.choice(ms, group.max() + 1)
                other = np.where(rng.random(len(own)) < share, rng.choice(ms[ms < 5], len(own)), own)
                x = np.clip(np.where(late, other[group], own[group]) + rng.normal(0, 0.025, len(ms)), 4.301, 8.999)
                take = rng.random(len(ms)) < (rate.mean() if by is None else by[late.astype(int), np.digitize(x, [5, 6.5])])
                out.append([(day, x), (day[take], x[take])])
            return out

        tell("nothing there, the rule of T-2310 takes all sizes alike", lambda: made(0, None))
        tell("nothing there, it takes them as in 2022", lambda: made(0, rate))
        tell("15% of the whales of August to October replaced by short ones", lambda: made(0.15, None))
        tell("30%", lambda: made(0.3, None))

    g = k[k.tallest.notna()].sort_values("t")
    group, takes = rival(k, 3)[2], g.by_2310.notna().to_numpy()

    def thinned():
        out = []
        for n in (860, 568):  # so many tracks of 2023 and 2024 pass the rule of T-2310
            order = rng.permutation(group.max() + 1)
            many = np.cumsum(np.bincount(group, takes, group.max() + 1)[order])
            q = g[np.isin(group, order[: np.searchsorted(many, n) + 1])]
            out.append([(q.day.to_numpy(), q.tallest.to_numpy()), (q.day[q.by_2310.notna()].to_numpy(), q.by_2310.dropna().to_numpy())])
        return out

    print("The whales of 2022 as they were, by lot as many as 2023 and 2024 have")
    tell("the pattern of 2022 itself", thinned)


if __name__ == "__main__":
    check()
    k = tracks()
    if sys.argv[1:] == ["seen"]:
        k = k[k.recorder == "2022"]
        print("2022")
        for column, title in READINGS.items():
            say(title, k, column)
        beside(k)
    elif sys.argv[1:] == ["power"]:
        power(k[k.recorder == "2022"])
    elif sys.argv[1:] == ["count"]:
        k = k[k.recorder != "2022"]
        print("2023 and 2024")
        print("BY THE PLAN: " + verdict([say(title, k, column) for column, title in READINGS.items()]))
        beside(k)
    else:
        sys.exit(__doc__)
