"""The lengths of the male sperm whales that Blandford took off Nova Scotia, August to October against the other months. A comparison without a verdict, see plan-catches.md

python3 catches.py seen       how many there are, when and how far apart, without a length
python3 catches.py power      how often so few groups would give a clear answer, if the lengths are dealt out by lot, half a minute
python3 catches.py count      the comparison
"""

import itertools
import math
import pathlib
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
FOOT, GAP, NEAR = 0.3048, 7, 50  # metres; days between two catches of one group; km between two catches on one ground
RECORDER = 42.30, 65.99


def males():
    w = pd.read_csv(HERE / "catches.csv", dtype=dict(date=str))
    w["date"] = pd.to_datetime(w.date)
    w = w.assign(year=w.date.dt.year, month=w.date.dt.month)
    w["late"] = w.month.isin((8, 9, 10))
    return w[(w.sex == 1) & w.length_ft.notna()].sort_values("date", ignore_index=True)


def km(a, b):
    """Between each place of a and each place of b, both as rows of latitude and longitude"""
    a, b = np.radians(np.atleast_2d(a))[:, None], np.radians(np.atleast_2d(b))[None]
    h = np.sin((a - b)[..., 0] / 2) ** 2 + np.cos(a[..., 0]) * np.cos(b[..., 0]) * np.sin((a - b)[..., 1] / 2) ** 2
    return 6371 * 2 * np.arcsin(np.sqrt(h))


def groups(w, gap=GAP):
    """Catches with no more than so many days between them and on one side of the calendar are one group. It is an episode of the fishery, and no known company of whales"""
    return (w.year.astype(str) + "-" + w.late.astype(str) + "-" + (w.groupby(["year", "late"]).date.diff().dt.days.fillna(0) > gap).groupby([w.year, w.late]).cumsum().astype(str)).to_numpy()


def ways(w, gap=GAP, calendar=False):
    """For each year with males on both sides: its rows, their groups, and every way to put as many groups on the side of August to October as there are, the real one first.
    With `calendar` only those that a window of 92 days somewhere in the year gives without cutting a group"""
    out, group = [], groups(w, gap)
    for y in sorted(w.year.unique()):
        k = (w.year == y).to_numpy()
        names = sorted(set(group[k]))
        real = tuple(g for g in names if w.late[k & (group == g)].iloc[0])
        if not 0 < len(real) < len(names):
            continue
        if calendar:
            day = w.date.dt.day_of_year.to_numpy()
            span = {g: (day[k & (group == g)].min(), day[k & (group == g)].max()) for g in names}
            found = {tuple(g for g in names if span[g][0] >= s and span[g][1] < s + 92) for s in range(-91, 367) if all(b < s or a >= s + 92 or (a >= s and b < s + 92) for a, b in span.values())}
            every = [real] + sorted(c for c in found if len(c) == len(real) and c != real)
        else:
            every = [real] + [c for c in itertools.combinations(names, len(real)) if c != real]
        out.append((k, group, every))
    return out


def apart(w, feet, **how):
    """The mean of August to October less the mean of the other months in each year, then the mean over the years with the weight a b / (a + b) for a and b males on the two sides. One value for each way, the real one first"""
    num, den = np.zeros(1), np.zeros(1)
    for k, group, every in ways(w, **how):
        side = np.array([np.isin(group[k], c) for c in every])
        a, b = side.sum(1), (~side).sum(1)
        weight = a * b / (a + b)
        num = np.add.outer(num, weight * ((side * feet[k]).sum(1) / a - (~side * feet[k]).sum(1) / b)).ravel()
        den = np.add.outer(den, weight).ravel()
    return num / den


def say(title, w, **how):
    used = np.isin(w.year, [w.year[k].iloc[0] for k, _, _ in ways(w)])
    if not used.any():
        return print(f"  {title}: no year with both sides")
    every, late = apart(w, w.length_ft.to_numpy(float), **how), w.late[used]
    d, year = every[0], w.year[used]
    print(
        f"  {title}: {late.sum()} males of August to October and {(~late).sum()} others in {', '.join(str(y) for y in sorted(set(year)))}, {(~used).sum()} in years with one side only. {d:+.1f} feet ({d * FOOT:+.2f} m), as little in {np.sum(every <= d + 1e-9)} of {len(every):,} ways"
    )


