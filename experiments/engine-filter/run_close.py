#!/usr/bin/env python3
"""Second test: the mended filter on ships within 1 km. plan-close.md says why. run_test.py does the fetching and the hunting rows.

    python3 run_close.py read close.csv SOUND [PROCESSES]        fetches each recording, keeps its loudness curve in SOUND, hears the engine with both filters, lays hunting rows into the ship recordings
    python3 run_close.py mix close.csv SOUND [PROCESSES]         all eight known whales, one after the other, laid into each recording: lines without a filter, with the first and with the mended one
    python3 run_close.py tables close.csv SOUND FOLDER           the tables, for count_close.py and recount_close.py
SOUND must hold the known whales (run_test.py truth).
"""
import json, pathlib, sys, time
from multiprocessing import get_context
import numpy as np
import engine_filter, hear as H, loud_clicks, run_test as R

FILTERS = dict(first=engine_filter.without_engine, mended=loud_clicks.without_engine); key, FB = R.key, H.FB


def use(name): H.ef.without_engine = FILTERS[name]


def read(j):
    r, sound = j; f = pathlib.Path(sound) / f"close_{key(r)}.json"; z = pathlib.Path(sound) / f"{key(r)}.npz"
    if f.exists(): return key(r) + " was there"
    try:
        X, sha = R.fetch(r["file"]); L = R.curve(X); np.savez_compressed(z, L=H.level(L)); L = np.load(z)["L"] / 4.; o = dict(kind=r["kind"], sha256=sha, seconds=round(X.shape[1] / 16000, 2), blocks=len(range(0, max(1, len(L) - H.ef.N + 1), H.ef.STEP))); keeps = {}
        for n in FILTERS: use(n); y, keep, up, T = H.filtered(L); keeps[n] = keep; o[n] = dict(engine=len(T), turn=round(float(np.median([b[1] / b[4] for b in T])), 2) if T else "", beat=round(float(np.median([b[1] for b in T])), 2) if T else "", kept=int(keep.sum())); o["sounds"] = len(keep)
        if r["kind"] != "quiet":
            import judge as J
            h = J.hear(X, r["recorder"], r["recording"]); b = R.way(r)
            if b and len(h["t"]) > 1:
                i = np.clip(np.searchsorted(h["t"], y["t"]), 1, len(h["t"]) - 1); i -= abs(h["t"][i - 1] - y["t"]) < abs(h["t"][i] - y["t"]); ok = abs(h["t"][i] - y["t"]) < .003; on = abs((h["az"][i] - b(y["t"]) + 180) % 360 - 180) <= 20; tick = H.ticks(y["t"], y["s"]); keep = keeps["mended"]
                o["from_ship"] = {n: [int((q & ok).sum()), int((q & ok & on).sum())] for n, q in (("kept", keep), ("gone", ~keep & ~tick))}
            o["rows"] = {}
            for n, kind in enumerate(R.ROWS):
                rng = np.random.default_rng([31122026, n, int(sha[:8], 16)]); L2, t = R.laid(L, R.rows(kind, len(L) / FB, rng), rng); q = [len(t)]
                for v in FILTERS: use(v); y2, k2, _, T2 = H.filtered(L2); a = H.near(t, y2["t"]); q += [int(a.sum()), int((a & H.near(t, y2["t"][k2])).sum()), len(T2)]
                o["rows"][kind] = q
    except Exception as e: o = dict(kind=r["kind"], error=repr(e)[:200])
    f.write_text(json.dumps(o)); return f"{key(r)} {json.dumps(o)}"


def mix(j):
    a, k, sound = j; S = pathlib.Path(sound); f = S / f"close_mix_{a}__{k}.json"
    if f.exists(): return f.name + " was there"
    L = H.mixed(*(np.load(S / n)["L"] / 4. for n in (f"whale_{a}.npz", f"{k}.npz"))); o = dict(whale=a, recording=k, seconds=len(L) / FB, none=H.look(L)[0], engine={})
    for n in FILTERS: use(n); T = H.filtered(L)[3]; o[n], o["engine"][n] = H.look(L, True)[0] if T else o["none"], len(T)      # without an engine the finder gets the same sounds
    f.write_text(json.dumps(o)); return f"{f.name} " + " ".join(f"{n} {len(o[n])}" for n in ("none", *FILTERS)) + f" engine {o['engine']}"


def pairs(lst): return [(key(w), key(r)) for r in R.read_csv(lst) for w in R.read_csv(H.HERE / "whales.csv")]


def tables(lst, sound, folder):
    S, F = pathlib.Path(sound), pathlib.Path(folder); F.mkdir(exist_ok=True); get = lambda n: json.loads((S / n).read_text()); Q = []
    for r in R.read_csv(lst):
        o = get(f"close_{key(r)}.json"); q, g = o.get("from_ship", {}), o.get("rows", {}); Q.append(dict(recorder=r["recorder"], recording=r["recording"], **{k: o.get(k, "") for k in "kind sha256 seconds blocks sounds error".split()}, **{f"{n}_{m}": o.get(n, {}).get(m, "") for n in FILTERS for m in ("engine", "turn", "beat", "kept")}, **{f"{n}_{m}": q[n][i] if q else "" for n in ("kept", "gone") for i, m in enumerate(("with_direction", "from_ship"))}, **{f"{n}_{m}": g[n][i] if g else "" for n in R.ROWS for i, m in enumerate(("made", "heard", "left_first", "engine_first", "heard_again", "left_mended", "engine_mended"))}))
    R.write(F / "recordings.csv", Q); M = [get(f"close_mix_{a}__{k}.json") for a, k in pairs(lst) if (S / f"close_mix_{a}__{k}.json").exists()]
    R.write(F / "mixes.csv", [dict(whale=m["whale"], recording=m["recording"], seconds=round(m["seconds"], 2), **{f"engine_{n}": m["engine"][n] for n in FILTERS}) for m in M]); R.write(F / "lines.csv.gz", [dict(whale=m["whale"], recording=m["recording"], version=v, mid=u[0], ms=round(u[1], 3)) for m in M for v in ("none", *FILTERS) for u in m[v]])


if __name__ == "__main__":
    what, *a = sys.argv[1:]
    if what == "tables": sys.exit(tables(*a))
    H.load(); work, J = dict(read=lambda: (read, [(r, a[1]) for r in R.read_csv(a[0])]), mix=lambda: (mix, [(*p, a[1]) for p in pairs(a[0])]))[what](); t = time.time(); part = [int(x) for x in a[3].split("/")] if a[3:] else [0, 1]; J = J[part[0]::part[1]]
    with get_context("fork").Pool(int(a[2]) if a[2:] else 4, maxtasksperchild=16) as p:
        for i, s in enumerate(p.imap_unordered(work, J, 1), 1): print(i, "of", len(J), round(time.time() - t), "s", s[:500], flush=True)
