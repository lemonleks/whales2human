"""Does a hunting whale make slow clicks more often when more whales hunt around it?

    python3 company.py score SEASON [...]     the rules of plan.md, from the published tables
    python3 company.py power SEASON [...]     the same rule on made-up callers with a known answer

Nothing is measured again. The tables are those of ../slow-listeners and ../slow-audience. Needs numpy.

Calls of the hunting whales in a recording = rate of its day x N ** g, where N whales hunt in it.
g = 1  every whale calls at its own pace, g = 0  a company calls like one whale, g > 1  each whale calls more in company."""
import csv
import re
import sys
from collections import namedtuple
from multiprocessing import Pool
from pathlib import Path

import numpy as np

TABLES = Path(__file__).resolve().parents[1]
SAME = 15                                   # degrees, two bouts of one recording closer than this are one caller, as published
MATCH = 6                                   # degrees between a caller and a hunting whale that are one whale
TURNS = np.arange(30, 331, 5)               # degrees, a caller turned like this meets a hunting whale only by chance
HOURS = 24                                  # recordings of one day are compared with each other
LONG = 400                                  # s, short and long recordings are not compared with each other
LIMIT = 1.6                                 # g of an audience effect as large as T-2122 looked for, odds x1.25 for each further whale: 1.25 ** 5 = 6 ** 0.62
FAR, GAPS = 90, (-120, -60, 60, 120)        # the published sets: degrees to another whale, minutes to a control
GRID = np.arange(-3, 5.001, 0.01)
DRAWS = 2000
Recording = namedtuple("Recording", "season minute seconds heard bouts callers")
turn = lambda x: (x + 180) % 360 - 180
week = lambda r: (r.season, r.minute // 10080)


# ------------------------------------------------------------------ the published tables
def rows(folder, name):
    with open(TABLES / folder / f"{name}.csv", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def distinct(bearings):
    """Directions of the callers: a bout belongs to the first caller that has a bout within SAME degrees"""
    out = []
    for b in bearings:
        for c in out:
            if min(abs(turn(b - x)) for x in c) < SAME:
                c.append(b)
                break
        else:
            out.append([b])
    return [c[0] for c in out]


def read(seasons):
    R = []
    for k, s in enumerate(seasons):
        bouts, seconds = {}, {r["recording"]: int(r["seconds"]) for r in rows("slow-listeners", f"{s}-recordings")}
        for r in rows("slow-listeners", f"{s}-bouts"):
            bouts.setdefault(r["recording"], []).append((float(r["begin"]), float(r["bearing"]), int(r["clicks"])))
        for r in rows("slow-audience", f"{s}-around"):
            n = r["recording"]
            y, m, d, h, mi = re.search(r"\.(\d{4})(\d\d)(\d\d)T(\d\d)(\d\d)", n).groups()
            minute = int(np.datetime64(f"{y}-{m}-{d}").astype(int)) * 1440 + int(h) * 60 + int(mi)
            b = sorted(bouts.get(n, []))
            R.append(Recording(k, minute, seconds[n], np.array(r["bearings"].split(), float), b, distinct([x[1] for x in b])))
    return R


# ------------------------------------------------------------------ fit: a free rate for each block, whole weeks drawn
def slopes(x, block, weeks):
    """A function of the calls y: slope of their log likelihood, mean calls = rate of the block * exp(b * x), for every week (rows) and every b of GRID"""
    name, n = {}, {}
    k = np.array([name.setdefault(b, len(name)) for b in block])
    o = np.argsort(k, kind="stable")
    x, at = np.asarray(x, float)[o], np.r_[0, np.flatnonzero(np.diff(k[o])) + 1]
    e = np.exp(GRID[:, None] * x)
    mean = (np.add.reduceat(e * x, at, 1) / np.add.reduceat(e, at, 1)).T
    w = np.array([n.setdefault(weeks[i], len(n)) for i in o[at]])
    member = (w == np.arange(len(n))[:, None]).astype(float)

    def of(y):
        y = np.asarray(y, float)[o]
        return (member @ np.add.reduceat(y * x, at))[:, None] - (member * np.add.reduceat(y, at)) @ mean
    return of


def root(u):
    """b at which each row of u, falling with b, crosses 0"""
    k = np.clip((u > 0).sum(1), 1, len(GRID) - 1)
    i = np.arange(len(u))
    a, b = u[i, k - 1], u[i, k]
    return GRID[k - 1] + (GRID[k] - GRID[k - 1]) * np.clip(a / np.where(a == b, 1, a - b), 0, 1)


def draw(n, times=DRAWS, seed=0):
    return np.random.default_rng(seed).multinomial(n, np.full(n, 1 / n), times).astype(float)


def interval(u, times=DRAWS):
    b = root(draw(len(u), times) @ u)
    return root(u.sum(0)[None])[0], *np.percentile(b, [2.5, 97.5])


# ------------------------------------------------------------------ 1. calls of hunting whales and the size of the company
def meets(heard, callers, match):
    """For each caller 1 if a hunting whale is there, less the share met by chance: its mean is 0 for a caller that does not hunt"""
    out = 0.0
    for c in callers:
        d = turn(heard - c)
        p = (abs(turn(d - TURNS[:, None])) < match).any(1).mean()
        out += ((abs(d) < match).any() - p) / (1 - p)
    return out


def company(Q, hours=HOURS, size=lambda r: len(r.heard)):
    """Slopes for recordings Q with a hunting whale or more: b is g"""
    return slopes([np.log(size(r)) for r in Q], [(r.season, r.minute // (60 * hours), r.seconds > LONG) for r in Q], [week(r) for r in Q])


def verdict(lo, hi):
    a = "MORE in company" if lo > 1 else "NOT MORE in company" if hi < LIMIT else "undecided if more in company"
    return a + (", FEWER for each whale" if hi < 1 else "") + (", not one voice" if lo > 0 else ", one voice not excluded")


def groups(r, near=30):
    """Number of whales if directions closer than this to the next one are one whale"""
    b = np.sort(r.heard)
    return max(1, int((np.diff(np.r_[b, b[0] + 360]) >= near).sum()))


# ------------------------------------------------------------------ 2. what the published score would be
def sets(R):
    """[(week, recordings of the set, the first with slow clicks)]"""
    at = {(r.season, r.minute): r for r in R}
    out = []
    for r in R:
        if r.callers:
            k = [at[q] for g in GAPS for q in [(r.season, r.minute + g)] if q in at and not at[q].callers]
            if k:
                out.append((week(r), [r, *k]))
    return out


def others(r, callers):
    return sum(min(abs(turn(x - c)) for c in callers) > FAR for x in r.heard)


def published(S, x):
    """The published score: odds for each other whale. x: others in each recording of each set, the first with slow clicks"""
    n = [len(v) for v in x]
    return slopes(np.concatenate(x), np.repeat(np.arange(len(n)), n), [w for (w, _), v in zip(S, x) for _ in v])([float(i == 0) for v in x for i in range(len(v))])


def redrawn(a):
    """Expected log odds if the caller of each set is any whale that hunts in its recordings, drawn with weight N ** (g - 1)"""
    S, g, seed, trials = a
    rng, T = np.random.default_rng(seed), []
    for w, Q in S:
        P = [(i, c) for i, r in enumerate(Q) for c in r.heard]
        if P:
            i = np.array([p[0] for p in P])
            X = np.array([[others(r, [c]) for r in Q] for _, c in P], float)
            p = np.array([len(Q[k].heard) for k in i], float) ** (g - 1)
            T.append((w, i, X, p / p.sum()))
    out = []
    for _ in range(trials):
        x = []
        for _, i, X, p in T:
            k = rng.choice(len(i), p=p)
            x.append(np.r_[X[k, i[k]], np.delete(X[k], i[k])])
        out.append(root(published([(w, None) for w, *_ in T], x).sum(0)[None])[0])
    return out


# ------------------------------------------------------------------ 3. the line of the published figure
def line(R):
    """By weeks: long recordings with one hunting whale, those with slow clicks, callers, calls of that whale; recordings with six or more, those with slow clicks"""
    n = {}
    W = np.array([n.setdefault(week(r), len(n)) for r in R])
    V = np.array([[one, one and bool(r.callers), one * len(r.callers), meets(r.heard, r.callers, MATCH) if one else 0, six, six and bool(r.callers)]
                  for r in R for one, six in [(len(r.heard) == 1 and r.seconds > LONG, len(r.heard) >= 6 and r.seconds > LONG)]], float)
    T = np.zeros((len(n), 6))
    np.add.at(T, W, V)
    t = np.vstack([T.sum(0), draw(len(n)) @ T])
    first, own = t[:, 1] / t[:, 0], t[:, 3] / t[:, 0]
    show = lambda v: f"{v[0]:.1%} ({np.percentile(v[1:], 2.5):.1%} to {np.percentile(v[1:], 97.5):.1%})"
    half = np.percentile(t[1:, 3] / t[1:, 2], 97.5) < 0.5
    print(f"   {t[0, 0]:.0f} long recordings with one hunting whale: slow clicks in {show(first)}, {t[0, 2]:.0f} callers, of them this whale {show(t[:, 3] / t[:, 2])}: {'most are OTHERS' if half else 'not shown that most are others'}")
    print(f"   this whale makes slow clicks in {show(own)}")
    print(f"   expected with six, as the published line has it {show(1 - (1 - first) ** 6)}, if each further whale adds its own calls only {show(1 - (1 - first) * (1 - own) ** 5)}, seen with six or more {show(t[:, 5] / t[:, 4])}")


# ------------------------------------------------------------------ commands
def score(seasons):
    R = read(seasons)
    print(f"{' and '.join(seasons)}: {len(R)} recordings, {sum(len(r.heard) for r in R)} hunting whales, {sum(len(r.callers) for r in R)} callers")
    print("1. calls of the hunting whales = rate of the day x N ** g")

    def show(name, R, decides=False, match=MATCH, callers=lambda r: r.callers, **k):
        Q = [r for r in R if len(r.heard)]
        y = [meets(r.heard, callers(r), match) for r in Q]
        u, n = company(Q, **k)(y), sum(y)
        g, lo, hi = interval(u)
        print(f"   {name:44s} g {g:.2f} ({lo:.2f} to {hi:.2f}), {n:.0f} calls, {len(u)} weeks" + (f"  {verdict(lo, hi) if n >= 100 and len(u) >= 12 else 'too few, no verdict'}" if decides else ""))
    show("decides", R, True)
    show("inside 6 hours", R, hours=6)
    show("inside a week", R, hours=168)
    show("a hunting whale within 15 degrees", R, match=15)
    show("rows of 7 slow clicks or more", R, callers=lambda r: distinct([b for _, b, n in r.bouts if n >= 7]))
    show("directions closer than 30 degrees are one", R, size=groups)
    show("long recordings only", [r for r in R if r.seconds > LONG])
    for k, s in enumerate(seasons if len(seasons) > 1 else ()):
        show(f"{s} alone", [r for r in R if r.season == k])
    print("   hunting whales in a recording, their calls for 100 of them, calls of other whales for 100 recordings")
    for n in range(1, 7):
        Q = [r for r in R if len(r.heard) == n or n == 6 and len(r.heard) > 6]
        own = sum(meets(r.heard, r.callers, MATCH) for r in Q)
        print(f"   {n}{'+' if n == 6 else ' '} {len(Q):5d} recordings {100 * own / max(sum(len(r.heard) for r in Q), 1):5.1f} {100 * (sum(len(r.callers) for r in Q) - own) / max(len(Q), 1):5.1f}")
    S = sets(R)
    print("2. the published score: odds of slow clicks for each other whale")
    e, lo, hi = np.exp(interval(published(S, [np.r_[others(q[0], q[0].callers), [others(r, q[0].callers) for r in q[1:]]].astype(float) for _, q in S])))
    print(f"   seen x{e:.2f} ({lo:.2f} to {hi:.2f}), {len(S)} sets")
    with Pool(4) as p:
        for name, g in (("each at its own pace, g = 1", 1.0), ("one voice, g = 0", 0.0)):
            o = np.concatenate(p.map(redrawn, [(S, g, seed, 75) for seed in range(4)]))
            print(f"   expected if {name}: x{np.exp(o.mean()):.2f} (95% of studies {np.exp(np.percentile(o, 2.5)):.2f} to {np.exp(np.percentile(o, 97.5)):.2f})")
    print("3. the line of the published figure")
    line(R)


def invented(a):
    """Each caller stays in its day. A third are hunting whales of that day, drawn with weight N ** (g - 1), the others come from anywhere"""
    seasons, g, seed, trials = a
    R, rng = read(seasons), np.random.default_rng(seed)
    some = [i for i, r in enumerate(R) if len(r.heard)]
    fit = company([R[i] for i in some])
    day = {}
    for i, r in enumerate(R):
        day.setdefault((r.season, r.minute // 1440), []).append(i)
    out = []
    for _ in range(trials):
        C = [[] for _ in R]
        for q in day.values():
            P = [(i, b) for i in q for b in R[i].heard]
            p = np.array([len(R[i].heard) for i, _ in P], float) ** (g - 1)
            for _ in range(sum(len(R[i].callers) for i in q)):
                if P and rng.random() < 1 / 3:
                    i, b = P[rng.choice(len(P), p=p / p.sum())]
                    C[i].append(b + rng.normal(0, 2))
                else:
                    C[q[rng.integers(len(q))]].append(rng.uniform(-180, 180))
        out.append(interval(fit([meets(R[i].heard, C[i], MATCH) for i in some]), 500))
    return out


def power(seasons):
    with Pool(4) as p:
        for g in (0.0, 0.5, 0.7, 1.0, 1.3, LIMIT):
            e, lo, hi = np.array([v for o in p.map(invented, [(seasons, g, seed, 50) for seed in range(4)]) for v in o]).T
            print(f"  true g {g:.1f}: found {np.median(e):.2f} (95% of studies {np.percentile(e, 2.5):.2f} to {np.percentile(e, 97.5):.2f}). "
                  f"More in company {np.mean(lo > 1):.0%}, not more {np.mean((hi < LIMIT) & (lo <= 1)):.0%}, fewer for each whale {np.mean(hi < 1):.0%}, one voice excluded {np.mean(lo > 0):.0%}")


if __name__ == "__main__":
    {"score": score, "power": power}[sys.argv[1]](sys.argv[2:])
