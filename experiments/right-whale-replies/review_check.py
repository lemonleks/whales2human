"""Reviewer's own program, written from the text of plan.md. It shares only the file reader with the author's programs.
Exact times (no bins), straight lines between the 20-minute knots, L-BFGS on another scale of the parameters, a tight stop, several starts.
Extra, not in the plan: the link gets its own strength for every day, or for every recorder, so that days and recorders can disagree.
python3 -I review_check.py ccb.RData"""
import os, sys
import numpy as np
from scipy.optimize import minimize
from scipy.sparse import csr_matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rdata import load

SPEED, NEAR, MEMORY, CURVE = 90., 10., 60., .6


def read(path):
    d = load(path)
    t, m = np.array(d['data']['ts'], float), np.array(d['data']['marks']).astype(int)
    D = np.array(d['distmat'], float)
    end = np.ceil(t.max())
    knots = np.r_[np.arange(0, end, 20.), end]
    nt = np.array(d['noise']['ts'], float)
    Z = np.array([np.array(d['noise']['maru_%d' % k], float)[np.searchsorted(nt, knots)] for k in range(len(D))])
    return t, m, D, end, knots, (Z - Z.mean(1, keepdims=True)) / Z.std(1, ddof=1, keepdims=True)


def past(t, src, at, decay):
    """Sum over src calls before `at` of exp(-decay x age), and nothing else. Plain double loop in pieces."""
    out = np.zeros(len(at))
    for i in range(0, len(at), 400):
        age = at[i:i + 400, None] - src[None]
        out[i:i + 400] = np.where(age > 0, np.exp(-decay * np.clip(age, 0, 1e4)), 0).sum(1)
    return out


class Bay:
    def __init__(s, t, m, D, end, knots, Z, back=False, decay=.151, near=NEAR, group=None, curve=CURVE):
        """group: None = one strength; else a number per call (its day, its recorder) and each group gets its own strength.
        The group is that of the call that FOLLOWS (in the direction looked at)."""
        K = len(D)
        clock = knots
        if back:
            t, knots, Z = end - t, (end - knots)[::-1], Z[:, ::-1]
            clock = clock[::-1]
        o = np.argsort(t, kind='stable'); t, m = t[o], m[o]
        s.K, s.t, s.m, s.curve, s.knots = K, t, m, curve, knots
        n = len(t); M = len(knots)
        i = np.clip(np.searchsorted(knots, t, side='right') - 1, 0, M - 2)
        f = (t - knots[i]) / (knots[i + 1] - knots[i])
        s.W = csr_matrix((np.r_[1 - f, f], (np.r_[np.arange(n), np.arange(n)], np.r_[m * M + i, m * M + i + 1])), shape=(n, K * M))
        gap = np.diff(knots); s.area = (np.r_[gap, 0] + np.r_[0, gap]) / 2
        w = 2 * np.pi * clock / 1440
        s.X = np.array([np.c_[np.ones(M), Z[k], np.sin(w), np.cos(w), np.sin(2 * w), np.cos(2 * w), np.sin(3 * w), np.cos(3 * w)] for k in range(K)])
        s.own, s.xn = np.zeros(n), np.zeros(n)
        tail = lambda a: (1 - np.exp(-decay * np.clip(end - a, 0, None))) / decay
        s.Iown = np.array([tail(t[m == k]).sum() for k in range(K)])
        for k in range(K):
            q = m == k
            s.own[q] = past(None, t[q], t[q], decay)
            for l in range(K):
                if l != k and D[k, l] < near:
                    s.xn[q] += past(None, t[m == l] + D[k, l] / SPEED, t[q], decay)
        s.g = np.zeros(n, int) if group is None else np.asarray(group)[o]
        G = s.g.max() + 1
        if group is None or np.array_equal(s.g, m):
            s.In = np.zeros(G)
            for k in range(K):
                for l in range(K):
                    if l != k and D[k, l] < near:
                        s.In[0 if group is None else k] += tail(t[m == l] + D[k, l] / SPEED).sum()
        else:                                             # days: integral over the span of each day
            cut = [t[s.g == q].min() for q in range(G)]
            order = np.argsort(cut); edge = np.r_[0, [(t[s.g == a].max() + t[s.g == b].min()) / 2 for a, b in zip(order, order[1:])], end]
            s.In = np.zeros(G)
            for k in range(K):
                for l in range(K):
                    if l != k and D[k, l] < near:
                        a = t[m == l] + D[k, l] / SPEED
                        for r, q in enumerate(order):
                            lo, hi = np.maximum(a, edge[r]), edge[r + 1]
                            ok = hi > lo
                            s.In[q] += ((np.exp(-decay * np.clip(lo - a, 0, None)) - np.exp(-decay * np.clip(hi - a, 0, None)))[ok] / decay).sum()
        s.near = near
        s.rho = np.exp(-20 / MEMORY)

    def fit(s, z=None, tol=1e-13, sd=70.7):
        """sd: spread allowed to the background slopes (noise, time of day). 70.7 = in effect free, as in the plan."""
        K, M, G, C = s.K, len(s.knots), len(s.In), s.curve
        nb = 8 * K
        size = np.bincount(s.m, minlength=K)
        v = 1 - s.rho ** 2

        def f(z):
            b, a, g, w = z[:nb].reshape(K, 8), z[nb:nb + K], z[nb + K:nb + K + G], z[nb + K + G:]
            # own bouts and links as shares: a = share of a recorder's calls, g = share of the group's calls (both kept >= 0 by bounds)
            mu = np.exp(np.clip(np.einsum('kmp,kp->km', s.X, b) + C * w, -40, 8))
            ka, kg = size / s.Iown, 1 / s.In
            lam = s.W @ mu.ravel() + a[s.m] * ka[s.m] * s.own + g[s.g] * kg[s.g] * s.xn * 100
            e = w[1:] - s.rho * w[:-1]
            val = np.log(lam).sum() - (mu * s.area).sum() - (a * size).sum() - 100 * g.sum() - w[0] ** 2 / 2 - (e ** 2).sum() / 2 / v
            r = 1 / lam
            gm = (s.W.T @ r).reshape(K, M) * mu - mu * s.area
            gw = C * gm.sum(0); gw[0] -= w[0]; gw[1:] -= e / v; gw[:-1] += s.rho * e / v
            ga = np.bincount(s.m, r * s.own, minlength=K) * ka - size
            gg = 100 * (np.bincount(s.g, r * s.xn, minlength=G) * kg - 1)
            # weak pull of the background slopes to zero, so that an idle recorder cannot run away
            val -= (b[:, 1:] ** 2).sum() / 2 / sd ** 2
            gb = np.einsum('km,kmp->kp', gm, s.X); gb[:, 1:] -= b[:, 1:] / sd ** 2
            return -val, -np.r_[gb.ravel(), ga, gg, gw]
        if z is None:
            z = np.zeros(nb + K + G + M); z[:nb].reshape(K, 8)[:, 0] = np.log(.5 * np.maximum(size, 1) / s.knots.max()); z[nb:nb + K] = .4; z[nb + K:nb + K + G] = 1. / G
        bounds = [(None, None)] * nb + [(0, .98)] * K + [(0, None)] * G + [(None, None)] * M
        r = minimize(f, z, jac=True, method='L-BFGS-B', bounds=bounds, options=dict(maxiter=20000, maxfun=30000, maxcor=40, ftol=tol, gtol=1e-6))
        s.z, s.val = r.x, -r.fun
        s.link = 100 * r.x[nb + K:nb + K + G]
        s.b = r.x[:nb].reshape(K, 8)
        s.back = (np.exp(np.einsum('kmp,kp->km', s.X, s.b) + C * r.x[nb + K + G:]) * s.area).sum(1)
        s.ownn = (r.x[nb:nb + K] * size).sum()
        return s


