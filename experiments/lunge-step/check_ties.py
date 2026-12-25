"""Reviewer: the author's own step.py, unchanged, with a gap of exactly 2.0 s clearly inside or clearly outside the window.
All times stand on a grid of 0.1 s, so gaps of exactly 2.0 s are common. step.py compares large floating-point numbers with 2.0,
so rounding noise decides each of them.   python3 check_ties.py FOLDER [worlds]"""
import sys
import numpy as np
import step
from rows import load

g = step.groups(load(sys.argv[1])[0]); n = int(sys.argv[2]) if len(sys.argv) > 2 else 4999
for name in "3456":
    for wide, label in ((2.0, "as committed"), (2.001, "2.0 s counts as within"), (1.999, "2.0 s does not count")):
        o = step.test(g[name], n, np.random.default_rng([20261224, int(name)]), wide)
        t = [o[k]["tied"] for k in ("order", "shape")]
        print("group", name, "|", label, "| hits", round(o["real"] * o["total"]), "of", o["total"], "| tied order %.4f, shape %.4f" % tuple(t),
              "| passes", max(o[k]["p"] for k in ("order", "shape")) <= .01 and min(t) >= .10, flush=True)
