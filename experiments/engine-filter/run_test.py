#!/usr/bin/env python3
"""Reads the recordings of the test once and lays known whales into them. plan.md says why.

    python3 run_test.py read LIST SOUND [PROCESSES]          fetches each recording, keeps its loudness curve in SOUND (outside of the repository), hears the engine, the made-up hunting rows, and where the sounds come from
    python3 run_test.py truth whales.csv SOUND [PROCESSES]   the known whales alone, and which of their lines four microphones back
    python3 run_test.py mix LIST SOUND [PROCESSES]           three known whales, one after the other, laid into each recording: lines of the old and the new version
    python3 run_test.py tables LIST SOUND FOLDER             the tables, for count.py and recount.py
"""
import csv, gzip, hashlib, io, json, math, pathlib, sys, time, urllib.request
from multiprocessing import get_context
import numpy as np
import hear as H

HERE = H.HERE; STORE = "https://storage.googleapis.com/noaa-passive-bioacoustic/"; FB = H.FB; EACH = 3
ROWS = "quick", "steady"                                  # rows of 5 to 20 s that speed up, and rows of 40 s at one speed
sys.path.insert(1, str(HERE.parent / "one-against-four"))
read_csv = lambda p: list(csv.DictReader(gzip.open(p, "rt") if str(p).endswith(".gz") else open(p)))
key = lambda r: f"{r['recorder']}_{r['recording']}"


def write(p, R):
    with (gzip.open if str(p).endswith(".gz") else open)(p, "wt", newline="") as f: o = csv.DictWriter(f, list(R[0]), lineterminator="\n"); o.writeheader(); o.writerows(R)


def fetch(name):
    import soundfile as sf
    for k in range(4):
        try:
            with urllib.request.urlopen(STORE + name, timeout=120) as f: d = f.read()
            break
        except OSError:
            if k == 3: raise
            time.sleep(5)
    X, fs = sf.read(io.BytesIO(d), dtype="float32", always_2d=True); assert fs == 16000 and X.shape[1] == 4, (fs, X.shape); return X.T.copy(), hashlib.sha256(d).hexdigest()


def curve(X): return H.r.w.clicks(H.r.r4.up(X[0].copy()))["L"] / 4.


def rows(kind, seconds, rng):
    """Times of made-up hunting rows."""
    t, a = [], 10.
    while a < seconds - 5:
        d = rng.uniform(5, 20) if kind == "quick" else 40.; top = rng.uniform(20, 60) if kind == "quick" else rng.uniform(15, 60); u = a
        while u < min(a + d, seconds - 1): t.append(u); u += (1 + .03 * rng.normal()) / (5 * (top / 5) ** ((u - a) / d) if kind == "quick" else top)
        a += d + (rng.uniform(20, 60) if kind == "quick" else 30.)
    return np.array(t)


def laid(L, t, rng):
    L = L.copy(); i = (t * FB).astype(int); i = i[i < len(L) - 3]; h = rng.normal(16, 3, len(i)).clip(8, 30)
    for d, less in ((0, 0), (1, 3), (2, 7)): L[i + d] = np.maximum(L[i + d], h - less)
    return L, np.sort(i / FB)


def way(r):
    """The ship's true bearing at every moment, turned into the recorder's own bearing."""
    U = HERE.parent / "whale-minutes"; north = {q["recorder"]: q["north"] for q in read_csv(U / "recorders.csv")}[r["recorder"]]; p = sorted((float(q["second"]), float(q["east"]), float(q["north"])) for q in read_csv(U / "ships-passed.csv.gz") if (q["recorder"], q["recording"], q["ship"]) == (r["recorder"], r["recording"], r["ship"]))
    if not p or not north: return None
    s, e, n = map(np.array, zip(*p)); return lambda t: (np.degrees(np.arctan2(np.interp(t, s, e), np.interp(t, s, n))) + float(north) - 90) % 360      # lander.py counts its bearings from another arm than recorders.csv: 90 degrees less


def read(j):
    r, sound = j; f = pathlib.Path(sound) / f"{key(r)}.json"
    if f.exists(): return key(r) + " was there"
    try:
        X, sha = fetch(r["file"]); L = curve(X); y, keep, up, T = H.filtered(L); np.savez_compressed(f.with_suffix(".npz"), L=H.level(L), t=y["t"].astype("f8"), keep=keep)
        o = dict(kind=r["kind"], sha256=sha, seconds=round(X.shape[1] / 16000, 2), sounds=len(keep), kept=int(keep.sum()), blocks=len(range(0, max(1, len(L) - H.ef.N + 1), H.ef.STEP)), engine=len(T), turn=round(float(np.median([b[1] / b[4] for b in T])), 2) if T else None, beat=round(float(np.median([b[1] for b in T])), 2) if T else None)
        import judge as J
        h = J.hear(X, r["recorder"], r["recording"]); b = way(r) if r.get("ship") else None
        if b and len(h["t"]):
            i = np.clip(np.searchsorted(h["t"], y["t"]), 1, len(h["t"]) - 1); i -= abs(h["t"][i - 1] - y["t"]) < abs(h["t"][i] - y["t"]); ok = abs(h["t"][i] - y["t"]) < .003; on = abs((h["az"][i] - b(y["t"]) + 180) % 360 - 180) <= 20; tick = H.ticks(y["t"], y["s"])
            o["from_ship"] = {n: [int((q & ok).sum()), int((q & ok & on).sum())] for n, q in (("kept", keep), ("gone", ~keep & ~tick))}
        if r["kind"] == "whale":
            d = np.sort(h["direct"]); ask = J.asker(h); o["whales"] = dict(straight=len(d), in_list=int(H.near(d, y["t"], .003).sum()), left=int(H.near(d, y["t"][keep], .003).sum()), old=[[*u, ask(*u)[0]] for u in H.look(L)[0]], new=[[*u, ask(*u)[0]] for u in H.look(L, True)[0]])
        if r["kind"] == "quiet":
            o["rows"] = {}
            for n, kind in enumerate(ROWS): rng = np.random.default_rng([20261231, n, int(sha[:8], 16)]); L2, t = laid(L, rows(kind, len(L) / FB, rng), rng); y2, k2, _, T2 = H.filtered(L2); a = H.near(t, y2["t"]); o["rows"][kind] = [len(t), int(a.sum()), int((a & H.near(t, y2["t"][k2])).sum()), len(T2)]
    except Exception as e: o = dict(kind=r["kind"], error=repr(e)[:200])
    f.write_text(json.dumps(o)); return f"{key(r)} {o}"


