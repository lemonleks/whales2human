"""No files needed. Exercise the clock and measure alarms under artificial worlds."""
import sys
from pathlib import Path

import numpy as np
from scipy.stats import binom, binomtest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import risk


def test_clock():
    z = np.zeros(1000)
    z[100:250] = 210
    z[282:323] = 12
    z[345:380] = 201
    descent = z.copy()
    descent[311:323] = 205
    assert np.array_equal(z[:311], descent[:311])
    assert 310 in set(risk.old_keys(z, 0)) - set(risk.old_keys(descent, 0))
    assert all(310 not in dict((r[0], r) for r in risk.issue(v)) for v in [z, descent])
    for t, *state in risk.issue(z):
        assert list(risk.issue(z[:t]))[-1] == (t, *state)
    # Until just before the target, a positive and a negative look alike.
    alt = z.copy()
    alt[340:] = 0
    assert list(risk.issue(z[:340])) == list(risk.issue(alt[:340]))
    assert list(risk.issue(alt[:340]))[-1][0] == 340
    assert tuple(v.item() for v in risk.targets(z, np.array([340]))) == (1, 1)
    assert tuple(v.item() for v in risk.targets(alt, np.array([340]))) == (0, 0)
    # Two crossings in one bin. The second reaches 200 precisely at +600.
    s = np.zeros(920)
    s[300:302], s[309:910], s[909] = 11, 14, 200
    assert all(v.item() == 1 for v in risk.targets(s, np.array([300])))
    assert all(np.isnan(v.item()) for v in risk.targets(s[:909], np.array([300])))
    s[909], s[910] = 14, 200
    assert tuple(v.item() for v in risk.targets(s, np.array([300]))) == (1, 0)


def simulate(multiplier, pending, rng):
    # The three schedules see identical surface observations.
    def draws(n, p):
        return rng.random((500, 12, n)) < p

    cue = draws(500, .1)
    odds = (.15 / .85) * np.where(cue, multiplier, 1.)
    deep = draws(500, odds / (1 + odds)) & draws(500, .2)
    flags = draws(pending, .7)
    shallow = draws(pending, .5)
    c, d = (v.sum(axis=2) for v in (deep & cue, deep & ~cue))
    for name, keep in [("surface", np.zeros_like(flags)), ("selected", shallow),
                       ("all-submerged", np.ones_like(flags))]:  # post hoc rival
        a = cue.sum(axis=2) + (flags & keep).sum(axis=2)
        b = 500 + keep.sum(axis=2) - a
        count = int(((c * b < d * a).sum(axis=1) >= 10).sum())
        low, high = binomtest(count, 500).proportion_ci()
        print(multiplier, pending, name, count, round(low, 5), round(high, 5))


def surface_reference(factor):
    """Post hoc calibration. Integrate over cue count and D count after cue."""
    s = np.arange(1, 500)[:, None]
    d = np.arange(500)[None, :]
    p = .2 * .15 * factor / (.85 + .15 * factor)
    # More than d*(500-s)/s non-cue events. Endpoints s=0,500 cannot win.
    group = (binom.pmf(s, 500, .1) * binom.pmf(d, s, p) *
             binom.sf(d * (500 - s) // s, 500 - s, .03)).sum()
    print("reference 10,11 groups", factor, binom.sf([9, 10], 12, group))


if __name__ == "__main__":
    test_clock()
    print("clock OK, fair signs only", binom.sf(9, 12, .5))
    stream = np.random.default_rng(25286)
    for factor, n in [(1, 250), (.5, 250), (.25, 250), (1, 0)]:
        simulate(factor, n, stream)
    for factor in (1, .5, .25):
        surface_reference(factor)
