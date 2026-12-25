"""After the review: could the planned rule see five encounters of which four in five are in step? Made-up whales as in the plan, 66 seas of each kind.
"Seen" here is p of .025 or less and a gain of 10% or more. The part of the rule about strangers is left out.

    python -I power_groups.py INPUTS
"""
import sys
import warnings
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import yardstick as y  # noqa: E402

warnings.filterwarnings("ignore")
Z, X = y.ziphius(sys.argv[1])
y.window(Z, 48)
F = y.prepare([w for w in Z if w.group in y.FRESH and w.group != "ca11"])
for share, lag in ((0, 2), (.8, 2), (.8, 1)):
    P = []
    for i in range(66):
        rng = np.random.default_rng(777000 + 1000 * lag + 100 * int(10 * share) + i)
        V = y.world(F, rng)
        r = y.measure(y.couple(V, rng, share, 48, lag) if share else V, rng, 99, 200, 150.0)
        P.append((r["cases"], r["gain"], r["p"]))
    P = np.array(P)
    print(f"each encounter in step with chance {share:.1f}, moves up to {lag} min apart: {len(P)} seas, mean cases {P[:, 0].mean():.0f}, median gain {np.nanmedian(P[:, 1]):+.1f}, seen in {np.mean((P[:, 2] <= .025) & (P[:, 1] >= 10)):.0%}", flush=True)
