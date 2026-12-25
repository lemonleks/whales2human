"""Do the clicks of a recorder come from whales or from one fixed direction? A look after the count of third-plan.md, no score.

    python3 fixed.py WORK [...]       work folders of scan.py detect

Of each file with 100 clicks or more the louder half is taken, and the direction with most of them within 6 degrees. A whale moves and clicks evenly.
A part of the mooring stays where it is for months."""
import sys
from pathlib import Path

import numpy as np

near = lambda a, deg: a > np.cos(np.radians(deg))


def main_direction(d):
    d = d[d[:, 1] > np.median(d[:, 1])]
    u = d[:, 2:5] / np.linalg.norm(d[:, 2:5], axis=1)[:, None]
    k = u[:: max(1, len(u) // 200)]
    m = k[near(k @ u.T, 6).sum(1).argmax()]
    t = d[near(u @ m, 6), 0]
    g = np.diff(t)
    even = np.mean((g[1:] > 0.35) & (g[1:] < 2) & (abs(g[1:] / g[:-1] - 1) < 0.2)) if len(g) > 11 else 0.0
    return m, len(t) >= 30 and even > 0.5


for work in sys.argv[1:]:
    files = [np.load(f)["d"] for f in sorted(Path(work, "clicks").glob("*.npz"))]
    found = [main_direction(d) for d in files if len(d) >= 100]
    m, even = np.array([f[0] for f in found]), sum(f[1] for f in found)
    first = near(m @ m.T, 8)
    a = first[first.sum(1).argmax()]
    rest = first[~a][:, ~a]
    b = rest.sum(1).max() if len(rest) else 0
    print(f"  {Path(work).name:16s} {len(files)} files, {len(m)} with 100 clicks. Main direction the same in {a.mean():.0%} of them, a second one in {b / len(m):.0%}."
          f" Even rhythm of a whale from the main direction in {even}")
