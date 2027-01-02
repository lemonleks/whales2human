#!/usr/bin/env python3
"""Step 2 once more, click by click, so that the half-minutes of ships can be left out as plan.md says. Made after the count, because count_six.py had forgotten this in step 2.

    python3 clean_again.py read test.csv FOLDER PARTS [PROCESSES]      reads the same piece of each recording again and cleans it with version 3 and with the newest version, with the settings of read_here.py
    python3 clean_again.py table PARTS clicks.csv.gz

FOLDER: the tables of read_here.py. They say which piece was cleaned and which lines it has, which of these are confirmed and which stand in a half-minute with a row of equal steps.
One line for each click of 18 dB or more: ms from the beginning of the piece, dB over the noise, and as 0 or 1:
ship   in a half-minute with a line that count_six.py leaves out as a ship's (15 s on each side of its middle)
line   it stands where a confirmed line, outside of these half-minutes, expects the echo of another click (behind() of ../echo-steps/fainter.py); later: 40 ms later; any: at any line of either version, confirmed or not, ship or not
chance at how many of eight delays 16 to 40 ms aside it would stand there, too
old, new   it is gone after the cleaning by version 3, by the newest version
A recording whose lines all stand in half-minutes of ships is not cleaned again, it has nothing to say here.
"""
import csv, gzip, json, pathlib, sys, time
from multiprocessing import get_context
import numpy as np
import places_six
import read_here as h, read41, take_out4, count_six as c

r = h.r; w = r.w; NAMES = "ms db ship line later any chance old new".split()


def piece(row, i, sha):
    """The sound of piece i of the recording, as read4.py cuts it, and when it begins."""
    data, got, sha_ = r.rh.fetch(row["file"], int(row["bytes"])); assert sha_ == sha, "another file"; view = memoryview(data); w.HEAD.clear(); far = w.fetch; w.fetch = lambda q, a, b: bytes(view[a:b]); k = 0
    try:
        n = w.length(row["file"])
        for a, b, late in r.runs(row["file"]):
            for s in np.arange(a, min(b, n) - 20, r.rs.PIECE):
                if k == i: x, t0 = r.rh.cut(row["file"], int(row["bytes"]), s, min(s + r.rs.PIECE, b, n)); return x, t0 + late
                k += 1
    finally: w.fetch = far; view.release()


def one(j):
    row, name, i, sha, lines, out = j; f = pathlib.Path(out) / (name + ".json"); t9 = time.time()
    if f.exists(): return name + " is there"
    x, t0 = piece(row, i, sha); read41.NOW[0] = f"i_{name}_00"; take_out4.finder4 = h.FINDER; z = w.clicks(x); t, s = z["t"], z["s"]
    L = [(float(q["mid"]) - t0, float(q["ms"]), float(q["way"]), float(q["score"]), c.ship(q), c.c.sure(q)) for q in lines]; ship = np.zeros(len(t), bool)
    for q in L:
        if q[4]: ship |= (t >= q[0] - 15) & (t < q[0] + 15)
    good = [q[:4] for q in L if q[5] and not q[4]]; at = lambda K, d=0.: r.fa.behind(z, K, d) if K else np.zeros(len(t), bool); gone = [~r.still(t, np.ones(len(t), bool), way(x)[0]) for way in (r.old_way, r.new_way)]
    o = [np.round(1e3 * t, 1), np.round(s.astype(float), 1), ship, at(good), at(good, 40.), at([q[:4] for q in L]), sum(at(good, d).astype(int) for d in r.fa.ASIDE), *gone]; k = s >= 18
    f.write_text(json.dumps({n: [float(v) if n in ("ms", "db") else int(v) for v in q[k]] for n, q in zip(NAMES, o)})); return f"{name} {k.sum()} clicks {time.time() - t9:.0f} s"


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "table":
        P = sorted(pathlib.Path(a[1]).glob("*.json"))
        with gzip.GzipFile(a[2], "wb", mtime=0) as o:
            o.write(("recording," + ",".join(NAMES) + "\n").encode())
            for f in P: q = json.loads(f.read_text()); [o.write((f.stem + "," + ",".join(f"{v:g}" if n == "db" else f"{v:.1f}" if n == "ms" else str(v) for n, v in zip(NAMES, l)) + "\n").encode()) for l in zip(*(q[n] for n in NAMES))]
        sys.exit()
    w.PREFIX, w.BUCKET = h.b.places_here.HERE_; w.HEAD.clear(); w.LINE.clear(); F = pathlib.Path(a[2]); pathlib.Path(a[3]).mkdir(parents=True, exist_ok=True); name = lambda q: "p_" + q["deployment"] + "_" + w.stamp(q["file"]); T = {name(q): q for q in csv.DictReader(open(a[1])) if q["kind"] == "whales"}; table = c.c.table; sha = {q["recording"]: q["sha256"] for q in table(F / "islands-recordings.csv.gz")}; S = table(F / "islands-said.csv.gz"); J = []
    for q in table(F / "islands-cleaned.csv.gz"):
        V = {k: [v for v in S if v["recording"] == q["recording"] and v["piece"] == q["piece"] and v["finder"] == k] for k in ("old", "new")}; four = lambda v: tuple(float(v[k]) for k in ("mid", "ms", "way", "score")); L = V["old"] + [v for v in V["new"] if r.union([four(u) for u in V["old"]], [four(v)])[-1] == four(v)]      # both versions together, a line that both have only once, as read4.py does
        if q["recording"] in T: J.append((T[q["recording"]], q["recording"], int(q["piece"]), sha[q["recording"]], L, a[3])) if not all(c.ship(v) for v in L) else print(q["recording"], "has only half-minutes of ships")
    J.sort(key=lambda j: -len(j[4])); t = time.time(); print(len(J), flush=True)
    with get_context("fork").Pool(int(a[4]) if a[4:] else 4, maxtasksperchild=4) as p:
        for i, s in enumerate(p.imap_unordered(one, J, 1), 1): print(i, "of", len(J), s, "|", round(time.time() - t), "s in all", flush=True)
