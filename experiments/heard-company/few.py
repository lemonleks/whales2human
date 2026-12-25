#!/usr/bin/env python3
"""After the score: is the interval too narrow with eight encounters? python3 few.py Blainvilles_per_min.xlsx"""
import pathlib, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import heard

T = {8: 2.365, 7: 2.447}      # two-sided 95% points of Student's t, encounters less one
dives = heard.read(sys.argv[1])
true = [d["heard"] for d in dives]
rng = np.random.default_rng(7)


def jack(D, h, y=None):
    y = D.y if y is None else y
    names = sorted(set(D.enc)); n = len(names)
    b = D.slope(h, y)
    one = np.array([D.slope(h, y, keep=D.enc != e) for e in names])
    se = np.sqrt((n - 1) / n * ((one - one.mean()) ** 2).sum())
    return b, b - T[n] * se, b + T[n] * se


for t in heard.TARGETS:
    D = heard.Design(dives, t)
    b, lo, hi = jack(D, true)
    cover = np.zeros(2); wrong = np.zeros(2); n = 400
    for _ in range(n):                                   # shifted counts with 0.15 planted
        h = heard.shifted(dives, rng); y = D.y + .15 * D.clean(D.column(h, 0))
        a = heard.interval(D, h, rng, y, 500); j = jack(D, h, y)[1:]
        for i, (l, u) in enumerate((a, j)):
            cover[i] += l <= .15 <= u; wrong[i] += -.15 < l and u < .15
    print(f"{t:6} {b:+.3f}  leave-one-out with t: {lo:+.3f} to {hi:+.3f}  | planted 0.15 lies inside: planned interval "
          f"{cover[0] / n:.0%}, leave-one-out {cover[1] / n:.0%}; wrongly 'smaller': {wrong[0] / n:.0%}, {wrong[1] / n:.0%}")
