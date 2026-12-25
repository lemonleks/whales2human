"""Gate: rebuild published numbers of Kang et al. (arXiv 2404.12583v1, Table 3) inside the authors' own limits (eta >= 0.15).

python3 -I rebuild.py ccb.RData fits.npz
"""
import os, sys
import numpy as np
from scipy.optimize import minimize_scalar
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import Calls, fit

c = Calls(sys.argv[1])
args = (c.t, c.m, c.D, c.X, c.knots, c.T)
print('calls', len(c.t), ' recorders', c.K, ' minutes', c.T)
one = fit(*args)
print('model i   -2logL %.0f   published: mean 24483, at the mean of the parameters %d' % (one['dev'], 2 * 24483 - 24558))
r = minimize_scalar(lambda q: fit(*args, eta=np.exp(q))['dev'], bounds=(np.log(.15), np.log(3)), method='bounded', options=dict(xatol=.005))
three = fit(*args, eta=float(np.exp(r.x)))
print('model iii -2logL %.0f   eta %.3f   phi %.3f   published: mean 22130, at the mean of the parameters %d' % (three['dev'], three['eta'], three['phi'], 2 * 22130 - 22196))
best = None
for delta in (.4, .6, .8, 1.0, 1.3, 1.6):
    s = one['z'] if best is None else best['z']
    q = fit(*args, eta=.151, delta=delta, start=None if best is None else s)
    print('model iv, one delta %.1f, eta .151: marginal logL %.1f   -2logL %.0f   phi %.3f' % (delta, q['marg'], q['dev'], q['phi']), flush=True)
    if best is None or q['marg'] > best['marg']:
        best = q
print('model iv, best: delta %.1f  -2logL %.0f  published at the mean of the parameters %d   phi %.3f, published .32 (.29 to .35)' % (best['delta'], best['dev'], 2 * 21712 - 21908, best['phi']))
E = np.exp(-best['phi'] * c.D)
off = best['a'][:, None] * E / best['eta'] * np.bincount(c.m, minlength=c.K)[:, None]
print('expected calls: background %.0f, own recorder %.0f, other recorders %.0f' % (np.trapezoid(best['mu'], dx=c.T / (len(c.knots) - 1), axis=1).sum(), np.trace(off), off.sum() - np.trace(off)))
print('a per recorder', np.round(best['a'], 3))
np.savez(sys.argv[2], mu=best['mu'], a=best['a'], phi=best['phi'], eta=best['eta'], delta=best['delta'], b=best['b'], w=best['w'])
