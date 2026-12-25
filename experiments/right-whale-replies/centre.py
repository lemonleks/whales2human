"""Chosen AFTER the score: one whale again, but the missed calls go to the two recorders in the middle (6 and 7), which have few whales
of their own. Nobody answers. python3 -I centre.py ccb.RData N"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from replies import *
from after import blind, two, show


def overflow(t, m, c, rng, own, hold):
    """Recorders 6 and 7 keep the share `own` of their real number of calls as calls of their own whales. The rest comes from neighbours:
    a call there is missed with one chance, the same all the time, set so that 6 and 7 end with about 122 and 184. hold (minutes): a whale stays
    in one place for so long, and only whales on the side of the middle (half of them) can be heard next by 6 or 7."""
    out = m.copy()
    side = rng.random((c.K, int(c.T // hold) + 1)) < .5
    pick = rng.random((c.K, int(c.T // hold) + 1)) < .5
    spell = (t // hold).astype(int)
    for k, want in ((5, 122), (6, 184)):
        nb = (c.D[m, k] > 0) & (c.D[m, k] < 10) & (m != 5) & (m != 6) & side[m, spell]
        both = m == 4                                     # recorder 5 is a neighbour of both
        nb &= ~both | (pick[m, spell] == (k == 6))
        p = min(.95, want * 1.12 * (1 - own) / max(nb.sum(), 1))
        out[nb & (rng.random(len(t)) < p)] = k
    return t, out


if __name__ == '__main__':
    c = Calls(sys.argv[1])
    N = int(sys.argv[2])
    x, q = answers(c.t, c.m, c)
    n = np.bincount(c.m, minlength=c.K).astype(float)
    for own in (0.02, .3, .6):
        for hold in (30., 180.):
            for name, w in (('own bouts as fitted', dict(a=q['a'], eta=ETA)), ('quick own bouts', dict(a=q['a'] * .5 / ETA, eta=.5))):
                want = n * 1.12
                want[[5, 6]] *= own
                want[[k for k in range(10) if k not in (5, 6)]] *= 1 + 306 * (1 - own) / (n.sum() - 306)
                rng = np.random.default_rng(13)
                R = [two(*blind(*overflow(*bay(rng, c, q['b'], s2=1., tau=60., reach=8., want=want, **w), c, rng, own, hold), c, rng), c) for _ in range(N)]
                show('own share at 6 and 7 %.2f, stays %3.0f min, %s' % (own, hold, name), R)
    # real bouts: the outer recorders on other days, their missed calls to the middle
    for hold in (30., 180.):
        rng = np.random.default_rng(14)
        R = []
        for _ in range(N):
            s = np.r_[rng.permutation(9), rng.integers(9)] * 1440.
            tt = (c.t + s[c.m]) % c.T
            o = np.argsort(tt)
            a, b = tt[o], c.m[o]
            keep = (b != 5) & (b != 6)
            R.append(two(*blind(*overflow(a[keep], b[keep], c, rng, 0., hold), c, rng), c))
        show('real bouts of the outer recorders, all calls at 6 and 7 overflow, %3.0f min' % hold, R)
