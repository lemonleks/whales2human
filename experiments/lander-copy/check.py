"""check.py: every number of theories/failed/lander-copy.md from whales.csv. Standard library, about 15 seconds.

A copy off the seabed must come later at the upper of two hydrophones, by 2 x (upright part of the arm) x sin(angle) / c.
Slope of the measured shift on that: 1 = seabed, 0 = travels with the click. Whole recorder days are drawn."""
import csv
import math
import random
from pathlib import Path

R = list(csv.DictReader(open(Path(__file__).with_name("whales.csv"))))
for r in R:
    for k in list(r)[3:]:
        r[k] = float(r[k]) if r[k] else math.nan
    r["day"] = r["recording"][:16]
    r["pair"] = 2 * r["pair_lag_ms"]  # wanted by the seabed if the lander stood upright
    r["want"] = 2e3 * r["upright_arm_m"] * r["sin_angle"] / 1500


def days(rows, x, y):
    d = {}
    for r in rows:
        if math.isfinite(r[x]) and math.isfinite(r[y]):
            e = d.setdefault(r["day"], [0.0, 0.0, 0])
            e[0] += r[x] * r[y]
            e[1] += r[x] ** 2
            e[2] += 1
    return d


def slope(d, n=10000, seed=1):
    v, rng = list(d.values()), random.Random(seed)
    s = []
    for _ in range(n):
        q = rng.choices(v, k=len(v))
        s.append(sum(e[0] for e in q) / sum(e[1] for e in q))
    s.sort()
    return sum(e[0] for e in v) / sum(e[1] for e in v), s[int(0.05 * n)], s[int(0.95 * n)]


def reading(lo, hi):
    return "seabed" if lo <= 1 <= hi and not lo <= 0 <= hi else "travels with the click" if lo <= 0 <= hi and not lo <= 1 <= hi else "undecided"


def show(name, rows, x="want", y="shift_ms"):
    d = days(rows, x, y)
    m, lo, hi = slope(d)
    print(f"{name:46s} {m:5.2f} ({lo:.3f} to {hi:.3f})  whales {sum(e[2] for e in d.values())}, days {len(d)}: {reading(lo, hi)}")
    return d


one, two = [r for r in R if r["look"] == "1"], [r for r in R if r["look"] == "2"]
clear = [r for r in two if r["score"] >= 4]
fits = lambda r: r["likeness"] >= 0.8 and abs(r["shift_ms"]) < 0.95
upright = [r for r in clear if fits(r)]
main = [r for r in upright if r["sin_angle"] > 0]
steep = [r for r in main if r["sin_angle"] >= math.sin(math.radians(15))]
print("whales", len(R), "first look", len(one), "new", len(two), "clear (score 4 or more), new", len(clear), "first", sum(r["score"] >= 4 for r in one))
print("\nFirst look (F), lander taken as upright")
show("  planted seabed copy", one, "pair", "planted_ms")
show("  clear whales", [r for r in one if r["score"] >= 4], "pair")
print("\nNew recordings, lander taken as upright (F2, F3)")
show("  planted seabed copy", two, "pair", "planted_ms")
show("  F2", upright, "pair")
show("  F3, copy due 2 ms or more after the click", [r for r in upright if 11 * r["pair"] * 1.5 / 1.495 >= 2], "pair")
print("\nNew recordings, true angle from four hydrophones (F5)")
D = show("  F5, the reading that counts", main)
show("  F5, 15 degrees or more", steep)
print("\nLooked at afterwards")
# one wave cannot shift by more than its own way over .5 m plus that of the click, .06 ms for reading
can = lambda r: abs(r["shift_ms"]) <= 0.5 / 1.5 + abs(r["four_lag_ms"]) + 0.06
show("  without shifts sound cannot make", [r for r in main if can(r)])
show("  the same, 15 degrees or more", [r for r in steep if can(r)])
far = [r for r in main if r["want"] >= 0.2]
print(f"  seabed asks for .2 ms or more: {len(far)} whales on {len({r['day'] for r in far})} days, within .1 ms of no shift {sum(abs(r['shift_ms']) <= .1 for r in far)}, of the seabed's shift {sum(abs(r['shift_ms'] - r['want']) <= .1 for r in far)}")
for a in sorted({r["recording"][:7] for r in main}):
    q = [r for r in main if r["recording"][:7] == a]
    if len(q) >= 10:
        show("  " + a, q)
    else:
        print(f"  {a}: {len(q)} whales, too few")

