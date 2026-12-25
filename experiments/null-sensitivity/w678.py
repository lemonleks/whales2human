"""Helpers shared by a6, a7, a8: cached originals, displacement in the on-animal span, planted descents."""
import csv, hashlib, io, os, runpy, sys, contextlib, time
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
from pathlib import Path
import numpy as np
import scipy.io
import core

REPO = Path(os.environ.get("W2H_REPO", Path(__file__).resolve().parents[2]))
DATA = Path(os.environ.get("W2H_DATA", "data"))
OUT = Path(os.environ.get("W2H_STUDY", Path(__file__).resolve().parent))
V, WCAP = 1.0, 1.5
LO_HI = (60, 300)

WEAR = {r["tag"]: (int(r["on_whale_s"]), int(r["off_whale_s"]))
        for r in csv.DictReader((REPO/"experiments/behaviour-labels/deployments.csv").open())}

_loadmat, _digest = scipy.io.loadmat, hashlib.file_digest
_mat, _sums = {}, {}
WORLD = {}            # tag name (sw15_061b) -> dict of arrays that replace the originals


def original(name):
    if name not in _mat:
        f = next((DATA/"S06").glob(name+"prh1*.mat"))
        _mat[name] = _loadmat(f, squeeze_me=True, variable_names=["fs", "p", "pitch", "Aw"])
    return _mat[name]


def loadmat(path, *a, variable_names=None, **k):
    """The program's reader: a fresh copy of the original, or of the world's version."""
    name = Path(path).name[:9]
    d = {**original(name), **WORLD.get(name, {})}
    return {n: (np.array(v) if isinstance(v, np.ndarray) else v) for n, v in d.items()
            if variable_names is None or n in variable_names}


class _Sum:
    def __init__(self, h): self.h = h
    def hexdigest(self): return self.h


def file_digest(f, kind):
    """The real digest of the file on disk, computed once per process."""
    key = (os.path.realpath(f.name), kind)
    if key not in _sums:
        _sums[key] = _digest(f, kind).hexdigest()
    return _Sum(_sums[key])


scipy.io.loadmat, hashlib.file_digest = loadmat, file_digest


def namespace(program):
    argv, sys.argv = sys.argv, [str(program)]
    try:
        return runpy.run_path(str(program), run_name="w2h_part")
    finally:
        sys.argv = argv


def quiet(f, *a, **k):
    with contextlib.redirect_stdout(io.StringIO()):
        return f(*a, **k)


def displaced(name, delta, end=None, fields=("p", "pitch")):
    """Move a record by delta s inside its on-animal span; everything else is missing.

    delta None: the real alignment, untouched (off-animal samples too)."""
    d = original(name)
    if delta is None:
        return {v: np.array(d[v], float) for v in fields}
    fs = float(d["fs"])
    on, off = WEAR[name]
    n = len(d["p"])
    i, j = int(on*fs), min(n, int((off if end is None else min(off, end))*fs))
    out = {}
    for v in fields:
        a = np.full(np.shape(d[v]), np.nan)
        a[i:j] = core.displace(np.asarray(d[v], float)[i:j], round(delta*fs))
        out[v] = a
    return out


def descend(rec, fs, starts, size, rise, hold, back):
    """Add descents of `size` m over `rise` s, kept `hold` s, given back over `back` s.

    |dw| <= WCAP: a new descent gets only the room left; the return gives back what was realised.
    Pitch follows sin(theta') = clip(sin(theta) - dw/V). Returns the number of capped responses."""
    p, pitch = rec["p"], rec["pitch"]
    dp = np.zeros(len(p)+1)                       # depth increment per sample
    caps = 0
    for s in np.sort(starts):
        k0 = max(1, int(np.floor(s*fs)))
        k = np.arange(k0, min(len(p), int(np.ceil((s+rise+hold+back)*fs))+2))
        if not len(k):
            continue
        now, was = k/fs-s, (k-1)/fs-s
        want = size*(core.ramp(now/rise)-core.ramp(was/rise))
        room = np.maximum(WCAP/fs-dp[k], 0)
        got = np.minimum(want, room)
        caps += bool((want > room+1e-12).any())
        up = core.ramp((now-rise-hold)/back)-core.ramp((was-rise-hold)/back)
        dp[k] += got-got.sum()*up
    dp = dp[:len(p)]
    off = np.cumsum(dp)
    rec["p"] = np.maximum(p+off, np.minimum(p, 0))
    dw = dp*fs
    hit = dw != 0
    rec["pitch"] = pitch.copy()
    rec["pitch"][hit] = np.arcsin(np.clip(np.sin(pitch[hit])-dw[hit]/V, -1, 1))
    return caps


