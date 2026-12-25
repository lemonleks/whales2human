"""Asked for by @DenisSergeevitch in review, after the score: the same fits as `linked` and `mirror`, but from many starting values and with a
tight stop, keeping the highest log likelihood with penalties. One start can stop at a worse solution. Used by after.py and drop.py on the REAL
calls, and by best.py itself:  python3 -I best.py limit|own|bays ccb.RData [N]
limit: the published model on the real calls at other decays, as free_limit in replies.py but from many starts.
bays: how far one start is from the best of several, in made-up bays.  own: the reviewer's program with a strength for every day or recorder."""
import os, sys
import numpy as np
from scipy.optimize import minimize
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model
import replies

STARTS = 40


def tight(f, z, options, **k):
    return minimize(f, z, options=dict(options, maxiter=30000, maxfun=40000, ftol=1e-13, gtol=1e-7), **k)


def starts(z, K, n, rng):
    """From one solution z: every parameter scaled by 0.3 to 1.7, or the background slopes set back to zero and the links to another strength."""
    for i in range(n):
        if i % 2 == 0:
            yield z * rng.uniform(.3, 1.7, len(z))
        else:
            q = z.copy()
            q[:8 * K].reshape(K, 8)[:, 1:] *= rng.uniform(0, .3)
            q[:8 * K].reshape(K, 8)[:, 0] = np.maximum(q[:8 * K].reshape(K, 8)[:, 0], -6 + rng.normal(0, 1, K))
            q[8 * K:9 * K + 1] += rng.normal(0, 1, K + 1)
            yield q


def best(f, t, m, c, n=STARTS, seed=1):
    """f is replies.linked or replies.mirror. Returns the best fit, and how many starts reached it."""
    old, model.minimize = model.minimize, tight
    try:
        rng = np.random.default_rng(seed)
        R = [f(t, m, c)]
        for z in starts(R[0][1]['z'], c.K, n, rng):
            R.append(f(t, m, c, z))
    finally:
        model.minimize = old
    pen = np.array([q['pen'] for _, q in R])
    x, q = R[int(np.nanargmax(pen))]
    return x, q, int((pen > np.nanmax(pen) - .05).sum())


def two_best(t, m, c, n=STARTS):
    x, q, k = best(replies.linked, t, m, c, n)
    y, qb, l = best(replies.mirror, t, m, c, n)
    return x, y, x - y, q['marg'] - qb['marg'], q['pen'], qb['pen'], k, l, n + 1


if __name__ == '__main__':
    from replies import Calls, noise, worlds, make
    c, Z, N = Calls(sys.argv[2]), noise(sys.argv[2], Calls(sys.argv[2])), int(sys.argv[3]) if len(sys.argv) > 3 else 0
    if sys.argv[1] == 'limit':
        L = {}
        for eta in replies.FREE:
            replies.ETA = eta
            x, q, k = best(replies.answers, c.t, c.m, c); L[eta] = q['marg']
            print('published model, decay %.3f: published count %.0f, log likelihood with the curve summed out %.1f, with penalties %.1f, reached from %d of %d starts' % (eta, x, q['marg'], q['pen'], k, STARTS + 1), flush=True)
        top = max(L, key=L.get); print('best decay %.3f, 2 x gain over .151: %.1f' % (top, 2 * (L[top] - L[.151])))
    if sys.argv[1] == 'bays':
        from after import blind
        W = worlds(c)
        for name in ('answers as published, bay-wide tide', 'answers as published, local tide 60 min 8 km', 'one whale, 40% of calls missed at random'):
            rng = np.random.default_rng(21)
            A, B = [], []
            for _ in range(N):
                t, m = blind(*make(rng, c, Z, dict(W[name], want=W[name]['want'] * 1.12)), c, rng)
                x, y = replies.linked(t, m, c)[0], replies.mirror(t, m, c)[0]
                A.append((x, x - y)); r = two_best(t, m, c, 12); B.append((r[0], r[2]))
            A, B = np.array(A), np.array(B); d = B - A
            stands = lambda q: 100 * ((q[:, 0] >= 100) & (q[:, 1] >= 55)).mean()
            print('%-48s %d bays, one start: linked %.0f, difference %.0f, "stands" %.0f%% | best of 13: linked %.0f, difference %.0f, "stands" %.0f%% | moved by more than 5 in %.0f%% of bays, largest move %.0f' % (
                name, N, *A.mean(0), stands(A), *B.mean(0), stands(B), 100 * (abs(d).max(1) > 5).mean(), abs(d).max()), flush=True)
    if sys.argv[1] == 'own':
        from review_check import Bay, read
        B = read(sys.argv[2]); t, m = B[0], B[1]
        day = ((t + 30) // 1440).astype(int)
        for sd, how in ((70.7, 'background free'), (2, 'background held in bounds')):
            for name, g in (('one strength', None), ('day', day), ('recorder', m)):
                out = []
                for back in (False, True):
                    rng = np.random.default_rng(3)
                    q = Bay(*B, back=back, group=g).fit(sd=sd); z0, top, first = q.z, (q.val, q.link), q.link.sum()
                    for _ in range(30):
                        q = Bay(*B, back=back, group=g).fit(z0 * rng.uniform(.3, 1.7, len(z0)), sd=sd)
                        if q.val > top[0]:
                            top = (q.val, q.link)
                    out.append((top[1], first))
                d = out[0][0] - out[1][0]
                print('reviewer\'s program, %s, %s: linked %.1f (one start %.1f), backwards %.1f (%.1f), difference %.1f; forwards ahead in %d of %d | %s' % (
                    how, name, out[0][0].sum(), out[0][1], out[1][0].sum(), out[1][1], d.sum(), (d > 0).sum(), len(d), ' '.join('%.0f' % v for v in d)), flush=True)
