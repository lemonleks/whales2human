#!/usr/bin/env python3
"""The second look, with the sound of the clicks: look.md, "The first rule was too easy".

    python3 look_again.py enough looked.csv again_files.csv        the recordings that had clicks enough by the first rule
    python3 look_again.py more again_files.csv more_files.csv REGION=EVERY ...      more recordings of a region, none of those in files.csv
    python3 look_again.py read LIST OUT [PROCESSES]
    python3 look_again.py count OUT [OUT ...]

For every click that the first rule counted: the energy of 5 ms around it, over the median of the piece, in the bands .5 to 3, 3 to 6, 6 to 14, 14 to 25 and 30 to 60 kHz. A click SOUNDS LIKE A WHALE if it stands MID dB or more over the noise from 6 to 14 kHz, and no less there than from .5 to 3 kHz. A knock on the mooring or a ship's propeller is strongest below 3 kHz.
Only these clicks are then counted, and only among them the rhythm is asked (rhythm.py).
A piece is a whale's if at least SHARE of its loud low clicks sound like a whale and if there are no more than MOST of them. Steady knocks and dense noise, up to 100 a second, hold some clicks that pass by chance.
Limits chosen on known_files.csv (95 recordings with whales at places where our tools had been) and on pictures of 60 recordings of this look.
"""
import csv, sys, time
from collections import Counter, defaultdict
from multiprocessing import get_context
import numpy as np
import look_here as h, look, rhythm

SHARE, MOST = .5, 250
BANDS, MID, LONG = ((500, 3000), (3000, 6000), (6000, 14000), (14000, 25000), (30000, 60000)), 10., 1024


def over(x, t, fs):
    """Energy of each click in the five bands, dB over the median of 600 places of the piece."""
    f = np.fft.rfftfreq(LONG, 1 / fs); W = np.hanning(LONG).astype("f4"); cut = lambda i: np.abs(np.fft.rfft(x[i[:, None] + np.arange(LONG)] * W, axis=1)) ** 2
    N = np.median(cut(np.linspace(0, len(x) - LONG - 1, 600).astype(int)), 0); S = cut(np.clip((t * fs).astype(int) - 400, 0, len(x) - LONG - 1)); return np.stack([10 * np.log10(np.maximum(S[:, (f >= a) & (f < b)].sum(1) / max(N[(f >= a) & (f < b)].sum(), 1e-20), 1e-3)) for a, b in BANDS], 1)


def one(r):
    import islands, whale as w
    w.BUCKET = "https://storage.googleapis.com/noaa-passive-bioacoustic/"; name, size = r["file"], int(r["bytes"]); o = defaultdict(list); r = {k: r[k] for k in ("region", "deployment", "file", "bytes", "md5")}
    try:
        for q in look.PLACES:
            at = int(size * q) - look.PIECE // 2; x, t0 = w.decode(w.fetch(name, max(0, at), min(size, at + look.PIECE)), name, at <= 0); t, b = np.zeros(0), np.zeros((0, 5))
            if len(x) >= w.FS:
                z = w.clicks(x)
                if len(z["t"]): p = 10 ** (z["k"] / 10); t = z["t"][~look.burst(z["t"] + t0) & (10 * np.log10(p[:, :3].sum(1) / p[:, 4:].sum(1)) > look.LOW) & (z["s"] >= look.LOUD)]; b = over(x, t, w.FS) if len(t) else b
            ok = (b[:, 2] >= MID) & (b[:, 2] >= b[:, 0]); a = t[ok]; k = rhythm.kind(a) if len(a) >= 4 else ("neither", 0, "", "")
            o["clicks"].append(len(t)); o["whale_clicks"].append(int(ok.sum())); o["seconds"].append(len({int(v) for v in a})); o["kinds"].append(k[0][0]); o["rows"].append(k[1]); o["gaps_s"].append(str(k[2]) or "-"); o["bands"].append("/".join(f"{v:.0f}" for v in np.median(b, 0)) if len(t) else "-")
    except Exception as e: return dict(r, **{k: "" for k in "clicks whale_clicks seconds kinds rows gaps_s bands kind".split()}, why=type(e).__name__)
    enough = [i for i in range(len(o["kinds"])) if min(o["whale_clicks"][i], o["seconds"][i]) >= look.LEAST and o["whale_clicks"][i] >= SHARE * o["clicks"][i] and o["clicks"][i] <= MOST]; kind = max((o["kinds"][i] for i in enough), key="nmw".index) if enough else ""
    return dict(r, **{k: " ".join(map(str, v)) for k, v in o.items()}, kind=dict(w="whale", m="machine", n="neither").get(kind, "none"), why="")


def read(table, out, processes=8):
    import islands, whale as w
    R = list(csv.DictReader(open(table))); t = time.time(); w.clicks(np.random.default_rng(0).normal(size=w.FS * 2).astype("f4") * 1e-3); O = []
    with get_context("fork").Pool(int(processes)) as p:
        for i, r in enumerate(p.imap(one, R, 4), 1):
            O.append(r)
            if i % 250 == 0: print(i, "of", len(R), round(time.time() - t), "s", dict(Counter(q["region"] for q in O if q["kind"] == "whale")), flush=True)
    look.write(out, O)


def count(*tables):
    G = defaultdict(list)
    for r in (r for t in tables for r in csv.DictReader(open(t))): G[r["region"], r["deployment"]].append(r); G[r["region"], "all"].append(r)
    for (g, d), q in sorted(G.items()): w = [r for r in q if r["kind"] == "whale"]; print(f"{g:15s} {d:14s} {len(q):5d} looked at again, {sum(r['why'] != '' for r in q)} not read; a whale's sound and rhythm in {len(w):3d} on {len({h.when(r['file'])[:6] for r in w}):3d} days; a whale's sound alone in {sum(r['kind'] == 'neither' for r in q):3d}, an exact clock {sum(r['kind'] == 'machine' for r in q)}")


if __name__ == "__main__":
    what, *a = sys.argv[1:]
    if what == "enough": look.write(a[1], [{k: r[k] for k in ("region", "deployment", "file", "bytes", "md5")} for r in csv.DictReader(open(a[0])) if r["kind"] in ("whale", "machine", "neither")])
    elif what == "more":
        every = dict(q.split("=") for q in a[2:]); D = [d for d in h.deployments() if d["region"] in every]; look.write(a[1], [dict(region=d["region"], deployment=d["deployment"], file=f, bytes=b, md5=m) for d in D for i, (f, b, m) in enumerate(h.files(d["folder"])) if i % int(d["every"]) and i % int(every[d["region"]]) == int(every[d["region"]]) // 2])
    else: dict(read=read, count=count)[what](*a)
