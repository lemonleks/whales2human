"""Asked for in review, after the score. python3 -I starts.py starts|held|decay ccb.RData [N]
starts: the planned fits with a much tighter stop, and from other starting values (links and curve only, then every parameter).
held:   the same with the reviewer's program and its background slopes held in bounds (spread 2), so that no recorder can run away.
decay:  how the "decay without its limit" and its gain come out in bays with long shared activity, with and without answers."""
import os, sys
import numpy as np
from scipy.optimize import minimize
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model
from replies import Calls, answers, bay, free_limit, linked, mirror, ETA

if __name__ == '__main__':
    c = Calls(sys.argv[2])
    if sys.argv[1] == 'starts':
        def look(name, *z):
            r = [f(c.t, c.m, c, s) for f, s in zip((linked, mirror, answers), z)]
            print('%-34s linked %.1f  backwards %.1f  difference %.1f  published count %.1f (phi %.3f, -2logL %.0f) | log likelihood with penalties %.3f %.3f %.3f' % (
                name, r[0][0], r[1][0], r[0][0] - r[1][0], r[2][0], r[2][1]['phi'], r[2][1]['dev'], *(q['pen'] for _, q in r)), flush=True)
            return [q['z'] for _, q in r]
        look('as planned', None, None, None)
        model.minimize = lambda f, z, options, **k: minimize(f, z, options=dict(options, maxiter=30000, maxfun=40000, ftol=1e-13, gtol=1e-7), **k)
        z = look('tight stop', None, None, None)
        rng = np.random.default_rng(1)
        for i in range(5):
            look('tight, other links and curve %d' % (i + 1), *(v + rng.normal(0, .5, len(v)) * (np.arange(len(v)) >= 80) for v in z))
        for i in range(5):
            look('tight, every parameter moved %d' % (i + 1), *(v * rng.uniform(.3, 1.7, len(v)) for v in z))
    if sys.argv[1] == 'held':
        from review_check import Bay, read
        B, rng = read(sys.argv[2]), np.random.default_rng(1)
        z = [None, None]
        for i in range(9):
            r = [Bay(*B, back=k).fit(None if i == 0 else z[k] * rng.uniform(.3, 1.7, len(z[k])), sd=2) for k in (0, 1)]
            z = [q.z for q in r] if i == 0 else z
            print('slopes held, start %d: linked %.1f  backwards %.1f  difference %.1f | log likelihood with penalties %.3f %.3f' % (
                i, r[0].link.sum(), r[1].link.sum(), r[0].link.sum() - r[1].link.sum(), r[0].val, r[1].val), flush=True)
        r = [Bay(*B, back=k, decay=.11).fit(sd=2).link.sum() for k in (0, 1)]
        print('slopes held, decay .110: linked %.1f  backwards %.1f  difference %.1f' % (*r, r[0] - r[1]))
    if sys.argv[1] == 'decay':
        N = int(sys.argv[3])
        q = answers(c.t, c.m, c)[1]
        A = dict(b=q['b'], a=q['a'], eta=ETA, want=np.bincount(c.m, minlength=c.K).astype(float), reach=8.)
        W = {'nobody answers, shared activity 60 min': dict(A, s2=1., tau=60),
             'nobody answers, shared activity 120 min': dict(A, s2=1., tau=120),
             'answers with decay .151, shared activity 120 min': dict(A, s2=.6, tau=120, phi=q['phi'])}
        for name, w in W.items():
            rng = np.random.default_rng(8)
            R = np.array([free_limit(*bay(rng, c, **w), c)[:2] for _ in range(N)])
            print('%-50s %d bays: best decay .110 or slower in %.0f%% | 2 x gain over .151: mean %.0f (%.0f to %.0f), as large as the real 50.4 in %.0f%%' % (
                name, N, 100 * (R[:, 0] < .15).mean(), R[:, 1].mean(), *np.percentile(R[:, 1], [5, 95]), 100 * (R[:, 1] >= 50.4).mean()), flush=True)
