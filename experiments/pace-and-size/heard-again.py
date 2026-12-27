"""Test 9 again, after the count: length and slow rows joined only where both tables give the same bearing to 0.1 degrees and each has it once. slow-heard.py took any one length within 3
degrees, which can be another whale. Found by our adviser

    python3 heard-again.py seen.csv inside.csv lots.csv slow-heard.csv"""

import csv
import importlib
import sys
from collections import Counter

import after as A
import numpy as np
from slow import LEAST

H = importlib.import_module("slow-heard")
key = lambda r: (r["recorder"], r["recording"], f"{float(r['bearing']):.1f}")
known = {}
for path in sys.argv[1:4]:
    for r, ok in A.paced(path):
        if ok:
            known.setdefault(key(r), set()).add(float(r["pulses"]))
heard = list(csv.DictReader(open(sys.argv[4])))
once = Counter(key(r) for r in heard)
rows = [(r["recorder"], r["recording"][:8], *known[k], float(r["slow_share"]) >= LEAST, int(r["usual"])) for r in heard if once[k := key(r)] == 1 and len(known.get(k, ())) == 1]
print(f"{len(rows)} times a whale was followed for 100 gaps or more and its length read. One animal can stand there many times")
draw = np.random.default_rng(1)
for place, recorders in H.PLACES.items():
    print(place)
    for name, keep in (("12.5 m or longer", lambda ms: ms >= H.LARGE), ("under 11 m", lambda ms: ms < H.SMALL)):
        k = [r for r in rows if r[0] in recorders and keep(r[2])]
        if not k:
            continue
        a = np.array([(r[3], r[4] == 2, r[4] == 0) for r in k], float)
        days = {}
        for r, x in zip(k, a):
            days.setdefault(r[:2], []).append(x)
        m = np.array([np.mean(d, axis=0) for d in days.values()])
        low, high = np.percentile([m[draw.integers(len(m), size=len(m))].mean(0) for _ in range(10000)], [2.5, 97.5], axis=0)
        print(f"   {name}: {len(k)} on {len(m)} days. Slow rows say male in {a[:, 0].mean():.0%}, each day once {m[:, 0].mean():.0%} ({low[0]:.0%} to {high[0]:.0%}). Usual gap 0.8 s or more in {a[:, 1].mean():.0%}, each day once {m[:, 1].mean():.0%}. 0.6 s or less in {a[:, 2].mean():.0%}, each day once {m[:, 2].mean():.0%} ({low[2]:.0%} to {high[2]:.0%})")

print("The same days: slow rows say male, large minus small, each day once")
for place, recorders in H.PLACES.items():
    days = {}
    for r in rows:
        if r[0] in recorders and (r[2] >= H.LARGE or r[2] < H.SMALL):
            days.setdefault(r[:2], ([], []))[int(r[2] < H.SMALL)].append(r[3])
    d = np.array([np.mean(large) - np.mean(small) for large, small in days.values() if large and small])
    low, high = np.percentile([d[draw.integers(len(d), size=len(d))].mean() for _ in range(10000)], [2.5, 97.5])
    print(f"   {place}: {len(d)} days, {100 * d.mean():+.1f} points ({100 * low:+.1f} to {100 * high:+.1f})")
