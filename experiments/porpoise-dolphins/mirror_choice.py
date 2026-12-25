#!/usr/bin/env python3
"""Does the first check of after.py bend its own mirror? Written after the review of 25 December 2026. Uses visitors.py.

That check keeps only visits with porpoises heard 15 to 120 minutes before the first dolphin click. The mirror of
T-2769 scores 15 to 75 minutes before that click. Here the visits are moved to times without dolphins, nothing is
planted, and T-2769 runs on all of them and on those that the check would keep.

  python3 -I mirror_choice.py DATA RULES TABLES
"""
import os, runpy, sys
import numpy as np

g = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'visitors.py'))
M, S = g['rules'](sys.argv[2]), g['load'](sys.argv[1]); n = int(sys.argv[3]); name = 'T-2769'
kept = lambda V, S: {l: np.array([v for v in V[l] if S[l]['p'][max(v[0] - 24, 0):v[0] - 3].any()], int).reshape(-1, 3) for l in S}
V = g['keep'](g['real'](S, g['RULES'][name][3]), name, M); out = {'all visits': [], 'visits the check keeps': []}
for i in range(n):
    rng = np.random.default_rng([25, i]); F, D = g['move'](S, V, rng, '', g['RULES'][name][3]); T = g['plant'](S, F, D, rng, 0)
    for k, W in zip(out, (F, kept(F, T))): out[k].append(g['run'](M, name, T, W, rng, 400))
print(f'{name}, {n} made-up tables without any reaction')
for k, R in out.items():
    q = lambda c: np.array([r[c] for r in R]); print(f'  {k}: missing after {q("loss").mean():+.2f}, mirror {q("mir").mean():+.2f} ({q("mir").min():+.2f} to {q("mir").max():+.2f}), scored {q("n").mean():.0f}, mirror visits {q("nm").mean():.0f}')
