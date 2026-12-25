"""Reviewer's trial for part 1: Bryde's whales hush after a minke call, but only where they can hear it.
Uses the made-up worlds and the rule of cross.py.   usage: python3 -I review_hearing.py BRYDES_CSV BOINGS_CSV RUNS"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import cross as c

B, M = c.Flat(c.load(sys.argv[1], c.SHA_B)), c.Flat(c.load(sys.argv[2], c.SHA_M))
P, runs = c.pairs(B, M, False), int(sys.argv[3])
for far in (15, 20, 30):
    for share, name in ((1., "as deep as own kind"), (.5, "half as strong")):
        rng, words, r = np.random.default_rng([11, far, int(share * 10)]), {}, []
        for _ in range(runs):
            l, n = c.Now(B, c.shifts(B, rng)), c.Now(M, c.shifts(M, rng))
            l, _lost = c.hush(P, l, n, rng, c.QUIET, share, (3, far))
            z = c.one(P, l, n, rng, 199)
            words[z["word"]] = words.get(z["word"], 0) + 1
            r.append(z["r"])
        print(f"heard only within {far} km, {name}: {runs} runs, {words}; ratio at 10 to 45 km {np.mean(r):.2f}", flush=True)
