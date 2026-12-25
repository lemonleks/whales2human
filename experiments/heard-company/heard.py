#!/usr/bin/env python3
"""Does the number of other whales heard this minute foretell what a hunting beaked whale does next?

python3 heard.py Blainvilles_per_min.xlsx --power    sensitivity on shifted lists only, no true alignment
python3 heard.py Blainvilles_per_min.xlsx --score    the planned score
Needs numpy and openpyxl.
"""
import argparse, collections, hashlib, sys
import numpy as np
import openpyxl

SHA = "3900002181b1112f21e3ae80bd95bcb3e65a5cbaba31ecc92147f47828123b10"
TARGETS = ("pause", "depth", "level")
LIMIT = 0.15          # smallest useful change, in within-dive SD of the target per extra whale
DRAWS = 4999


def read(path):
    if hashlib.sha256(open(path, "rb").read()).hexdigest() != SHA:
        sys.exit("input differs from the pinned file")
    dives, tag, dive = collections.OrderedDict(), None, None
    for r in openpyxl.load_workbook(path, data_only=True).active.iter_rows(min_row=2, values_only=True):
        tag, dive = r[0] or tag, r[1] or dive
        dives.setdefault((tag, dive), []).append(r[2:])
    out = []
    for (tag, dive), v in dives.items():
        a = np.array(v, float)
        assert (a[:, 0] == np.arange(1, len(a) + 1)).all()
        out.append(dict(encounter=tag[:8], tag=tag, dive=dive, heard=a[:, 1] - 1, level=a[:, 2], pauses=a[:, 3],
                        pause=a[:, 4], depth=a[:, 5]))
    return out


class Design:
    """Rows are decisions at the end of minute t; the target is minute t+1. First and last minute are never targets,
    and t+2 must exist for the backward comparison."""

    def __init__(self, dives, target):
        self.dives, X, y, self.enc, self.idx = dives, [], [], [], []
        for k, d in enumerate(dives):
            n = len(d["pause"])
            for t in range(1, n - 2):
                ph = (t + 1) / n
                own = [d["pause"][t], d["pause"][t - 1], d["depth"][t], d["depth"][t] - d["depth"][t - 1],
                       d["level"][t], d["level"][t - 1], ph, ph * ph]
                X.append(own + [float(j == k) for j in range(len(dives))])
                y.append(d[target][t + 1] - (d["depth"][t] if target == "depth" else 0.0))
                self.idx.append((k, t)); self.enc.append(d["encounter"])
        X, y = np.array(X), np.array(y)
        s = X[:, :8].std(0); X[:, :8] = (X[:, :8] - X[:, :8].mean(0)) / s
        self.Q = np.linalg.qr(X)[0]
        dive = np.array([k for k, _ in self.idx])
        within = y - np.array([y[dive == k].mean() for k in range(len(dives))])[dive]
        self.sd = within.std(); self.raw = y
        self.y = self.clean(y / self.sd)
        self.enc = np.array(self.enc)
        self.k, self.t = np.array(self.idx).T

    def clean(self, a):
        return a - self.Q @ (self.Q.T @ a)

    def column(self, heard, lag):
        return np.array([heard[k][t + lag] for k, t in self.idx], float)

    def slope(self, heard, y=None, lag=0, keep=None):
        h, y = self.clean(self.column(heard, lag)), self.y if y is None else y
        if keep is not None:
            h, y = h[keep], y[keep]
        return h @ y / (h @ h)


def shifted(dives, rng):
    return [np.roll(d["heard"], rng.integers(1, len(d["heard"]))) for d in dives]


def swapped(dives, rng):
    """Each dive gets the list of a dive of another encounter, read at the same share of the hunt."""
    out = []
    for d in dives:
        other = [e for e in dives if e["encounter"] != d["encounter"]]
        e, n = other[rng.integers(len(other))]["heard"], len(d["heard"])
        out.append(e[np.minimum((np.arange(n) + .5) / n * len(e), len(e) - 1).astype(int)])
    return out


def test(D, heard, y, rng, draws):
    """Slope and the larger of two two-sided p-values."""
    b = D.slope(heard, y)
    ps = []
    for make in (shifted, swapped):
        base = [dict(d, heard=h) for d, h in zip(D.dives, heard)]
        null = np.array([D.slope(make(base, rng), y) for _ in range(draws)])
        ps.append((1 + (np.abs(null) >= abs(b) - 1e-12).sum()) / (draws + 1))
    return b, ps


def interval(D, heard, rng, y=None, draws=4000):
    """Whole encounters redrawn; slope from the sums of the cleaned columns."""
    h, y = D.clean(D.column(heard, 0)), D.y if y is None else y
    names = sorted(set(D.enc))
    xy = np.array([(h * y)[D.enc == e].sum() for e in names]); xx = np.array([(h * h)[D.enc == e].sum() for e in names])
    pick = rng.integers(len(names), size=(draws, len(names)))
    return np.percentile(xy[pick].sum(1) / xx[pick].sum(1), [2.5, 97.5])


def power(dives):
    rng = np.random.default_rng(1)
    for target in TARGETS:
        D = Design(dives, target)
        print(f"{target}: {len(D.y)} minutes, {len(set(D.enc))} encounters")
        for plant in (0, .1, .15, .2, .3):
            hit = out = 0
            for _ in range(200):
                heard = shifted(dives, rng)                       # never the true alignment
                y = D.y + plant * D.clean(D.column(heard, 0))
                b, ps = test(D, heard, y, rng, 199)
                hit += max(ps) <= .05 / 3
                lo, hi = interval(D, heard, rng, y, 1000)
                out += -LIMIT < lo and hi < LIMIT
            print(f"  planted {plant:.2f} SD per whale: found {hit / 200:.0%}, 'smaller than {LIMIT}' {out / 200:.0%}")


def score(dives):
    rng = np.random.default_rng(20261225)
    true = [d["heard"] for d in dives]
    for target in TARGETS:
        D = Design(dives, target)
        b, ps = test(D, true, None, rng, DRAWS)
        lo, hi = interval(D, true, rng)
        back = D.slope(true, lag=2)
        same = D.slope(true, lag=1)
        null = [D.slope(h) - D.slope(h, lag=2) for h in (shifted(dives, rng) for _ in range(DRAWS))]
        pc = (1 + (np.abs(null) >= abs(b - back) - 1e-12).sum()) / (DRAWS + 1)
        print(f"\n{target}: {len(D.y)} minutes, 1 SD = {D.sd:.2f}")
        print(f"  heard in the minute before  {b:+.3f} SD per whale ({lo:+.3f} to {hi:+.3f}), "
              f"p shifted {ps[0]:.4f}, p swapped {ps[1]:.4f}")
        print(f"  heard in the same minute    {same:+.3f}")
        print(f"  heard in the minute after   {back:+.3f}, before less after {b - back:+.3f}, p {pc:.4f}")
        print("  without one encounter      ", "  ".join(f"{e}: {D.slope(true, keep=D.enc != e):+.3f}"
                                                         for e in sorted(set(D.enc))))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("table"); ap.add_argument("--power", action="store_true"); ap.add_argument("--score", action="store_true")
    a = ap.parse_args()
    d = read(a.table)
    if a.power: power(d)
    elif a.score: score(d)
    else: sys.exit("choose --power or --score")