def cells():
    s = {"zero": dict(q=1.0, m=0.0)}
    for q, ms in ((1.0, (.5, 1, 2, 4)), (.5, (1, 2)), (.2, (1, 2))):
        for m in ms:
            s[f"q{q:g}_m{m:g}"] = dict(q=q, m=float(m))
    s["vary_m1"] = dict(q=.8, m=1.0, vary=True)
    s["real_q1_m1"] = dict(q=1.0, m=1.0, real=True)
    s["drop_q1_m1"] = dict(q=1.0, m=1.0, drop=True)
    s["real_q0.5_m1"] = dict(q=.5, m=1.0, real=True)
    s["real_q0.2_m1"] = dict(q=.2, m=1.0, real=True)
    return s


HEAD = ["zero", "q1_m1", "q0.5_m1", "q0.2_m1", "vary_m1"]


def answers(r, dates, spec, dominant):
    """Responder flags and a uniform draw for the latency, one each per bout."""
    dates = np.asarray(dates)
    yes = core.responders(r, len(dates), spec["q"], dates if spec.get("vary") else None)
    late = r.random(len(dates))
    if spec.get("drop"):
        yes &= dates != dominant
    if not spec["m"]:
        yes[:] = False
    return yes, late


def physical(rec, base, fs):
    """Checks on one planted record against the record before planting."""
    ok = np.isfinite(rec["p"]) & np.isfinite(base["p"])
    step = lambda x: float(np.nanmax(np.abs(np.diff(x))))
    return dict(pitch_max=round(float(np.degrees(np.nanmax(np.abs(rec["pitch"])))), 3),
                above=int((rec["p"][ok] < np.minimum(base["p"][ok], 0)-1e-9).sum()),
                step=step(rec["p"]), own=step(base["p"]), added=step(rec["p"]-base["p"]))


def show(out):
    print("20 records: max |pitch|", max(o["pitch_max"] for o in out), "| samples above surface", sum(o["above"] for o in out),
          "| records whose largest depth step exceeds their own", sum(o["step"] > o["own"]+1e-9 for o in out),
          "| own largest step per 0.1 s, min-max", round(min(o["own"] for o in out), 3), round(max(o["own"] for o in out), 3),
          "| largest step the plant adds", round(max(o["added"] for o in out), 3))


def size(tid, measure, worlds=200):
    """S: pooled median |scored outcome| over zero-dose worlds; measured once, before any planting."""
    import json
    f = OUT/f"S-{tid}.json"
    if not f.exists():
        per = [np.abs(measure(d)) for d in range(worlds)]
        pool = np.concatenate(per)
        f.write_text(json.dumps(dict(S=float(np.median(pool)), worlds=worlds, cases=len(pool),
                                     world_median_5_95=[float(v) for v in np.percentile([np.median(x) for x in per if len(x)], [5, 95])],
                                     rule="median absolute scored outcome pooled over all scored cases of the zero cell, draws 0-199"))+"\n")
    return json.loads(f.read_text())["S"]


def gates(mod, published, real_text, tid, n=40):
    """Prints the gates every test owes."""
    row, text = mod.real(True, text=True)
    miss = [x for x in published if x not in text]
    print("G1", "PASS" if not miss else f"FAIL {miss}", "stat", row["stat"])
    print("G2", "PASS" if (row["support"], row["survive"], row["passed"]) == (1, 0, 0) else "FAIL", row, "|", real_text)
    s = mod.real(False)
    print("real short run equal", all(s[k] == row[k] for k in ("stat", "support", "survive", "passed")))
    print("S", mod.S())
    mod.g3()
    names, bad, a, b = list(mod.CELLS), 0, [], []
    for d in range(n):
        c = names[d % len(names)]
        t = time.time(); x = mod.one(c, d+200); a.append(time.time()-t)
        t = time.time(); y = mod.one(c, d+200, full=True); b.append(time.time()-t)
        diff = [k for k in ("stat", "support", "survive", "passed") if x[k] != y[k]]
        if diff:
            bad += 1
            print("DIFFERENT", c, d+200, x, y)
    print(f"short = full on {n-bad}/{n} worlds; seconds per short run mean {np.mean(a):.2f} max {np.max(a):.2f}; full {np.mean(b):.2f}")
    t = time.time(); [mod.one("q1_m1", d) for d in range(5)]
    print(f"seconds per short run with change {(time.time()-t)/5:.2f}")
    mod.sanity()


def machinery(mod, cells, n=40):
    for c in cells:
        r = [mod.one(c, d) for d in range(n)]
        m = lambda k: np.mean([float(x[k]) for x in r])
        print(f"{c:11} support {m('support'):.3f} survive {m('survive'):.3f} passed {m('passed'):.3f} stat {m('stat'):+.6f} "
              f"change {m('change'):+.4f} cases {m('cases'):.1f} (min {min(x['cases'] for x in r)}) planted {m('planted'):.1f}", flush=True)
