"""How large would the habit of the Gulf look if a share of our ends is false? The strict case: a whale whose end is false shows no habit at all, and
nobody goes by its false end.

    python3 worlds.py ../tracks > worlds.txt"""
import os, sys
from multiprocessing import Pool

import numpy as np

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import score, track

FOLLOW = 0.113      # this share of pairs gives +8 in 100 when no end is false (after.txt)


def one(a):
    F, false, seed = a
    rng, E = np.random.default_rng(seed), []
    for d, s, x, y, z, f, b, w in F:
        e = score.deal(x, y, b, w, 1, rng)[0][0].copy()
        true = rng.random(len(x)) >= false
        for i in np.argsort(e):
            for j in range(len(x)):
                if true[i] and true[j] and e[j] > e[i] and e[i] - max(x[i], x[j]) >= score.SHARED and abs(z[i] - z[j]) >= score.APART and rng.random() < FOLLOW:
                    t = min(e[j], e[i] + rng.uniform(0, 180))
                    if track.allowed(np.array([t]), *w)[0] and t - x[j] >= track.LONG:
                        e[j] = t
        E.append(e)
    r = score.result(*score.tables(F, E, deals=200, seed=seed + 1), [f[1] for f in F], 400)
    return r[0], r[2]


if __name__ == "__main__":
    F = score.load(sys.argv[1])
    with Pool(4) as p:
        for false in (0, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.50):
            R = np.array(p.map(one, [(F, false, 41 * k + 7) for k in range(1000)], chunksize=5))
            print(f"false ends {false:.0%}: a habit of 8 looks like {np.median(R[:, 0]):+.1f} in 100, upper end at or below 3.2 in {np.mean(R[:, 1] <= 3.2):.1%} of 1,000 worlds", flush=True)
