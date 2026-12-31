"""A second, separate count of the main numbers, sharing no code with read_mixed.py.  python -I check.py ARM...
Strict cut: the lowest score with at most 1 false a minute in dolphin, orca, shrimp and sonar, taken from the scores themselves and not from a grid. Luck: listed times moved by .2 to .5 s, all of them, pooled."""
import json, pickle, sys, re; from pathlib import Path; import numpy as np; H = Path(__file__).resolve().parent; C = H.parents[2] / "cache"
rows = [r for r in json.load(open(C / "array/full_whale_lines.json")) if r["day"] == "1706_20170918"]; want = {}
for r in rows:
    t = np.array(r["t"], float); o = np.argsort(t); t = t[o]; dB = np.broadcast_to(np.array(r["dB"], float), len(t))[o]; free = np.concatenate([[True], np.diff(t) >= .09]); want.setdefault(r["key"], []).append(t[free & (dB >= 12)])
def hit(p, u): return int(sum(np.any(np.abs(p[None, :] - q[:, None]) <= .005, 1).sum() for q in np.array_split(u, max(1, len(u) // 500)))) if len(p) and len(u) else 0
def cut(D, allow):
    c = 0
    for k in ("dolphin", "orca", "shrimp", "sonar"): v = [x for x in D if x["set"] == "none" and x["kind"] == k]; s = np.sort(np.concatenate([x["score"] for x in v]))[::-1]; n = int(allow * sum(x["sec"] for x in v) / 60); c = max(c, float(s[n]) if len(s) > n else 0)
    return c
for a in ["control", "real", *sys.argv[1:]]:
    for s in (1, 2):
        d = C / "three/dev3" if a in ("control", "real") else H / "scores"; D = pickle.load(open(d / f"array_{a}{s}.pkl", "rb")); L = pickle.load(open(d / f"array_{a}{s}_real.pkl", "rb")); c = cut(D, 1); f = n = l = m = 0
        for x in L:
            if x["key"] not in want or x["day"] != "1706_20170918": continue
            u = np.concatenate(want[x["key"]]); p = x["t"][x["s"] > c]; n += len(u); f += hit(p, u)
            for h in (-.5, -.4, -.3, -.2, .2, .3, .4, .5): m += len(u); l += hit(p, u + h)
        e = l / m
        if a == "control": base = globals().setdefault("base", {}); base[s] = cut(D, 10)
        F = {k: round(sum((x["score"] > base[s]).sum() for x in D if x["set"] == "none" and x["kind"] == k) / sum(x["sec"] / 60 for x in D if x["set"] == "none" and x["kind"] == k), 1) for k in ("dolphin", "quiet")}; print(f"{a}{s}: strict cut {c:.4f}, {n} clicks, found {f / n:.3f}, luck {e:.3f}, more than luck {(f / n - e) / (1 - e):.3f} | false a minute at the control's loose cut {F}")
