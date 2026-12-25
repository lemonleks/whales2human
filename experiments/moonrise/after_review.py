"""Points of the second agent's review, worked out again with the programs of the study. Chosen AFTER the score.

python3 -I after_review.py BINS        output: results/after_review.txt

1 the change by half hours
2 a short loss: 35% of the pieces with clicks lost in the first half hour after a false moonrise. What does the frozen rule say?
3 dolphins: does the drop at moonrise differ from the difference between moonlit and moonless hours?
4 the scale of the count of clicks: what would half as many clicks look like?
Errors: 32 false moons, as in the plan."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import moonrise as m
import sky

B = m.load(sys.argv[1])
SEAS = {sea: {s: B[sea, s] for s in m.SITES[sea]} for sea in m.SITES}
PARTS = [(0, 24), (0, 6), (6, 12), (12, 18), (18, 24)]
DARK = [(a, n, "dark") for a in ("sperm", "near") for n in ("rise", "set")]


def level(sea, site, x, shift):
    """hours with a bright, high moon: pieces with common dolphins, and pieces expected from moonless hours at the same clock time within 15 nights"""
    n = len(x[1]) // 12
    d = sky.days(m.START[sea]) + np.arange(n * 12) / m.DAY
    ok = (x[0] >= 0) & (x[1] >= 0) & (sky.sky(d, *m.SITES[sea][site])[0] < m.DARK)
    _, moon, lit, _ = sky.sky(d - shift, *m.SITES[sea][site])
    f = lambda q: q.reshape(n, 12).sum(1).astype(float)
    up, down = ok & (moon > 15) & (lit >= .5), ok & (moon < 0)
    U, u, D, e = f(up & (x[1] > 0)), f(up), f(down & (x[1] > 0)), f(down)
    D, e = D * (e >= 6), e * (e >= 6)
    A = a = 0
    for k in range(-15, 16):
        if k:
            t = np.arange(n) + 24 * k
            q = (t >= 0) & (t < n)
            A, a = A + D[t * q] * q, a + e[t * q] * q
    w = (u >= 6) & (a > 0)
    return np.array([U[w].sum(), (A[w] / a[w] * u[w]).sum()])


def everything(shift, rng):
    G = {sea: {s: m.Site(sea, s, shift) for s in SEAS[sea]} for sea in SEAS}
    out = {}
    for p in PARTS:
        v, _ = m.ranges({sea: m.measure(G[sea], SEAS[sea], DARK, after=p) for sea in SEAS}, rng, 10)
        out |= {(p,) + k: x for k, x in v.items()}
    s = sum(level("atlantic", q, x, shift) for q, x in SEAS["atlantic"].items())
    out["level"] = s[0] / s[1] - 1
    if shift:                                                               # the short loss, and the whole frozen rule on it
        Y = {}
        for sea in SEAS:
            Y[sea] = {}
            for s, x in SEAS[sea].items():
                soon = np.zeros(len(x[0]), bool)
                for k in range(6):
                    e = G[sea][s].ev["rise"] + k
                    soon[e[(e >= 0) & (e < len(soon))]] = True
                Y[sea][s] = np.stack([np.where((x[0] > 0) & soon & (rng.random(len(soon)) < .35), 0, x[0]), x[1], x[2]])
        v, w = m.ranges({sea: m.measure(G[sea], Y[sea]) for sea in SEAS}, rng, 400)
        out["said"], out["moved"] = m.verdict(v, w, m.errors())[0], v["both", "sperm", "rise", "dark"] - out[(0, 24), "both", "sperm", "rise", "dark"]
    return out


rng = np.random.default_rng(5)
true, false = everything(0, rng), [everything(s, rng) for s in m.SHIFTS]


def line(name, f):
    e = np.sqrt(np.mean([f(x) ** 2 for x in false]))
    v = f(true)
    print(f"   {name:50s} {100 * v:+6.1f}%  ({100 * (v - 1.96 * e):+.1f} to {100 * (v + 1.96 * e):+.1f})   error {100 * e:.1f}%")


print("1 change by half hours")
for sea, a in (("both", "sperm"), ("atlantic", "sperm"), ("gulf", "sperm"), ("atlantic", "near")):
    for p in PARTS:
        for t in ("rise", "turn"):
            line(f"{sea} {a} {t}, minutes {5 * p[0]} to {5 * p[1]}", lambda x: x[p, sea, a, t, "dark"])
said = [x["said"] for x in false]
print(f"2 35% lost in the first half hour: the two-hour number moves by {100 * np.mean([x['moved'] for x in false]):+.1f}%. The frozen rule says "
      + ", ".join(f"{k} in {said.count(k)}" for k in ("yes", "no", "undecided")) + f" of {len(said)} sets")
print("3 common dolphins, Atlantic. A quick drop of 20% gives a turn of -16.4% (trials.txt), so a drop of x gives 0.82 x")
turn = lambda x: x[(0, 24), "atlantic", "near", "turn", "dark"]
line("bright moon up against no moon", lambda x: x["level"])
line("turn", turn)
line("turn minus 0.82 times the first", lambda x: turn(x) - .82 * x["level"])
print("4 mean of log10(1 + clicks) over all recorded pieces, if every piece with clicks held half as many, or a third fewer")
for sea in SEAS:
    q = np.concatenate([x[0][x[0] >= 0] for x in SEAS[sea].values()]).astype(float)
    print(f"   {sea}: " + ", ".join(f"{100 * (np.log10(1 + f * q).sum() / np.log10(1 + q).sum() - 1):+.0f}%" for f in (1 / 2, 2 / 3)))
