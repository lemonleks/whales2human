"""Review, chosen after the result: do linked made-up whales also run opposite in depth when each keeps the real whale's level of the day?

The author's made-up pairs, but the deep level follows BW05 and BW10 day by day (upper quarter of each day in Figure 4).
Input: the .npz made by read_figures.py and the number of runs a case.
"""
import sys
import numpy as np
from scipy.stats import spearmanr
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import made_up
from lockstep import joint_p, rank, shifted

d, n = np.load(sys.argv[1]), int(sys.argv[2])
t = 1 + 3 / 61 + np.arange(24 * 144) / 144
LEVEL = []
for w in (5, 10):
    v = np.interp(t, d[f"t{w}"] - 28., d[f"L{w}"])
    top = np.percentile(v.reshape(24, 144), 75, axis=1)
    LEVEL.append(np.interp(np.arange(24 * 144), np.arange(24) * 144 + 72, top))
    print(f"BW{w:02d} deep level of each day, m:", *top.round().astype(int))

plain, turn = made_up.whale, [0]


def whale(rng):
    p = plain(rng)
    p["deep"] = LEVEL[turn[0] % 2]                     # pair() makes BW05's double first, then BW10's
    turn[0] += 1
    return p


made_up.whale = whale
total = np.zeros(3, int)
print("case | runs | pass the plan's rule | of these depth correlation of the first week below 0 | below -0.27 | middle")
for name, c, case in (("copies within 2 h", .5, "clock"), ("copies within 4 h", .25, "clock"),
                      ("copies within 8 h", .125, "clock"), ("one whale copies within 4 h", .25, "one-way")):
    rng = np.random.default_rng(11)
    r = []
    for _ in range(n):
        (a, x), (b, y) = made_up.pair(rng, c, case, True)
        if joint_p([rank(shifted(a, b, *w)) for w in made_up.W]) <= .02:
            r.append(spearmanr(x[:432], y[:432])[0])
    r = np.array(r)
    q = np.array([len(r), (r < 0).sum(), (r < -.27).sum()])
    total += q
    print(f"{name} | {n} | {q[0]} | {q[1]} | {q[2]} | {np.median(r):+.2f}", flush=True)
print("all |", 4 * n, "|", " | ".join(map(str, total)))
