"""After the score: what the extra checks give for made-up pairs, linked and not."""
import sys
import numpy as np
from scipy.stats import spearmanr
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from lockstep import DAY, joint_p, rank, shifted
from made_up import W, pair

n = int(sys.argv[1])


def depth(p, q):
    out = []
    for lo, hi in W:
        out.append({k: spearmanr(p[lo:hi], q[lo + k * DAY:hi + k * DAY])[0] for k in range(-30, 31) if lo + k * DAY >= 0 and hi + k * DAY <= len(q)})
    return out


print("case | runs | pass main rule | of these: other whale held p<=.02 | other whale held p>.05 | depth p<=.02 | depth p>.20 | depth opposite in first stretch | opposite and other whale p>.05 | lock at 1 day off, share of true")
for name, c, case in (("clock only", 0, "clock"), ("strong shared day cause", 0, "strong day"), ("copies within 2 h", .5, "clock"), ("copies within 4 h", .25, "clock"),
                      ("copies within 8 h", .125, "clock"), ("one whale copies within 4 h", .25, "one-way")):
    rng = np.random.default_rng(7)
    m = n * (6 if name == "clock only" else 1)
    rows = []
    for _ in range(m):
        (a, x), (b, y) = pair(rng, c, case, True)
        v = [shifted(a, b, *w) for w in W]
        p1 = joint_p([rank(t) for t in v])
        if p1 > .02:
            continue
        p2 = joint_p([rank(shifted(b, a, *w)) for w in W])
        e = depth(x, y)
        rows.append((p2, joint_p([rank(t) for t in e]), e[0][0], np.mean([t[k] / t[0] for t in v for k in (1, -1) if k in t])))
    r = np.array(rows)
    c = lambda q: f"{int(q.sum())}"
    both = (r[:, 0] > .05) & (r[:, 2] < 0)
    print(f"{name} | {m} | {len(r)} | {c(r[:, 0] <= .02)} | {c(r[:, 0] > .05)} | {c(r[:, 1] <= .02)} | {c(r[:, 1] > .2)} | {c(r[:, 2] < 0)} | {c(both)} | {np.median(r[:, 3]):.2f}", flush=True)
