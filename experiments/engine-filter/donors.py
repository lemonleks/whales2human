#!/usr/bin/env python3
"""The known whales that are laid into the recordings of the test: python3 donors.py whales.csv > donors.txt

From the recordings of T-4255 and T-4607 with four microphones. For each recorder the recording in which version 4 has lines that four microphones back in the most half-minutes, without an engine by engine_filter.py; the eight recorders with the most. Needs the sound of these recordings (fetched one at a time, not kept).
truth.csv.gz (made by run_test.py) then holds the lines that both versions must find again.
"""
import collections, csv, gzip, sys
import run_test as T

if __name__ == "__main__":
    U = T.HERE.parent / "echo-version-4" / "new"; L = collections.defaultdict(set); F = {r["recording"]: r for r in csv.DictReader(gzip.open(U / "atlantic-recordings.csv.gz", "rt"))}
    for r in csv.DictReader(gzip.open(U / "atlantic-lines.csv.gz", "rt")):
        if r["finder"] == "new" and r["answer"] == "1": L[r["recording"]].add(r["mid"])
    T.H.load(); best = {}
    for k in sorted(L, key=lambda k: (-len(L[k]), k)):
        rec, stamp = k.rsplit("_", 1)
        if rec in best: continue
        X, sha = T.fetch(F[k]["file"]); assert sha == F[k]["sha256"]; n = len(T.H.filtered(T.curve(X))[3]); print(k, len(L[k]), "half-minutes,", n, "blocks with an engine", flush=True)
        if not n: best[rec] = dict(recorder=rec, recording=stamp, half_minutes=len(L[k]), file=F[k]["file"], sha256=sha)
        if len(best) == 8: break
    T.write(sys.argv[1], list(best.values()))
