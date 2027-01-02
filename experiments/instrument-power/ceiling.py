"""Coverage ceilings from independent losses and counts at the Wilson gates."""
from math import ceil, floor, sqrt
from pathlib import Path
from statistics import NormalDist
import sys

from scipy.stats import binom

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run

SCENARIOS = ("aid_clock", "aids", "omit")


def thresholds(n):
    z = NormalDist().inv_cdf(0.975)
    minimum = ceil(0.80*n + z*sqrt(0.80*0.20*n))
    maximum = floor(0.05*n - z*sqrt(0.05*0.95*n))
    return minimum, maximum


def coverage(q, setting):
    clock, loss, _, onset = dict(run.settings(q))[setting]
    pair = (1-clock)*(1-loss)*(1-onset)
    represented = binom.sf(3, 24, pair)
    # Dropping the richest group costs exactly one when coverage could pass.
    required = 52 + int(setting == "omit")
    return pair, represented, binom.sf(required-1, 64, represented)


if __name__ == "__main__":
    print("panels minimum_power_hits maximum_family_hits")
    for n in (2000, 20000):
        print(n, *thresholds(n))
    print("scenario question pair group coverage_ceiling coverage_failure")
    for name in SCENARIOS:
        for question in run.TASKS:
            p, g, c = coverage(question, name)
            fail = binom.cdf(51 + int(name == "omit"), 64, g)
            assert abs(c + fail - 1) < 1e-12
            print(name, question, f"{p:.8f}", f"{g:.8f}", f"{c:.9g}", f"{fail:.9g}")
