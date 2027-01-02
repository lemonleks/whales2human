#!/usr/bin/env python3
"""Reads each recording of the test once and hears it with version 3 and with the newest version of the echo tools.

    python3 read_here.py LIST OUT [PROCESSES]        python3 read_here.py tables OUT FOLDER

old   version 3 (T-4244)
new   the mended version 4 as in T-5021 (../california-four/read_both.py), with one more mend: wide_ticks.py of T-5337, for the recorder ticks that spoiled T-5021
Beside each line stands what the judge needs: follow and twice (../california-four/louder_too.py), the same 73 ms later, and the ship check of ../california-four/ship_rows.py for its half-minute: sounds in the 30 s, strength and step of the best row of equal steps, strength after the sounds were moved by lot.
"""
import csv, json, pathlib, sys, time
from multiprocessing import get_context
import numpy as np
import places_six
import read_both as b, no_ticks, wide_ticks, no_beat, louder_too, ship_rows, finder4, take_out4

no_ticks.ticks = wide_ticks.ticks
r = b.r; LOOK, ISLAND, FINDER = b.MENDED; SAID = []
COLUMNS = "sounds follow wrong twice wrong_twice in_30s row step_ms by_lot".split()


def look(z, seed):
    L, S, V = LOOK(z, seed)
    if any(L.values()):
        y = finder4.sounds(z); T = no_ticks.sounds(z)["t"]; seen = {}
        for k in r.SETS:
            for u in L[k]:
                m = round(u[0], 1)
                if m not in seen:
                    t = T[(T >= m - ship_rows.HALF) & (T < m + ship_rows.HALF)]; seen[m] = [len(t), *(ship_rows.row(t) if len(t) >= ship_rows.FEW else (None, None)), ship_rows.row(ship_rows.moved(t))[0] if len(t) >= ship_rows.FEW else None]
                f = [louder_too.follow(y["t"], y["s"], z["L"], r.l.FB, u[0], u[1] + d, u[2]) for d in (0, louder_too.FAR)]; w = [no_beat.twice(y["t"], y["s"], z["L"], r.l.FB, u[0], u[1] + d, u[2]) for d in (0, louder_too.FAR)]
                SAID.append([f[0][0], f[0][1], f[1][1], *w, *seen[m]])
    return L, S, V


def one(j):
    row, out = j; r.look, take_out4.finder4 = look, FINDER; SAID.clear(); said = ISLAND((row, out)); f = pathlib.Path(out) / f"i_p_{row['deployment']}_{r.w.stamp(row['file'])}.json"; n = json.loads(f.read_text())
    if "said" not in n and "lines" in n: assert len(SAID) == len(n["lines"]), (len(SAID), len(n["lines"])); n["said"] = [list(v) for v in SAID]; f.write_text(json.dumps(n, default=float))
    return said


def tables(out, folder):
    p = pathlib.Path(folder); p.mkdir(parents=True, exist_ok=True); r.tables(out, str(p)); N = [json.loads(f.read_text()) for f in sorted(pathlib.Path(out).glob("i_*.json"))]
    r.write(p / "islands-said.csv.gz", ["recording", *"finder piece mid ms way score".split(), *COLUMNS], [[n["recording"], *v, *(None if x is None else round(x, 3) for x in q)] for n in N if "said" in n for v, q in zip(n["lines"], n["said"])])


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "tables": tables(*a[1:3]); sys.exit()
    w = r.w; w.PREFIX, w.BUCKET = b.places_here.ISLANDS; r.r4.load(); w.PREFIX, w.BUCKET = b.places_here.HERE_; w.HEAD.clear(); w.LINE.clear(); pathlib.Path(a[1]).mkdir(parents=True, exist_ok=True); J = [(q, a[1]) for q in csv.DictReader(open(a[0]))]; t = time.time()
    with get_context("fork").Pool(int(a[2]) if a[2:] else 4, maxtasksperchild=4) as p:
        for i, s in enumerate(p.imap_unordered(one, J, 1), 1): print(i, "of", len(J), s, "|", round(time.time() - t), "s in all", flush=True)
