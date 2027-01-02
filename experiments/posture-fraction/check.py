"""Second optimizer: minimize weighted error by linear programming, without knots."""
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import linprog

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bound


def verify(rows):
    dates = [r.date for r in rows]
    w = np.array([1/dates.count(d)/len(set(dates)) for d in dates])
    m = np.array([r.m for r in rows])
    y = np.array([r.y for r in rows])
    base = w @ abs(m-y)
    slow = np.array([r.slow for r in rows])

    def gain(group, cap=1., use_all=False):
        levels = sorted(set(group))
        X = np.array([[v == g for g in levels] for v in group], float)
        X *= m[:, None]
        if not use_all:
            X[~slow] = 0
        eye = np.eye(len(rows))
        # For each case, z bounds both signs of m - Xr - y.
        fit = linprog(np.r_[np.zeros(len(levels)), w],
                      np.block([[X, -eye], [-X, -eye]]), np.r_[m-y, y-m],
                      bounds=[(0, cap)]*len(levels)+[(0, None)]*len(rows),
                      method="highs")
        assert fit.success
        return base-fit.fun

    one = [0]*len(rows)
    fixed = base - w @ abs(np.where(slow, .8*m, m)-y)
    return [fixed, gain(one), gain(one, .2), gain(one, use_all=True),
            gain(dates), gain([r.tag for r in rows]), gain(range(len(rows)))]


if __name__ == "__main__":
    n = 0
    for mode, label, rows in bound.panels(Path(sys.argv[1])):
        actual = verify(rows)
        reference = bound.gains(rows)
        assert max(abs(x-y) for x, y in zip(actual, reference[:1]+reference[2:], strict=True)) < 1e-8
        n += 1
        if label.endswith("omit-gap090a"):
            expected = (67, 32) if label == "omit-gap090a" else (36, 16)
            assert (len(rows), sum(r.slow for r in rows)) == expected
            assert abs(actual[1]) < 1e-8
            print(label, *expected, "best common gain zero")
        if label == "all":
            assert len(rows) == 81 and sum(r.slow for r in rows) == 37
            assert round(actual[0], 3) == (-1.786 if mode == "raw" else -1.507)
            assert abs(actual[1]) < 1e-8
            print(mode, "right derivative by date, positive means higher error")
            for day in sorted({r.date for r in rows}):
                sub = [r for r in rows if r.date == day]
                slope = sum(r.m if r.y >= r.m else -r.m for r in sub if r.slow)/len(sub)
                print(day, "%.6f" % slope)
            for r in rows:
                if r.line in (1474, 1350):
                    print(r.line, r.tag, r.slow, "forecast %.4f observed %.4f" % (r.m, r.y))
    assert n == 27
    print("verified", n, "panels")