def truth(j):
    r, sound = j; f = pathlib.Path(sound) / f"whale_{key(r)}.json"
    if f.exists(): return key(r) + " was there"
    import judge as J
    X, sha = fetch(r["file"]); assert sha == r["sha256"]; L = curve(X); ask = J.asker(J.hear(X, r["recorder"], r["recording"])); np.savez_compressed(f.with_suffix(".npz"), L=H.level(L)); a, b = H.look(L)[0], H.look(L, True); assert b[2] == 0 and a == b[0]
    f.write_text(json.dumps([[*u, ask(*u)[0]] for u in a])); return f"{key(r)}: {len(a)} lines, {sum(ask(*u)[0] == 1 for u in a)} backed"


def mix(j):
    a, k, sound = j; f = pathlib.Path(sound) / f"mix_{a}__{k}.json"
    if f.exists(): return f.name + " was there"
    A, B = (np.load(pathlib.Path(sound) / n)["L"] / 4. for n in (f"whale_{a}.npz", f"{k}.npz")); L = H.mixed(A, B); old, m, _ = H.look(L); y, keep, up, T = H.filtered(L); new, n, _ = H.look(L, True) if T else (old, m, 0)
    f.write_text(json.dumps(dict(whale=a, recording=k, seconds=len(L) / FB, old=old, new=new, sounds=[m, n], engine=len(T)))); return f"{f.name} {len(old)} {len(new)} engine {len(T)}"


def pairs(lst): W = [key(w) for w in read_csv(HERE / "whales.csv")]; return [(W[(i * EACH + q) % len(W)], key(r)) for i, r in enumerate(read_csv(lst)) if r["kind"] != "whale" for q in range(EACH)]


def tables(lst, sound, folder):
    S, F = pathlib.Path(sound), pathlib.Path(folder); F.mkdir(exist_ok=True); R = []; get = lambda n: json.loads((S / n).read_text())
    for r in read_csv(lst):
        o = get(key(r) + ".json"); q = o.get("from_ship", {}); g = o.get("rows", {}); w = o.get("whales", {})
        R.append(dict(recorder=r["recorder"], recording=r["recording"], **{k: o.get(k, "") for k in "kind sha256 seconds sounds kept blocks engine turn beat error".split()}, **{f"{n}_{m}": q[n][i] if q else "" for n in ("kept", "gone") for i, m in enumerate(("with_direction", "from_ship"))}, **{f"{n}_{m}": g[n][i] if g else "" for n in ROWS for i, m in enumerate(("made", "heard", "left", "engine"))}, **{k: w.get(k, "") for k in ("straight", "in_list", "left")}))
    write(F / "recordings.csv", R); write(F / "truth.csv", [dict(whale=key(w), mid=u[0], ms=round(u[1], 3), way=round(u[2], 4), backed=u[3]) for w in read_csv(HERE / "whales.csv") for u in get(f"whale_{key(w)}.json")])
    M = [get(f"mix_{a}__{k}.json") for a, k in pairs(lst) if (S / f"mix_{a}__{k}.json").exists()]; write(F / "mixes.csv", [dict(whale=m["whale"], recording=m["recording"], seconds=round(m["seconds"], 2), sounds_old=m["sounds"][0], sounds_new=m["sounds"][1], engine=m["engine"]) for m in M])
    write(F / "lines.csv.gz", [dict(whale=m["whale"], recording=m["recording"], version=v, mid=u[0], ms=round(u[1], 3), way=round(u[2], 4)) for m in M for v in ("old", "new") for u in m[v]] or [dict(whale="")])
    own = [dict(recording=key(r), version=v, mid=u[0], ms=round(u[1], 3), way=round(u[2], 4), backed=u[3]) for r in read_csv(lst) if r["kind"] == "whale" for v in ("old", "new") for u in get(key(r) + ".json").get("whales", {}).get(v, [])]
    if own: write(F / "real_whales.csv", own)


if __name__ == "__main__":
    what, *a = sys.argv[1:]
    if what == "tables": sys.exit(tables(*a))
    H.load(); work, J = dict(read=lambda: (read, [(r, a[1]) for r in read_csv(a[0])]), truth=lambda: (truth, [(r, a[1]) for r in read_csv(a[0])]), mix=lambda: (mix, [(*p, a[1]) for p in pairs(a[0])]))[what](); t = time.time(); pathlib.Path(a[1]).mkdir(exist_ok=True)
    with get_context("fork").Pool(int(a[2]) if a[2:] else 4, maxtasksperchild=8) as p:
        for i, s in enumerate(p.imap_unordered(work, J, 1), 1): print(i, "of", len(J), round(time.time() - t), "s", s[:400], flush=True)
