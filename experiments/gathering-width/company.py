"""AFTER the score: does leaving out ships that stayed together remove a common sighting, or a real gathering too?

python3 -I company.py DATA_FOLDER TRIALS       The same three filters on real sightings and on made-up ones.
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
n = len(D["names"]); p, q = D["ship"][T["a"]], D["ship"][T["b"]]
code = np.minimum(p, q).astype(np.int64) * n + np.maximum(p, q)


def together(km, days):
    """Pairs of ships less than km apart north-south (150 km east-west) on so many days within any 11."""
    z = (T["lag"] == 0) & (T["ns"] < km) & (p < q)
    t = {}
    for c, d in zip(code[z], D["day"][T["a"][z]]):
        t.setdefault(int(c), []).append(int(d))
    k = days - 1
    return [c for c, v in t.items() if len(v) > k and min(np.array(sorted(v))[k:] - np.array(sorted(v))[:-k]) <= 10]


m = (T["lag"] == 0) & (T["ns"] < 30) & (T["a"] < T["b"])
D["close"] = np.stack([T["a"][m], T["b"][m]], 1)
F = {"all pairs": None, "not 3 days within 100 km": (100, 3), "not 3 days within 25 km": (25, 3), "not 6 days within 25 km": (25, 6)}
Q = {}
for name, f in F.items():
    keep = None if f is None else ~np.isin(code, together(*f))
    Q[name] = [M.Lift(D, T, b, M.DAY, M.MONTH, keep) for b in (M.NEAR, M.FAR)]
S = D["sperm"]
for b, i in (("near", 0), ("far", 1)):
    l = Q["all pairs"][i]; one = l.w > 0
    print(f"{b}: the other ship met sperm whales in {100 * S[l.b][one & S[l.a]].mean():.1f}% of pairs when the first did,",
          f"{100 * S[l.b][one & ~S[l.a]].mean():.1f}% when it did not; pairs with a first ship that did {int((one & S[l.a]).sum())}")
print("REAL")
for name, (a, b) in Q.items():
    print(M.line(D, name + ", near", a, a.value(S, S))); print(M.line(D, name + ", far", b, b.value(S, S)))
del T
for kind in ("none", "company 0.3", "patch 1.8", "wide 0.8", "wide 1.0"):
    v = []
    for r in range(int(sys.argv[2])):
        s, _ = Y.world(np.random.default_rng([77, r, *kind.encode()]), D, kind)
        v.append([l.value(s, s)[0] for x in Q.values() for l in x])
    w = np.nanpercentile(v, [10, 50, 90], axis=0).round(2)
    print("INVENTED", kind, "| near, far 10/50/90%:", "; ".join(
        f"{k}: {'/'.join(map(str, w[:, 2 * i]))}, {'/'.join(map(str, w[:, 2 * i + 1]))}" for i, k in enumerate(Q)), flush=True)
