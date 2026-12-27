"""A rule that finds the males: not the usual time between clicks counts, but whether slow clicks come in steady rows. plan-slow.md

    python3 slow.py try                                              the parts of the rule on rows made by hand
    python3 slow.py known clall.txt ListOfTagsUsed.txt               the 55 whales on which it was chosen
    python3 slow.py new clall.txt ListOfTagsUsed.txt slow.csv        the whales that had no part in it

THE RULE. An hour of clicks, 600 or more. All gaps from 0.3 to 2.5 s. A slow row: three or more gaps one after the other, each 0.8 s or more and within a fifth of the one before. If one gap in
twenty or more stands in a slow row, a grown male clicks there. Inputs as in tags.py, needs numpy and pandas"""

import hashlib
import sys

import numpy as np
from tags import MALES, SHA, share
from tags import classes as windows

SLOW, ROW, ALIKE, LEAST, HOUR, CLICKS = 0.8, 3, 0.2, 0.05, 3600, 600
# under 11 m by their pulses, sex unknown, where groups of females live. Lengths: the table of the same authors that gave those of the males in tags.py
SMALL = """pm10_211b pm10_222a pm10_222b pm10_226a pm10_228a pm10_228b pm10_230a sw21_196a sw21_209a sw21_211a sw21_215a sw21_215b sw21_221a sw21_230a sw21_242a
sw02_239b sw02_254c sw03_162a sw03_163a sw03_164a sw03_165b sw03_173b""".split()


def slow_share(t):
    """The share of the gaps that stand in slow rows"""
    g = np.diff(np.asarray(t, float))
    slow = (g >= SLOW) & (g < 2.5)
    like = np.r_[False, slow[1:] & slow[:-1] & (abs(np.diff(np.log(np.maximum(g, 1e-3)))) < ALIKE)]  # this gap goes on with the row of the one before
    edge = np.flatnonzero(np.diff(np.r_[0, like, 0]))
    long = edge[1::2] - edge[::2] + 1
    return long[long >= ROW].sum() / max(np.sum((g >= 0.3) & (g < 2.5)), 1)


def hours(t, length=HOUR):
    t = np.unique(t)
    for a in np.arange(t[0], t[-1], length):
        q = t[(t >= a) & (t < a + length)]
        if len(q) >= CLICKS * length / HOUR:
            yield q


def asked(t, lost=0.0, draw=None, length=HOUR):
    """Hours of one whale: how many, in how many the rule says male, in how many the usual window of five minutes is one of an adult male and of a social group"""
    out = []
    for q in hours(t, length):
        c = windows(q)[:, 0].astype(int)
        most = np.bincount(c, minlength=3).argmax() if len(c) else 1
        k = q if not lost else q[draw.random(len(q)) >= lost]
        out.append((slow_share(k) >= LEAST, most == 2, most == 0))
    return np.array(out, float).reshape(-1, 3)


def say(name, whales, draw, lost=0.0, length=HOUR):
    """whales: tag -> click times. Each whale one vote"""
    v = {tag: a for tag, t in whales.items() if len(a := asked(t, lost, draw, length))}
    m, low, high = share([a.mean(0) for a in v.values()], [tag[:8] for tag in v], draw)
    print(f"{name}: {len(v)} of {len(whales)} whales, {sum(map(len, v.values()))} hours. The rule says male in {m[0]:.0%} ({low[0]:.0%} to {high[0]:.0%}). By the most common window: adult male {m[1]:.0%}, social group {m[2]:.0%}")
    return v, low[0], high[0]


