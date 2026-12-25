"""Two checks the independent reviewer asked for after the score.

    python3 after.py thin tracks     does leaving out as many tracks at random raise the score as much as leaving out the doubtful ends?
    python3 after.py cut tracks      how large does a habit look if a share of the ends is false, cut at a random moment?"""
import sys
from multiprocessing import Pool

import numpy as np

import score
import track


def thin(a):
    F, n, seed = a
    rng = np.random.default_rng(seed)
    gone = np.zeros(sum(len(f[2]) for f in F), bool)
    gone[rng.choice(len(gone), n, replace=False)] = True
    G, i = [], 0
    for d, s, x, y, z, f, b, w in F:
        k = ~gone[i : i + len(x)]
        i += len(x)
        if k.any():
            G.append((d, s, x[k], y[k], z[k], f[k], score.blocks(x[k]), w))
    return score.result(*score.tables(G, deals=200, seed=seed), [g[1] for g in G], 2)[0]


def cut(a):
    """dealt hunts, a whale falls silent within three minutes after another one in this share of pairs, then a share of the hunts is cut"""
    F, follow, false, seed = a
    rng, E = np.random.default_rng(seed), []
    for d, s, x, y, z, f, b, w in F:
        e = score.deal(x, y, b, w, 1, rng)[0][0].copy()
        may = lambda t: track.allowed(np.array([t]), *w)[0]
        for i in np.argsort(e):
            for j in range(len(x)):
                if e[j] > e[i] and e[i] - max(x[i], x[j]) >= score.SHARED and abs(z[i] - z[j]) >= score.APART and rng.random() < follow:
                    t = min(e[j], e[i] + rng.uniform(0, 180))
                    if may(t) and t - x[j] >= track.LONG:
                        e[j] = t
        for j in np.flatnonzero(rng.random(len(x)) < false):
            for _ in range(20):
                t = rng.uniform(x[j] + track.LONG, max(e[j], x[j] + track.LONG))
                if may(t):
                    e[j] = t
                    break
        E.append(e)
    r = score.result(*score.tables(F, E, deals=200, seed=seed + 1), [f[1] for f in F], 400)
    return r[0], r[2]


if __name__ == "__main__":
    F = score.load(sys.argv[2])
    with Pool(4) as p:
        if sys.argv[1] == "thin":
            for n, real in ((267, 1.1), (392, 2.1), (547, 2.5)):
                R = np.array(p.map(thin, [(F, n, 31 * k) for k in range(2000)], chunksize=10))
                print(f"{n} tracks left out at random, 2,000 times: middle {np.median(R):+.1f}, 95% {np.percentile(R, 2.5):+.1f} to {np.percentile(R, 97.5):+.1f}, at or above {real:+.1f} in {np.mean(R >= real - 0.05):.0%}", flush=True)
        else:
            for follow, false in ((0.113, 0.0), (0.113, 0.265), (0.113, 0.5), (0.0, 0.265)):
                R = np.array(p.map(cut, [(F, follow, false, 37 * k) for k in range(1000)], chunksize=5))
                print(f"follow {follow:.1%}, false ends {false:.1%}: looks like {np.median(R[:, 0]):+.1f} in 100, upper end at or below 3.2 in {np.mean(R[:, 1] <= 3.2):.1%} of 1,000 worlds", flush=True)
