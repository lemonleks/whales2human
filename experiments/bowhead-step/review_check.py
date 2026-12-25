"""Second count for the review, written from plan.md alone (numpy and pillow). Shares no code with the scorer.

Input: the Figure 6 picture and the Figure 4 picture named in the plan.
Part 1 is the plan's rule. Parts 2 to 5 were chosen by the reviewer after seeing the result.
"""
import sys
import numpy as np
from PIL import Image

DAY, KM = 61, 1.025
pic = [np.array(Image.open(f).convert("RGB")).astype(int) for f in sys.argv[1:3]]


def colours(p):
    return p[..., 0], p[..., 1], p[..., 2]


# ---- phases, Figure 6(b): columns 146 to 1605, rows 545 to 861, zero at 703.5, pi is 136 rows
r, g, b = colours(pic[0][545:862, 146:1606])
angle = (703.5 - np.arange(545, 862)) * np.pi / 136


def phase(ink):
    n = np.maximum(ink.sum(0), 1)
    c, s = (np.cos(angle) @ ink) / n, (np.sin(angle) @ ink) / n
    return np.where(np.hypot(c, s) > .5, np.exp(1j * np.arctan2(s, c)), np.nan)


bw05, bw10 = phase((r > 180) & (g < 120) & (b < 120)), phase((r < 90) & (g < 90) & (b < 90))
print("columns clear for both whales:", int(np.isfinite(bw05 * bw10).sum()), "of", len(bw05))

# ---- distance, Figure 6(c): the plan gives the scale but not the row of 0 km; 1334 is the lower frame of the panel
r, g, b = colours(pic[0][930:1330, 146:1606])
dark = (np.maximum(np.maximum(r, g), b) < 110) & (np.maximum(np.maximum(r, g), b) - np.minimum(np.minimum(r, g), b) < 60)
dark[1213 - 930:1218 - 930] = False                    # the dotted line
km = np.array([(1334 - 930 - np.median(np.flatnonzero(c))) / KM if c.any() else np.nan for c in dark.T])
km = np.array([np.nanmedian(km[max(0, i - 10):i + 11]) for i in range(len(km))])
beyond = np.flatnonzero(km > 130)
print(f"first column beyond 130 km {beyond[0]}, last {beyond[-1]} (plan: 432 and 1112)")
WEEKS = ((0, 432), (1113, 1460))


def plain(x, y):
    z = x * np.conj(y)
    return abs(np.nanmean(z))


def centred(x, y):
    """The same, less what the two whales' own favourite phases give without any link."""
    ok = np.isfinite(x * y)
    x, y = x[ok], y[ok]
    return abs((x * np.conj(y)).mean() - x.mean() * np.conj(y.mean()))


def places(x, y, how, weeks=WEEKS):
    out = []
    for lo, hi in weeks:
        v = {k: how(x[lo:hi], y[lo + k * DAY:hi + k * DAY]) for k in range(-23, 24) if lo + k * DAY >= 0 and hi + k * DAY <= len(y)}
        w = [q for k, q in v.items() if k]
        out.append((v[0], sum(q >= v[0] for q in v.values()), len(v), np.median(w), max(w)))
    return out


def joint(t):
    (_, a, n, *_), (_, c, m, *_) = t
    return sum((i * j) <= a * c for i in range(1, n + 1) for j in range(1, m + 1)) / n / m


def show(name, t):
    print(f"  {name}: " + "; ".join(f"{v:+.2f} place {a} of {n} (wrong days: middle {m:+.2f}, best {h:+.2f})" for v, a, n, m, h in t) + (f"; joint p {joint(t):.3f}" if len(t) == 2 else ""))


print("1. THE PLAN'S RULE")
show("BW05 held", places(bw05, bw10, plain))
show("BW10 held", places(bw10, bw05, plain))
show("days beyond 130 km", places(bw05, bw10, plain, ((432, 1113),)))

print("2. Lock less the part that each whale's own favourite phase gives")
show("BW05 held", places(bw05, bw10, centred))
show("BW10 held", places(bw10, bw05, centred))

print("3. Which days carry the lock (stretches cut by the reviewer after looking at Figure 6b)")
for name, lo, hi in (("1.0 to 4.0 April", 0, 183), ("4.0 to 8.1 April", 183, 432), ("19.3 to 21.4 April", 1113, 1241), ("21.4 to 25.0 April", 1241, 1460)):
    x, y = bw05[lo:hi], bw10[lo:hi]
    net = [np.unwrap(np.angle(z[np.isfinite(z)])) / 2 / np.pi for z in (x, y)]
    days = (hi - lo) / DAY
    v, a, n, *_ = places(bw05, bw10, plain, ((lo, hi),))[0]
    print(f"  {name}: lock {v:.2f}, place {a} of {n}; cycles a day BW05 {(net[0][-1] - net[0][0]) / days:.2f}, BW10 {(net[1][-1] - net[1][0]) / days:.2f}; "
          f"how strongly each whale keeps to one phase {abs(np.nanmean(x)):.2f}, {abs(np.nanmean(y)):.2f}")


# ---- depth measure, Figure 4: 1 March at column 121.5, 1676 columns for 92 days, plus the plan's 2.0 days
def depth(top, bottom, lo=600, hi=1200):
    r, g, b = colours(pic[1][top + 1:bottom - 1, lo:hi])
    ink = np.where((g < 195) & ((abs(r - b) < 25) | ((r - g > 60) & (abs(g - b) < 60))), 255 - g, 0)
    n = ink.sum(0)
    lev = np.where(n > 0, 400 * (bottom - (ink * np.arange(top + 1, bottom - 1)[:, None]).sum(0) / np.maximum(n, 1)) / (bottom - top), np.nan)
    t = (np.arange(lo, hi) - 121.5) / (1676 / 92) + 2 - 30
    ok = np.isfinite(lev)
    return np.interp(1 + (np.arange(1460) + 3) / DAY, t[ok], lev[ok])


def ranks(v):
    return np.argsort(np.argsort(v)).astype(float)


def corr(x, y):
    return np.corrcoef(ranks(x), ranks(y))[0, 1]


def slow(v):
    k = np.ones(DAY)
    return np.convolve(v, k, "same") / np.convolve(np.ones(len(v)), k, "same")


L5, L10 = depth(752, 934), depth(1673, 1855)
print("4. Depth in Figure 4, rank correlation, split into the level from day to day and the rise and fall within a day")
show("as the page has it", places(L5, L10, corr))
show("rise and fall within a day (running mean of 24 h taken off)", places(L5 - slow(L5), L10 - slow(L10), corr))
print("  running mean of 24 h alone:", " and ".join(f"{corr(slow(L5)[lo:hi], slow(L10)[lo:hi]):+.2f}" for lo, hi in WEEKS))
print("  mean of each 24 h from 1 April, BW05:", [int(L5[i:i + DAY].mean()) for i in range(0, 432, DAY)], "BW10:", [int(L10[i:i + DAY].mean()) for i in range(0, 432, DAY)])
