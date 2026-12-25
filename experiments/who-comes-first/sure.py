"""After the score: the same test with whales whose size is sure. Each half of a train of clicks must show the size on its own.

    python3 sure.py > sure.txt      first.py, with ../deep-gulf/halves.csv.gz"""
import csv
import gzip

import numpy as np

import first as F

HALVES = F.HERE.parent / "deep-gulf" / "halves.csv.gz"
rows = list(csv.DictReader(gzip.open(F.TRAINS, "rt")))
halves = [(float(h["first"]), float(h["second"])) for h in csv.DictReader(gzip.open(HALVES, "rt"))]
assert len(rows) == len(halves)
good = [(r, h) for r, h in zip(rows, halves) if r["recorder"] in F.TEST and F.ours(r) and float(r["jitter"]) < 0.045 and float(r["pace"]) < 1.2 and float(r["peak"]) > max(5, 1.3 * float(r["second"]))]
size, a, b = np.array([(float(r["spacing"]), *h) for r, h in good]).T


def table(margin):
    """the hours of first.py, with a train counted only if both halves lie within the limits, give or take the margin"""
    d = F.load(F.TEST)
    for q in d.values():
        q["L"][:], q["S"][:] = False, False
    n = [0, 0]
    for (r, (x, y)), s in zip(good, size):
        q = d[r["recorder"]]
        i = int(np.rint(float(r["hour"]) - q["start"]))
        if F.LARGE <= s < 7 and min(x, y) >= F.LARGE - margin and max(x, y) < 7:
            q["L"][i] = True
            n[0] += 1
        if 2.2 < s < F.SMALL and max(x, y) < F.SMALL + margin and min(x, y) > 2.2:
            q["S"][i] = True
            n[1] += 1
    return d, n


for name, m, wrong in (("large", (size >= F.LARGE) & (size < 7), np.minimum(a, b) < F.SMALL), ("small", (size > 2.2) & (size < F.SMALL), np.maximum(a, b) >= F.LARGE)):
    print(f"{m.sum()} trains read as {name}: one half alone reads as the other size in {(wrong & m).sum() / m.sum():.0%}")
for margin in (0.0, 0.1):
    d, n = table(margin)
    v = F.say(f"Both halves within the limits, give or take {margin} ms", d)
    g = F.together(d)
    print(f"   {n[0]} large and {n[1]} small trains. Small whales within 12 h {g[0]:.1%}, 3 to 10 days away {g[1]:.1%}: ratio {g[2]:.2f} ({g[3]:.2f} to {g[4]:.2f})")