if __name__ == "__main__":
    draw = np.random.default_rng(1)
    if sys.argv[1:] == ["try"]:
        at = lambda *g: np.cumsum([0, *g])
        assert slow_share(at(*[0.5] * 20)) == 0
        assert slow_share(at(*[0.5] * 17, 1, 1, 1)) == 3 / 20
        assert slow_share(at(*[0.5] * 18, 1, 1)) == 0  # two are no row
        assert slow_share(at(*[0.5] * 17, 1, 1.5, 1)) == 0  # not steady
        assert slow_share(at(0.9, 0.9, 0.9, 0.5, 0.9, 0.9, 0.9, 0.9)) == 7 / 8
        assert slow_share(at(0.9, 0.9, 0.9, 3.0, 0.9, 0.9)) == 3 / 5  # a pause ends a row and is no gap
        t = np.cumsum(0.5 * np.exp(draw.normal(0, 0.05, 7000)))
        print("a whale at 0.5 s with every fifth click lost:", round(slow_share(t[draw.random(7000) > 0.2]), 3), " every third:", round(slow_share(t[draw.random(7000) > 1 / 3]), 3))
        sys.exit(print("the parts of the rule do what they say"))
    import pandas as pd

    for i, right in SHA.items():
        assert hashlib.sha256(open(sys.argv[i + 1], "rb").read()).hexdigest() == right, sys.argv[i + 1]
    clicks = pd.read_csv(sys.argv[2], sep=" ", header=None, skiprows=1, names=["row", "t", "tag", "z"], usecols=["t", "tag"])
    sex = pd.read_csv(sys.argv[3], sep=" ", header=None, skiprows=1, names=["row", "tag", "place", "year", "sex", "duration", "clicks", "rate", "dives"]).set_index("tag")
    times = {tag: v.to_numpy() for tag, v in clicks.groupby("tag").t}
    if sys.argv[1] == "known":
        for lost in (0, 0.1, 0.2, 0.3):
            print(f"\n{lost:.0%} of the clicks taken away by chance")
            say("17 grown males", {t: times[t] for t in MALES}, draw, lost)
            say("38 females", {t: times[t] for t in sex.index[sex.sex.isin(["F", "AF"])]}, draw, lost)
        sys.exit()
    males, small = {t: v for t, v in times.items() if t not in sex.index}, {t: times[t] for t in SMALL}
    assert len(males) == 32 and set(SMALL) <= set(sex.index[sex.sex == "UN"])
    a, low, high = say("32 males off Norway that met sonar", males, draw)
    b, low2, high2 = say(f"{len(small)} small whales, Azores and Gulf of Mexico", small, draw)
    print("VERDICT")
    print("   1. Does the rule find the males, in more than three quarters of their hours?:", "yes" if low > 0.75 else "no" if high < 0.75 else "cannot tell")
    print("   2. Does it leave the small ones alone, fewer than one hour in five?:", "yes" if high2 < 0.2 else "no" if low2 > 0.2 else "cannot tell")
    print("\nWithout a vote")
    rest = sex.index[sex.sex == "UN"].difference(SMALL)
    say("Mediterranean, sex unknown", {t: times[t] for t in rest if sex.place[t] == "Mediterranean"}, draw)
    say("Azores and Gulf of Mexico, sex and length unknown or longer", {t: times[t] for t in rest if sex.place[t] in ("Azores", "GoM")}, draw)
    say("shorter males off Delaware, young ones off Dominica, one in the Gulf", {t: times[t] for t in sex.index[sex.sex.isin(["M", "JM"])].difference(MALES)}, draw)
    for lost in (0.1, 0.2, 0.3):
        say(f"males, {lost:.0%} of the clicks taken away", males, draw, lost)
        say(f"small whales, {lost:.0%} taken away", small, draw, lost)
    for length in (1800, 7200):
        say(f"males, pieces of {length // 60} minutes", males, draw, length=length)
        say(f"small whales, pieces of {length // 60} minutes", small, draw, length=length)
    pd.DataFrame([(t, w, len(x), *x.sum(0).astype(int)) for w, v in (("male", a), ("small", b)) for t, x in v.items()], columns=["tag", "who", "hours", "rule_says_male", "usual_window_adult_male", "usual_window_social_group"]).to_csv(sys.argv[4], index=False, lineterminator="\n")
