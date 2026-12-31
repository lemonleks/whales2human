"""Small exact checks independent of the conflict solver."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from drift import limits, threshold
from joint import solve


def exhaustive():
    # Times 0 and 4 have offset zero. At 1, 2, 3 enumerate all feasible
    # half-unit offsets. Integer constraints and half-unit strict slack
    # suffice here. The lower envelope of any feasible miss choices with
    # late thresholds raised by half a unit is one such path.
    paths = [(u, v, w) for u, v, w in product(range(-2, 3), range(-4, 5), range(-2, 3))
             if abs(v-u) <= 2 and abs(w-v) <= 2]
    for ds in product(range(-3, 4), repeat=3):
        for width in (0, 1, 2):
            count = min(sum(abs(v-2*d) <= 2*width for v, d in zip(path, ds)) for path in paths)
            found, _ = solve([(0, 0, 0), (4, 0, 0)], list(enumerate(ds, 1)), width)
            assert found == count
    # Equal timestamps and exact equality at the two boundaries.
    assert solve([(0, -1, 1)], [(0, 0), (0, 0)], 1)[0] == 2
    assert solve([(0, -2, 2)], [(0, 0), (0, 0)], 1)[0] == 0
    assert solve([(0, -2, 2)], [(0, -1), (0, 1)], 1)[0] == 1


def edges():
    strips = [(F(0), F(1), F(2))]
    assert limits(strips, F(20000)) == (20000, 20003)
    assert threshold(strips, F(20000), F(20000), False).startswith("50.000000@")
    assert threshold(strips, F(20000), F(20003), True).startswith("50.000000@")
    for fn in (lambda: limits([(0, 0, 0), (0, 1, 1)], 0),
               lambda: solve([(0, 0, 0), (1, 2, 2)], [(0, 0)])):
        try:
            fn()
        except ValueError:
            continue
        raise AssertionError("Contradictory constraints accepted")


if __name__ == "__main__":
    exhaustive()
    edges()
    print("1,029 enumerations, coincident queries, contact and inconsistency checks passed")
