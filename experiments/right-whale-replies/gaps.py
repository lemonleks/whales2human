"""Chosen AFTER the score: how close together do calls come, at the same, neighbouring and far recorders?
Compared with the same calls when every recorder is moved by its own 6 to 15 minutes. python3 -I gaps.py ccb.RData"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Calls
E = np.array([0, 5, 10, 15, 20, 25, 30, 45, 60, 90, 120, 180, 300, 600.]) / 60


def lagcount(t, m, pairs):
    n = np.zeros(len(E) - 1)
    for k, l in pairs:
        d = np.abs(t[m == k][:, None] - t[m == l][None])
        if k == l:
            d = d[np.triu_indices(len(d), 1)]
        n += np.histogram(d, E)[0]
    return n


if __name__ == '__main__':
    c = Calls(sys.argv[1])
    t, m = c.t, c.m
    near = [(k, l) for k in range(10) for l in range(k) if c.D[k, l] < 10]
    mid = [(k, l) for k in range(10) for l in range(k) if 10 <= c.D[k, l] < 13.5]
    far = [(k, l) for k in range(10) for l in range(k) if c.D[k, l] >= 13.5]
    rng = np.random.default_rng(1)
    print('seconds          ', ' '.join('%4.0f-%-4.0f' % (a * 60, b * 60) for a, b in zip(E, E[1:])))
    print('same recorder    ', ' '.join('%9d' % v for v in lagcount(t, m, [(k, k) for k in range(10)])))
    for name, P in (('neighbours', near), ('10 to 13.5 km', mid), ('farther', far)):
        o = lagcount(t, m, P)
        S = np.array([lagcount(t + (rng.uniform(6, 15, 10) * rng.choice([-1, 1], 10))[m], m, P) for _ in range(300)])
        print('%-16s ' % name, ' '.join('%9d' % v for v in o))
        print('   moved          ' + ' '.join('%9.1f' % v for v in S.mean(0)))
        print('   ratio          ' + ' '.join('%9.2f' % v for v in o / S.mean(0)))
