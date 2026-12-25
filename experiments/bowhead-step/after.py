"""Checks chosen after the score. Input: the .npz made by read_figures.py."""
import sys
import numpy as np
from scipy.signal import hilbert
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from lockstep import DAY, joint_p, lock, rank, shifted, unit, windows

d = np.load(sys.argv[1])
a, b, day = unit(d["z5"]), unit(d["z10"]), d["day"]
near = windows(d["dist"])


def rule(a, b, win):
    v = [shifted(a, b, *w) for w in win]
    r = [rank(x) for x in v]
    return " and ".join(f"{x[0]:.2f} (place {q[0]} of {q[1]})" for x, q in zip(v, r)) + f", joint p {joint_p(r):.3f}"


def at(x):
    return int(np.searchsorted(day, x))


print("A. Leave out days after the common tagging (31 March, evening) and before the common end")
for s in (0, 1, 2, 3):
    print(f"  first {s} days out: {rule(a, b, ((s * DAY, near[0][1]), near[1]))}")
print(f"  last day out: {rule(a, b, (near[0], (near[1][0], near[1][1] - DAY)))}")

print("B. Leave out one day at a time")
for w, (lo, hi) in enumerate(near):
    out = []
    for s in range(lo, hi - DAY // 2, DAY):
        q = a.copy(); q[s:s + DAY] = 0
        win = list(near)
        v = {k: abs((q[lo:hi] * np.conj(b[lo + k * DAY:hi + k * DAY])).sum()) / max((abs(q[lo:hi] * b[lo + k * DAY:hi + k * DAY]) > .5).sum(), 1)
             for k in range(-30, 31) if lo + k * DAY >= 0 and hi + k * DAY <= len(b)}
        out.append(f"{day[s]:.0f} April {v[0]:.2f} place {rank(v)[0]}/{len(v)}")
    print("  " + "; ".join(out))

print("C. The authors' printed difference: lock", " and ".join(f"{abs(np.nanmean(np.exp(2j * np.pi * d['diff'][lo:hi]))):.2f}" for lo, hi in near))

print("D. By distance, near days only, all clear columns")
x = a * np.conj(b)
for lo, hi in ((0, 40), (40, 80), (80, 131)):
    for w in near:
        c = np.arange(*w); c = c[(d["dist"][c] >= lo) & (d["dist"][c] < hi) & (abs(x[c]) > .5)]
        if len(c) > DAY // 2:
            print(f"  {lo}-{hi} km, April {day[c[0]]:.1f} to {day[c[-1]]:.1f}, {len(c) / DAY:.1f} days: lock {abs(x[c].mean()):.2f}")
far_end = [(at(5.9), near[0][1]), (near[1][0], at(21.8))]
print("  80 km or more:", rule(a, b, far_end), "distance", [f"{d['dist'][p:q].min():.0f}-{d['dist'][p:q].max():.0f}" for p, q in far_end])

print("E. Same two whales from Figure 4, where neither curve hides the other")


def fig4(w):
    t, v = d[f"t{w}"] - 28., d[f"L{w}"]
    z = np.exp(1j * np.angle(hilbert(v - v.mean())))
    return np.interp(day, t, z.real) + 1j * np.interp(day, t, z.imag), np.interp(day, t, v)


z5, L5 = fig4(5)
z10, L10 = fig4(10)
print("  phases:", rule(unit(z5), unit(z10), near))
print("  phases, BW10 held:", rule(unit(z10), unit(z5), near))
print("F. Depth itself instead of phase (Figure 4, rank correlation inside each stretch)")
from scipy.stats import spearmanr
for name, p, q in (("BW05 held", L5, L10), ("BW10 held", L10, L5)):
    r = []
    for lo, hi in near:
        v = {k: spearmanr(p[lo:hi], q[lo + k * DAY:hi + k * DAY])[0] for k in range(-30, 31) if lo + k * DAY >= 0 and hi + k * DAY <= len(q)}
        r.append(rank(v)); print(f"  {name}: true day {v[0]:+.2f}, wrong days {min(y for k, y in v.items() if k):+.2f} to {max(y for k, y in v.items() if k):+.2f}, place {r[-1][0]} of {r[-1][1]}")
    print(f"  joint p {joint_p(r):.3f}")

print("G. Cycles each whale completes inside the stretches")
for n, z in (("BW05", a), ("BW10", b)):
    print(" ", n, [round(float(np.ptp(np.unwrap(np.angle(z[lo:hi][abs(z[lo:hi]) > .5])))) / 2 / np.pi, 1) for lo, hi in near], "in", [round((hi - lo) / DAY, 1) for lo, hi in near], "days")
print("H. Best delay between the whales, mean direction of the difference in cycles:", [round(float(np.angle(x[lo:hi].sum()) / 2 / np.pi), 2) for lo, hi in near])
print("I. Printed difference on the columns that are clear for both whales: lock", [round(float(abs(np.nanmean(np.exp(2j * np.pi * d["diff"][lo:hi])[abs(x[lo:hi]) > .5]))), 2) for lo, hi in near])
