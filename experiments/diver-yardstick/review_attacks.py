"""Attacks by the second reviewer agent, all after the score. Uses the readers and the count of review_check.py.

    python -I review_attacks.py INPUTS
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import review_check as r  # noqa: E402

folder, rng = Path(sys.argv[1]), np.random.default_rng(99)
cover, dives = r.logs(folder)
S = r.sperm(folder, cover, dives)



def r_shift(W, shift, reach):
    a, b = W
    n = h = 0
    for w, q, d in ((a, b, shift), (b, a, -shift)):
        for to in (0, 1):
            m = w.moves(to).astype(int) - d
            ok = ~np.isnan(q.at("state", m - reach)) & ~np.isnan(q.at("state", m + reach))
            o = q.moves(to)
            n += ok.sum()
            h += sum(np.abs(o - x).min() <= reach for x in m[ok]) if len(o) else 0
    return int(n), int(h)


print("A. Dominica pairs: joint moves within 2 minutes if the clock of the second tag is wrong by some minutes (best of -30 to +30)")
for g in ("dom14_106", "dom14_114", "dom15_100", "dom14_119", "dom15_090", "dom15_091"):
    W = S[g][0]
    at = {d: r_shift(W, d, 2) for d in range(-30, 31)}
    far = [h / n for d in range(31, 121) for n, h in (r_shift(W, d, 2), r_shift(W, -d, 2)) if n]
    best = max(at, key=lambda d: at[d][1] / max(at[d][0], 1))
    print(f"  {g}: as used {at[0][1]} of {at[0][0]}; best at {best:+d} min, {at[best][1]} of {at[best][0]}; moved by 31 to 120 min: mean {100 * np.mean(far):.0f}%, highest {100 * max(far):.0f}%")

print("B. Gulf of California: moves of a pair that count as within KM km. Minutes from the move to the nearest GPS fix of the worse-placed whale")
for km in (2, 1, .5):
    away = []
    for g in ("gulf March", "gulf April"):
        W = S[g][0]
        for i, w in enumerate(W):
            for j, b in enumerate(W):
                if i == j:
                    continue
                e = np.r_[w.moves(0), w.moves(1)].astype(int)
                d = np.hypot(*(np.interp(e, w.xy[0], w.xy[k], np.nan, np.nan) - np.interp(e, b.xy[0], b.xy[k], np.nan, np.nan) for k in (1, 2)))
                e = e[(d <= km) & ~w.far(e) & ~b.far(e) & ~np.isnan(b.at("state", e))]
                away += [max(np.abs(w.xy[0] - x).min(), np.abs(b.xy[0] - x).min()) for x in e]
    a = np.array(away)
    print(f"  within {km} km: {len(a)} moves, median {np.median(a):.0f} min, a fix of both within 10 min for {np.mean(a <= 10):.0%}, none within 30 min for {np.mean(a > 30):.0%}")
