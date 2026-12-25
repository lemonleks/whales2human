#!/usr/bin/env python3
"""Recount without heard.py: own reader (zip and XML), full least squares with dive constants. Then checks after the score.

python3 check.py Blainvilles_per_min.xlsx      needs numpy only
"""
import re, sys, zipfile
from xml.etree import ElementTree as ET
import numpy as np

z = zipfile.ZipFile(sys.argv[1])
ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
words = ["".join(t.text or "" for t in s.iter(ns + "t")) for s in ET.fromstring(z.read("xl/sharedStrings.xml"))]
sheet = next(n for n in z.namelist() if n.startswith("xl/worksheets/sheet"))
table, dive = [], None
for row in list(ET.fromstring(z.read(sheet)).iter(ns + "row"))[1:]:
    c = {}
    for x in row:
        v = x.find(ns + "v")
        if v is not None:
            c[re.match("[A-Z]+", x.get("r"))[0]] = words[int(v.text)] if x.get("t") == "s" else v.text
    dive = c.get("B", dive)
    table.append([dive] + [float(c[k]) for k in "CDEFGH"])
names = list(dict.fromkeys(r[0] for r in table))
minute = {(r[0], int(r[1])): dict(n=r[2] - 1, level=r[3], pauses=r[4], pause=r[5], depth=r[6]) for r in table}
length = {d: max(m for a, m in minute if a == d) for d in names}


def fit(target, cue, stage=True, only=None, ahead=1):
    X, y, g = [], [], []
    for d in names:
        if only and not only(d):
            continue
        for m in range(2, length[d] - 1):
            if (d, m + ahead) not in minute or (ahead > 1 and m + ahead >= length[d]):
                continue
            now, old, new = minute[d, m], minute[d, m - 1], minute[d, m + ahead]
            s = m / length[d]
            X.append([cue(d, m), now["pause"], old["pause"], now["depth"], now["depth"] - old["depth"], now["level"],
                      old["level"]] + ([s, s * s] if stage else []) + [float(d == e) for e in names])
            y.append(new[target] - (now["depth"] if target == "depth" else 0)); g.append(d)
    X, y, g = np.array(X), np.array(y), np.array(g)
    sd = np.sqrt(np.mean([(v - y[g == e].mean()) ** 2 for v, e in zip(y, g)]))
    b = np.linalg.lstsq(X, y / sd, rcond=None)[0]
    return b[0], len(y), sd


count = lambda d, m: minute[d, m]["n"]
for t in ("pause", "depth", "level"):
    b, n, sd = fit(t, count)
    print(f"{t:6} {b:+.3f} SD per whale, {n} minutes, 1 SD = {sd:.2f}")
print("\nAfter the score, no verdict")
tests = {
    "nobody else heard, against somebody": lambda d, m: float(minute[d, m]["n"] == 0),
    "change of the count from the minute before": lambda d, m: minute[d, m]["n"] - minute[d, m - 1]["n"],
    "mean count of two minutes": lambda d, m: (minute[d, m]["n"] + minute[d, m - 1]["n"]) / 2,
}
for name, cue in tests.items():
    print(f"{name:44}", "  ".join(f"{t} {fit(t, cue)[0]:+.3f}" for t in ("pause", "depth", "level")))
print(f"{'without the stage of the hunt':44}", "  ".join(f"{t} {fit(t, count, stage=False)[0]:+.3f}" for t in ("pause", "depth", "level")))
print(f"{'two minutes ahead':44}", "  ".join(f"{t} {fit(t, count, ahead=2)[0]:+.3f}" for t in ("pause", "depth", "level")))
print(f"{'number of pauses instead of their length':44}", f"pauses {fit('pauses', count)[0]:+.3f}")
