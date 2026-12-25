"""AFTER the score: are the 95% limits honest? python3 -I limits.py DATA_FOLDER TRIALS

Worlds with nothing shared from day to day. "Patchy" has the same recipe with grounds, seasons and years twice as uneven.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pairs as P  # noqa: E402
import score as M  # noqa: E402
import synthetic as Y  # noqa: E402

base = sys.argv[1].rstrip("/") + "/"
D, _ = P.read(base); M.add_blocks(D)
T, _ = P.pair_table(D, P.spoken(base, D["names"]))
D["close"] = np.zeros((0, 2), int)
Q = {"near": M.Lift(D, T, M.NEAR, M.DAY, M.MONTH), "far": M.Lift(D, T, M.FAR, M.DAY, M.MONTH),
     "0-200 km, 4-7 days": M.Lift(D, T, (0, 200), (4, 7), M.MONTH)}
del T
S = D["sperm"]
real = {k: q.value(S, S) for k, q in Q.items()}
plain = Y.smooth


def uneven(rng, x, y, t, km, days):
    return 2 * plain(rng, x, y, t, km, days)


for name, f in (("plain", plain), ("patchy", uneven)):
    Y.smooth = f
    v = {k: [] for k in Q}
    for r in range(int(sys.argv[2])):
        s, _ = Y.world(np.random.default_rng([99, r]), D, "none")
        for k, q in Q.items():
            x = q.value(s, s)
            v[k].append((np.log(x[0]), M.spread(D, [(1, x[1])]), x[2][0]))
    for k, a in v.items():
        a = np.array(a); z = a[:, 0] / a[:, 1]; r = real[k]
        print(f"{name:7s} {k:20s} median lift {np.exp(np.median(a[:, 0])):.2f}, scatter of its logarithm {a[:, 0].std():.3f}, "
              f"stated error {np.median(a[:, 1]):.3f}, lower limit above 1 in {100 * (z > 1.96).mean():.1f}%, "
              f"upper below 1 in {100 * (z < -1.96).mean():.1f}%, met {np.median(a[:, 2]):.0f} | "
              f"real lift {r[0]:.2f}, met {r[2][0]:.0f}, reached by {100 * (np.exp(a[:, 0]) >= r[0]).mean():.1f}% of trials", flush=True)
