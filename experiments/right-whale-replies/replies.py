"""How many "answers" does the published method find in bays where nobody answers, but neighbours are busy in the same hours?

python3 -I replies.py trials ccb.RData N SEED [world]   made-up bays only
python3 -I replies.py score  ccb.RData                  the real calls, once
"""
import os, sys
import numpy as np
from scipy.signal import lfilter
from scipy.stats import t as student
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Calls, fit, C
from who import noise, who, miss

ETA, DELTA, NULLS, NEAR = 0.151, 0.6, 40, 10.0
FREE = (.02, .04, .075, .11, .151, .25, .5)
BIN, LAGS = 20.0, (2, 3, 4)
S2 = np.r_[0, np.geomspace(.05, 4, 24)]
TAU = np.array([15, 20, 30, 45, 60, 90, 120, 180, 300, 600.])
REACH = np.array([2, 3, 4, 6, 8, 12, 16, 24, 40, 80, 1e6])


def answers(t, m, c, start=None):
    """The published model inside the published limits, one delta: expected number of calls excited by calls at OTHER recorders."""
    q = fit(t, m, c.D, c.X, c.knots, c.T, eta=ETA, delta=DELTA, start=start)
    n = np.bincount(m, minlength=c.K)
    off = (q['a'] / ETA * n)[:, None] * np.exp(-q['phi'] * c.D)
    return off.sum() - np.trace(off), q


def linked(t, m, c, start=None):
    """OUR variant: neighbours closer than 10 km pull with a strength that may be zero. Expected number of calls linked to them."""
    q = fit(t, m, c.D, c.X, c.knots, c.T, eta=ETA, delta=DELTA, start=start, link=NEAR)
    return q['linked'], q


