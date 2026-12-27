"""How many hunts that one recorder has does its neighbour have, 281 m away? Autumn 2019, Blake Escarpment, after the counts

    python3 closing-in-faint/neighbours.py       in the folder experiments"""

import collections
import csv
import datetime as dt
import gzip
import pathlib

E = pathlib.Path("."); t0 = dt.datetime(2018, 1, 1); T = lambda s: (dt.datetime.strptime(s, "%Y%m%dT%H%M%SZ") - t0).total_seconds()
read = {(r["recorder"], r["recording"]) for f in ("closing-in", "closing-in-faint") for r in csv.DictReader(open(E / f / "tracks.csv")) if r["recorder"].startswith("BLE")}
lasts = {(rec, r["recording"]): float(r["seconds"]) for rec in ("BLE2018-384", "BLE2019-705") for r in csv.DictReader(gzip.open(E / f"whale-minutes/recordings/{rec}.csv.gz", "rt"))}
span = {rec: sorted((T(s) - (51 if rec == "BLE2018-384" else 0), T(s) - (51 if rec == "BLE2018-384" else 0) + lasts[rec, s], s) for r, s in read if r == rec) for rec in ("BLE2018-384", "BLE2019-705")}
joint = [(max(a, c), min(b, d), s, q) for a, b, s in span["BLE2018-384"] for c, d, q in span["BLE2019-705"] if min(b, d) > max(a, c)]
print(len(joint), "pairs of recordings read at both,", round(sum(b - a for a, b, *_ in joint) / 3600, 2), "h, dates", sorted({s[:8] for *_, s, q in joint}))
B = [r for f in ("closing-in", "closing-in-faint") for r in csv.DictReader(open(E / f / "buzzes.csv")) if r["recorder"].startswith("BLE")]
seen = set(); L = collections.defaultdict(list)
for r in B:
    if set(r["same_sound"].split()) & seen: continue
    seen.add(r["buzz"]); rec, s, sec, _ = r["buzz"].split("_"); L[rec].append((T(s) + float(sec) - (51 if rec == "BLE2018-384" else 0), r["reader_one"] + r["reader_two"], r))
inside = lambda t: any(a + 5 <= t <= b - 5 for a, b, *_ in joint)
one, two = ([x for x in L[rec] if inside(x[0])] for rec in ("BLE2018-384", "BLE2019-705"))
yes = lambda k: [x for x in k if x[1] == "BB"]
print("rows in joint time", len(one), len(two), "both yes", len(yes(one)), len(yes(two)))
def found(k, other, d=3): return [min(((abs(x[0] - y[0]), y) for y in other), key=lambda q: q[0], default=(9e9, None)) for x in k]
for name, a, b in (("of the first's BB", yes(one), two), ("of the second's BB", yes(two), one)):
    f = found(a, b); print(name, len(a), "| BB in the other", sum(d < 3 and y[1] == "BB" for d, y in f), "| any row in the other", sum(d < 3 for d, y in f), "| labels", collections.Counter(y[1] for d, y in f if d < 3))
for x, (d, y) in zip(yes(one), found(yes(one), two)): print(x[2]["buzz"], x[2]["db_over_noise"], x[2]["clicks"], "->", (y[2]["buzz"], y[1], y[2]["db_over_noise"], round(d, 1)) if d < 3 else "-")