print("\nFive questions about the rule, on made-up studies with the same whales, days and angles (300 each)")
groups = {}
for r in main:
    groups.setdefault(r["day"], []).append(r)
pool = [[r["shift_ms"] for r in g] for g in groups.values()]


def study(rng, truth, noise):
    d = {}
    for k, g in groups.items():
        real = rng.choice(pool)  # errors as untidy as the real ones, whole days together
        e = d[k] = [0.0, 0.0, len(g)]
        for r in g:
            miss = {"none": 0.0, "real": rng.choice(real), "any": 0.0}[noise]
            y = rng.uniform(-0.95, 0.95) if noise == "any" else truth * r["want"] + miss
            e[0] += r["want"] * y
            e[1] += r["want"] ** 2
    return d


for name, truth, noise in (("1 perfect seabed", 1, "none"), ("1 perfect, travels with the click", 0, "none"), ("2 any bump at random", 0, "any"),
                           ("3 seabed, errors as real", 1, "real"), ("3 travels with the click, errors as real", 0, "real")):
    rng, c, without = random.Random(name), {}, 0
    for i in range(300):
        _, lo, hi = slope(study(rng, truth, noise), 400, i)
        c[reading(lo, hi)] = c.get(reading(lo, hi), 0) + 1
        without += not lo <= 1 <= hi
    print(f"  {name:42s}", ", ".join(f"{k} {v / 3:.0f}%" for k, v in sorted(c.items(), key=lambda q: -q[1])), f"| seabed excluded {without / 3:.0f}%")
got = slope(D)[0]
near = lambda rows, y: (sum(abs(v - r["want"]) <= 0.1 for r, v in zip(rows, y)))
rng, n, low, few = random.Random("seabed as ours"), 5000, 0, 0
for i in range(n):  # a true seabed copy with errors as real: how often is it as far from 1 as ours?
    a = b = hit = 0
    for g in groups.values():
        real = rng.choice(pool)
        for r in g:
            e = rng.choice(real)
            a += r["want"] * (r["want"] + e)
            b += r["want"] ** 2
            hit += r["want"] >= 0.2 and abs(e) <= 0.1
    low += a / b <= got
    few += hit <= near(far, [r["shift_ms"] for r in far])
print(f"    a true seabed copy with such errors gives a slope of {got:.2f} or less in {low} of {n:,} studies, and {near(far, [r['shift_ms'] for r in far])} or fewer of {len(far)} whales near its shift in {few}")
s0 = sum(r["shift_ms"] ** 2 for r in main) / len(main)
s1 = sum((r["shift_ms"] - r["want"]) ** 2 for r in main) / len(main)
m = sorted(r["shift_ms"] for r in main)[len(main) // 2]
print(f"  4 mean squared error, ms2: no shift {s0:.4f}, seabed {s1:.4f}, one constant ({m:.2f} ms) {sum((r['shift_ms'] - m) ** 2 for r in main) / len(main):.4f}")
w = max(D.values(), key=lambda e: e[1])[1] / sum(e[1] for e in D.values())
o = [slope({k: v for k, v in D.items() if k != q}, 2000) for q in D]
print(f"  5 groups are {len(D)} recorder days, the largest weighs {w:.0%}. Without any one day: slope {min(v[0] for v in o):.2f} to {max(v[0] for v in o):.2f}, highest upper end {max(v[2] for v in o):.2f}")
