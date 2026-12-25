"""Gates and ordinary size for a3 and a5. Usage: a3.py [gates | short | size | sane]"""
import json, os, sys, time
from pathlib import Path
import numpy as np
import core, a35_common as c

HERE = Path(__file__).resolve().parent
KEYS = ("stat", "support", "survive", "passed")


def gates(m):
    print("program checksum", core.sha(m.PROGRAM)[:8] == m.PIN)
    v = m.real(True)
    ok = all(round(float(v[k]), 6) == x for k, x in m.PUBLISHED.items() if k == "stat")
    print("G1 stat", v["stat"], "equal", ok, "cases", v["cases"], v["note"])
    print("G2 support", v["support"], "retired", not v["survive"], "passed", v["passed"])
    s = m.real(False)
    print("short run on real data equal", all(v[k] == s[k] for k in KEYS))
    hits = m.world("gate", 0)
    y, y0, a = m.compare("gate", 0, m.program(True), hits)
    if m.ID == "a3":
        want = y0 - np.log1p(.1*np.expm1(y0))
        got = y0-y
    else:
        want, got = 1-y0, y-y0
    print("G3 planted", len(hits), "answered cases", a.sum(), "of", len(a), "| answered: realised",
          got[a].mean(), "planted size", want[a].mean(), "ratio", got[a].mean()/want[a].mean(),
          "| all cases: realised", got.mean(), "ratio", got.mean()/want.mean())


def short(m, n=40):
    cells = [k for k in m.CELLS if k != "gate"]
    bad, secs, passed = 0, [], 0
    for i in range(n):
        cell, draw = cells[i % len(cells)], 1000+i
        t = time.time(); a = m.one(cell, draw); secs.append(time.time()-t)
        b = m.one(cell, draw, full=True)
        same = all(a[k] == b[k] or (a[k] != a[k] and b[k] != b[k]) for k in KEYS)
        bad += not same
        passed += b["passed"]
        if not same:
            print("DIFFERENT", cell, draw, a, b)
        print(i, cell, a["support"], a["survive"], a["passed"], round(secs[-1], 2), flush=True)
    print("worlds", n, "different", bad, "passes among them", passed, "median seconds", np.median(secs))


def size(m, n=200):
    out = HERE / f"S-{m.ID}{getattr(m, 'VARIANT', '')}.json"
    d = json.loads(out.read_text()) if out.exists() else {"worlds": []}
    key, t0 = ("mad" if m.ID == "a3" else "base"), time.time()
    for draw in range(len(d["worlds"]), n):
        r = m.one("zero", draw)
        d["worlds"].append([None if r[key] != r[key] else r[key], r["support"], r["cases"], r["note"]])
        if time.time()-t0 > 540:
            break
    x = [w[0] for w in d["worlds"] if w[0] is not None]
    d.update(S=float(np.mean(x)), kind=key, n=len(d["worlds"]), scored=len(x),
             support=float(np.mean([w[1] for w in d["worlds"]])))
    out.write_text(json.dumps(d))
    print({k: v for k, v in d.items() if k != "worlds"}, "mean cases", np.mean([w[2] for w in d["worlds"]]))


def sane(m, n=20):
    top = [k for k, s in m.CELLS.items() if s["q"] == 1 and s.get("f", s.get("m")) in (.9, 4)][0]
    seen = 0
    for draw in range(n):
        hits = m.world(top, draw)
        tag = m.TAGS[draw % len(m.TAGS)]
        new = {k: v.copy() for k, v in c.STATE[tag].items()}
        m.world(top, draw, dose=False)
        old = c.STATE[tag]
        assert abs(np.nan_to_num(new["pitch"])).max() <= np.pi/2+1e-12
        assert np.array_equal(new["p"], old["p"], equal_nan=True)
        same = all(np.array_equal(np.isnan(new[k]), np.isnan(old[k])) for k in new)
        assert same
        lim = c.original(tag)
        for k in new:
            f = (lambda v: abs((np.diff(v)+np.pi) % (2*np.pi)-np.pi)) if k in ("head", "roll") else \
                (lambda v: abs(np.diff(v, axis=0)))
            if np.nanmax(f(new[k])) > np.nanmax(f(lim[k]))+1e-9:
                print("step larger than the record's own", tag, draw, k, np.nanmax(f(new[k])), np.nanmax(f(lim[k])))
        seen += 1
    print("records checked", seen, "cell", top)


def main(m):
    for what in sys.argv[1:] or ["gates", "sane", "short", "size"]:
        {"gates": gates, "short": short, "size": size, "sane": sane}[what](m)
