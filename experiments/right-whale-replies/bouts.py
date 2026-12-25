"""Chosen AFTER the score. A count without any model, with its own code for reading lags.
A bout at a recorder: calls less than Q minutes apart. Count the calls of neighbours (< 10 km) in the W minutes BEFORE each bout begins and in the
W minutes AFTER it ends. Shared activity and one whale on two recorders give as many before as after. Answers give more before.
python3 -I bouts.py ccb.RData N"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import replies
from replies import *
from after import blind, two


def ends(t, m, c, Q, W):
    before = after = bouts = 0
    for k in range(c.K):
        x = np.sort(t[m == k])
        if not len(x):
            continue
        g = np.diff(x) >= Q
        first, last = x[np.r_[True, g]], x[np.r_[g, True]]
        nb = np.sort(t[(c.D[m, k] > 0) & (c.D[m, k] < 10)])
        ok = (first > W) & (last < c.T - W)
        before += (np.searchsorted(nb, first[ok]) - np.searchsorted(nb, first[ok] - W)).sum()
        after += (np.searchsorted(nb, last[ok] + W) - np.searchsorted(nb, last[ok])).sum()
        bouts += ok.sum()
    return bouts, before, after, before - after


if __name__ == '__main__':
    c, Z = Calls(sys.argv[1]), noise(sys.argv[1], Calls(sys.argv[1]))
    N = int(sys.argv[2])
    W_ = worlds(c)
    names = ['answers as published, local tide 60 min 8 km', 'nobody answers, local tide 60 min 8 km', 'nobody answers, sudden shared bursts 60 min 8 km', 'one whale, 40% of calls missed at random']
    sets = {n: [] for n in names}
    for n in names:
        rng = np.random.default_rng(9)
        for _ in range(N):
            sets[n].append(blind(*make(rng, c, Z, dict(W_[n], want=W_[n]['want'] * 1.12)), c, rng))
    for Q, W in ((5, 5), (10, 5), (10, 10), (20, 10)):
        print('bouts with gaps under %d min, %d min looked at: real: %d bouts, neighbours\' calls before %d, after %d, difference %d' % (Q, W, *ends(c.t, c.m, c, Q, W)))
        for n in names:
            d = np.array([ends(t, m, c, Q, W) for t, m in sets[n]])
            print('     %-52s difference %4.0f (%4.0f to %4.0f)' % (n, d[:, 3].mean(), *np.percentile(d[:, 3], [5, 95])))
    # which neighbours count
    for near in (8.0, 10.0, 12.0):
        replies.NEAR = near
        R = np.array([two(t, m, c) for t, m in sets[names[0]][:30]])
        S = np.array([two(t, m, c) for t, m in sets[names[3]][:30]])
        print('links up to %.0f km: difference in bays with answers %.0f (%.0f to %.0f), one whale %.0f (%.0f to %.0f), real %.0f' % (near, R[:, 2].mean(), *np.percentile(R[:, 2], [5, 95]), S[:, 2].mean(), *np.percentile(S[:, 2], [5, 95]), two(c.t, c.m, c)[2]))
    replies.NEAR = 10.0