def pair(B, **k):
    f, b = Bay(*B, **k).fit(), Bay(*B, back=True, **k).fit()
    return f, b


if __name__ == '__main__':
    B = read(sys.argv[1]); t, m, D, end, knots, Z = B
    print('calls %d, minutes %.0f, pairs under 10 km %d, shortest %.2f km' % (len(t), end, ((D > 0) & (D < 10)).sum() // 2, D[D > 0].min()))
    print('by recorder', np.bincount(m)); day = ((t + 30) // 1440).astype(int); print('by day', np.bincount(day))
    f, b = pair(B)
    print('PLAN  linked %.1f, backwards %.1f, difference %.1f | log likelihood with penalties: forwards minus backwards %.1f' % (f.link.sum(), b.link.sum(), f.link.sum() - b.link.sum(), f.val - b.val))
    rng = np.random.default_rng(4)
    for i in range(4):
        u, w = Bay(*B).fit(f.z * rng.uniform(.3, 1.7, len(f.z))), Bay(*B, back=True).fit(b.z * rng.uniform(.3, 1.7, len(b.z)))
        print('   other start: %.1f %.1f | log likelihood against the first start %.2f %.2f (below zero = a worse, false stop)' % (u.link.sum(), w.link.sum(), u.val - f.val, w.val - b.val))
    print('background of recorder 6 (level, largest slope, expected calls): forwards %.1f, %.1f, %.0f | backwards %.1f, %.1f, %.0f' % (f.b[5, 0], abs(f.b[5, 1:]).max(), f.back[5], b.b[5, 0], abs(b.b[5, 1:]).max(), b.back[5]))
    for sd in (3, 2, 1, .5):
        u, w = Bay(*B).fit(sd=sd), Bay(*B, back=True).fit(sd=sd)
        print('   background slopes held to a spread of %.1f: linked %.1f, backwards %.1f, difference %.1f' % (sd, u.link.sum(), w.link.sum(), u.link.sum() - w.link.sum()))
    near5 = sum(((m != m[i]) & (D[m[i]][m] < NEAR) & (t < t[i]) & (t > t[i] - 5)).any() for i in range(len(t)))
    print('calls with a neighbour in the 5 minutes before: %d' % near5)
    for e in (.075, .11, .25):
        f1, b1 = pair(B, decay=e)
        print('decay %.3f: linked %.1f, backwards %.1f, difference %.1f' % (e, f1.link.sum(), b1.link.sum(), f1.link.sum() - b1.link.sum()))
    for name, g in (('day', day), ('recorder', m)):
        f, b = pair(B, group=g)
        d = f.link - b.link
        print('own strength for each %s: linked %.0f, backwards %.0f, difference %.0f; forwards ahead in %d of %d' % (name, f.link.sum(), b.link.sum(), d.sum(), (d > 0).sum(), len(d)))
        for q in range(len(d)):
            print('   %s %d: forwards %5.1f backwards %5.1f difference %5.1f' % (name, q + 1, f.link[q], b.link[q], d[q]))
        n = len(d)
        print('   sum %.0f, standard error from the spread between %ss %.0f' % (d.sum(), name, d.std(ddof=1) * np.sqrt(n)))
