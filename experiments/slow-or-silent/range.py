"""After the score: how much does it matter to compare with whales silent for *about* as long, as in the exploratory look at 2023?
Two steps were changed at once in the first version of this program (range.txt before 25 December 2026). Here they are taken apart.

    python3 -I range.py WORK

WORK/worlds, if it is there, gives the false yeses of each way on made-up whales without a link."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import silence as s

WAYS = ["exactly as long, every silence counts once (the plan)", "exactly as long, mean over recordings first", "about as long (factor 1.5), every moment counts once", "about as long (factor 1.5), mean over recordings first"]


def ways(t):
    """week, season, again, then what is expected in each of the four ways"""
    t, out = t[t[:, 8] <= s.CROWD], []
    mean = lambda q: np.mean([q[q[:, 1] == r, 9].mean() for r in np.unique(q[:, 1])])
    for c in t[t[:, 3] == 1]:
        p = t[(t[:, 3] == 0) & (t[:, 0] == c[0]) & (t[:, 1] != c[1]) & (t[:, 5] >= c[5] / 2) & (t[:, 5] <= c[5] * 2) & (abs(t[:, 6] - c[6]) <= 5)]
        same, about = p[p[:, 4] == c[4]], p[(p[:, 4] >= c[4] / 1.5 - 1e-9) & (p[:, 4] <= c[4] * 1.5 + 1e-9)]
        if len(set(same[:, 1])) >= s.PEERS:
            out.append((c[2], c[0], c[9], same[:, 9].mean(), mean(same), about[:, 9].mean(), mean(about)))
    return np.array(out)


work = Path(sys.argv[1])
for years in ["2023"], ["2022", "2024"]:
    x = ways(s.load(work, years, True)[0])
    print(f"{' and '.join(years)}: {x[:, 2].sum():.0f} of {len(x)} callers hunt again. Expected from others silent for")
    for k, w in enumerate(WAYS):
        print(f"  {w:<56}{x[:, 3 + k].sum():5.1f}")
path = Path(sys.argv[2]) if len(sys.argv) > 2 else work / "worlds"
if (path / "world-0.npy").exists():
    t = np.load(path / "world-0.npy")
    rng, words = np.random.default_rng(2), []
    for _ in range(400):                         # studies of the real size, as in silence.py made-up
        x = t[np.isin(t[:, 2], rng.permutation(2 * s.WEEKS)[:round(193 / s.IN_WEEK)])]
        c = rng.permutation(np.flatnonzero(x[:, 3] == 1))
        y = ways(np.delete(x, c[56:], 0))
        words.append([s.verdict(y[:, [0, 1, 2, 3 + k]], 400)["word"] == "THE CALL ADDS" for k in range(4)] + [y[:, 2].mean() - y[:, 3 + k].mean() for k in range(4)])
    print("Made-up whales without a link, 400 studies of the real size")
    for k, w in enumerate(WAYS):
        print(f"  {w:<56}false yes {np.mean(words, 0)[k]:.1%}, callers seem {100 * np.mean(words, 0)[4 + k]:+.1f} points off")
