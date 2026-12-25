"""After the score, no plan: could the same whale, the time between episodes or one stage make it? Uses setting.py.

Usage: python3 -I experiments/setting-dive/after.py retag.csv S06_DIR"""
import csv
import importlib.util
import pathlib
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("setting", pathlib.Path(__file__).with_name("setting.py"))
T = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T)

data = T.tags(sys.argv[1], sys.argv[2])
own = {(r["Tag"][2:].lstrip("0"), float(r["TsTo"]), r["Whale"]) for r in csv.DictReader(open(sys.argv[1], encoding="utf-8-sig")) if r["Focal"] == "1.0"}
kinds = sorted({r[4] for v in data.values() for r in v})
codes = {t: np.array([kinds.index(r[4]) for r in v]) for t, v in data.items()}
base = {t: T.masks(v) for t, v in data.items()}


def show(name, ms, keep=None):
    v, days = T.table(keep or data, ms, codes)
    (s, m), sci, b, top, word, n = T.result(v, np.random.default_rng(20261231), 10000)
    print(f"{name}: {n} days, {m[0]:.3f} {m[1]:.3f} {m[2]:.3f}; same stage over another {m[1] - m[2]:+.3f} ({top[0]:+.3f} to {top[1]:+.3f}); share {s:+.2f} ({sci[0]:+.2f} to {sci[1]:+.2f}) {word}", flush=True)


show("as planned", base)
ms = {}
for t, v in data.items():
    f = np.array([(t, r[0], r[2]) in own for r in v])
    ms[t] = tuple(m & (f[:, None] != f) for m in base[t])
show("the wearer against the other voices only, so never a whale with itself", ms)
show("the same across episodes only", {t: (base[t][0], ms[t][1], ms[t][2]) for t in data})
for low, high in ((300, 3600), (1800, 1e9), (3600, 1e9)):
    ms = {}
    for t, v in data.items():
        at = np.array([r[0] for r in v])
        d = abs(at[:, None] - at)
        ms[t] = base[t][0], base[t][1] & (d >= low) & (d < high), base[t][2] & (d >= low) & (d < high)
    show(f"other episodes {low / 60:.0f} min away or more" + (f", under {high / 60:.0f}" if high < 1e9 else ""), ms)
for a, b in (("down", "shallow"), ("down", "up"), ("up", "shallow"), ("deep", "shallow")):
    ms = {}
    for t, v in data.items():
        st = np.array([r[3] for r in v])
        ok = np.isin(st, (a, b))
        ms[t] = tuple(m & ok[:, None] & ok for m in base[t])
    show(f"calls at {a} and {b} only", ms)
first = {t: v for t, v in data.items() if t not in ("61b", "61c")}
show("without 2 March 2015", {t: base[t] for t in first}, first)
