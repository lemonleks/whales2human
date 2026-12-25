"""Score the plan once. Input: the .npz made by read_figures.py."""
import sys
import numpy as np
from scipy.signal import hilbert
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from lockstep import DAY, flat, joint_p, lock, rank, shifted, unit, windows

YES, NO = .02, .20
d = np.load(sys.argv[1])
a, b, day = unit(d["z5"]), unit(d["z10"]), d["day"]


def show(name, v):
    r, n = rank(v)
    w = [x for k, x in v.items() if k]
    print(f"  {name}: true day {v[0]:.2f}; {n - 1} wrong days {min(w):.2f} to {max(w):.2f}, middle {np.median(w):.2f}; place {r} of {n}")
    return r, n


def pair(a, b, win, label):
    v = [shifted(a, b, *w) for w in win]
    for w, x in zip(win, v):
        print("  " + " ".join(f"{k:+d}:{y:.2f}" for k, y in x.items()))
    p = joint_p([show(f"{label} April {day[w[0]]:.1f} to {day[w[1] - 1]:.1f}", x) for w, x in zip(win, v)])
    print(f"  joint p {p:.3f}")
    return p


print("1. MAIN RULE: BW05 held, BW10 moved by whole days, days with the whales within 130 km")
near = windows(d["dist"])
p = pair(a, b, near, "near")
print("VERDICT:", "yes, more in step than on the wrong days" if p <= YES else "no" if p > NO else "undecided")

print("2. The article's sign: longest stretch with a flat difference (band of two cycles), days")
n = len(a)
f = {k: flat(a[max(0, -k * DAY):n - max(0, k * DAY)], b[max(0, k * DAY):n - max(0, -k * DAY)]) for k in range(-8, 9)}
u = 2 * np.pi * d["diff"]
print(f"  printed curve {flat(np.exp(1j * u), np.ones(n)):.1f}, true day as read here {f[0]:.1f}")
print("  " + " ".join(f"{k:+d}:{x:.1f}" for k, x in f.items()))
print("  wrong days at least as flat:", sum(f[k] >= f[0] for k in f if k), "of 16")

print("3. Days beyond 130 km")
show("far", shifted(a, b, near[0][1], near[1][0]))

print("4. Other readings of the main rule")
print(" within 100 km"); pair(a, b, windows(d["dist"], 100.), "near")
print(" BW10 held, BW05 moved"); pair(b, a, near, "near")


def phase4(w):
    """Phase of the depth measure of Figure 4 on the page's own days, moved to April days of Figure 6."""
    t, v = d[f"t{w}"] - 30 + 2., d[f"L{w}"]
    z = np.exp(1j * np.angle(hilbert(v - v.mean())))
    g = day[0] + np.arange(-60 * DAY, 60 * DAY) / DAY
    q = np.interp(g, t, z.real, 0, 0) + 1j * np.interp(g, t, z.imag, 0, 0)
    q[(g < t[0]) | (g > t[-1])] = 0
    return q, 60 * DAY                                  # column of day[0]


print("5. Strangers of other weeks and years, all whales read from Figure 4")
P = {w: phase4(w) for w in (1, 5, 7, 8, 9, 10, 12)}


def places(held, lo, hi, w):
    z, zero = P[w]
    h, hz = P[held]
    x = h[hz + lo:hz + hi]
    out = {}
    for k in range(-59, 60):
        i, j = zero + lo + k * DAY, zero + hi + k * DAY
        if i >= 0 and j <= len(z) and (z[i:j] != 0).mean() > .95:
            out[k] = lock(x, unit(z[i:j]))
    return out


for lo, hi in near:
    t = places(5, lo, hi, 10)
    print(f" April {day[lo]:.1f} to {day[hi - 1]:.1f}: BW05 with BW10 on the true day {t[0]:.2f}; place {rank(t)[0]} of {len(t)}")
    for w in (1, 8, 9, 12):
        v = list(places(5, lo, hi, w).values())
        if v:
            print(f"  with BW{w:02d}: {len(v)} placements, middle {np.median(v):.2f}, top {max(v):.2f}, at least as high as the true pair {sum(x >= t[0] for x in v)}")

print("6. The other whales tagged at the same time, read from Figure 4 (BW07 held)")
z, zero = P[7]
on = np.where(z != 0)[0]
lo, hi = on[0] - zero, on[-1] + 1 - zero
for w in (5, 10):
    v = places(7, lo, hi, w)
    print(f"  BW07 with BW{w:02d}, April {day[0] + lo / DAY:.1f} to {day[0] + hi / DAY:.1f}:", "true day not covered" if 0 not in v else f"{v[0]:.2f}, place {rank(v)[0]} of {len(v)}, middle of wrong days {np.median([x for k, x in v.items() if k]):.2f}")
