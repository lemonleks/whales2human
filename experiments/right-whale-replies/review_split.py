"""Reviewer: does the direction in time hold up when the link may differ from recorder to recorder, or from day to day?
The author's page counts days and recorders inside ONE fit with ONE strength per direction. Here each gets its own strength (review_check.py),
on the real calls and on made-up bays from the author's simulator, blind to quick calls as the release is.
Background slopes held to a spread of 2 (the free fit runs away at recorder 6). python3 -I review_split.py ccb.RData N"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import replies
from replies import Calls, answers, bay, ETA
from after import blind
from review_attack import split
from review_check import Bay, read


def look(B):
    t, m = B[0], B[1]
    day = ((t + 30) // 1440).astype(int)
    out = []
    for g in (None, day, m):
        f, b = [Bay(*B, group=g, back=k).fit(sd=2, tol=1e-11).link for k in (False, True)]
        d = f - b
        out += [d.sum(), (d > 0).sum()]
    return np.array(out)[[0, 2, 3, 4, 5]]


if __name__ == '__main__':
    path, N = sys.argv[1], int(sys.argv[2])
    c, B = Calls(path), read(path)
    real = look(B)
    print('REAL one strength: difference %.0f | own strength per day: %.0f, ahead on %d of 9 | own strength per recorder: %.0f, ahead at %d of 10' % tuple(real), flush=True)
    x, q = answers(c.t, c.m, c)
    n = np.bincount(c.m, minlength=c.K).astype(float)
    A = dict(b=q['b'], a=q['a'], eta=ETA, want=n * 1.12, tau=60, reach=8.)
    W = {'answers as published, local activity': lambda r: bay(r, c, **dict(A, phi=q['phi'], s2=.6)),
         'answers as published, bay-wide activity': lambda r: bay(r, c, **dict(A, phi=q['phi'], s2=.36, reach=1e6)),
         'one whale, 50% at a neighbour': lambda r: split(*bay(r, c, **dict(A, s2=1.)), c, r, .5, 30.)}
    for name, f in W.items():
        rng = np.random.default_rng(303)
        R = np.array([look((*blind(*f(rng), c, rng), *B[2:])) for _ in range(N)])
        print(name)
        for j, what in enumerate(('one strength: difference', 'per day: sum', 'per day: days ahead', 'per recorder: sum', 'per recorder: recorders ahead')):
            print('   %-32s %6.1f (%.0f to %.0f) | real %.0f, as low as real in %.0f%%, as high in %.0f%%' % (what, R[:, j].mean(), *np.percentile(R[:, j], [5, 95]), real[j], 100 * (R[:, j] <= real[j]).mean(), 100 * (R[:, j] >= real[j]).mean()), flush=True)
