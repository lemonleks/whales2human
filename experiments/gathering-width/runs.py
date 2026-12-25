"""AFTER the score: how many separate events are behind the joint meetings? Asked for by @DenisSergeevitch.

python3 -I runs.py DATA_FOLDER
A joint meeting is a pair of ship-days. Meetings of the same two ships up to 3 days apart are joined into one run.
"""
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pairs as P  # noqa: E402
import score as M  # noqa: E402

base = sys.argv[1].rstrip("/") + "/"
D, _ = P.read(base); M.add_blocks(D)
T, _ = P.pair_table(D, P.spoken(base, D["names"]))
S = D["sperm"]
for name, band in (("near", M.NEAR), ("far", M.FAR)):
    l = M.Lift(D, T, band, M.DAY, M.MONTH); u = (l.w > 0) & S[l.a] & S[l.b]
    pair = {(min(i, j), max(i, j)) for i, j in zip(l.a[u].tolist(), l.b[u].tolist())}
    days = defaultdict(list)
    for i, j in pair:
        days[tuple(sorted((int(D["ship"][i]), int(D["ship"][j]))))].append(int(min(D["day"][i], D["day"][j])))
    runs = sum(1 + int((np.diff(sorted(v)) > 3).sum()) for v in days.values())
    most = max(len(v) for v in days.values())
    print(f"{name}: joint meetings {len(pair)}, runs {runs}, pairs of ships {len(days)}, most meetings of one pair of ships {most}")
