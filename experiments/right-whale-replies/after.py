"""Checks chosen AFTER the score. python3 -I after.py real|bays|semi ccb.RData [N]"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import replies
from replies import *
from best import two_best


def real(name, t, m, c, n=40):
    """A row on the real calls: many starting values, a tight stop, the best kept (best.py). The first version had one start and a loose
    stop, and some of its rows had stopped at a worse solution: see after_one_start.txt."""
    r = two_best(t, m, c, n)
    print('%s: linked %.0f, backwards %.0f, difference %.0f, gain of the true direction %.1f | log likelihood with penalties %.1f and %.1f, reached from %d and %d of %d starts' % ((name,) + r), flush=True)
    return r


def two(t, m, c):
    x, q = linked(t, m, c)
    y, qb = mirror(t, m, c)
    return x, y, x - y, q['marg'] - qb['marg']


def dead(t, m, c, gap):
    """The release seems to hold no two calls closer than this at any two recorders: keep the first."""
    keep, last = np.zeros(len(t), bool), -9.
    for i in range(len(t)):
        if t[i] - last >= gap:
            keep[i], last = True, t[i]
    return t[keep], m[keep]


def blind(t, m, c, rng):
    """As in the release: a call soon after another, at ANY recorder, is lost. Chances of being kept from gaps.py at the farthest pairs."""
    keep, last = np.zeros(len(t), bool), -9.
    for i in range(len(t)):
        g = (t[i] - last) * 60
        if rng.random() < np.interp(g, [7.5, 12.5, 17.5, 22.5, 27.5], [0, .18, .32, .81, 1]):
            keep[i], last = True, t[i]
    return t[keep], m[keep]


def show(name, R):
    R = np.array(R)
    s = (R[:, 0] >= 100) & (R[:, 2] >= 55)
    print('%-66s linked %4.0f (%4.0f to %4.0f)  difference %4.0f (%4.0f to %4.0f)  "stands" %3.0f%%  difference >= 86 in %3.0f%%' % (
        name, R[:, 0].mean(), *np.percentile(R[:, 0], [5, 95]), R[:, 2].mean(), *np.percentile(R[:, 2], [5, 95]), 100 * s.mean(), 100 * ((R[:, 0] >= 100) & (R[:, 2] >= 86)).mean()), flush=True)


if __name__ == '__main__':
    c, Z = Calls(sys.argv[2]), noise(sys.argv[2], Calls(sys.argv[2]))
    t, m = c.t, c.m
    if sys.argv[1] == 'real':
        g = np.diff(t) * 60
        print('shortest gaps between any two calls in a row, seconds:', np.round(np.sort(g)[:6], 2), '| at the same recorder', np.round(np.sort(g[m[1:] == m[:-1]])[:4], 2), '| at others', np.round(np.sort(g[m[1:] != m[:-1]])[:4], 2))
        print('gaps, seconds: ', ' '.join('%s: %d' % (a, ((g >= lo) & (g < hi)).sum()) for a, lo, hi in (('0-5', 0, 5), ('5-10', 5, 10), ('10-20', 10, 20), ('20-30', 20, 30), ('30-60', 30, 60), ('60-120', 60, 120))))
        for near in (8.0, 10.0, 12.0, 30.0):
            replies.NEAR = near
            real('links up to %2.0f km' % near, t, m, c)
        replies.NEAR = 10.0
        far = Calls(sys.argv[2])
        far.D = np.where((c.D > 13), 9.0, np.where(c.D > 0, 50.0, 0))
        real('only recorders more than 13 km apart linked', t, m, far)
        for d in (.4, .8, 1.2):
            replies.DELTA = d
            real('shared curve %.1f' % d, t, m, c)
        replies.DELTA = .6
        for e in (.05, .075, .11, .25, .5, 1.):
            replies.ETA = e
            real('decay %.3f for bouts and links' % e, t, m, c)
        replies.ETA = .151
        rng = np.random.default_rng(5)
        R = []
        for _ in range(60):                      # every recorder moved by its own whole number of days
            s = rng.permutation(np.r_[np.arange(9), rng.integers(9)])[:c.K] * 1440.
            tt = (t + s[m]) % c.T
            o = np.argsort(tt)
            R.append(two_best(tt[o], m[o], c, 6)[:4])
        show('real calls, each recorder moved by whole days (7 starts)', R)
    if sys.argv[1] == 'bays':
        N = int(sys.argv[3])
        x, q = answers(t, m, c)
        n = np.bincount(m, minlength=c.K).astype(float)
        a, b = q['a'], q['b']
        B = lambda **k: dict(dict(b=b, a=a, eta=ETA, want=n, s2=1., tau=60, reach=8.), **k)
        apart = 1e-3                               # activity of every recorder on its own
        W = {
            'answers as published, blind for 6 s after each call': (B(phi=q['phi'], s2=.6), None, .1),
            'nobody answers, blind for 6 s': (B(), None, .1),
            'nobody answers, own bouts decay .05': (B(a=a * .05 / ETA, eta=.05), None, 0),
            'nobody answers, own bouts decay .5': (B(a=a * .5 / ETA, eta=.5), None, 0),
            'nobody answers, sudden shared bursts 15 min': (B(s2=1.5, tau=15, bursts=True), None, 0),
            'nobody answers, sudden shared bursts 30 min, strong': (B(s2=2.5, tau=30, bursts=True), None, 0),
            'nobody answers, sudden bursts shared by all neighbours, 15 min, strong': (B(s2=2.5, tau=15, reach=16., bursts=True), None, 0),
            'one whale, 20% missed, own bouts decay .05': (B(a=a * .05 / ETA, eta=.05), dict(flat=.2), 0),
            'one whale, 20% missed, own bouts decay .5': (B(a=a * .5 / ETA, eta=.5), dict(flat=.2), 0),
            'one whale, 20% missed, sudden bursts 15 min': (B(s2=1.5, tau=15, reach=apart, bursts=True), dict(flat=.2), 0),
            'one whale, 40% missed, sudden bursts 15 min': (B(s2=1.5, tau=15, reach=apart, bursts=True), dict(flat=.4), 0),
            'one whale, 40% missed, sudden bursts 30 min, strong': (B(s2=2.5, tau=30, reach=apart, bursts=True), dict(flat=.4), 0),
            'one whale, 40% missed, next recorder new every 3 h': (B(), dict(flat=.4, hold=180.), 0),
            'one whale, 40% missed, stronger own bouts': (B(a=np.minimum(a * 1.5, .8 * ETA)), dict(flat=.4, hold=180.), 0),
        }
        for name, (w, ms, gap) in W.items():
            rng = np.random.default_rng(31)
            R = []
            for _ in range(N):
                tt, mm = make(rng, c, Z, dict(w, **({'miss': ms} if ms else {})))
                if gap:
                    tt, mm = dead(tt, mm, c, gap)
                R.append(two(tt, mm, c))
            show(name, R)
    if sys.argv[1] == 'semi':
        N = int(sys.argv[3])
        x, q = answers(t, m, c)
        n = np.bincount(m, minlength=c.K).astype(float)
        A = dict(b=q['b'], a=q['a'], eta=ETA, want=n * 1.12, tau=60, reach=8.)

        def moved(rng):                            # the real calls, every recorder on another day: real bouts, no links
            s = rng.permutation(9)
            s = np.r_[s, s[rng.integers(8)]] * 1440.
            tt = (t + s[m]) % c.T
            o = np.argsort(tt)
            return tt[o], m[o]

        def lost(p, hold):
            return lambda rng: miss(*moved(rng), c, Z, rng, flat=p, hold=hold)[:2]
        W = {
            'made-up: answers as published, blind as the release': lambda r: bay(r, c, **dict(A, phi=q['phi'], s2=.6)),
            'made-up: nobody answers, blind as the release': lambda r: bay(r, c, **dict(A, s2=1.)),
            'made-up: one whale, 20% missed, blind as the release': lambda r: miss(*bay(r, c, **dict(A, s2=1.)), c, Z, r, flat=.2)[:2],
            'made-up: one whale, 40% missed, blind as the release': lambda r: miss(*bay(r, c, **dict(A, s2=1.)), c, Z, r, flat=.4)[:2],
            'real bouts on other days, blind as the release': moved,
            'real bouts on other days, one whale, 20% missed': lost(.2, 30.),
            'real bouts on other days, one whale, 40% missed': lost(.4, 30.),
            'real bouts on other days, one whale, 40% missed, neighbour kept 3 h': lost(.4, 180.),
            'real bouts on other days, one whale, 50% missed, neighbour kept 12 h': lost(.5, 720.),
        }
        for name, f in W.items():
            rng = np.random.default_rng(77)
            show(name, [two(*blind(*f(rng), c, rng), c) for _ in range(N)])
