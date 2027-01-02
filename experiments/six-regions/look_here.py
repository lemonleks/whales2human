#!/usr/bin/env python3
"""A quick look at six regions where our echo tools have never been: in which recordings does a sperm whale click? look.md has the rule in words.

    python3 look_here.py list files.csv                           the recordings that are looked at, from the archive's list
    python3 look_here.py read files.csv looked.csv [PROCESSES]    four pieces of 2.5 MB of each: clicks and their rhythm in one reading
    python3 look_here.py count looked.csv

The rule for a click and for a row are those of ../california-four/look.py and rhythm.py, unchanged.
"""
import csv, json, pathlib, re, sys, time, urllib.parse, urllib.request
from collections import Counter, defaultdict
from multiprocessing import get_context
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
for q in ("rocky-islands", "california-four"): sys.path.insert(1, str(HERE.parent / q))
import look, rhythm
API = "https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?"


def deployments(): return list(csv.DictReader(open(HERE / "recorders.csv")))
def when(f): m = re.findall(r"_(\d{6})_(\d{6})", f.rsplit("/", 1)[-1])[-1]; return m[0] + m[1]


def files(folder):
    o, page = [], ""
    while True:
        q = json.load(urllib.request.urlopen(API + urllib.parse.urlencode(dict(prefix=folder, fields="items(name,size,md5Hash),nextPageToken", maxResults=1000, **({"pageToken": page} if page else {}))), timeout=90))
        o += [(f["name"], f["size"], f["md5Hash"]) for f in q.get("items", []) if f["name"].endswith(".x.flac")]; page = q.get("nextPageToken")
        if not page: return sorted((f for f in o if when(f[0])[:2] != "00"), key=lambda f: when(f[0]))     # one recorder's clock began in the year 2000


def one(r):
    import islands, whale as w
    w.BUCKET = "https://storage.googleapis.com/noaa-passive-bioacoustic/"; name, size = r["file"], int(r["bytes"]); N, S, K = [], [], []
    try:
        for q in look.PLACES:
            at = int(size * q) - look.PIECE // 2; x, t0 = w.decode(w.fetch(name, max(0, at), min(size, at + look.PIECE)), name, at <= 0)
            if len(x) < w.FS: N.append(0); S.append(0); K.append(("neither", 0, "", "")); continue
            z = w.clicks(x); t = z["t"] + t0; n = len(t); a = look.whale_like(t, z["s"], z["k"]) if n else []; N.append(len(a)); S.append(len({int(v - t0) for v in a}))
            if n: p = 10 ** (z["k"] / 10); c = t[~look.burst(t) & (10 * np.log10(p[:, :3].sum(1) / p[:, 4:].sum(1)) > look.LOW) & (z["s"] >= look.LOUD)]
            else: c = t
            K.append(rhythm.kind(c) if len(c) >= 4 else ("neither", 0, "", ""))
    except Exception as e: return dict(r, clicks="", seconds="", kinds="", rows="", gaps_s="", change_ms="", kind="", why=type(e).__name__)
    enough = any(min(a, b) >= look.LEAST for a, b in zip(N, S)); best = max((k[0] for k in K), key=("neither", "machine", "whale").index)
    return dict(r, clicks=" ".join(map(str, N)), seconds=" ".join(map(str, S)), kinds=" ".join(k[0][0] for k in K), rows=" ".join(str(k[1]) for k in K), gaps_s=" ".join(str(k[2]) or "-" for k in K), change_ms=" ".join(str(k[3]) or "-" for k in K), kind=best if enough else "none", why="")


def read(table, out, processes=8):
    import islands, whale as w
    R = list(csv.DictReader(open(table))); t = time.time(); w.clicks(np.random.default_rng(0).normal(size=w.FS * 2).astype("f4") * 1e-3); O = []
    with get_context("fork").Pool(int(processes)) as p:
        for i, r in enumerate(p.imap(one, R, 4), 1):
            O.append(r)
            if i % 250 == 0: print(i, "of", len(R), round(time.time() - t), "s", Counter((q["region"], q["kind"]) for q in O if q["kind"] == "whale"), flush=True)
    look.write(out, O)


def count(table):
    R = list(csv.DictReader(open(table))); G = defaultdict(list); [G[r["region"], r["deployment"]].append(r) for r in R]; G.update({(k, "all"): [r for r in R if r["region"] == k] for k in {r["region"] for r in R}})
    for (g, d), q in sorted(G.items()): w = [r for r in q if r["kind"] == "whale"]; print(f"{g:18s} {d:14s} {len(q):5d} looked at, {sum(r['why'] != '' for r in q):2d} not read, clicks enough in {sum(r['kind'] in ('whale', 'machine', 'neither') for r in q):4d}: a whale's rhythm {len(w):3d} on {len({when(r['file'])[:6] for r in w}):3d} days, an exact clock {sum(r['kind'] == 'machine' for r in q):3d}")


if __name__ == "__main__":
    what, *a = sys.argv[1:]
    if what == "list": look.write(a[0], [dict(region=d["region"], deployment=d["deployment"], file=f, bytes=b, md5=m) for d in deployments() for f, b, m in files(d["folder"])[::int(d["every"])]])
    else: dict(read=read, count=count)[what](*a)
