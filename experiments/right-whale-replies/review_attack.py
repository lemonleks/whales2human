"""Reviewer's attacks on the author's program (which is imported here, not changed).
1. One whale (or one group) between two recorders, with links about as strong as in the real calls. How often does the rule say "stands"?
2. "Forwards beats backwards on 9 of 9 days and 10 of 10 recorders": how often do bays WITHOUT answers give such full agreement?
All bays are blind to quick calls as the release is. python3 -I review_attack.py ccb.RData N"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from replies import *
from after import blind


def split(t, m, c, rng, p, hold):
    """No call is lost. With chance p a call is booked at a neighbour of its recorder; the neighbour stays the same for `hold` minutes."""
    near = [np.flatnonzero((c.D[k] < 10) & (np.arange(c.K) != k)) for k in range(c.K)]
    S = int(c.T // hold) + 1
    nxt = np.array([rng.choice(near[k], S) for k in range(c.K)])
    return t, np.where(rng.random(len(t)) < p, nxt[m, (t // hold).astype(int)], m)


def parts(t, m, c):
    x, q = linked(t, m, c); y, qb = mirror(t, m, c)
    f = q['g'] * q['Xn'] / q['lam']
    b = np.zeros(len(t)); b[np.argsort(-t)] = qb['g'] * qb['Xn'] / qb['lam']
    day = ((t + 30) // 1440).astype(int)
    d, r = np.bincount(day, f - b), np.bincount(m, f - b, minlength=c.K)
    return x, x - y, max((d > 0).sum(), (d < 0).sum()) == len(d), max((r > 0).sum(), (r < 0).sum()) == c.K


if __name__ == '__main__':
    c, N = Calls(sys.argv[1]), int(sys.argv[2])
    x, q = answers(c.t, c.m, c)
    n = np.bincount(c.m, minlength=c.K).astype(float)
    print('real: linked %.0f, difference %.0f, all days one way %s, all recorders one way %s' % parts(c.t, c.m, c), flush=True)
    B = lambda **k: dict(dict(b=q['b'], a=q['a'], eta=ETA, want=n * 1.12, s2=1., tau=60, reach=8.), **k)
    W = {
        'one whale, 30% at a neighbour, 30 min': (B(), .3, 30.),
        'one whale, 50% at a neighbour, 30 min': (B(), .5, 30.),
        'one whale, 50% at a neighbour, 180 min': (B(), .5, 180.),
        'one whale, 50%, 180 min, stronger bouts': (B(a=np.minimum(q['a'] * 1.4, .8 * ETA)), .5, 180.),
        'one whale, 50%, 180 min, stronger local activity': (B(s2=2.), .5, 180.),
        'one whale, 50%, 180 min, sudden shared bursts 60 min': (B(bursts=True), .5, 180.),
        'one whale, 50%, 180 min, sudden shared bursts 30 min': (B(bursts=True, tau=30, s2=1.5), .5, 180.),
    }
    A = []
    for name, (w, p, hold) in W.items():
        rng = np.random.default_rng(101)
        R = []
        for _ in range(N):
            R.append(parts(*blind(*split(*bay(rng, c, **w), c, rng, p, hold), c, rng), c))
        R = np.array(R, float); A.append(R)
        s = R[:, 0] >= 100
        print('%-54s linked %4.0f (%4.0f to %4.0f) difference %4.0f (%4.0f to %4.0f) | "stands" %3.0f%%, difference >= 86 %3.0f%% | all days one way %3.0f%%, all recorders %3.0f%%' % (
            name, R[:, 0].mean(), *np.percentile(R[:, 0], [5, 95]), R[:, 1].mean(), *np.percentile(R[:, 1], [5, 95]), 100 * (s & (R[:, 1] >= 55)).mean(), 100 * (s & (R[:, 1] >= 86)).mean(), 100 * R[:, 2].mean(), 100 * R[:, 3].mean()), flush=True)
    A = np.concatenate(A)
    for lo, hi in ((100, 180), (180, 240), (240, 330)):
        r = A[(A[:, 0] >= lo) & (A[:, 0] < hi)]
        print('all bays with %d to %d linked: %d bays, spread (sd) of the difference %.0f, >= 55 in %.0f%%, >= 86 in %.0f%%, all days one way in %.0f%%, all recorders in %.0f%%' % (lo, hi, len(r), r[:, 1].std(), 100 * (r[:, 1] >= 55).mean(), 100 * (r[:, 1] >= 86).mean(), 100 * r[:, 2].mean(), 100 * r[:, 3].mean()))
    r = A[(A[:, 0] >= 100) & (abs(A[:, 1]) >= 55)]
    print('bays without answers whose difference is 55 or more in EITHER direction: %d, all days one way in %.0f%%, all recorders in %.0f%%' % (len(r), 100 * r[:, 2].mean(), 100 * r[:, 3].mean()))
