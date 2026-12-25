"""What do the returns to hunting consist of? Asked by the second reviewer, chosen after the score.

    python3 -I returns.py WORK > returns.txt

The plan calls it hunting if two clicks 0.4 to 1.6 s apart fall in one step of 5 s. Here the same callers and the same others are counted again with
returns that need more, by one rule for both. Moments, directions and comparison are those of silence.py."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import silence as s

WORK, YEARS, LOW = Path(sys.argv[1]), ["2022", "2024"], .55
files = [r["recording"] for y in YEARS for r in sorted(s.pick(y), key=lambda r: r["recording"])]
low = None                                       # share of energy below 4 kHz for the clicks of the recording at hand


def busy(x):
    return bool(len(x) and (np.bincount((x[s.hunting(x)] // s.STEP).astype(int)) >= 2).any())


def longest(ok):
    best = run = 0
    for v in ok:
        run = run + 1 if v else 0
        best = max(best, run)
    return best


def look(self, i, az):
    """Everything about the two minutes after step i, kept for later"""
    m = (abs(s.turn(self.az - az)) < s.BEAM) & (self.t >= i * s.STEP) & (self.t < i * s.STEP + s.AHEAD)
    x, w = self.t[m], low[m]
    h = s.hunting(x)
    keep = []
    for a in x:
        if not keep or a - keep[-1] > .25:
            keep.append(a)
    d = np.diff(keep)
    seen.append(dict(planned=busy(x), clicks=len(h), run=longest((d >= .4) & (d <= 1.6)), high=busy(x[w <= LOW]), share=float((w[h] > LOW).mean()) if len(h) else 0., t=x - i * s.STEP, low=w > LOW, hunt=h))
    return len(seen) - 1


s.Beams.again = look
seen, table = [], []
for k, name in enumerate(files):
    z, rows = np.load(WORK / (name + ".npz")), np.load(WORK / "rows" / (name + ".npz"))["forward"]
    t, az, level, w, n = *(z[q].astype(float) for q in ("t", "az", "s", "low")), int(z["seconds"])
    m = (t >= 0) & (t < n)
    low = w[m]
    table += [(s.YEAR[name.split(".")[0]], k, s.week(name), *r) for r in s.recording(t[m], az[m], level[m], n, rows, True)]
table = np.array(table, float)


def score(label, rule, never=()):
    """never: recordings whose caller is counted as not hunting again"""
    u = table.copy()
    u[:, 9] = [rule(seen[int(q)]) for q in table[:, 9]]
    for name in never:
        u[(u[:, 3] == 1) & (u[:, 1] == files.index(name)), 9] = 0
    v = s.verdict(s.matched(u)[0], 20000)
    s.show(label, v)
    print(f"{'':<46}-> {v['word']}, lower end {v['rlo']:.3f}, limit {s.FINDING:.3f}")


planned = lambda o: o["planned"]
print("1. The planned rule (20,000 draws)")
score("  as planned", planned)
few = [r for r in table if r[3] == 1 and r[8] <= s.CROWD and seen[int(r[9])]["planned"] and seen[int(r[9])]["clicks"] <= 2]
print("2. Callers whose return has only two hunting clicks. Seconds after the moment, L = most energy below 4 kHz, * = hunting click")
for r in few:
    o = seen[int(r[9])]
    print(f"  {files[int(r[1])]}:", " ".join(f"{a:.1f}{'L' if b else ''}{'*' if j in o['hunt'] else ''}" for j, (a, b) in enumerate(zip(o["t"], o["low"]))))
print("3. If these two are not hunting (touches callers only, so it is no fair test)")
two = ["AMAR511.20220824T160110Z", "AMAR370.20240910T204124Z"]
for never in [two[0]], [two[1]], two:
    score("  without " + " and ".join(n.split("T")[0] for n in never), planned, never)
print("4. A stricter return, the same for callers and others")
for n in 3, 4, 5, 8, 10, 20:
    score(f"  {n} hunting clicks or more", lambda o: o["planned"] and o["clicks"] >= n)
for n in 2, 3, 4, 5, 8:
    score(f"  {n + 1} clicks in a row, 0.4 to 1.6 s apart", lambda o: o["planned"] and o["run"] >= n)
score("  low clicks taken out first", lambda o: o["high"])
print("5. Are low clicks a mark of callers? Share of returns in which most hunting clicks are low")
use = table[table[:, 8] <= s.CROWD]
for lab, who in ("callers", 1), ("others", 0):
    q = [seen[int(r[9])]["share"] > .5 for r in use if r[3] == who and seen[int(r[9])]["planned"]]
    print(f"  {lab}: {np.mean(q):.0%} of {len(q)}")
