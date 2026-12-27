"""Were there again many sperm whales near Jordan Basin in the spring of 2021? python3 spring.py FOLDER [AEON4-679], once. The rule is in plan.md, its test in test_spring.py

With the name of the second recorder behind it, its months are left out, because its shape was not good enough

FOLDER holds distance.csv and bearings.csv (../../whale-distances), heard.csv.gz and pulses.csv.gz (../heard.py)"""

import pathlib
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import count as c  # noqa: E402
from draw_2021 import SPRING, STAY  # noqa: E402

c.STAY.update(STAY)
c.PLACE.update(dict.fromkeys(STAY, "Jordan Basin"))
EDGE = 39000  # m, as in table.py: distance.py looks no farther than 40 km
ALONE = "AEON4-509"  # the recorder that was there from April to June
MAP = 0.0054  # whales per 100 km2 from April to June, the number in the plan


def whales(folder):
    """Each followed whale, as ../../whale-distances/table.py makes them, over a level floor, because the bearings of these recorders have no north"""
    key = [*c.KEY, "whale"]
    read = lambda name: pd.read_csv(folder / name, dtype={"recorder": str})
    w = read("bearings.csv")[[*key, "from", "to"]].merge(read("distance.csv")[[*key, "distance", "low", "high"]], on=key, how="outer", validate="one_to_one", indicator=True)
    if not (w._merge == "both").all():
        sys.exit(f"NOT COUNTED: {(w._merge == 'left_only').sum()} whales without a line of distance, {(w._merge == 'right_only').sum()} distances without a whale")
    w = w.drop(columns="_merge").astype(dict.fromkeys(("from", "to", "distance", "low", "high"), float))
    w[["distance", "low", "high"]] = w[["distance", "low", "high"]].where(lambda v: v <= EDGE)
    w["long"] = w["to"] - w["from"] + 1
    return c.measure(w.merge(read("pulses.csv.gz"), on=key, how="left", validate="one_to_one"), c.NEAR)


def complete(folder, w):
    """A recording that was lost would pass for one without whales. So nothing is counted unless all are there"""
    sample, heard = (pd.read_csv(f, dtype={"recorder": str}) for f in (HERE / "sample.csv.gz", folder / "heard.csv.gz"))
    m = sample.merge(heard, on=c.KEY, how="left", validate="one_to_one")
    said = m.set_index(c.KEY).whales
    found = w.groupby(c.KEY).size().reindex(said.index, fill_value=0)
    wrong = [f"{k} {n}" for k, n in (("recordings not heard:", m.seconds.isna().sum()), ("recordings with another number of whales:", (said != found).sum())) if n]
    if wrong or len(m) != 3400 or round(m.weight.sum()) != 24048:
        sys.exit("NOT COUNTED: " + ", ".join(wrong or ["another sample"]))


def parts(s):
    spring = s.month.isin(SPRING)
    return s[spring], s[~spring]


def judge(s, m, rng):
    x, y = parts(s)
    a, b = c.draws(x, rng), c.draws(y, rng)
    here, ratio = c.limits(a), c.limits(a / np.maximum(b, 1e-12))
    if here[0] > MAP and ratio[0] > 1:
        said = "SPRING AGAIN"
    elif ratio[1] < 1 or here[1] < MAP:
        said = "NOT AGAIN"
    else:
        said = "CANNOT TELL"
    return said, here, ratio


def show(s, m, rng):
    x, y = parts(s)
    said, here, ratio = judge(s, m, rng)
    t = c.on_map(x, m)
    print(f"April to June 2021: {c.rate(x):.4f} whales followed per 100 km2 nearer than 5 km (95% {here[0]:.4f} to {here[1]:.4f}). On the map {MAP} ({t.lower:.4f} to {t.upper:.4f}; {t.density:.5f} weighted by the time recorded)")
    print(f"Other months: {c.rate(y):.4f}. Ratio {c.ratio(x, y):.2f} (95% {ratio[0]:.2f} to {ratio[1]:.2f}), on the map {t.density / c.on_map(y, m).density:.2f}")
    print(said)
    x, y = parts(s[s.recorder == ALONE])  # another recorder may hear better or worse
    lo, hi = c.limits(c.draws(x, rng) / np.maximum(c.draws(y, rng), 1e-12))
    print(f"Within the first recorder alone: other months {c.rate(y):.4f} (February and March {c.rate(y[y.month < 4]):.4f}, July {c.rate(y[y.month == 7]):.4f}), ratio {c.ratio(x, y):.2f} (95% {lo:.2f} to {hi:.2f})")


if __name__ == "__main__":
    folder, rng, m = pathlib.Path(sys.argv[1]), np.random.default_rng(2021), c.chart()
    w = whales(folder)
    complete(folder, w)
    s, lost, empty = c.table(folder, w, sample=HERE / "sample.csv.gz")
    s, w = (x[~x.recorder.isin(sys.argv[2:])] for x in (s, w))
    print(f"{len(s)} recordings, {lost} more could not be heard, {empty} times six hours for which nothing stands")
    show(s, m, rng)

    print("\nWithout a vote")
    again = lambda some: (t := c.table(folder, some, sample=HERE / "sample.csv.gz")[0])[~t.recorder.isin(sys.argv[2:])]
    strict = again(w.assign(near=w.surely * w.pulses.notna()))
    x, y = parts(strict)
    lo, hi = c.limits(c.draws(x, rng))
    rich = (x.near * x.weight).groupby(x.day).sum()
    print(f"  strictest count (clear pulses, upper limit nearer than 5 km): April to June {c.rate(x):.4f} ({lo:.4f} to {hi:.4f}) on {(rich > 0).sum()} days, other months {c.rate(y):.4f}")
    for name, k in (("clear pulses", "pulsed"), ("by the upper limit of distance", "surely"), ("by its lower limit", "maybe")):
        x, y = parts(s)
        print(f"  {name}: April to June {c.rate(x, k):.4f}, other months {c.rate(y, k):.4f}")
    for near in (3000, 4000, 6000, 8000):
        x, y = parts(again(c.measure(w, near)))
        print(f"  circle of {near / 1000:.0f} km: April to June {c.rate(x, near=near):.4f}, other months {c.rate(y, near=near):.4f}")
    for r, q in w.groupby("recorder"):
        near = q[q.distance < c.NEAR]
        print(f"  {r}: {q.long[q.distance.notna()].sum() / q.long.sum():.0%} of the minutes of followed whales have a distance; of those nearer than 5 km {near.long[near.pulses.notna()].sum() / near.long.sum():.0%} have clear pulses")
    week = parts(s)[0]
    week = (week.near * week.weight).groupby(week.week).sum()
    print(f"  the strongest week has {week.max() / max(week.sum(), 1e-9):.0%} of April to June")
    for (year, month), q in s.groupby([s.day.dt.year, "month"]):
        lo, hi = c.limits(c.draws(q, rng))
        print(
            f"  {year}-{month:02d}: {c.rate(q):.4f} ({lo:.4f} to {hi:.4f}), map {c.on_map(q, m).density:.4f}; near whales on {q[q.near > 0].day.nunique()} of {q.day.nunique()} days,"
            f" sea {q.noise.median():.0f} dB"
        )
    s.assign(minutes=s.near * s.weight).groupby(["recorder", "year", "month"])[["time", "minutes"]].sum().reset_index().to_csv(folder / "months.csv", index=False)
