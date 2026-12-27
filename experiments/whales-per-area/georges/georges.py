"""Are sperm whales in Georges Basin in spring and gone in late summer? python3 georges.py FOLDER, once. The rule is in plan.md, its test in test_georges.py

FOLDER holds heard.csv.gz and pulses.csv.gz (../heard.py) and bearings.csv (../../whale-distances/bearings.py)"""

import pathlib
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import count as c  # noqa: E402
from draw_georges import LATE, SPRING, STAY  # noqa: E402

c.STAY.update(STAY)
c.PLACE.update(dict.fromkeys(STAY, "Georges Basin"))
RECORDINGS, ALL = 5100, 55368
MAP = dict(zip(range(1, 13), (0.006, 0.010, 0.017, 0.005, 0.008, 0.014, 0.016, 0.047, 0.135, 0.022, 0.004, 0.003)))  # whales per 100 km2 within 5 km, ../spring-2025/five-places.txt


def read(folder, name):
    return pd.read_csv(folder / name, dtype={"recorder": str})


def table(folder):
    """One line for each recording: the time it stands for and the minutes in which whales are followed in it, at any distance"""
    key = [*c.KEY, "whale"]
    w = read(folder, "bearings.csv")[[*key, "from", "to"]].merge(read(folder, "pulses.csv.gz"), on=key, how="left", validate="one_to_one")
    w = w.astype({"from": float, "to": float, "pulses": float})
    w["followed"] = w["to"] - w["from"] + 1
    w["pulsed"] = w.followed * w.pulses.notna()
    s = pd.read_csv(HERE / "sample.csv.gz", dtype={"recorder": str}).merge(read(folder, "heard.csv.gz"), on=c.KEY, how="left", validate="one_to_one")
    s = s.merge(w.groupby(c.KEY).agg(followed=("followed", "sum"), pulsed=("pulsed", "sum"), n=("followed", "size")).reset_index(), on=c.KEY, how="left")
    s[["followed", "pulsed", "n"]] = s[["followed", "pulsed", "n"]].fillna(0.0)
    if len(s) != RECORDINGS or round(s.weight.sum()) != ALL or s.seconds.isna().any() or (s.n != s.whales).any():
        sys.exit(f"NOT COUNTED: {s.seconds.isna().sum()} recordings not heard, {(s.n != s.whales).sum()} with another number of whales than heard.py says, {len(s)} in the sample")
    s["day"] = pd.to_datetime(s.recording.str[:8])
    s["month"] = s.day.dt.month
    s["week"] = (s.day - s.recorder.map({r: pd.Timestamp(a) for r, (_, a, _) in STAY.items()})).dt.days // 7
    s["time"] = s.weight * s.seconds / 60
    return s


def rate(x, kind="followed"):
    """Whales followed at any moment, in the mean"""
    return (x[kind] * x.weight).sum() / x.time.sum()


def draws(x, rng, kind="followed"):
    return c.draws(x, rng, kind) * c.area(c.NEAR)


def judge(s, rng, kind="followed"):
    x, y = s[s.month.isin(SPRING)], s[s.month.isin(LATE)]
    low, high = c.limits(draws(x, rng, kind) / np.maximum(draws(y, rng, kind), 1e-12))
    each = {r: (rate(q[q.month.isin(SPRING)], kind), rate(q[q.month.isin(LATE)], kind)) for r, q in s.groupby("recorder")}
    said = "INSIDE IN SPRING" if low > 1 and all(a > b for a, b in each.values()) else "NOT SO" if high < 1 else "CANNOT TELL"
    return said, c.over(rate(x, kind), rate(y, kind)), low, high, each


if __name__ == "__main__":
    folder, rng = pathlib.Path(sys.argv[1]), np.random.default_rng(2022)
    s = table(folder)
    said, ratio, low, high, each = judge(s, rng)
    x, y = s[s.month.isin(SPRING)], s[s.month.isin(LATE)]
    f = lambda m: np.mean([MAP[k] for k in m])
    print(f"Whales followed at any moment, any distance. February to May {rate(x):.4f}, July to October {rate(y):.4f}. Ratio {ratio:.2f} (95% {low:.2f} to {high:.2f}), on the map {f(SPRING) / f(LATE):.2f}")
    for r, (a, b) in each.items():
        print(f"  {r}: {a:.4f} and {b:.4f}")
    print(said)
    print("\nWithout a vote")
    said, ratio, low, high, each = judge(s, rng, "pulsed")
    print(f"  clear pulses alone: ratio {ratio:.2f} ({low:.2f} to {high:.2f}): {said}")
    for r, q in s.groupby("recorder"):
        print(f"  {r}: whales with clear pulses have {q.pulsed.mul(q.weight).sum() / max(q.followed.mul(q.weight).sum(), 1e-9):.0%} of the minutes")
        for (year, month), m in q.groupby([q.day.dt.year, "month"]):
            print(
                f"    {year}-{month:02d}: {rate(m):.4f}; a whale in {(m.followed > 0).sum()} of {len(m)} recordings, on {m[m.followed > 0].day.nunique()} of {m.day.nunique()} days; clicks in {(m.clicks > 0).mean():.0%}"
                f" of the recordings; sea {m.noise.median():.0f} dB; map {MAP[month]:.3f}"
            )
    week = s[s.month.isin(SPRING)]
    week = (week.followed * week.weight).groupby([week.recorder, week.week]).sum()
    print(f"  the strongest week has {week.max() / max(week.sum(), 1e-9):.0%} of February to May")
