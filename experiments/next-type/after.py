"""After the score, no plan: what the stage gives if own calls are not known, and other ways to draw the test. Uses score.py.

Usage: python3 -I experiments/next-type/after.py retag.csv S06_DIR"""
import importlib.util
import pathlib
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
F = importlib.util.module_from_spec(spec)
spec.loader.exec_module(F)
calls, names = F.load(*sys.argv[1:3])
K = len(names)
k = np.array([c["k"] for c in calls])
base = F.Layout(calls, K)
X0 = base.features(k)
y0 = k[base.target]
rng = np.random.default_rng(20261226)


def gain(name, b, i, j):
    x = b[:, i] - b[:, j]
    m, lo, hi = F.band(x, rng)
    return f"{name} {m:+.3f} ({lo:+.3f} to {hi:+.3f}) on {(x > 0).sum()} of {len(x)} days"


none = np.zeros_like(X0)
b = F.held_out(base, none, y0, ((False, False), (True, False)))
print("without own calls: how common the types are {:.3f} bits, with the stage {:.3f}; ".format(*b.mean(0)) + gain("saved by the stage", b, 0, 1))
only = X0.copy()
only[:, :2] = 0
b = F.held_out(base, only, y0, ((False, False), (False, True), (True, False), (True, True)))
print(gain("without own calls: saved by the other whale", b, 0, 1) + "; " + gain("the same with the stage known", b, 2, 3))


class Part:
    """Some of the targets only."""

    def __init__(self, keep):
        n = np.bincount(base.day[keep], minlength=len(base.days))
        keep = keep & (n[base.day] >= 10)
        self.keep, self.K, self.stage = keep, K, base.stage[keep]
        u, self.day = np.unique(base.day[keep], return_inverse=True)
        self.days = [base.days[i] for i in u]


FOUR = ((False, False), (True, False), (False, True), (True, True))


def show(name, keep=None, X=X0):
    p = Part(np.ones(len(y0), bool) if keep is None else keep)
    b = F.held_out(p, X[p.keep], y0[p.keep], FOUR)
    print(f"{name}: {p.keep.sum()} targets; " + gain("stage", b, 0, 1) + "; " + gain("other whale, stage known", b, 1, 3), flush=True)


show("as planned")
show("calls of the wearer, whose own stage this is", base.own)
show("calls of the others", ~base.own)
show("without sw061, the largest day", base.day != base.days.index("sw061"))
odd = ~np.isin(base.day, [base.days.index(d) for d in ("sw103", "sw115")])
show("without sw103 and sw115, the two days where the stage misleads most", odd)
near = np.array([calls[i]["t"] - max(calls[j]["end"] for j in base.theirs[i]) for i in base.target])
show("the other whale ended less than 5 s before", near < 5)
for r in (.5, 8.):
    F.RIDGE = r
    show(f"stage table held with a ridge of {r:g} in place of 2")
F.RIDGE = 2.
mine, theirs = X0[:, 0].argmax(1), X0[:, 2].argmax(1)
d = mine != theirs
print(f"last types of the caller and of the other whale differ in {d.sum()} targets: the caller repeats its own in {(y0[d] == mine[d]).sum()}, takes the other's in {(y0[d] == theirs[d]).sum()}, does neither in {((y0[d] != mine[d]) & (y0[d] != theirs[d])).sum()}")
for day in ("sw103", "sw115"):
    q = base.day == base.days.index(day)
    print(f"{day}, by stage of the targets: " + "; ".join(f"{s} " + ", ".join(f"{names[j]} {n}" for j, n in sorted(enumerate(np.bincount(y0[q & (base.stage == i)], minlength=K)), key=lambda z: -z[1])[:4] if n) for i, s in enumerate(F.STAGES) if (q & (base.stage == i)).any()))
q = ~np.isin(base.day, [base.days.index(d) for d in ("sw103", "sw115")])
print("the other twelve days: " + "; ".join(f"{s} " + ", ".join(f"{names[j]} {n}" for j, n in sorted(enumerate(np.bincount(y0[q & (base.stage == i)], minlength=K)), key=lambda z: -z[1])[:4]) for i, s in enumerate(F.STAGES)))
