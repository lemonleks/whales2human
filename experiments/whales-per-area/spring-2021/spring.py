"""Were there again many sperm whales near Jordan Basin in the spring of 2021? python3 spring.py FOLDER, once. The rule is in plan.md, its test in test_spring.py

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


def whales(folder):
    """Each followed whale, as ../../whale-distances/table.py makes them, over a level floor, because the bearings of these recorders have no north"""
    key = [*c.KEY, "whale"]
    read = lambda name: pd.read_csv(folder / name, dtype={"recorder": str})
    w = read("bearings.csv")[[*key, "from", "to"]].merge(read("distance.csv")[[*key, "distance", "low", "high"]], on=key, how="left", validate="one_to_one")
    w = w.astype(dict.fromkeys(("from", "to", "distance", "low", "high"), float))
    w[["distance", "low", "high"]] = w[["distance", "low", "high"]].where(lambda v: v <= EDGE)
    w["long"] = w["to"] - w["from"] + 1
    return c.measure(w.merge(read("pulses.csv.gz"), on=key, how="left"), c.NEAR)


def parts(s):
    spring = s.month.isin(SPRING)
    return s[spring], s[~spring]


def judge(s, m, rng):
    x, y = parts(s)
    a, b = c.draws(x, rng), c.draws(y, rng)
    here, ratio = c.limits(a), c.limits(a / np.maximum(b, 1e-12))
    foretold = c.on_map(x, m).density
    if here[0] > foretold and ratio[0] > 1:
        said = "SPRING AGAIN"
    elif ratio[1] < 1 or here[1] < foretold:
        said = "NOT AGAIN"
    else:
        said = "CANNOT TELL"
    return said, here, ratio, foretold


def show(s, m, rng):
    x, y = parts(s)
    said, here, ratio, foretold = judge(s, m, rng)
    t = c.on_map(x, m)
    print(f"April to June 2021: {c.rate(x):.4f} whales followed per 100 km2 nearer than 5 km (95% {here[0]:.4f} to {here[1]:.4f}). On the map {foretold:.4f} ({t.lower:.4f} to {t.upper:.4f})")
    print(f"Other months: {c.rate(y):.4f}. Ratio {c.ratio(x, y):.2f} (95% {ratio[0]:.2f} to {ratio[1]:.2f}), on the map {foretold / c.on_map(y, m).density:.2f}")
    print(said)


if __name__ == "__main__":
    folder, rng, m = pathlib.Path(sys.argv[1]), np.random.default_rng(2021), c.chart()
    w = whales(folder)
    s, lost, empty = c.table(folder, w, sample=HERE / "sample.csv.gz")
    print(f"{len(s)} recordings, {lost} more could not be heard, {empty} times six hours for which nothing stands")
    show(s, m, rng)

    print("\nWithout a vote")
    strict = c.table(folder, w.assign(near=w.surely * w.pulses.notna()), sample=HERE / "sample.csv.gz")[0]
    x, y = parts(strict)
    lo, hi = c.limits(c.draws(x, rng))
    rich = (x.near * x.weight).groupby(x.day).sum()
    print(f"  strictest count (clear pulses, upper limit nearer than 5 km): April to June {c.rate(x):.4f} ({lo:.4f} to {hi:.4f}) on {(rich > 0).sum()} days, other months {c.rate(y):.4f}")
    for name, k in (("clear pulses", "pulsed"), ("by the upper limit of distance", "surely"), ("by its lower limit", "maybe")):
        x, y = parts(s)
        print(f"  {name}: April to June {c.rate(x, k):.4f}, other months {c.rate(y, k):.4f}")
    for near in (3000, 4000, 6000, 8000):
        x, y = parts(c.table(folder, c.measure(w, near), sample=HERE / "sample.csv.gz")[0])
        print(f"  circle of {near / 1000:.0f} km: April to June {c.rate(x, near=near):.4f}, other months {c.rate(y, near=near):.4f}")
    x, y = parts(s[s.recorder == ALONE])
    lo, hi = c.limits(c.draws(x, rng) / np.maximum(c.draws(y, rng), 1e-12))
    print(f"  the first recorder alone: other months {c.rate(y):.4f}, ratio {c.ratio(x, y):.2f} ({lo:.2f} to {hi:.2f})")
    for (year, month), q in s.groupby([s.day.dt.year, "month"]):
        lo, hi = c.limits(c.draws(q, rng))
        print(
            f"  {year}-{month:02d}: {c.rate(q):.4f} ({lo:.4f} to {hi:.4f}), map {c.on_map(q, m).density:.4f}; near whales on {q[q.near > 0].day.nunique()} of {q.day.nunique()} days,"
            f" sea {q.noise.median():.0f} dB"
        )
    s.assign(minutes=s.near * s.weight).groupby(["recorder", "year", "month"])[["time", "minutes"]].sum().reset_index().to_csv(folder / "months.csv", index=False)
