"""Reviewer's check of 'an answer to 10 of 100 heard calls is excluded'. The planted answers of places.py are copies of placed calls, so every
planted answer is caught by 4 or more recorders. A real answer first has to be caught. How many are?
  python3 -I check_review_heard.py IN WORK RUNS        IN and WORK as in plan.md; uses places.py for the made-up seasons only"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import places as p
IN, WORK, RUNS = sys.argv[1], sys.argv[2], int(sys.argv[3]); YEARS = ['2008', '2011', '2013']; rng = np.random.default_rng(31); DUE = {'2008': 100.6, '2011': 39.2, '2013': 61.4}
steps = np.array([0, 2, 4, 6, 8, 12, 16, 20, 25, 30, 40, 99.]); share = {}
for y in YEARS:
    R = p.recorders(IN, y); c, a = np.load(f'{WORK}/calls_{y}.npy'), np.load(f'{WORK}/arrivals_{y}.npy'); good = (c[:, 3] >= 5) & (c[:, 5] < 6); K = len(R)
    hit = np.zeros((len(c), K), bool); s = a[:, 2] >= 0; hit[a[s, 2].astype(int), a[s, 1].astype(int)] = True
    d = np.hypot(c[:, 1:2] - R[:, 0], c[:, 2:3] - R[:, 1]); b = np.digitize(d, steps) - 1; g, h, e = b[good], hit[good], d[good]
    others = h.sum(1)[:, None] - h                                           # a recorder is judged only by calls that 5 others placed
    q = others >= 5; rate = np.array([h[q & (g == k)].mean() if (q & (g == k)).any() else 0 for k in range(len(steps) - 1)])
    out = []
    for spread in (0, 1.2):                                                  # calls equally loud, or the loudness spread of the author's one-whale trial
        z = rng.normal(size=(200, len(g), 1)) * spread; pr = np.clip(rate[g], 1e-6, 1 - 1e-6); n = (rng.random((200, len(g), K)) < 1 / (1 + np.exp(-(np.log(pr / (1 - pr)) + z)))).sum(2); out.append((np.mean(n >= 4), np.mean(n >= 5)))
    share[y] = out; print(y, 'recorders', K, '| caught, by km', dict(zip(steps[:-1].tolist(), rate.round(2).tolist())), '| calls from the places of used calls that 4 or more recorders catch: %.0f%% (5 or more: %.0f%%); with unequal loudness %.0f%% (%.0f%%)' % tuple(100 * v for o in out for v in o), flush=True)
tot = sum(DUE.values()); P = [sum(share[y][k][0] * DUE[y] for y in YEARS) / tot for k in (0, 1)]; print('mean over years, weighted by calls due: %.2f, with unequal loudness %.2f' % tuple(P), flush=True)
w = p.load(WORK, ['2007', '2008', '2011', '2013'])
for true in (10, 20, 30):
    kind = f'answers {true * P[0]:.1f}'; T = []; g = np.random.default_rng([31, true])
    for _ in range(RUNS):
        q = w.moved(g); o = np.argsort(q.o[:, 0]); k = np.empty(len(o), int); k[o] = np.arange(len(o)); q = p.World(q.o[o], q.ta, q.ra, np.where(q.ca >= 0, k[q.ca], -1), q.s[o])
        q = p.plant(kind, q, g); o = np.argsort(q.o[:, 0]); k = np.empty(len(o), int); k[o] = np.arange(len(o)); q = p.World(q.o[o], q.ta, q.ra, np.where(q.ca >= 0, k[q.ca], -1)); T.append(p.run(q, g, 29, 200)[0]['R'])
    T = np.array(T); print(f'{true} of 100 heard calls answered, of which {true * P[0]:.1f} are caught: ratio {T.mean():.2f} ({np.percentile(T, 5):.2f} to {np.percentile(T, 95):.2f}); as low as the real 1.108 in {np.mean(T <= 1.108):.0%} of {RUNS}', flush=True)
