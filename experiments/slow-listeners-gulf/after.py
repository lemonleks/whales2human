"""Attempts to break the result, chosen after the score except where plan.md names them.

    python3 after.py            from cases.csv
    python3 after.py WORK       also from the clicks: silence planted before the listeners are looked for"""
import csv
import sys
from pathlib import Path

import numpy as np

import gulf as G

C = G.cases()
d = np.array([c["after"] - c["before"] for c in C])
before, after = np.array([c["before"] for c in C]), np.array([c["after"] for c in C])
week = np.array([c["week"] for c in C])
start = np.array([f"{c['recording']}/{c['begin']}" for c in C])
g = G.groups([float(c["scatter"]) < G.STEADY for c in C], [float(c["beat"] or 0) >= G.BEAT for c in C])


def say(name, w, x, more=""):
    s, c = G.interval(w, x)
    print(f"  {name:62s} {s:+.3f}  95% [{c[0]:+.3f}, {c[1]:+.3f}]  {len(x)} {more}")
    return s, c


print("Named in the plan")
ent = {G.minute(r["recording"]) for s in ("2022", "2023", "2024") for r in csv.DictReader(open(G.OLD / f"{s}-bouts.csv"))}
near = np.array([any(abs(e - G.minute(c["recording"])) <= 30 for e in ent) for c in C])
date = np.array([any(e // 1440 == G.minute(c["recording"]) // 1440 for e in ent) for c in C])
say("without recordings within 30 min of a row at the entrance", week[~near], d[~near])
print("Chosen after the score")
say("without dates with a row at the entrance", week[~date], d[~date])
R = G.moments(C, 1000)
for n, m in g.items():
    say(f"{n}: less the mean of random moments", week[m], (d - R.mean(0))[m])
u, i = np.unique(start, return_inverse=True)
say("every beginning counts once", np.array([week[i == k][0] for k in range(len(u))]), np.array([d[i == k].mean() for k in range(len(u))]))
k = np.array([(before[j] + after[j]) > 0 for j in range(len(C))])
say("listeners heard in either minute", week[k], d[k])
snr = np.array([float(c["snr"]) for c in C])
say("the louder half of the callers", week[snr > np.median(snr)], d[snr > np.median(snr)])
W = np.unique(week)
one = [d[week != w].mean() for w in W]
print(f"  one week left out: {min(one):+.3f} to {max(one):+.3f}")
lim = []
for seed in range(20):
    r = np.random.default_rng(seed + 1)
    q = np.unique(week, return_inverse=True)[1]
    N, M = np.bincount(q, d), np.bincount(q)
    j = r.integers(0, len(W), (4000, len(W)))
    lim.append(np.percentile(N[j].sum(1) / M[j].sum(1), [2.5, 97.5]))
print(f"  20 other draws of weeks: lower end {min(x[0] for x in lim):+.3f} to {max(x[0] for x in lim):+.3f}, upper end {min(x[1] for x in lim):+.3f} to {max(x[1] for x in lim):+.3f}")
sums = np.array([d[week == w].sum() for w in W])
f = np.random.default_rng(3).choice([-1, 1], (20000, len(W))) @ sums
print(f"  signs of whole weeks flipped: p {np.mean(abs(f) >= abs(sums.sum()) - 1e-9):.2f}")

print("Do some stop while others begin? Shares of the listeners, against 1000 random moments of the same recordings")
rng, keys = np.random.default_rng(4), [(c["recording"], c["begin"]) for c in C]
B0, A0 = [], []
for _ in range(1000):
    at = {q: int(round(rng.uniform(60, int(c["seconds"]) - 60) / 5)) for q, c in zip(keys, C)}
    B0.append([c["on"][at[q] - 12:at[q]].mean() for q, c in zip(keys, C)])
    A0.append([c["on"][at[q]:at[q] + 12].mean() for q, c in zip(keys, C)])
B0, A0 = np.array(B0), np.array(A0)
for n, m in g.items():
    for what, h in (("clicking before, silent after", lambda b, a: (b >= 0.25) & (a == 0)), ("silent before, clicking after", lambda b, a: (b == 0) & (a >= 0.25)), ("changes by half a minute or more", lambda b, a: abs(a - b) >= 0.5)):
        q = h(B0, A0)[:, m].mean(1)
        s = h(before, after)[m].mean()
        print(f"  {n:22s} {what:34s} {s:.3f} against {q.mean():.3f} [{np.percentile(q, 2.5):.3f}, {np.percentile(q, 97.5):.3f}]")

print("Both places")
sys.path.insert(0, str(G.OLD))
import slow
for name, s in (("the test years of T-2038", ("2022", "2024")), ("all its years", ("2022", "2023", "2024"))):
    x = slow.exposures(*slow.read([str(G.OLD / q) for q in s]))
    ew, ed = x[:, 0].astype(int), x[:, 2] - x[:, 1]
    say(f"entrance, {name}", ew, ed)
    say("  with the Gulf, calendar weeks shared", np.r_[ew, week], np.r_[ed, d])

if len(sys.argv) > 1:
    import json
    print("Silence planted in the clicks for the whole minute after, before listeners are looked for. 200 studies a row")
    A = json.loads((G.NEAR / "arrays.json").read_text())
    s, tab = slow, []
    rows = {}
    for r in csv.DictReader(open(G.HERE / "cases.csv")):
        rows.setdefault((r["recorder"], r["recording"], float(r["begin"])), []).append(r)
    B = G.rows()
    for (rec, n, t0), rr in rows.items():
        L = [r for r in rr if r["who"] == "listener"]
        if not L:
            continue
        z = np.load(Path(sys.argv[1]) / rec / f"{n}.npz")
        cal = {q: np.array(A[rec][q]) for q in ("T", "up")}
        e, v = s.lander.directions(z["d"], cal, 11.8)
        t, az = e[:, 0].astype(float), s.lander.azel(v, cal["up"])[0]
        callers = [q["bearing"] for q in B[rec, n]]
        for r in L:
            b = float(r["bearing"])
            keep = ~((abs(s.turn(az - b)) < 6) & (t >= t0) & (t < t0 + 60))
            found = [x for c, x in s.listeners(t[keep], az[keep], callers) if abs(s.turn(c - b)) < 6]
            i = int(round(t0 / 5))
            if found:
                h = np.histogram(found[0], np.arange(0, int(r["seconds"]) + 5, 5))[0] >= 2
                tab.append((G.minute(n) // 10080, h[i:i + 12].mean() - h[i - 12:i].mean(), 1))
            else:
                tab.append((G.minute(n) // 10080, 0, 0))
    T = np.array(tab, float)
    assert len(T) == len(d) and (T[:, 0] == week).all()
    print(f"  {np.sum(T[:, 2] == 0)} of {len(T)} listeners are no longer listed once their minute is empty")
    for share in (0, 0.05, 0.1, 0.2, 0.3):
        out = []
        for seed in range(200):
            r = np.random.default_rng(seed)
            hit = r.random(len(d)) < share
            x = np.where(hit, T[:, 1], d)
            ok = ~hit | (T[:, 2] == 1)
            c = [G.interval(week[ok & m], x[ok & m], 500)[1] for m in list(g.values())[:3]]
            out.append((x[ok].mean(), G.judge(c) == "THEY GO ON HUNTING HERE TOO", c[0][1] < 0))
        o = np.mean(out, 0)
        print(f"  {share:4.0%} silent: change {o[0]:+.3f}, 'go on here too' in {o[1]:.0%}, interval below 0 in {o[2]:.0%}")
