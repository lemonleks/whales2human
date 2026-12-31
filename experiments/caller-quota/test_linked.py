"""Compare every lower-bound step with complete small searches."""
from itertools import product
from pathlib import Path
from random import Random
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from linked import M, condition, exhaustive, joint_dates, repair, two_dates


def check():
    rng = Random(5216)
    def data(n, d):
        return [repair.sample.Row(str(d), "test", 0,
                                  rng.randrange(-4, 5)*10**11, rng.randrange(-4, 5)*10**11)
                for _ in range(n)]
    def slope():
        return rng.randint(-M, M)
    two = three = 0
    for n in range(1, 7):
        for k in range(1, 5):
            for _ in range(5):
                free, fixed = data(5, 0), data(n, 1)
                slopes = [slope(), slope()]
                totals = [rng.randint(5, 12), rng.randint(n, 12)]
                exact = exhaustive([free, fixed], [k, n], slopes, totals)
                assert two_dates(free, k, fixed, slopes, totals) <= exact
                two += 1
    for sizes in ([1, 1, 1], [2, 1, 2], [1, 2, 2], [3, 2, 1]):
        for _ in range(5):
            groups = [data(4, 0), data(3, 1), data(sizes[2], 2)]
            totals = [rng.randint(4, 12) for g in groups]
            endpoints = [sorted((slope(), slope())) for g in groups]
            lower = condition(groups, sizes, endpoints, totals)
            for bits in product((0, 1), repeat=3):
                slopes = [e[i] for i, e in zip(bits, endpoints)]
                assert lower[bits] <= exhaustive(groups, sizes, slopes, totals)
                three += 1
    print("two-date supports, three-date conditional corners", two, three)
    joint_dates.check()


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    check()