def tide(t, m, c):
    """Strength, memory and reach of the activity that recorders share, only from calls at least 20 minutes apart."""
    base = fit(t, m, c.D, c.X, c.knots, c.T)
    M = int(c.T // BIN)
    mid = np.array([np.interp((np.arange(M) + .5) * BIN, c.knots, base['mu'][k]) * BIN for k in range(c.K)])
    n = np.array([np.histogram(t[m == k], np.arange(M + 1) * BIN)[0] for k in range(c.K)])
    r = n - mid
    k, l = np.nonzero(~np.eye(c.K, dtype=bool))
    num = np.array([(r[k, :-h] * r[l, h:]).sum(1) for h in LAGS])
    den = np.array([(mid[k, :-h] * mid[l, h:]).sum(1) for h in LAGS])
    best = (np.inf,)
    h = np.array(LAGS)[:, None] * BIN
    for tau in TAU:
        for reach in REACH:
            f = np.exp(-h / tau) * np.exp(-c.D[k, l] / reach)[None]
            e = ((num[None] - np.expm1(S2[:, None, None] * f[None]) * den[None]) ** 2 / den[None]).sum((1, 2))
            j = e.argmin()
            if e[j] < best[0]:
                best = (e[j], S2[j], tau, reach)
    return best[1:], base


def bay(rng, c, b, a, eta, phi=None, s2=0.0, tau=60.0, reach=1e6, want=None, split=0.0, bursts=False, step=2.0):
    """A made-up bay. Shared activity: log-normal, variance s2, memory tau (min), falling with distance as exp(-d/reach).
    phi None: calls pull only calls at their own recorder. want: expected calls per recorder (sets the background level)."""
    K = c.K
    g = np.arange(0, c.T + step, step)
    r = np.exp(-step / tau)
    L = np.linalg.cholesky(np.exp(-c.D / reach) + 1e-9 * np.eye(K))
    e = L @ rng.standard_normal((K, len(g)))
    e[:, 1:] *= np.sqrt(1 - r * r)
    u = np.sqrt(s2) * lfilter([1], [1, -r], e, axis=1)
    if bursts:  # sudden starts, one near each recorder every 3 hours on average, fading with memory tau; same variance s2
        jump = (rng.random((K, len(g))) < step / 180) * rng.exponential(1, (K, len(g)))
        u = lfilter([1], [1, -r], np.exp(-c.D / reach) @ jump, axis=1)
        u = np.sqrt(s2) * (u - u.mean()) / u.std()
        u -= np.log(np.exp(u).mean(1, keepdims=True)) - s2 / 2
    E = np.eye(K) if phi is None else np.exp(-phi * c.D)
    base = np.array([np.exp(np.interp(g, c.knots, c.X[k] @ b[k]) - s2 / 2) for k in range(K)])
    if want is not None:
        # want = back + (offspring matrix)' want
        back = want - (a / eta * want) @ E
        back = np.maximum(back, .05 * want)
        base *= (back / (np.exp(s2 / 2) * base.sum(1) * step))[:, None]
        base *= np.exp(s2 / 2)
    mu = base * np.exp(u - (s2 / 2 if want is not None else 0))
    t, m = [], []
    for k in range(K):
        cum = np.r_[0, np.cumsum(mu[k] * step)]
        x = np.sort(rng.uniform(0, cum[-1], rng.poisson(cum[-1])))
        t.append(np.interp(x, cum, np.r_[g, g[-1] + step])); m.append(np.full(len(x), k))
    t, m = np.concatenate(t), np.concatenate(m)
    at, am, pt, pm = [t], [m], t, m
    while len(pt):
        nt, nm = [], []
        for k in range(K):
            q = np.repeat(np.arange(len(pt)), rng.poisson(a[pm] / eta * E[pm, k]))
            nt.append(pt[q] + c.D[pm[q], k] / C + rng.exponential(1 / eta, len(q))); nm.append(np.full(len(q), k))
        pt, pm = np.concatenate(nt), np.concatenate(nm)
        at.append(pt); am.append(pm)
    t, m = np.concatenate(at), np.concatenate(am)
    if split:
        q = np.flatnonzero(rng.random(len(t)) < split)
        k = (c.D + 1e9 * np.eye(K))[m[q]].argmin(1)
        t = np.r_[t, t[q] + rng.random(len(q)) * c.D[m[q], k] / C]; m = np.r_[m, k]
    ok = (t > 0) & (t < c.T)
    t, m = t[ok], m[ok]
    o = np.argsort(t)
    return t[o], m[o]


def numbers(t, m, c, Z, free=False):
    """The planned numbers for one set of calls."""
    x, q = linked(t, m, c)
    y, qb = mirror(t, m, c)
    slope, se, _ = who(t, m, c, q, Z)
    pub, qp = answers(t, m, c)
    r = [len(t), x, y, x - y, slope, se, pub, qp['phi']]
    return r + (list(free_limit(t, m, c)[:2]) if free else [])


def matched(t, m, c, Z, rng, nulls=NULLS):
    """The same numbers in bays in which nobody answers, with this many calls per recorder, bouts and shared slow activity as strong,
    as lasting and as far-reaching as in these calls, measured between recorders only at 20 minutes apart and more."""
    x, q = linked(t, m, c)
    (s2, tau, reach), base = tide(t, m, c)
    n = np.bincount(m, minlength=c.K).astype(float)
    own = np.minimum(q['a'], .9 * ETA)
    N = [numbers(*bay(rng, c, base['b'], own, ETA, None, s2, tau, reach, want=n), c, Z) for _ in range(nulls)]
    return (s2, tau, reach), np.array(N)


def free_limit(t, m, c):
    """The published model without the lower limit on the decay: best decay, and 2 x gain in log likelihood (curve summed out) over .151."""
    L, z = {}, None
    for eta in FREE[::-1]:
        q = fit(t, m, c.D, c.X, c.knots, c.T, eta=eta, delta=DELTA, start=z)
        z = q['z'].copy()
        z[c.K * 8:c.K * 9] += 0
        L[eta] = q['marg']
    best = max(L, key=L.get)
    return best, 2 * (L[best] - L[ETA]), L


def mirror(t, m, c, start=None):
    """The same with time run backwards: calls linked to neighbours' calls that come LATER."""
    o = np.argsort(-t)
    return linked((c.T - t)[o], m[o], Mirror(c), start)


class Mirror:
    def __init__(s, c):
        s.K, s.D, s.T, s.knots = c.K, c.D, c.T, np.sort(c.T - c.knots)
        s.X = c.X[:, ::-1]


def worlds(c):
    """Rates from the published fit to the real bay. No real count between recorders enters."""
    x, q = answers(c.t, c.m, c)
    n = np.bincount(c.m, minlength=c.K).astype(float)
    b, a, phi = q['b'], q['a'], q['phi']
    A = dict(b=b, a=a, eta=ETA, want=n)
    quick = dict(b=b, a=a * .5 / ETA, eta=.5, want=n)
    L = dict(A, s2=1., tau=60, reach=8.)
    return {
        'answers as published, bay-wide tide': dict(A, phi=phi, s2=.36, tau=60),
        'answers as published, local tide 60 min 8 km': dict(A, phi=phi, s2=.6, tau=60, reach=8.),
        'quick answers (mean 2 min), local tide 60 min 8 km': dict(quick, phi=phi, s2=.6, tau=60, reach=8.),
        'nobody answers, bay-wide tide 60 min': dict(A, s2=.36, tau=60),
        'nobody answers, local tide 60 min 8 km': dict(A, s2=1., tau=60, reach=8.),
        'nobody answers, local tide 120 min 8 km': dict(A, s2=1., tau=120, reach=8.),
        'nobody answers, local tide 30 min 8 km': dict(A, s2=1., tau=30, reach=8.),
        'nobody answers, local tide 15 min 8 km': dict(A, s2=1., tau=15, reach=8.),
        'nobody answers, local tide 5 min 8 km': dict(A, s2=1., tau=5, reach=8.),
        'nobody answers, strong local tide 45 min 6 km': dict(A, s2=2., tau=45, reach=6.),
        'nobody answers, sudden shared bursts 60 min 8 km': dict(A, s2=1., tau=60, reach=8., bursts=True),
        'nobody answers, 5% of calls split on two recorders': dict(L, split=.05),
        'one whale, 10% of calls missed at random': dict(L, miss=dict(flat=.1)),
        'one whale, 20% of calls missed at random': dict(L, miss=dict(flat=.2)),
        'one whale, 40% of calls missed at random': dict(L, miss=dict(flat=.4)),
        'one whale, misses follow the noise closely': dict(L, miss=dict(z50=1., soft=.5)),
        'one whale, misses follow the noise loosely': dict(L, miss=dict(z50=1.5, soft=2.)),
        'answers as published, and misses follow the noise': dict(A, phi=phi, s2=.6, tau=60, reach=8., miss=dict(z50=1., soft=.5)),
    }


def make(rng, c, Z, w):
    w = dict(w)
    ms = w.pop('miss', None)
    t, m = bay(rng, c, **w)
    return miss(t, m, c, Z, rng, **ms)[:2] if ms else (t, m)


if __name__ == '__main__':
    c, Z = Calls(sys.argv[2]), noise(sys.argv[2], Calls(sys.argv[2]))
    if sys.argv[1] == 'trials':
        N, seed = int(sys.argv[3]), int(sys.argv[4])
        r = lambda v, d=0: '%5.*f (%.*f to %.*f)' % (d, v.mean(), d, np.percentile(v, 5), d, np.percentile(v, 95))
        keep = {}
        for name, w in worlds(c).items():
            if len(sys.argv) > 5 and sys.argv[5] not in name:
                continue
            rng = np.random.default_rng(seed)
            R = np.array([numbers(*make(rng, c, Z, w), c, Z) for _ in range(N)])
            F = np.array([free_limit(*make(rng, c, Z, w), c)[:2] for _ in range(min(N, 25))])
            keep[name] = R
            low = (F[:, 1] >= 3.84) & (F[:, 0] < .15)
            print('%-52s calls %4.0f | linked %s | backwards %4.0f, difference %s | noise slope %s | published count %s phi %.2f | decay %.3f, below .15 in %3.0f%%' % (
                name, R[:, 0].mean(), r(R[:, 1]), R[:, 2].mean(), r(R[:, 3]), r(R[:, 4], 2), r(R[:, 6]), R[:, 7].mean(), np.median(F[:, 0]), 100 * low.mean()), flush=True)
        if len(sys.argv) > 6:
            np.savez(sys.argv[6], **{k.replace('/', ' '): v for k, v in keep.items()})

    if sys.argv[1] == 'score':
        rng = np.random.default_rng(2657)
        t, m = c.t, c.m
        r = numbers(t, m, c, Z)
        print('calls %d | published count %.0f, phi %.3f' % (r[0], r[6], r[7]))
        print('1 linked %.0f' % r[1])
        print('2 backwards %.0f, difference %.0f' % (r[2], r[3]))
        print('3 noise slope %.2f, error %.2f, 95%% range %.2f to %.2f' % (r[4], r[5], r[4] - 1.96 * r[5], r[4] + 1.96 * r[5]))
        eta, gain, L = free_limit(t, m, c)
        print('4 decay without the lower limit %.3f (median answer time %.1f min), 2 x gain over .151: %.1f |' % (eta, np.log(2) / eta, gain), ' '.join('%s: %.1f' % (k, v - L[ETA]) for k, v in L.items()))
        td, N = matched(t, m, c, Z, rng, 100)
        print('matched bays without answers: shared activity variance %.2f, memory %.0f min, reach %.0f km' % td)
        for k, name in ((1, 'linked'), (3, 'difference'), (6, 'published count'), (0, 'calls')):
            print('   %-16s %7.2f (%.2f to %.2f)   real %.2f, reached in %d of %d' % (name, N[:, k].mean(), *np.percentile(N[:, k], [5, 95]), r[k], (N[:, k] >= r[k]).sum(), len(N)))
        # where the linked calls are: chance of each call to be linked, summed
        x, q = linked(t, m, c)
        y, qb = mirror(t, m, c)
        f = q['g'] * q['Xn'] / q['lam']
        b = np.zeros(len(t)); b[np.argsort(-t)] = qb['g'] * qb['Xn'] / qb['lam']
        day = ((t + 30) // 1440).astype(int)
        for name, g in (('day', day), ('recorder', m)):
            for k in np.unique(g):
                s = g == k
                print('   %s %d: calls %4d  linked forwards %5.1f  backwards %5.1f' % (name, k + 1, s.sum(), f[s].sum(), b[s].sum()))
        d = np.array([(f - b)[day == k].sum() for k in np.unique(day)])
        print('difference by day: mean %.1f, 95%% range of the sum %.0f to %.0f' % (d.mean(), *(d.sum() + np.array([-1, 1]) * student.ppf(.975, len(d) - 1) * d.std(ddof=1) * np.sqrt(len(d)))))
        near = [(k, l) for k in range(c.K) for l in range(k) if c.D[k, l] < NEAR]
        cut = lambda t, m: sum((np.abs(t[m == k][:, None] - t[m == l][None]) <= c.D[k, l] / C).sum() for k, l in near)
        (s2, tau, reach), base = tide(t, m, c)
        n = np.bincount(m, minlength=c.K).astype(float)
        e = [cut(*bay(rng, c, base['b'], np.minimum(q['a'], .9 * ETA), ETA, None, s2, tau, reach, want=n)) for _ in range(100)]
        print('pairs at neighbours closer than the travel time of sound (cannot be answers): %d, in matched bays %.1f (%.0f to %.0f)' % (cut(t, m), np.mean(e), *np.percentile(e, [5, 95])))
        gap = np.diff(t); near5 = np.array([((m != m[i]) & (c.D[m[i]] [m] < NEAR) & (t < t[i]) & (t > t[i] - 5)).any() for i in range(len(t))])
        print('calls with a call at a neighbour in the 5 minutes before: %d of %d' % (near5.sum(), len(t)))
