"""What does the verdict of georges.py rest on? python3 beside.py FOLDER, FOLDER as there, with machines.csv. No vote, written before the count"""

import pathlib
import sys

import georges as g
import numpy as np
import pandas as pd

CLOCK, STILL = 1.0, 1.0  # % from one interval to the next, degrees: less of both is called a machine. The 61 whales of known.py have 1.1 % at least

if __name__ == "__main__":
    folder = pathlib.Path(sys.argv[1])
    s = g.table(folder)
    m = g.read(folder, "machines.csv")
    clock = m[(m.uneven < CLOCK) & (m.moved < STILL)]
    print(f"{len(m)} whales followed. Like a clock from one direction: {len(clock)}. With clear pulses: {m.pulses.notna().sum()}. Uneven by {m.uneven.min():.1f} to {m.uneven.max():.1f} %, middle {m.uneven.median():.1f}")

    x = s[s.followed > 0].sort_values("day")
    print("\nVisits (days with a followed whale, not more than two days apart)")
    for r, q in x.groupby("recorder"):
        visit = (q.day.diff().dt.days > 2).cumsum()
        for _, v in q.groupby(visit):
            name = "February to May" if v.month.iloc[0] in g.SPRING else "July to October" if v.month.iloc[0] in g.LATE else "neither"
            print(f"  {r} {v.day.min():%Y-%m-%d} to {v.day.max():%Y-%m-%d}: {len(v)} recordings, {v.followed.sum():.0f} minutes, weighted {(v.followed * v.weight).sum():.0f} ({name})")

    print("\nBy calendar year, whales followed at any moment (recordings with a whale)")
    for y, q in s.groupby(s.day.dt.year):
        part = lambda months: q[q.month.isin(months)]
        print(f"  {y}: " + "; ".join(f"{n} {g.rate(p):.4f} ({(p.followed > 0).sum()} of {len(p)})" if len(p) else f"{n} no recordings" for n, p in (("February to May", part(g.SPRING)), ("July to October", part(g.LATE)))))

    say = lambda name, q: print(f"  {name}: " + (lambda j: f"{j[0]}, ratio {j[1]:.2f} ({j[2]:.2f} to {j[3]:.2f})")(g.judge(q, np.random.default_rng(2022))))
    print("\nThe rule again")
    say("as it is", s)
    first = s.recorder.map({r: pd.Timestamp(a) for r, (_, a, _) in g.STAY.items()})
    for k in range(1, 7):
        say(f"weeks begin {k} days later", s.assign(week=((s.day - first).dt.days - k) // 7))
    if len(x):
        weight = (x.followed * x.weight).groupby([x.recorder, (x.groupby("recorder").day.diff().dt.days.fillna(99) > 2).cumsum()]).sum()
        best = x.set_index([x.recorder, (x.groupby("recorder").day.diff().dt.days.fillna(99) > 2).cumsum()]).loc[weight.idxmax()]
        gone = s.recording.isin(best.recording) & s.recorder.isin(best.recorder)
        say(f"without the strongest visit ({best.day.min():%Y-%m-%d} to {best.day.max():%Y-%m-%d})", s.assign(followed=s.followed.where(~gone, 0.0)))
    b = g.read(folder, "bearings.csv")
    b["minutes"] = b["to"].astype(float) - b["from"].astype(float) + 1
    lost = b.merge(clock[[*g.c.KEY, "whale"]], on=[*g.c.KEY, "whale"]).groupby(g.c.KEY).minutes.sum().rename("lost").reset_index()
    t = s.merge(lost, on=g.c.KEY, how="left")
    say("without those like a clock", s.assign(followed=(t.followed - t.lost.fillna(0)).to_numpy()))
    say("the year 2022 against 2022 alone", s[(s.recorder == "AEON3-509") & (s.day.dt.year == 2022)])
    say("the year 2024 against 2024 alone", s[(s.recorder == "AEON3-501") & (s.day.dt.year == 2024)])
