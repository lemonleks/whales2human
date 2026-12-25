#!/usr/bin/env python3
"""The planned conditions with comparison days from farther away. Chosen AFTER the score, asked for by @siriusfreak. The planned window is 30 days and its answer stays.
  python3 -I wide.py MONICET_DIR FUTURISMO_DIR"""
import importlib.util, os, sys
import numpy as np
sp = importlib.util.spec_from_file_location('visitors', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'visitors.py')); v = importlib.util.module_from_spec(sp); sp.loader.exec_module(v)
S = v.load(sys.argv[1], sys.argv[2]); A = [v.arrivals(o, v.MAIN) for o in S]; V = [o[v.MAIN] > 0 for o in S]
for zero in (1.035, 1.0):
    print('expected numbers raised by 3.5%, as planned' if zero > 1 else 'not raised')
    for far in (30, 45, 60):
        v.FAR, v.ZERO = far, zero; r = v.judge(S, A, V, np.random.default_rng(1), 4000)
        print(f"  comparison days 7 to {far} days away: {len(r['t'])} arrivals, missing {r['x']:+.3f} ({r['lo']:+.3f}, {r['hi']:+.3f}), mirror {r['mir']:+.3f}, after minus mirror 5% point {r['dlo']:+.3f}, "
              f"without one place or year at least {r['parts'][0]:+.3f}, without days with the visitor {r['cut']:+.3f}: the rule would read '{r['word']}'")
