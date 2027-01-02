#!/usr/bin/env python3
"""When did each known whale click, and how late did its echo come? The four microphones' own list, which the first tables kept only as one middle value for each minute.

    python3 echo_times.py four OUT [PROCESSES]        the 305 recordings of T-4255 (../one-against-four/new)
    python3 echo_times.py version4 OUT [PROCESSES]    the 205 US Atlantic recordings of T-4607 (../echo-version-4/new)
    python3 echo_times.py table four|version4 OUT     writes four.csv.gz or version4.csv.gz here, and checks it

Only recordings with a known whale in our tables are read, from NOAA's public archive, and they are not kept. The judge is ../one-against-four/judge.py, unchanged. No finder runs here.
Each file must have the SHA-256 of our tables. The check: from the new list the middle delay and the number of echoes of every whale in every minute are made again, and must be those of the old tables.
"""
import csv, gzip, hashlib, io, pathlib, sys, time
from multiprocessing import get_context
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent; UP = HERE.parent; sys.path.insert(1, str(UP / "one-against-four"))


def rows(p): p = str(p); return list(csv.DictReader(gzip.open(p, "rt") if p.endswith(".gz") else open(p)))


def tables(which):
    """-> recordings and minutes, with one name for a recording in both"""
    if which == "four": F = UP / "one-against-four" / "new"; R, M = rows(F / "recordings.csv"), rows(F / "minutes.csv"); [r.update(recording=f"{r['recorder']}_{r['stamp']}") for r in R + M]
    else: F = UP / "echo-version-4" / "new"; R, M = rows(F / "atlantic-recordings.csv.gz"), rows(F / "atlantic-minutes.csv.gz")
    known = {m["recording"] for m in M}; return [r for r in R if r["recording"] in known], M


def one(j):
    import read_four as r4, judge, soundfile as sf
    r, out = j; path = pathlib.Path(out) / (r["recording"] + ".npz")
    if path.exists(): return r["recording"] + " is there"
    t = time.time(); data = r4.fetch(r["file"]); assert hashlib.sha256(data).hexdigest() == r["sha256"], r["recording"]
    X, fs = sf.read(io.BytesIO(data), dtype="float32", always_2d=True); assert fs == r4.FS4 and X.shape[1] == 4; h = judge.hear(X.T.copy(), *r["recording"].rsplit("_", 1)); k = h["paired"]
    np.savez(path, whale=h["who"][k], t=h["direct"][k], ms=1e3 * h["lag"][k]); return f"{r['recording']} {k.sum()} echoes {time.time() - t:.0f} s"


def table(which, out):
    R, M = tables(which); by, wrong = {}, 0
    with gzip.GzipFile(HERE / f"{which}.csv.gz", "wb", 9, mtime=0) as f:
        f.write(b"recording,whale,t,ms\n")
        for r in sorted(R, key=lambda r: r["recording"]):
            z = np.load(pathlib.Path(out) / (r["recording"] + ".npz")); by[r["recording"]] = z["whale"], z["t"], z["ms"]
            for w, t, ms in zip(*by[r["recording"]]): f.write(f"{r['recording']},{w},{t:.4f},{ms:.3f}\n".encode())
    for m in M: w, t, ms = by[m["recording"]]; k = (w == int(m["whale"])) & (np.abs(t - float(m["mid"])) < 30); wrong += k.sum() != int(m["pairs"]) or abs(np.median(ms[k]) - float(m["ms"])) > .051
    print(f"{which}: {len(R)} recordings, {sum(len(v[0]) for v in by.values())} echoes; {len(M)} whale-minutes made again, {wrong} differ from the old table")


if __name__ == "__main__":
    if sys.argv[1] == "table": table(*sys.argv[2:])
    else:
        out = pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); J = [(r, out) for r in tables(sys.argv[1])[0]]
        with get_context("fork").Pool(int((sys.argv[3:] or [4])[0]), maxtasksperchild=8) as pool:
            for i, s in enumerate(pool.imap_unordered(one, J), 1): print(i, "of", len(J), s, flush=True)
