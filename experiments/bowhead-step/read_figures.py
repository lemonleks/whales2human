"""Read the curves of Figures 4, 6 and 7 of Podolskiy et al. 2024 (doi 10.1103/PhysRevResearch.6.033174, CC BY 4.0).

Input: the PNG pictures that `pdfimages -png` takes out of the article PDF (pages 5, 6 and 7).
Output: one .npz with phases, printed difference, distance and the depth measure of each whale.
No pair of whales is compared here except with the authors' own printed difference curve.
"""
import sys
import numpy as np
from PIL import Image
from scipy.ndimage import median_filter

PX = 61.0                      # columns per day in Figure 6 (2 April at 204, 22 April at 1424)


def load(path):
    return np.asarray(Image.open(path).convert("RGB")).astype(int)


def dots(mask, top, bottom, zero, pi, xs):
    """Mean unit vector of all inked pixels of a column; its length says how well the dots agree."""
    ys = np.arange(top, bottom)
    vec = np.exp(1j * (zero - ys) / pi * np.pi)
    z = np.zeros(len(xs), complex)
    for i, x in enumerate(xs):
        m = mask[top:bottom, x]
        if m.any():
            z[i] = vec[m].mean()
    return z


def figure6(path):
    a = load(path)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    xs = np.arange(146, 1606)
    out = {"day": 1 + (xs - 143) / PX}                                   # April 2010, 2.0 = 2 April 00:00
    out["z5"] = dots((r > 180) & (g < 120) & (b < 120), 545, 862, 703.5, 136.0, xs)
    out["z10"] = dots((r < 90) & (g < 90) & (b < 90), 545, 862, 703.5, 136.0, xs)
    blue = (b - r > 70) & (b - g > 70)
    grey = (a.max(2) < 110) & (a.max(2) - a.min(2) < 60)
    diff, dist = np.full(len(xs), np.nan), np.full(len(xs), np.nan)
    for i, x in enumerate(xs):
        s = np.where(blue[930:1330, x])[0]
        if len(s):
            diff[i] = (1176 - 930 - s.mean()) / 15.7                     # cycles
        s = np.where(grey[930:1330, x])[0] + 930
        s = s[(s < 1213) | (s > 1217)]                                   # the dotted line
        if len(s):
            dist[i] = (1334 - np.median(s)) / 1.025                      # km
    tick = np.min(np.abs(xs[:, None] - np.array([204, 509, 815, 1119, 1424])), 1) <= 2
    ok = np.isfinite(dist) & ~tick                                       # axis ticks hide the line there
    out["diff"], out["dist"] = diff, median_filter(np.interp(xs, xs[ok], dist[ok]), 21)
    return out


ROWS = [(15, 196), (197, 380), (382, 565), (567, 750), (752, 934), (936, 1118), (1120, 1302), (1304, 1486),
        (1488, 1671), (1673, 1855), (1857, 2039), (2041, 2223)]
# columns that hold the curve, so that arrows and labels are left out
CROP = {1: (900, 1795), 5: (600, 1200), 7: (950, 1150), 8: (300, 470), 9: (460, 1050), 10: (600, 1200), 12: (1200, 1500)}


def figure4(path):
    """Depth measure L (m) of each whale. Figure 4 stands 2.0 days early against Figures 6 and 7; hours agree."""
    a = load(path)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    out = {}
    for w, (lo, hi) in CROP.items():
        top, bot = ROWS[w - 1]
        ink = np.clip(255 - g[top + 1:bot - 1], 0, 255) * (np.abs(b - r)[top + 1:bot - 1] < 25)
        red = (r - g > 60)[top + 1:bot - 1] & (g - b < 60)[top + 1:bot - 1]
        ink = np.where(red, np.clip(255 - g[top + 1:bot - 1], 0, 255), ink)
        ink = ink * (ink > 60)
        ys = np.arange(top + 1, bot - 1)
        xs = np.arange(lo, hi)
        s = ink[:, lo:hi].sum(0)
        lev = np.where(s > 0, 400 * (bot - (ink[:, lo:hi] * ys[:, None]).sum(0) / np.maximum(s, 1)) / (bot - top), np.nan)
        f = np.where(np.isfinite(lev))[0]
        seg = max(np.split(f, np.where(np.diff(f) > 6)[0] + 1), key=len)
        k = np.arange(seg[0], seg[-1] + 1)
        out[f"t{w}"] = (xs[k] - 121.5) / (1676 / 92)                     # days after 1 March 00:00
        out[f"L{w}"] = np.interp(k, f, lev[f])
    return out


if __name__ == "__main__":
    f6, f4, dest = sys.argv[1:4]
    d = {**figure6(f6), **figure4(f4)}
    np.savez(dest, **d)
    ok = (abs(d["z5"]) > .5) & (abs(d["z10"]) > .5) & np.isfinite(d["diff"])
    e = np.angle(np.exp(2j * np.pi * d["diff"]) * np.conj(d["z5"]) * d["z10"]) / 2 / np.pi
    print("columns", len(ok), "with clear phases of both whales", int(((abs(d["z5"]) > .5) & (abs(d["z10"]) > .5)).sum()))
    print("against the printed difference: agreement %.3f, median error %.3f cycle" % (abs(np.exp(2j * np.pi * e[ok]).mean()), np.median(abs(e[ok]))))
    for w in CROP:
        print(f"BW{w:02d} days {d[f't{w}'][0]:.2f} to {d[f't{w}'][-1]:.2f} length {d[f't{w}'][-1] - d[f't{w}'][0]:.1f}")
