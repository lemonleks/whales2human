"""Tables and labels of the plan (sections 9, 14, 15) from res/*.csv."""
import csv, importlib, re, sys
from pathlib import Path
import numpy as np
import core

TESTS = ["a1", "a2", "a3", "a4", "a5", "a6", "a7", "a8", "b1", "b2"]
PUBLISHED = dict(a1=.238734, a2=-.00505890, a3=-.09207701, a4=-.20613973, a5=-.020770, a6=-.020231, a7=-.904740,
                 a8=-.00048308, b1=-4.866237, b2=.0000612446)
# cells: every whale, half, one in five, varying share, then the same three at the real alignment
GRID = {t: ["q1_m1", "q0.5_m1", "q0.2_m1", "vary_m1", "real_q1_m1", "real_q0.5_m1", "real_q0.2_m1"] for t in TESTS}
for t in ("a3", "a4"):
    GRID[t] = [c.replace("m1", "f0.5") for c in GRID[t]]
GRID["b2"] = ["r.20", "r.10", "r.04", "vary_r.20", "real_r.20", "real_r.10", "real_r.04"]


def num(x):
    try:
        return float(x)
    except ValueError:
        return np.nan


def load(test, folder="res"):
    cells = {}
    for r in csv.DictReader((Path(folder) / f"{test}.csv").open()):
        if r["error"]:
            cells.setdefault("errors", []).append(r)
            continue
        cells.setdefault(r["cell"], []).append(r)
    return cells


def summary(rows, published):
    n = len(rows)
    col = lambda k: np.array([num(r[k]) for r in rows])
    stat = col("stat")
    ok = np.isfinite(stat)
    low = int((stat[ok] <= published + 1e-9).sum())
    return dict(n=n, passed=col("passed").mean(), ci=core.wilson(int(col("passed").sum()), n), survive=col("survive").mean(),
                support=col("support").mean(), low=low / max(ok.sum(), 1), low_ci=core.wilson(low, int(ok.sum())),
                lost=int(n - ok.sum()), change=np.nanmean(col("change")) if np.isfinite(col("change")).any() else np.nan,
                mid=np.nanmedian(stat))


def label(test, s):
    g = GRID[test]
    z = s["zero"]
    base_ok = .025 <= z["low"] <= .975
    gate = [k for k, bad in (("G4", z["passed"] > .06), ("G5", z["support"] < .80)) if bad]
    notice = [s[g[i]]["passed"] >= .8 for i in range(3)]
    real = [s[g[i + 4]]["passed"] >= .8 for i in range(3)]
    top = max(v["passed"] for v in s.values())
    power = ("rule could not pass" if top <= .05 else "could notice" if notice[0] and real[0]
             else "depends on the base" if notice[0] or real[0] else "could not notice")
    speaks = [s[g[i]]["low"] <= .05 for i in range(3)]
    if not speaks[0]:
        no = "open"
    elif not base_ok or s[g[3]]["low"] > .05:
        no = "limited no"
    else:
        no = "informative no, strong" if speaks[1] else "informative no"
    return power, no, dict(gate=gate, base_ok=base_ok, notice=notice, real=real, speaks=speaks, top=top)


def answered(rows):
    """Share of the scored calls that got an answer of their own, where the note says so."""
    out = []
    for x in rows:
        hit, cue = re.search(r"answered=(\d+)", x["note"]), re.search(r"\bcue=(\d+)", x["note"])
        if hit and x["change"]:
            out.append(int(hit[1]) / max(int(cue[1]) if cue else int(x["cases"]), 1))
    return np.mean(out) if out else np.nan


def smallest(test, s, ok):
    """D80 and D5 of the plan: the smallest planted size at which the line is reached when all calls are answered."""
    m = importlib.import_module(test)
    sizes = [k for k in m.CELLS if k in s and (k.startswith("q1_") or k.startswith("r.")) and k != "q1_5m"]
    return next((k for k in sizes if ok(s[k])), "none")


def extend(s, test):
    """Amendment 15.8: does a headline number lie near a line?"""
    g = GRID[test][:4]
    return (any(.72 <= s[c]["passed"] <= .88 or .02 <= s[c]["low"] <= .08 for c in g) or .04 <= s["zero"]["passed"] <= .08)


if __name__ == "__main__":
    for t in sys.argv[1:] or TESTS:
        if not Path(f"res/{t}.csv").exists():
            continue
        c = load(t)
        s = {k: summary(v, PUBLISHED[t]) for k, v in c.items() if k != "errors"}
        print(f"\n## {t}  published {PUBLISHED[t]}  errors {len(c.get('errors', []))}")
        for k in importlib.import_module(t).CELLS:
            if k in s:
                v = s[k]
                print(f"{k:14} n {v['n']:5} pass {v['passed']:.3f} ({v['ci'][0]:.3f}-{v['ci'][1]:.3f}) survive {v['survive']:.3f} "
                      f"support {v['support']:.2f} | as low {v['low']:.4f} ({v['low_ci'][0]:.3f}-{v['low_ci'][1]:.3f}) "
                      f"median {v['mid']:+.6f} change {v['change']:+.4f} no stat {v['lost']}")
        if all(k in s for k in ["zero"] + GRID[t]):
            power, no, d = label(t, s)
            print(f"D80 {smallest(t, s, lambda v: v['passed'] >= .8)}  D5 {smallest(t, s, lambda v: v['low'] <= .05)}  "
                  f"scored calls answered at 'all' {answered(c[GRID[t][0]]):.2f}  base flagged {not d['base_ok']}  highest pass {d['top']:.3f}")
            print(f"labels of the plan, withdrawn by its section 10: {power}; {no}; gates failed: {d['gate'] or 'none'}")
