"""Review, chosen after the result: can the lock of review_check.py part 2 still see a link in the author's made-up pairs?

Uses the author's made-up whales and place rule on purpose; only the lock differs. Input: number of runs.
"""
import sys
import numpy as np
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from lockstep import joint_p, rank, shifted
from made_up import W, pair


def centred(a, b):
    ok = (abs(a) > .5) & (abs(b) > .5)
    a, b = a[ok], b[ok]
    return abs((a * b.conj()).mean() - a.mean() * b.conj().mean())


def p_centred(a, b):
    return joint_p([rank({k: centred(a[lo:hi], b[lo + 61 * k:hi + 61 * k]) for k in range(-23, 24)
                          if lo + 61 * k >= 0 and hi + 61 * k <= len(b)}) for lo, hi in W])


n = int(sys.argv[1])
print("case | runs | plan's lock p<=.02 | centred lock p<=.02 | pass the plan's rule | of these centred p>=.15 (the real pair: 0.155)")
for name, c, case, m in (("clock only", 0, "clock", 4 * n), ("no link, strong shared day cause", 0, "strong day", n), ("copies within 2 h", .5, "clock", n),
                         ("copies within 4 h", .25, "clock", n), ("copies within 8 h", .125, "clock", n), ("one whale copies within 4 h", .25, "one-way", n)):
    rng = np.random.default_rng(5)
    q = []
    for _ in range(m):
        a, b = pair(rng, c, case)
        q.append((joint_p([rank(shifted(a, b, *w)) for w in W]), p_centred(a, b)))
    q = np.array(q)
    s = q[:, 0] <= .02
    print(f"{name} | {m} | {s.mean():.3f} | {(q[:, 1] <= .02).mean():.3f} | {s.sum()} | {(q[s, 1] >= .15).sum()}", flush=True)
