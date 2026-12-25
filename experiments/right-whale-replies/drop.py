"""Chosen AFTER the score: does the link rest on one recorder? The same removal in made-up bays, blind as the release.
python3 -I drop.py ccb.RData N
The real rows take the best of 41 starts (best.py). The made-up bays still take one start and the loose stop of the plan."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from replies import *
from after import blind, two, real

class Without:
    """The bay without recorder k: its calls AND the recorder leave the model. (A first version took out the calls only. The model then saw a
    recorder that never answers, and the link fell to about zero in the real calls and in made-up bays with answers alike.)"""
    def __init__(s, c, k):
        i = np.arange(c.K) != k
        s.K, s.D, s.X, s.T, s.knots = c.K - 1, c.D[np.ix_(i, i)], c.X[i], c.T, c.knots
        s.k = k

    def __call__(s, t, m):
        i = m != s.k
        return t[i], m[i] - (m[i] > s.k)


if __name__ == '__main__':
    c, Z = Calls(sys.argv[1]), noise(sys.argv[1], Calls(sys.argv[1]))
    N = int(sys.argv[2])
    W_ = worlds(c)
    P = {}
    for n in ('answers as published, bay-wide tide', 'answers as published, local tide 60 min 8 km', 'one whale, 40% of calls missed at random'):
        rng = np.random.default_rng(21)
        P[n] = [blind(*make(rng, c, Z, dict(W_[n], want=W_[n]['want'] * 1.12)), c, rng) for _ in range(N)]
    for k in range(10):
        w = Without(c, k)
        r = real('without recorder %d: real' % (k + 1), *w(c.t, c.m), w)
        for n, B in P.items():
            R = np.array([two(*w(t, m), w) for t, m in B])
            print('      %-48s linked %4.0f (%4.0f to %4.0f), as low as real in %3.0f%%   difference %4.0f (%4.0f to %4.0f), as low as real in %3.0f%%' % (
                n, R[:, 0].mean(), *np.percentile(R[:, 0], [5, 95]), 100 * (R[:, 0] <= r[0]).mean(), R[:, 2].mean(), *np.percentile(R[:, 2], [5, 95]), 100 * (R[:, 2] <= r[2]).mean()), flush=True)
