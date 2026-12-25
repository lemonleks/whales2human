"""Asked for in review, after the score: every check on the real calls once more, with the background slopes held in bounds (spread 2).
Why: without bounds the background of recorder 6 can switch itself off (slopes of hundreds), and then the fit has no single best point. The
reviewer's program (review_check.py) is used, with nine starting values a row. If all agree, the row prints one number and "9 of 9".
python3 -I held.py ccb.RData"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from review_check import Bay, read


def row(name, B, **k):
    out = []
    for back in (False, True):
        rng = np.random.default_rng(1); q = Bay(*B, back=back, **k).fit(sd=2); z = q.z; R = [(q.val, q.link.sum())]
        for _ in range(8):
            u = Bay(*B, back=back, **k).fit(z * rng.uniform(.3, 1.7, len(z)), sd=2); R.append((u.val, u.link.sum()))
        top = max(R); out.append((top[1], sum(v > top[0] - .05 for v, _ in R), top[0]))
    (x, n, a), (y, l, b) = out
    print('%-34s linked %5.1f  backwards %5.1f  difference %5.1f | the same from %d and %d of 9 starts | log likelihood with penalties %.1f and %.1f' % (name, x, y, x - y, n, l, a, b), flush=True)
    return x, x - y


def without(B, k):
    t, m, D, end, knots, Z = B; i = np.arange(len(D)) != k; q = m != k
    return t[q], m[q] - (m[q] > k), D[np.ix_(i, i)], end, knots, Z[i]


if __name__ == '__main__':
    B = read(sys.argv[1]); row('as planned', B)
    for d in (8., 12., 30.): row('links up to %.0f km' % d, B, near=d)
    for d in (.4, .8, 1.2): row('shared curve %.1f' % d, B, curve=d)
    for e in (.05, .075, .11, .25, .5, 1.): row('decay %.3f for bouts and links' % e, B, decay=e)
    R = np.array([row('without recorder %d' % (k + 1), without(B, k)) for k in range(10)])
    print('one recorder left out: linked %.0f to %.0f; difference under 55 without recorder %s' % (R[:, 0].min(), R[:, 0].max(), ', '.join('%d (%.0f)' % (k + 1, R[k, 1]) for k in range(10) if R[k, 1] < 55)))
