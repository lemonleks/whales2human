#!/usr/bin/env python3
"""The same reliability once more without the two recordings in which @lemonleks heard a propeller (#5228): VAC2019-510, 22 February 2020, 23:01 and 23 February, 00:01 UTC. Left out after the fact.

    python3 propeller.py > propeller.txt
"""
import sys
import right_line as x

A, B = x.UP / "echo-version-4" / "new", x.UP / "mended-finder" / "mended"; OUT = ("VAC2019-510_20200222T230", "VAC2019-510_20200223T000"); keep = lambda r: x.c4.place(r) in x.c4.VOTE and not r["recording"].startswith(OUT)
M = [r for r in x.rows(A / "atlantic-minutes.csv.gz") if float(r["ms"]) >= x.c4.EARLY and keep(r)]; E = x.echoes("version4"); a, b = (x.rows(k / "atlantic-lines.csv.gz") for k in (A, B)); T = {"version 3": [r for r in a if r["finder"] == "old" and keep(r)], "version 4": [r for r in a if r["finder"] == "new" and keep(r)], "mended": [r for r in b if r["finder"] == "new" and keep(r)]}
for n, R in T.items(): x.mark(M, x.lines(R, R[0]["finder"]), E, n)
print(f"{len({r['recording'] for r in a if r['recording'].startswith(OUT)})} recordings left out, {len(M)} minutes stay")
for n in ("version 4", "mended"):
    for s, k in (("old", "o"), ("right", "r")): q = x.equal(M, T, n, k); print(f" {n}, {s} rule: version 3 {x.c4.say(q[0])}, {n} {x.c4.say(q[1])}, difference {x.c4.say(q[2], True)}")
