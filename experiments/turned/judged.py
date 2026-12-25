"""The judged tracks as one small table, for others who check the count.    python3 judged.py > judged.csv

Every lonely track with one whale on its bearing, cut by time and by loudness. read: how the two parts are read, "not clear" if one of them has no clear spacing.
quick_share: share of the gaps between clicks below 0.3 s, the rule is below 5%. peaks: place in ms / height."""
import csv
import gzip
import sys

import turned as T

names = [n for n in T.W.PACE if n != "2022"]
D, free, few, P = T.table(names)
share = {(r["season"], r["recording"], r["whale"]): r[T.SHORT] for r in csv.DictReader(open(T.HERE / "gaps.csv"))}
raw = {}
for r in csv.DictReader(gzip.open(T.HERE / "parts.csv.gz", "rt")):
    raw.setdefault(((r["season"], r["recording"], r["whale"]), r["split"]), []).append(r)
w = csv.writer(sys.stdout, lineterminator="\n")
w.writerow("season recording whale clicks quick_share split read spacing_first spacing_second peaks_first peaks_second".split())
for k in P:
    if free[k][0] and few[k]:
        for split in ("time", "loudness"):
            a, b = P[k][split]
            x = T.kind(a[0], b[0])
            f = lambda p: "" if p[0] != p[0] else f"{p[0]:.3f}"
            u, v = raw[k, split]
            w.writerow([*k, u["clicks"], share[k], split, {None: "not clear", 1: "one", 0: "neither", -1: "two"}[x], f(T.best(a[0])), f(T.best(b[0])), u["peaks"], v["peaks"]])
