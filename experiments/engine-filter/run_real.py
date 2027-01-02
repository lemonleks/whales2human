#!/usr/bin/env python3
"""Third test: the sounds themselves added, each at its recorded level. plan-real.md says why.

    python3 run_real.py check                                  the self-check: a click beside a louder noise, added as curves and as sounds
    python3 run_real.py mix LIST SOUND [PROCESSES]             all eight known whales added to each recording: lines without a filter, with the first and with the mended one
    python3 run_real.py tables LIST SOUND FOLDER               the tables, for count_real.py and recount_real.py
SOUND is an empty folder outside of the repository. No sound is kept in it, only the lines.
"""
import json, pathlib, sys, time
from multiprocessing import get_context
import numpy as np
import engine_filter, hear as H, loud_clicks, run_test as R

FILTERS = dict(first=engine_filter.without_engine, mended=loud_clicks.without_engine); key, FB = R.key, H.FB; WHALES = {}


def curve(x): return H.level(R.curve(x[None])) / 4.                      # one microphone (the first), as in the two tests before


def together(whale, ship):
    """The two sounds of the first microphone added, sample by sample, as they stand in the archive's files. Only then comes the loudness curve, over the noise of the sum."""
    n = min(len(whale), len(ship)); return curve(whale[:n] + ship[:n])


def lines(L):
    o = dict(none=H.look(L)[0], engine={})
    for n in FILTERS: H.ef.without_engine = FILTERS[n]; T = H.filtered(L)[3]; o[n], o["engine"][n] = H.look(L, True)[0] if T else o["none"], len(T)      # without an engine the finder gets the same sounds
    return o


def mix(j):
    r, sound = j; f = pathlib.Path(sound) / f"real_{key(r)}.json"
    if f.exists(): return key(r) + " was there"
    try:
        X, sha = R.fetch(r["file"]); x = X[0]; o = dict(kind=r["kind"], sha256=sha, seconds=round(len(x) / 16000, 2), rms=float(np.sqrt(np.mean((x - x.mean()) ** 2))), alone=lines(curve(x)), mixes=[])
        for a, w in WHALES.items(): L = together(w, x); o["mixes"].append(dict(whale=a, seconds=len(L) / FB, **lines(L)))
    except Exception as e: o = dict(kind=r["kind"], error=repr(e)[:200])
    f.write_text(json.dumps(o)); return f"{key(r)} " + (o.get("error") or " ".join(f"{n} {sum(len(m[n]) for m in o['mixes'])}" for n in ("none", *FILTERS)))


def tables(lst, sound, folder):
    S, F = pathlib.Path(sound), pathlib.Path(folder); F.mkdir(exist_ok=True); O = {key(r): (r, json.loads((S / f"real_{key(r)}.json").read_text())) for r in R.read_csv(lst)}; V = ("none", *FILTERS)
    R.write(F / "recordings.csv", [dict(recorder=r["recorder"], recording=r["recording"], kind=r["kind"], sha256=o.get("sha256", ""), seconds=o.get("seconds", ""), rms=f"{o['rms']:.3e}" if "rms" in o else "", error=o.get("error", ""), **{f"alone_{v}": len(o["alone"][v]) if "alone" in o else "" for v in V}, **{f"engine_{n}": o["alone"]["engine"][n] if "alone" in o else "" for n in FILTERS}) for r, o in O.values()])
    M = [(k, m) for k, (_, o) in O.items() for m in o.get("mixes", [])]; R.write(F / "mixes.csv", [dict(whale=m["whale"], recording=k, seconds=round(m["seconds"], 2), **{f"engine_{n}": m["engine"][n] for n in FILTERS}) for k, m in M])
    R.write(F / "lines.csv.gz", [dict(whale=m["whale"], recording=k, version=v, mid=u[0], ms=round(u[1], 3)) for k, m in M for v in V for u in m[v]])


def check():
    """Clicks that stand 10 times over their noise, beside a steady noise of ten times that power."""
    rng = np.random.default_rng(1); n = 16000 * 20; quiet = rng.normal(size=n).astype("f4") * 1e-3; loud = rng.normal(size=n).astype("f4") * 1e-3 * 10 ** .5; at = np.arange(8000, n - 8000, 8000); w = quiet.copy()
    for a in at: w[a:a + 12] += (np.hanning(12) * np.cos(np.arange(12) * 2.4) * 1.6e-2).astype("f4")
    top = lambda L: np.median([L[int(a / 16000 * FB) - 8:int(a / 16000 * FB) + 16].max() for a in at]); A, B = curve(w), curve(loud); alone, curves, sounds = top(A), top(H.mixed(A, B)), top(together(w, loud)); noise = top(curve(loud))
    print(f"a click over its noise {alone:.1f} dB; beside a ten times stronger noise: curves added {curves:.1f} dB, sounds added {sounds:.1f} dB; the stronger noise alone {noise:.1f} dB"); ok = curves > alone - 2 and alone - 10.5 < sounds < alone - 6 and sounds > noise; print("self-check passed" if ok else "SELF-CHECK FAILED"); sys.exit(not ok)


if __name__ == "__main__":
    H.load(); t0 = time.time()
    if sys.argv[1] == "check": check()
    if sys.argv[1] == "tables": tables(*sys.argv[2:5]); sys.exit()
    for r in R.read_csv(H.HERE / "whales.csv"): X, sha = R.fetch(r["file"]); assert sha == r["sha256"]; WHALES[key(r)] = X[0]
    J = [(r, sys.argv[3]) for r in R.read_csv(sys.argv[2])]
    with get_context("fork").Pool(int(sys.argv[4]) if len(sys.argv) > 4 else 1) as p:
        for s in p.imap_unordered(mix, J, chunksize=1): print(f"{time.time() - t0:5.0f} s", s, flush=True)
