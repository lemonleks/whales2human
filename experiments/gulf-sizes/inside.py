"""Is it so at two other recorders of AEON too? See plan-inside.md

python3 inside.py seen      the season of 2022 at the entrance, that we know, read from the tables of T-2310
python3 inside.py power     how often the rule passes in made-up seasons, 5 minutes
python3 inside.py count     Jordan Basin 2022 and 2023 and the Eastern Coastal Shelf 2022, by the plan. Then what stands beside it
"""

import sys

import numpy as np
import pandas as pd

# isort: split
import sizes

sys.path.insert(0, str(sizes.HERE.parent / "who"))
import who

PLACES = {"Jordan Basin": ("jordan2022", "jordan2023"), "Eastern Coastal Shelf": ("georges2022",)}  # the names of the files of T-2310, "georges" is AEON2
NAMES = [n for names in PLACES.values() for n in names]
READINGS = {"tallest": "the tallest peak from 4.3 ms on", "by_2310": "the rule of T-2310"}
GOOD = 6  # times the scatter, for the tallest peak


def tracks(names):
    out = []
    for name in names:
        d = who.load(name)
        stamp = pd.to_datetime([r.split(".")[1] for r in d["rec"]], format="%Y%m%dT%H%M%SZ")
        tall = [p[(p[:, 0] > who.LOW) & (p[:, 0] < who.HIGH) & (p[:, 1] >= GOOD)] for p in d["peaks"]]
        out.append(pd.DataFrame(dict(recorder=name, t=(stamp - pd.Timestamp(0)) / pd.Timedelta("1h"), tallest=[p[0, 0] if len(p) else np.nan for p in tall], by_2310=d["best"][:, 0], interval=np.exp(d["pace"]))))
    k = pd.concat(out, ignore_index=True)
    return k.assign(day=(k.t // 24).astype(int))


def read(k, column):
    return {n: sizes.turned(*k.loc[(k.recorder == n) & k[column].notna(), ["day", column]].to_numpy().T) for n in k.recorder.unique()}


def together(turns):
    """The mean of the seasons, and the share of all turns that give as little, and that give as much. Seasons of one year are turned alike, since they share the weather and perhaps whales"""
    years = {}
    for n, t in turns.items():
        years[n[-4:]] = years.get(n[-4:], 0) + t
    every = np.zeros(1)
    for t in years.values():
        every = np.add.outer(every, t).ravel()
    every, real = every[np.isfinite(every)] / len(turns), every[0] / len(turns)
    return (real, np.mean(every <= real + 1e-9), np.mean(every >= real - 1e-9)) if np.isfinite(real) else (np.nan, 1.0, 1.0)


def passes(turns, sign):
    """The mean of the seasons is as low (as high) in 5% of the turns or fewer, and each place has the same sign"""
    return together(turns)[1 if sign < 0 else 2] <= 0.05 and all(sign * np.mean([turns[n][0] for n in names]) > 0 for names in PLACES.values())


def verdict(both):
    return "shorter from August to October" if all(passes(v, -1) for v in both) else "longer from August to October" if all(passes(v, 1) for v in both) else "not shown"


def say(title, k, column):
    turns = read(k, column)
    d, low, high = together(turns)
    print(f"  {title}: {k[column].notna().sum():,} tracks, {d:+.2f} ms ({', '.join(f'{n} {t[0]:+.2f}' for n, t in turns.items())}), {100 * low:.1f}% of the turns give as little, {100 * high:.1f}% as much")
    return turns


def power(k, draws=1000):
    """Sizes by lot from those of the season, for tracks at the real times. Nothing of the real order in time is printed"""
    rng, rate = np.random.default_rng(0), sizes.rival(sizes.tracks(), 3)[4]
    for hours in (3, 168):
        parts = []
        for n in NAMES:
            g = k[(k.recorder == n) & k.tallest.notna()].sort_values("t")
            s, t, group, m = np.rint(100 * g.tallest.to_numpy()), g.t.to_numpy(), np.zeros(len(g), int), 0
            for i in range(len(g)):
                near = np.flatnonzero((t[i] - t[:i] <= hours) & (np.abs(s[:i] - s[i]) < 10))
                group[i], m = (group[near[-1]], m) if len(near) else (m, m + 1)
            parts.append((n, g.day.to_numpy(), g.tallest.to_numpy(), group, sizes.inside(g.day.to_numpy()), g.by_2310.notna().mean()))
        print(f"A whale stays as long as its spacing comes back within {hours} hours: {sum(len(p[1]) for p in parts):,} tracks of {sum(p[3].max() + 1 for p in parts)} whales. {draws:,} draws")
        for title, share, alike in (
            ("nothing there, the rule of T-2310 takes all sizes alike", 0, True),
            ("nothing there, it takes them as at the entrance in 2022", 0, False),
            ("15% of the whales of August to October replaced by some under 5 ms", 0.15, True),
            ("30%", 0.3, True),
        ):
            n, apart = np.zeros(2), []
            for _ in range(draws):
                both = [{}, {}]
                for name, day, ms, group, late, took in parts:
                    own = rng.choice(ms, group.max() + 1)
                    other = np.where(rng.random(len(own)) < share, rng.uniform(4.3, 5, len(own)), own)
                    x = np.clip(np.where(late, other[group], own[group]) + rng.normal(0, 0.025, len(ms)), 4.301, 8.999)
                    take = rng.random(len(ms)) < (took if alike else rate[late.astype(int), np.digitize(x, [5, 6.5])] * took / rate.mean())
                    both[0][name], both[1][name] = sizes.turned(day, x), sizes.turned(day[take], x[take])
                v = verdict(both)
                n += [v.startswith("shorter"), v.startswith("longer")]
                apart.append([together(t)[0] for t in both])
            print(f"  {title}: {100 * n[0] / draws:.1f}% shorter, {100 * n[1] / draws:.1f}% longer. In the mean {' and '.join(f'{x:+.2f}' for x in np.nanmean(apart, 0))} ms", flush=True)


if __name__ == "__main__":
    sizes.check()
    if sys.argv[1:] == ["seen"]:
        print("The entrance in 2022, from the tables of T-2310")
        for column, title in READINGS.items():
            say(title, tracks(["2022"]), column)
    elif sys.argv[1:] == ["power"]:
        power(tracks(NAMES))
    elif sys.argv[1:] == ["count"]:
        k = tracks(NAMES)
        print("Jordan Basin 2022 and 2023, Eastern Coastal Shelf 2022")
        print("BY THE PLAN: " + verdict([say(title, k, column) for column, title in READINGS.items()]))
        print("Without a vote:")
        for column, title in READINGS.items():
            say(f"a click every 0.55 s or more, {title}", k[k.interval >= 0.55], column)
        more = tracks(["georges2022", "georges2023", "georges2024", "jordan2022", "jordan2023", "wilkinson2023", "wilkinson2024", "basin2021", "basin2023"])
        for n, g in more.groupby("recorder"):
            month = pd.to_datetime(g.day, unit="D").dt.month
            print(f"  {n}, middle by month: " + ", ".join(f"{m}: {v:.1f} ({c})" for m, v, c in g.groupby(month).tallest.agg(["median", "count"]).itertuples() if c))
    else:
        sys.exit(__doc__)
