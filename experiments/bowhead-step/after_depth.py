"""After the score: depth curves of Figure 6(a) against Figure 4, and depth with a delay allowed. Inputs: Figure 6 picture, .npz."""
import sys
import numpy as np
from scipy.stats import spearmanr
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from lockstep import DAY, joint_p, rank, windows
from read_figures import load

p, d = load(sys.argv[1]), np.load(sys.argv[2])
r, g, b, day = p[..., 0], p[..., 1], p[..., 2], d["day"]
near = windows(d["dist"])


def level(mask):
    v = np.full(len(day), np.nan)
    for i in range(len(day)):
        s = np.where(mask[290:482, 146 + i])[0]
        if len(s):
            v[i] = (483.5 - 290 - s.mean()) / .515
    ok = np.isfinite(v)
    return np.interp(day, day[ok], v[ok])


six = {5: level((r > 150) & (g < 170) & (r - g > 60)), 10: level((r < 110) & (g < 110) & (b < 110))}
four = {w: np.interp(day, d[f"t{w}"] - 28., d[f"L{w}"]) for w in (5, 10)}
for w in (5, 10):
    print(f"BW{w:02d} depth, Figure 6(a) against Figure 4: rank correlation", [round(float(spearmanr(six[w][lo:hi], four[w][lo:hi])[0]), 2) for lo, hi in near])


def corr(x, y, lo, hi, lag):
    out = {}
    for k in range(-30, 31):
        v = [spearmanr(x[lo:hi], y[lo + k * DAY + s:hi + k * DAY + s])[0] for s in range(-lag, lag + 1, 3) if lo + k * DAY + s >= 0 and hi + k * DAY + s <= len(y)]
        if len(v) > lag / 3:
            out[k] = max(v)
    return out


for name, q in (("Figure 4", four), ("Figure 6(a)", six)):
    for lag in (0, 15):
        for t, (x, y) in (("BW05 held", (q[5], q[10])), ("BW10 held", (q[10], q[5]))):
            v = [corr(x, y, *w, lag) for w in near]
            print(f"{name}, delay up to {lag * 24 / DAY:.0f} h, {t}: " + "; ".join(f"{z[0]:+.2f} place {rank(z)[0]} of {len(z)}" for z in v) + f"; joint p {joint_p([rank(z) for z in v]):.3f}")
