"""Second program for the lifts: own reading of the files, tallies per ship-day instead of a pair table.

python3 -I check.py DATA_FOLDER            shares no code with pairs.py and score.py
"""
import sys
from collections import defaultdict
from datetime import date

import numpy as np

R = sys.argv[1].rstrip("/") + "/"


def table(p):
    with open(R + p, encoding="utf8") as f:
        head = f.readline().rstrip("\n").split("\t")
        for x in f:
            yield dict(zip(head, x.rstrip("\n").split("\t")))


def when(r):
    try:
        return date(int(r["Year"]), int(r["Month"]), int(r["Day"])).toordinal()
    except ValueError:
        return None


written = {}
for p in ("MauryLogbookData/maury_download_20180104.txt", "CoMLLogbookData/coml_locations_download_20180104.txt"):
    for r in table(p):
        written.setdefault((r["VoyageID"], when(r)), r["PosType"][:1])
place, whales = {}, defaultdict(set)
for r in table("AmericanOffshoreWhalingLogbookData/aowl/AmericanOffshoreWhalingLogbookData/aowl_20250916.txt"):
    if r["Source"] in ("Maury", "CoML"):
        k = (r["VoyageID"], when(r))
        place.setdefault(k, (float(r["Lat"]), float(r["Lon"])))
        if r["Encounter"] in ("Sight", "Strike"):
            whales[k].add(r["Species"])
byday = defaultdict(list)
for (v, d), (la, lo) in place.items():
    if written.get((v, d)) == "L" and -50 <= la <= 50:
        byday[d].append((v, la, lo, "Sperm" in whales[v, d]))
print("ship-days", sum(map(len, byday.values())), "with sperm whales", sum(x[3] for v in byday.values() for x in v))
met = defaultdict(set)
for r in table("CoMLLogbookData/coml_spoken_download_20180104.txt"):
    if r["VIDSpo"] and when(r):
        met[frozenset((r["VoyageID"], r["VIDSpo"]))].add(when(r))


def apart(p, q):
    dl = abs(p[2] - q[2]); dl = min(dl, 360 - dl)
    return abs(p[1] - q[1]) * 111.2, dl * 111.2 * np.cos(np.radians((p[1] + q[1]) / 2))


side = defaultdict(int)
for v in byday.values():
    for i, p in enumerate(v):
        for q in v[i + 1:]:
            if abs(p[1] - q[1]) < .02 and max(apart(p, q)) < 2:
                side[frozenset((p[0], q[0]))] += 1
side = {k for k, n in side.items() if n >= 5}
arr = {d: (np.array([x[1] for x in v]), np.array([x[2] for x in v]), np.array([x[3] for x in v]), [x[0] for x in v])
       for d, v in byday.items()}
WINDOWS = {"same day": [-1, 0, 1], "month": [s * k for k in range(20, 41) for s in (-1, 1)],
           "years": [s * 730 + k for s in (-1, 1) for k in range(-20, 21)]}
BANDS = {"near": (0, 50), "far": (100, 200)}
tally = {(b, w): [] for b in BANDS for w in WINDOWS}      # per ship-day: partners, partners with sperm whales
own = []
for d, (la, lo, s, ship) in arr.items():
    own.extend(s)
    got = {k: np.zeros((len(s), 2)) for k in tally}
    for w, lags in WINDOWS.items():
        for k in lags:
            if d + k not in arr:
                continue
            la2, lo2, s2, ship2 = arr[d + k]
            ns = abs(la[:, None] - la2) * 111.2
            dl = abs(lo[:, None] - lo2); dl = np.minimum(dl, 360 - dl)
            ok = dl * 111.2 * np.cos(np.radians((la[:, None] + la2) / 2)) < 150
            for i, j in zip(*np.nonzero(ok & (ns < 200))):
                a, b = ship[i], ship2[j]
                if a == b:
                    continue
                pr = frozenset((a, b))
                if pr in side or (abs(k) <= 3 and pr in met and
                                  any(abs(d - m) <= 3 or abs(d + k - m) <= 3 for m in met[pr])):
                    continue
                for n, (x, y) in BANDS.items():
                    if x <= ns[i, j] < y:
                        got[n, w][i] += (1, s2[j])
    for k in tally:
        tally[k].append(got[k])
own = np.array(own, float)
tally = {k: np.concatenate(v) for k, v in tally.items()}


def lift(b, w, base):
    one, two = tally[b, w], tally[b, base]
    ok = (one[:, 0] > 0) & (two[:, 0] > 0)
    seen, due = one[ok, 1], one[ok, 0] * two[ok, 1] / two[ok, 0]
    m, e = (own[ok] * seen).sum(), (own[ok] * due).sum()
    return f"{b} {w} over {base}: met {m:.0f} expected {e * seen.sum() / due.sum():.1f} lift {m / e / (seen.sum() / due.sum()):.4f}"


for a in (("near", "same day", "month"), ("far", "same day", "month"), ("near", "same day", "years"), ("near", "month", "years")):
    print(lift(*a))
