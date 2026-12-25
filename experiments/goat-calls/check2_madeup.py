"""Reviewer's attack on the made-up studies of T-2741. Uses score.py's own functions, chosen AFTER the score.

    python3 -I experiments/goat-calls/check2_madeup.py FILE        (numpy, about 10 minutes)

1. Do made-up calls look like the real ones?  2. Does the "no" survive callers that call just when the herd is about to leave?
"""
import importlib.util
import pathlib
import sys

import numpy as np

sys.dont_write_bytecode = True
sp = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).resolve().parent / "score.py")
S = importlib.util.module_from_spec(sp)
sys.modules["score"] = S
sp.loader.exec_module(S)

days = S.load(sys.argv[1])
H, T = S.prepare(days)
real = [h["real"] for h in H]
S.hazard(H, real)
rows = S.herd_rows(H, real)[0]
seen = S.extra(rows)


def looks(r):
    z = np.array([H[int(a)]["z"][int(c)] for a, c in zip(r[:, 0], r[:, 6])])
    return [z[:, 3].mean(), z[:, 4].mean(), z[:, 6].mean(), r[:, 3].mean(), (r[:, 3] - r[:, 4]).std(ddof=1), S.extra(r)]


NAMES = ["caller to the middle, m", "widest companion, m", "herd towards caller, 120 s before, m", "metres come",
         "scatter of a call around the expected, m", "extra metres"]
was = [h["state"].copy() for h in H]
r0 = looks(rows)
for f in (1, 1.5, 2):
    for h, w in zip(H, was):
        h["state"] = w * f
    g = np.random.default_rng([7, 7])
    D, five = [], []
    for k in range(400):
        fake = S.invent(H, days, "state", np.random.default_rng([S.SEED, 51, k]))
        r = S.herd_rows(H, [S.fake_silence(x, h) for x, h in zip(fake, H)])[0]
        D.append(looks(r))
        five.append((r[:, 3] - r[:, 4] + 10 * g.integers(0, 2, len(r))).mean())
    D = np.array(D)
    print(f"made-up calls, pull of the state x{f} (score.py: x1), 400 studies")
    for j, n in enumerate(NAMES):
        print(f"   {n:42s} real {r0[j]:6.1f} | made-up {np.median(D[:, j]):6.1f} ({np.percentile(D[:, j], 2.5):.1f} to {np.percentile(D[:, j], 97.5):.1f}), as high {np.mean(D[:, j] >= r0[j]):.3f}")
    print(f"   with a 5 m pull, as little as seen: {np.mean(np.array(five) <= seen):.1%}", flush=True)
for h, w in zip(H, was):
    h["state"] = w

null = np.array([S.study(H, None, days, "state", 0, np.random.default_rng([S.SEED, 9, k])) for k in range(400)], float)
print("callers who know the herd's next move, now with the sign turned: they call when it is about to LEAVE (200 studies a row)")
for force in (0, -.1, -.2, -.3):
    for m in (0, 5, 10):
        r = np.array([S.study(H, None, days, "herd turns", m, np.random.default_rng([S.SEED, 31, k]), force) for k in range(200)], float)
        say = [S.decide(x, null)["says"] for x in r]
        print(f"   foresight {force:4.1f}, pull {m:2d} m: extra {np.median(r[:, 0]):5.1f}, yes {say.count('yes') / 200:6.1%}, no {say.count('no') / 200:6.1%}, "
              f"as little as seen {np.mean(r[:, 0] <= seen):6.1%}", flush=True)
v = [S.V.voices(d["C"], t["n"], t["m"]) for d, t in zip(days, T)]
q = S.pair_rows(T, v)
print(f"pair measure: pairs {len(q)}, came {q[:, 2].sum():.0f}, expected {q[:, 3].sum():.1f}")
