"""The counts of plan.md again, written from its text without company.py: plain loops, another fit, other draws, and no simulation in part 2.

    python3 recount.py SEASON [...]        by the same agent, so a check of the program and not of the idea"""
import csv
import math
import random
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
gap = lambda a, b: abs((a - b + 180) % 360 - 180)


def load(season):
    base = HERE.parent
    bouts, out = defaultdict(list), []
    for r in csv.DictReader(open(base / "slow-listeners" / f"{season}-bouts.csv")):
        bouts[r["recording"]].append((float(r["begin"]), float(r["bearing"])))
    seconds = {r["recording"]: int(r["seconds"]) for r in csv.DictReader(open(base / "slow-listeners" / f"{season}-recordings.csv"))}
    for r in csv.DictReader(open(base / "slow-audience" / f"{season}-around.csv")):
        t = datetime.strptime(r["recording"].split(".")[1], "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
        callers = []                                                  # each is the list of its bearings
        for _, b in sorted(bouts[r["recording"]]):
            home = next((c for c in callers if any(gap(b, x) < 15 for x in c)), None)
            callers.append([b]) if home is None else home.append(b)
        days = int(t.timestamp()) // 86400
        out.append(dict(season=season, minute=int(t.timestamp()) // 60, day=days, week=(season, days // 7), long=seconds[r["recording"]] > 400,
                        whales=[float(x) for x in r["bearings"].split()], callers=[c[0] for c in callers]))
    return out


def calls(whales, callers):
    """Rule 3 of the plan"""
    s = 0.0
    for c in callers:
        p = sum(any(gap(w, c + t) < 6 for w in whales) for t in range(30, 331, 5)) / 61
        s += (any(gap(w, c) < 6 for w in whales) - p) / (1 - p)
    return s


def bisect(f, lo=-4.0, hi=6.0):
    """Root of a function that falls"""
    for _ in range(50):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if f(m) > 0 else (lo, m)
    return (lo + hi) / 2


def middle(v):
    v = sorted(v)
    return v[round(0.025 * (len(v) - 1))], v[round(0.975 * (len(v) - 1))]


def growth(R, draws=400):
    blocks = defaultdict(lambda: [0.0, 0.0, defaultdict(int)])
    for r in R:
        if r["whales"]:
            y, n = calls(r["whales"], r["callers"]), len(r["whales"])
            b = blocks[r["week"], r["season"], r["day"], r["long"]]
            b[0] += y
            b[1] += y * math.log(n)
            b[2][n] += 1
    weeks = defaultdict(list)
    for k, b in blocks.items():
        weeks[k[0]].append(b)

    def slope(week, g):
        s = 0.0
        for total, seen, sizes in week:
            z = sum(c * n ** g for n, c in sizes.items())
            s += seen - total * sum(c * n ** g * math.log(n) for n, c in sizes.items()) / z
        return s
    names, rng = sorted(weeks), random.Random(11)
    grid = [-4 + 0.1 * i for i in range(101)]
    table = {w: [slope(weeks[w], g) for g in grid] for w in names}     # for the draws only, straight lines between points 0.1 apart

    def root(times):
        u = [sum(n * table[w][i] for w, n in times.items()) for i in range(101)]
        i = next((i for i in range(1, 101) if u[i] <= 0), 100)
        return grid[i - 1] + 0.1 * u[i - 1] / (u[i - 1] - u[i]) if u[i - 1] > u[i] else grid[i]
    out = []
    for _ in range(draws):
        times = defaultdict(int)
        for w in rng.choices(names, k=len(names)):
            times[w] += 1
        out.append(root(times))
    return bisect(lambda g: sum(slope(weeks[w], g) for w in names)), middle(out), sum(b[0] for b in blocks.values()), len(names)


def published(R, hunting=False, other=lambda d: d > 90):
    """Odds for each other whale as published, and the odds a very large study would find if the caller were any whale of the set, drawn with weight N ** (g - 1).
    With hunting, after the score, every caller that hunts has a set of its own and the direction of that whale"""
    at = {(r["season"], r["minute"]): r for r in R}
    S = []
    for r in R:
        if r["callers"]:
            c = [at[k] for m in (-120, -60, 60, 120) for k in [(r["season"], r["minute"] + m)] if k in at and not at[k]["callers"]]
            if c:
                S += [(k, [r, *c]) for k in ([[min(r["whales"], key=lambda w: gap(w, k))] for k in r["callers"] if any(gap(w, k) < 6 for w in r["whales"])] if hunting else [r["callers"]])]
    far = lambda r, callers: sum(other(min(gap(w, c) for c in callers)) for w in r["whales"])

    def excess(x, own, b):
        e = [math.exp(b * v) for v in x]
        return own - sum(v * q for v, q in zip(x, e)) / sum(e)
    seen = [[far(r, k) for r in q] for k, q in S]
    out = [math.exp(bisect(lambda b: sum(excess(x, x[0], b) for x in seen), -3, 3))]
    for g in (1, 0):
        T = []
        for _, q in S:
            P = [(i, [far(r, [w]) for r in q], len(q[i]["whales"]) ** (g - 1)) for i in range(len(q)) for w in q[i]["whales"]]
            z = sum(p[2] for p in P)
            T += [(x, x[i], p / z) for i, x, p in P]
        out.append(math.exp(bisect(lambda b: sum(p * excess(x, own, b) for x, own, p in T), -3, 3)))
    return len(S), *out


def beside(R):
    one = [r for r in R if r["long"] and len(r["whales"]) == 1]
    first, own = sum(bool(r["callers"]) for r in one) / len(one), sum(calls(r["whales"], r["callers"]) for r in one)
    callers, a = sum(len(r["callers"]) for r in one), own / len(one)
    return len(one), callers, own / callers, 1 - (1 - first) ** 6, 1 - (1 - first) * (1 - a) ** 5


def neighbours(R, trials=20000):
    """After the score. Recordings with two hunting whales or more: whales closer than 30 degrees to the one that makes slow clicks, against a whale of the same recording taken at random"""
    seen, chance, rng = 0, [], random.Random(5)
    for r in R:
        near = [sum(gap(w, v) < 30 for v in r["whales"]) - 1 for w in r["whales"]]
        for c in r["callers"]:
            d = [gap(w, c) for w in r["whales"]]
            if len(d) > 1 and min(d) < 6:
                seen += near[d.index(min(d))]
                chance.append(near)
    draws = [sum(rng.choice(n) for n in chance) for _ in range(trials)]
    return seen / len(chance), sum(sum(n) / len(n) for n in chance) / len(chance), len(chance), (1 + sum(d <= seen for d in draws)) / (1 + trials)


if __name__ == "__main__":
    R = [r for s in sys.argv[1:] for r in load(s)]
    g, (lo, hi), n, weeks = growth(R)
    print(f"{' and '.join(sys.argv[1:])}: {len(R)} recordings, {sum(len(r['callers']) for r in R)} callers\n1. g {g:.2f} ({lo:.2f} to {hi:.2f}), {n:.0f} calls, {weeks} weeks")
    print("2. {} sets, published odds x{:.2f}, expected at its own pace x{:.2f}, with one voice x{:.2f}".format(*published(R)))
    print("3. {} long recordings with one hunting whale, {} callers, {:.1%} are this whale, line at six {:.1%} as published, {:.1%} with its own calls only".format(*beside(R)))
    print("After the score: {:.2f} whales within 30 degrees of the caller, {:.2f} of a random whale in its recording, {} callers, as few by chance p = {:.4f}".format(*neighbours(R)))
    print("{} callers that hunt, others 13 to 29 degrees away, published sets: odds x{:.2f}, any hunting whale x{:.2f}".format(*published(R, True, lambda d: 13 <= d < 30)))
