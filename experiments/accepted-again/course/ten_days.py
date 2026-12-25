"""List for sensitivity S5: every recording of ten station-days of AMAR705.

    python ten_days.py CLICK_DIR GEOMETRY.json ALL.csv OUT.csv

Five days with most pairs, five drawn with seed 5 from the other dates of the
published list. ALL.csv comes from listing.py. Counts of pairs only.
"""
import collections, csv, json, pathlib, sys
import numpy as np
import geometry as G, trains as T

clicks, geometry, everything, out = sys.argv[1:]
tables = G.read(clicks, "AMAR705")
trains, _ = T.collect(tables, np.array(json.loads(pathlib.Path(geometry).read_text())["A"]))
rows, _ = T.pairs_of(trains)
many = collections.Counter(trains[int(i)]["day"].split(".")[1] for i in rows[:, 0])
most = [d for d, _ in sorted(many.items(), key=lambda x: (-x[1], x[0]))[:5]]
rest = sorted({n.split(".")[1][:8] for n in tables} - set(most))
drawn = sorted(np.random.default_rng(5).choice(rest, 5, replace=False).tolist())
print("most pairs:", ",".join(most)); print("drawn:", ",".join(drawn))
use = [r for r in csv.DictReader(open(everything)) if r["file"].split(".")[-2][:8] in most + drawn]
with open(out, "w", newline="") as f:
    w = csv.DictWriter(f, use[0].keys(), lineterminator="\n"); w.writeheader(); w.writerows(use)
print(len(use), "recordings,", round(sum(int(r["bytes"]) for r in use) / 1e9, 1), "GB")
