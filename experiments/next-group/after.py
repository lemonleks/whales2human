"""Checks chosen AFTER the score. usage: after.py FOLDER_WITH_NPZ"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from near import *
import near
f = lambda c: '%.2f (%.2f-%.2f)' % tuple(c)

def pairs(sea, S, lag=0, keep=None, weight=None, r=None, gap=None):
    """Y and E per survey and ring, later meetings of the same day (lag 0) or the next day (lag 1)"""
    d = sea.d; nc = len(sea.crus); ci = np.searchsorted(sea.crus, S['cru']); Y = np.zeros((nc, NR + 1)); E = np.zeros((nc, NR + 1)); r = sea.rate(S, d['sea']) if r is None else r
    key = S['cru'].astype(np.int64) * 100000 + S['day'].astype(np.int64)
    for i in np.arange(len(key)) if keep is None else np.flatnonzero(keep):
        w = 1 if weight is None else weight[i]; a, b = np.searchsorted(sea.skey, [key[i] + lag, key[i] + lag + 1]); q = sea.order[a:b]; j = np.flatnonzero(key == key[i] + lag)
        if not lag: q = q[d['T'][q] > S['T'][i]]; j = j[(S['T'][j] > S['T'][i]) | ((S['T'][j] == S['T'][i]) & (j > i))]
        if gap: q = q[d['T'][q] > S['T'][i] + gap * 3600]; j = j[S['T'][j] > S['T'][i] + gap * 3600]
        np.add.at(E[ci[i]], ring(chord(S['X'][i], d['Q'][q])), w * r[q]); np.add.at(Y[ci[i]], ring(chord(S['X'][i], S['X'][j])), w)
    return Y, E
def ratio(Y, E, a, b, seed=3, B=2000):
    n = len(Y); D = np.c_[np.ones(n), np.random.default_rng(seed).multinomial(n, np.ones(n) / n, B).T].T; y, e = D @ Y, D @ E
    with np.errstate(all='ignore'): v = (y[:, a].sum(1) / e[:, a].sum(1)) / ((y[:, b].sum(1) / e[:, b].sum(1)) if b else 1)
    return v[0], *np.nanpercentile(np.where(np.isfinite(v[1:]), v[1:], 1e9), [2.5, 97.5])
def show(t, Y, E): print('  %-58s' % t, ' | '.join('%s %s' % (n, f(ratio(Y, E, a, [5]))) for n, a in (('5-20', [1, 2]), ('10-20', [2]), ('20-50', [3]), ('50-100', [4]))), '| pairs', [int(round(x)) for x in Y.sum(0)[:6]], flush=True)
def subset(S, m): return {k: v[m] for k, v in S.items()}
def thin(S, km):
    """keep a meeting only if it lies km or more from every kept earlier meeting of the day"""
    ok = np.ones(len(S['T']), bool); o = np.lexsort((S['T'], S['day'], S['cru']))
    for n, i in enumerate(o):
        for j in o[max(0, n - 60):n]:
            if ok[j] and S['cru'][j] == S['cru'][i] and S['day'][j] == S['day'][i] and chord(S['X'][i], S['X'][j]) < km: ok[i] = False; break
    return subset(S, ok)

if __name__ == '__main__':
  for name in ('pacific', 'atlantic'):
      d = dict(np.load(os.path.join(sys.argv[1], name + '.npz'))); sea = Sea(d); S = attach(sea, pick(d, 1)); print('=====', name.upper(), '(rate over that at 100-200 km)')
      Y, E = pairs(sea, S); show('as planned', Y, E)
      key = S['cru'].astype(np.int64) * 100000 + S['day'].astype(np.int64); u, inv, n = np.unique(key, return_inverse=True, return_counts=True)
      first = np.zeros(len(key), bool); [first.__setitem__(np.flatnonzero(inv == q)[S['T'][inv == q].argmin()], True) for q in range(len(u))]
      show('only the first meeting of each day as the start', *pairs(sea, S, keep=first)); show('every day counts once (meetings share its weight)', *pairs(sea, S, weight=1 / n[inv]))
      show('days with more than 5 meetings left out', *pairs(sea, S, keep=n[inv] <= 5))
      for k in (5, 10): T = thin(S, k); show('one meeting per %d km kept (%d left)' % (k, len(T['T'])), *pairs(sea, T))
      show('only track and meetings 2 h or more later', *pairs(sea, S, gap=2))
      if name == 'atlantic':
          c = [k for k in np.unique(S['cru'])]; surveys = sorted(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'atlantic-surveys.txt')).read().splitlines()[1:]); bad = next(i for i, l in enumerate(surveys) if 'Summer 2021' in l and 'Northeast' in l)
          show('without the survey on universal time (AMAPPS NE 2021)', *pairs(sea, S, keep=S['cru'] != bad))
          ne = np.array([any(w in surveys[int(q)] for w in ('NEFSC', 'Northeast')) for q in sea.crus]); show('Northeast surveys (%d)' % ne.sum(), Y[ne], E[ne]); show('Southeast and Gulf surveys (%d)' % (~ne).sum(), Y[~ne], E[~ne])
      else:
          yr = np.array([int(q) % 10000 for q in sea.crus]); show('surveys up to 1993', Y[yr <= 1993], E[yr <= 1993]); show('surveys from 1995', Y[yr > 1993], E[yr > 1993])
          import copy; d2 = dict(d); d2['Q'] = d['P']; s2 = copy.copy(sea); s2.d = d2; S2 = dict(S); S2['X'] = S['P']; show("read like the Atlantic: ship's place, no sea state", *pairs(s2, S2, r=sea.rate(dict(S, sea=0 * S['sea']), 0 * d['sea'])))
          calm = S['sea'] <= 1; m = d['sea'] <= 1; r = sea.rate(S, d['sea']) * m; show('only calm sea, Beaufort 0 to 3, on both sides', *pairs(sea, subset(S, calm), r=r))
      L = [ratio(np.delete(Y, q, 0), np.delete(E, q, 0), [1, 2], [5], B=1)[0] for q in range(len(Y))]; L2 = [ratio(np.delete(Y, q, 0), np.delete(E, q, 0), [3], [5], B=1)[0] for q in range(len(Y))]
      print('  any one survey left out: 5-20 km %.2f to %.2f, 20-50 km %.2f to %.2f' % (min(L), max(L), min(L2), max(L2)))
      Y1, E1 = pairs(sea, S, lag=1); print('  NEXT DAY, 0-50 km over 50-200 km: %s | pairs %d and %d' % (f(ratio(Y1, E1, [0, 1, 2, 3], [4, 5])), Y1.sum(0)[:4].sum(), Y1.sum(0)[4:6].sum()))
      print('  SAME DAY, 0-50 km over 50-200 km: %s' % f(ratio(Y, E, [0, 1, 2, 3], [4, 5])))
      print('  rate over other years, same day, by ring:', ' | '.join('%s %s' % (n, f(ratio(Y, E, [q], None))) for q, n in enumerate(('0-5', '5-10', '10-20', '20-50', '50-100', '100-200'))))