def seen(w):
    every = pd.read_csv(HERE / "catches.csv")
    print(f"{len(every)} sperm whales, {(every.sex == 1).sum()} males and {(every.sex == 2).sum()} females, males with a length {len(w)}. Stomach contents unknown in {(every.stomach == 0).sum()}")
    print(w.groupby(["year", "month"]).size().unstack(fill_value=0).to_string())
    print(f"Groups with no more than {GAP} days between two catches:")
    place = w[["latitude", "longitude_west"]].to_numpy()
    for g in sorted(set(groups(w)), key=lambda g: w.date[groups(w) == g].min()):
        q = w[groups(w) == g]
        print(f"  {q.date.min():%Y-%m-%d} to {q.date.max():%m-%d}: {len(q)} males, {'August to October' if q.late.iloc[0] else 'other months'}, {km(place[q.index], RECORDER).mean():.0f} km from the recorder at the entrance of the Gulf")
    total = sum((s := w.late[k]).sum() * (~s).sum() / len(s) for k, _, _ in ways(w))
    for k, _, _ in ways(w):
        a, b = place[k & w.late], place[k & ~w.late]
        print(f"  {w.year[k].iloc[0]}: weight {100 * len(a) * len(b) / (len(a) + len(b)) / total:.0f}%. The middle of the catches of the two sides lie {km(a.mean(0), b.mean(0))[0, 0]:.0f} km apart, the nearest two {km(a, b).min():.0f} km")
    print(
        f"Ways to deal the groups out: {math.prod(len(e) for _, _, e in ways(w))}, with gaps of 5 and 11 days {math.prod(len(e) for _, _, e in ways(w, 5))} and {math.prod(len(e) for _, _, e in ways(w, 11))}. Ways that a window of 92 days can give: {math.prod(len(e) for _, _, e in ways(w, calendar=True))}"
    )
    print(f"Males of 1972 with one of the other side within {NEAR} km: {near(w[w.year == 1972]).late.value_counts().to_dict()}")


def near(w):
    """Only males with one of the other side of the same year within some kilometres"""
    d = km(w[["latitude", "longitude_west"]].to_numpy(), w[["latitude", "longitude_west"]].to_numpy())
    other = (w.late.to_numpy()[:, None] != w.late.to_numpy()) & (w.year.to_numpy()[:, None] == w.year.to_numpy())
    return w[((d <= NEAR) & other).any(1)].reset_index(drop=True)


def power(w, draws=2000):
    rng, feet = np.random.default_rng(0), w.length_ft.to_numpy(float)
    for title, by in (("the whales of one day are alike", w.date), ("the whales of one group are alike", groups(w))):
        codes = pd.factorize(by)[0]
        for change in (0, -2, -4, -6):
            n = np.zeros(2)
            for _ in range(draws):
                own = rng.choice(feet, codes.max() + 1)  # half of the scatter belongs to the day or the group, half to the whale
                every = apart(w, feet.mean() + (own[codes] - feet.mean() + rng.choice(feet, len(w)) - feet.mean()) / np.sqrt(2) + change * w.late.to_numpy())
                n += [np.mean(every <= every[0] + 1e-9) <= 0.05, np.mean(every >= every[0] - 1e-9) <= 0.05]
            print(f"  {title}, true change {change:+d} feet: as low as in 5% of the ways or fewer in {100 * n[0] / draws:.1f}% of {draws:,}, as high in {100 * n[1] / draws:.1f}%", flush=True)


def count(w):
    say("all", w)
    say("only the ways that a window of 92 days can give", w, calendar=True)
    say("gaps of 5 days", w, gap=5)
    say("gaps of 11 days", w, gap=11)
    for title, k in (
        ("35 feet and more, the least that a land station might take", w.length_ft >= 35),
        ("37 feet and more, as the whales of the sound", w.length_ft >= 37),
        ("1970 alone", w.year == 1970),
        ("1971 alone", w.year == 1971),
        ("1972 alone", w.year == 1972),
    ):
        say(title, w[k].reset_index(drop=True))
    say(f"1972, only males with one of the other side within {NEAR} km", near(w[w.year == 1972]))
    print("By year and month, the mean in feet, how many, and how many of 46 feet (14 m) or more:")
    for y, g in w.groupby("year"):
        print(f"  {y}: " + ", ".join(f"{m}: {v.mean():.1f} ({len(v)}, {(v >= 46).sum()})" for m, v in g.groupby("month").length_ft))


if __name__ == "__main__":
    run = dict(seen=seen, power=power, count=count).get(sys.argv[1] if len(sys.argv) == 2 else "")
    run(males()) if run else sys.exit(__doc__)
