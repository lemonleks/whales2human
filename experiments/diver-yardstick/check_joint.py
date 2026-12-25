"""A second count of joint moves in the six new encounters, on seconds and not on minutes. Uses only the readers of check.py.

    python -I check_joint.py INPUTS
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import GROUPS, read  # noqa: E402

raw = read(sys.argv[1])
rng = np.random.default_rng(3)


def moves(k):
    """starts and ends of deep dives that lie inside covered stretches, in minutes"""
    cover, dives = raw[k]
    ok = [(a, b) for a, b in dives if any(a >= lo - 1 and b <= hi + 1 for lo, hi in cover)]
    return np.array([a for a, _ in ok]), np.array([b for _, b in ok])


def covered(k, t, pad=2):
    return np.array([any(lo + pad <= x <= hi - pad for lo, hi in raw[k][0]) for x in t], bool)


def count(shift):
    out = []
    for g in GROUPS:
        t0 = max(raw[k][0][0][0] for k in g)
        n = h = 0
        for a in g:
            for b in g:
                if a == b:
                    continue
                for s in (0, 1):
                    e, o = moves(a)[s], moves(b)[s] + shift[b]
                    e = e[(e >= t0) & (e < t0 + 2880)]
                    e = e[covered(b, e - shift[b])] if len(e) else e
                    n += len(e)
                    h += sum(np.abs(o - x).min() <= 2 for x in e)
        out.append((n, h))
    return np.array(out)


real = count(dict.fromkeys(raw, 0))
null = np.array([count({k: int(rng.integers(30, 121) * rng.choice([-1, 1])) for k in raw}) for _ in range(100)])
share = lambda q: q[..., 1].sum(-1) / q[..., 0].sum(-1)
m = share(null).mean()
print("; ".join(f"{g[0]}+: {h} of {n}" for g, (n, h) in zip(GROUPS, real)))
print(f"joint {100 * share(real):.1f}%, moved companions {100 * m:.1f}%, beyond chance {100 * (share(real) - m) / (1 - m):.1f}%")
