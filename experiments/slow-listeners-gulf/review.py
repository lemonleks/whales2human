"""Made after the review of #5253 by @DenisSergeevitch. No new score: how many directions are behind the 386 cases, and what the 15 degree rule does.

    python3 review.py            from cases.csv and the committed rows
    python3 review.py hash       streams the 216 recordings again, checks NOAA's MD5 and writes inputs.csv with paths, sizes and SHA-256"""
import csv
import gzip
import hashlib
import json
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

import gulf as G


def inputs():
    import urllib.request
    A = json.loads((G.NEAR / "arrays.json").read_text())
    M = {(r["recorder"], r["file"]): r for r in csv.DictReader(gzip.open(G.NEAR / "files.csv.gz", "rt"))}

    def one(k):
        name = f"{k[1]}.{A[k[0]]['kind']}"
        path = f"{A[k[0]]['folder']}/{name}"
        b = urllib.request.urlopen("https://storage.googleapis.com/noaa-passive-bioacoustic/" + path, timeout=120).read()
        assert hashlib.md5(b).hexdigest() == M[k[0], name]["md5"], path
        return *k, path, len(b), hashlib.sha256(b).hexdigest()

    with ThreadPoolExecutor(6) as p, open(G.HERE / "inputs.csv", "w") as f:
        f.write("recorder,recording,path,bytes,sha256\n")
        n = 0
        for r in p.map(one, sorted({x[:2] for x in G.listed()})):
            f.write(",".join(map(str, r)) + "\n")
            n += 1
    print(n, "recordings, MD5 as listed for T-2859")


def main():
    C, B = G.cases(), G.rows()
    d, week = np.array([c["after"] - c["before"] for c in C]), np.array([c["week"] for c in C])
    key = [(c["recorder"], c["recording"], c["bearing"]) for c in C]
    print(f"{len(C)} cases, {len(set(key))} directions in {len({k[:2] for k in key})} recordings, {len({k[0] for k in key})} deployments")
    off = np.array([min(abs(G.turn(float(c["bearing"]) - v["bearing"])) for v in B[c["recorder"], c["recording"]]) for c in C])
    for i in np.flatnonzero(off <= G.AWAY):
        print(f"  centre {off[i]:.1f} degrees from a row: {C[i]['recorder']} {C[i]['recording']} {C[i]['bearing']}, change {d[i]:+.3f}")
    ok, rng = off > G.AWAY, np.array(week)
    steady = np.array([float(c["scatter"]) < G.STEADY for c in C])
    beat = np.array([float(c["beat"] or 0) >= G.BEAT for c in C])
    first = np.array([key.index(k) == i for i, k in enumerate(key)])
    for name, keep in (("as scored, clicks within 15 degrees of a row taken out", np.ones(len(C), bool)), ("centres more than 15 degrees from every row", ok), ("each direction once, its first case", first), ("both", ok & first)):
        c = []
        for part, m in (("all", keep), ("steady row", keep & steady), ("listener with a beat", keep & beat)):
            s, q = G.interval(week[m], d[m])
            c.append(q)
            print(f"  {name + ', ' + part:78s} {s:+.4f} [{q[0]:+.3f}, {q[1]:+.3f}]  {m.sum()}")
        print("     ->", G.judge(c))
    place = lambda r: r.rstrip("ab").rstrip("0123456789")
    for name, u in (("deployments drawn", [c["recorder"] for c in C]), ("places drawn", [place(c["recorder"]) for c in C]), ("days drawn", [G.minute(c["recording"]) // 1440 for c in C])):
        s, q = G.interval(np.array(u), d)
        print(f"  {name:22s} {s:+.4f} [{q[0]:+.3f}, {q[1]:+.3f}]  {len(set(u))}")


if __name__ == "__main__":
    inputs() if sys.argv[1:] == ["hash"] else main()
