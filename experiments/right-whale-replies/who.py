"""Another whale, or the same whale missed by its nearest recorder?

If a whale's nearest recorder misses a call in the noise, the call is booked at the next recorder and looks like an answer there.
Then such "answers" become MORE frequent when the first recorder gets noisier. Real answers do not.
"""
import os, sys
import numpy as np
from scipy.optimize import minimize
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import pulls
from rdata import load


def noise(path, c):
    """Noise of every recorder in every minute, in the units used by the model (mean 0, sd 1 at the knots)."""
    d = load(path)['noise']
    nt = np.array(d['ts'], float)
    z = np.array([np.array(d['maru_%d' % k], float) for k in range(c.K)])
    at = z[:, np.searchsorted(nt, c.knots)]
    z = (z - at.mean(1, keepdims=True)) / at.std(1, ddof=1, keepdims=True)
    return z[:, nt >= 0][:, :int(c.T)]                  # column j = minute j


def who(t, m, c, q, Z):
    """Slope of the "answers" on the noise at the recorder of the FIRST call, per sd, with its error.
    Kept fixed: the published fit q. Fitted: size and noise slope of own bouts, size of answers, their slope on the noise at the first
    recorder (wanted) and at their own recorder."""
    K = c.K
    j = np.minimum(t.astype(int), Z.shape[1] - 1)
    G, _ = pulls(t, m, c.D, q['eta'], c.T)
    E = ((c.D > 0) & (c.D < 10)).astype(float)          # neighbours, as in linked()
    gx = max(q['g'], 1e-4)
    own = G[np.arange(len(t)), m] * q['a'][m]
    X = G * gx * E[m]
    zs, zo = Z[:, j].T, Z[m, j]
    # pull of each recorder in the middle of every minute
    grid = np.arange(Z.shape[1]) + .5
    P0 = np.zeros_like(Z)
    for l in range(K):
        x = np.sort(t[m == l]); run = np.zeros(len(x))
        if not len(x):
            continue
        for i in range(len(x)):
            run[i] = 1 + (run[i - 1] * np.exp(-q['eta'] * (x[i] - x[i - 1])) if i else 0)
        i = np.searchsorted(x, grid) - 1
        P0[l] = np.where(i >= 0, run[i] * np.exp(-q['eta'] * np.maximum(grid - x[i], 0)), 0)
    P, PO = P0 * gx, P0 * q['a'][:, None]
    mu = q['lam'] - q['parts'].sum(1) - q['g'] * q['Xn']

    def nll(v):
        h, om, g, ga, ka = v
        oe, ge, ke = np.exp(h + om * zo), np.exp(ga * zs), np.exp(g + ka * zo)
        lam = mu + own * oe + (X * ge).sum(1) * ke
        A, B = P * np.exp(ga * Z), np.exp(g + ka * Z)
        AE = E.T @ A
        so = PO * np.exp(h + om * Z)
        val = np.log(lam).sum() - so.sum() - (AE * B).sum()
        cr = (X * ge).sum(1) * ke
        gr = np.array([(own * oe / lam).sum() - so.sum(), (own * oe * zo / lam).sum() - (so * Z).sum(),
                       (cr / lam).sum() - (AE * B).sum(), ((X * ge * zs).sum(1) * ke / lam).sum() - ((E.T @ (A * Z)) * B).sum(),
                       (cr * zo / lam).sum() - (AE * B * Z).sum()])
        pen = .5 * (v ** 2).sum() / 9
        return -val + pen, -gr + v / 9
    r = minimize(nll, np.zeros(5), jac=True, method='BFGS')
    H = np.zeros((5, 5))
    for k in range(5):
        e = np.zeros(5); e[k] = 1e-4
        H[k] = (nll(r.x + e)[1] - nll(r.x - e)[1]) / 2e-4
    return r.x[3], np.sqrt(np.linalg.inv((H + H.T) / 2)[3, 3]), r.x


def miss(t, m, c, Z, rng, z50=1.0, soft=0.5, hold=30.0, flat=None):
    """Every call is lost at its nearest recorder with a chance that rises with the noise there, and is then booked at the next one, if that
    hears it. The next one is a neighbour within 10 km and stays the same within spells of `hold` minutes (the whale stays in its place). flat: the same chance at any noise."""
    j = np.minimum(t.astype(int), Z.shape[1] - 1)
    lost = rng.random(len(t)) < (flat if flat else 1 / (1 + np.exp(-(Z[m, j] - z50) / soft)))
    near = [np.flatnonzero((c.D[k] < 10) & (np.arange(c.K) != k)) for k in range(c.K)]
    S = int(c.T // hold) + 1
    nxt = np.array([rng.choice(near[k], S) for k in range(c.K)])
    n = nxt[m, (t // hold).astype(int)]
    lost2 = rng.random(len(t)) < (flat if flat else 1 / (1 + np.exp(-(Z[n, j] - z50) / soft)))
    keep = ~(lost & lost2)
    mm = np.where(lost, n, m)
    return t[keep], mm[keep], lost.mean()
