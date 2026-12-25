"""After the tempo score, no plan: is one kind of the rule really two types of coda, a slow 1+1+3 and a quick 5R? Uses tempo.py.

Usage: python3 -I experiments/setting-dive/tempo_after.py retag.csv S06_DIR"""
import csv
import importlib.util
import pathlib
import re
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("tempo", pathlib.Path(__file__).with_name("tempo.py"))
Q = importlib.util.module_from_spec(spec)
spec.loader.exec_module(Q)
T = Q.T
data = T.tags(sys.argv[1], sys.argv[2])
x = Q.tempos(sys.argv[1], data)
shape = {}
for r in csv.DictReader(open(sys.argv[1], encoding="utf-8-sig")):
    n = int(float(r["nClicks"]))
    g = np.array([float(r[f"ICI{i}"] or 0) for i in range(1, min(n, 41))])
    if n > 2 and g.min() > 0:
        shape.setdefault((r["Tag"][2:].lstrip("0"), float(r["TsTo"]), r["Whale"]), g / g.sum())
first = {t: np.array([shape[t, r[0], r[2]][0] for r in v]) for t, v in data.items()}

print("calls named 5LLss: length in seconds and ratio of the first gap to the last, by stage")
rows = [(r[3], 4 * np.exp(x[t][i]), shape[t, r[0], r[2]][0] / shape[t, r[0], r[2]][3]) for t, v in data.items() for i, r in enumerate(v) if r[4] == Q.MAIN]
for s in ("down", "up", "shallow", "deep"):
    q = np.array([r[1:] for r in rows if r[0] == s])
    print(f"  {s}: {len(q)} calls, length quantiles " + " ".join(f"{z:.2f}" for z in np.quantile(q[:, 0], (.05, .25, .5, .75, .95))) + f"; under 0.55 s {(q[:, 0] < .55).sum()}, of these with a ratio under 2: {((q[:, 0] < .55) & (q[:, 1] < 2)).sum()}; from 0.55 s on with a ratio under 2: {((q[:, 0] >= .55) & (q[:, 1] < 2)).sum()}")


def show(name, keep):
    ps = {}
    for t, v in data.items():
        k = np.unique([r[4] for r in v], return_inverse=True)[1]
        same = (k[:, None] == k) & keep(t, v)
        ps[t] = [np.nonzero(m & same) for m in T.masks(v)]
    m, days = Q.table(data, ps, x)
    (s, a), sci, base, top, word, n = Q.result(m, 20261232, T.DRAWS)
    a = -a
    print(f"{name}: {n} days, episode {a[0]:.3f}, same stage {a[1]:.3f}, another stage {a[2]:.3f}; another minus same {a[2] - a[1]:+.3f} ({top[0]:+.3f} to {top[1]:+.3f}); share {s:+.2f} ({sci[0]:+.2f} to {sci[1]:+.2f}) {word}", flush=True)


def both(ok):
    return ok[:, None] & ok


long = {t: 4 * np.exp(x[t]) for t in data}
main = {t: np.array([r[4] == Q.MAIN for r in v]) for t, v in data.items()}
show("as planned", lambda t, v: True)
show("1+1+3 with the first gap at least twice the last", lambda t, v: both(main[t] & np.array([shape[t, r[0], r[2]][0] >= 2 * shape[t, r[0], r[2]][-1] for r in v])))
show("the same and 0.55 s or longer", lambda t, v: both(main[t] & (long[t] >= .55) & np.array([shape[t, r[0], r[2]][0] >= 2 * shape[t, r[0], r[2]][-1] for r in v])))


def near(t, v):
    out = np.zeros((len(v),) * 2, bool)
    g = [shape[t, r[0], r[2]] for r in v]
    for n in sorted({len(z) for z in g}):
        i = np.array([j for j, z in enumerate(g) if len(z) == n])
        a = np.array([g[j] for j in i])
        out[np.ix_(i, i)] = abs(a[:, None] - a).sum(2) < .15
    return out


show("one kind and nearly one shape, parts of the call differ by under .15 in sum", near)
own = {(r["Tag"][2:].lstrip("0"), float(r["TsTo"]), r["Whale"]) for r in csv.DictReader(open(sys.argv[1], encoding="utf-8-sig")) if r["Focal"] == "1.0"}


def cross(t, v):
    f = np.array([(t, r[0], r[2]) in own for r in v])
    return f[:, None] != f


show("the wearer against other voices only", cross)

# The rule split at the thin place between the two types of five clicks
five = np.array([long[t][i] for t, v in data.items() for i, r in enumerate(v) if r[4][:1] == "5"])
print("calls of five clicks by length: " + ", ".join(f"{a:.2f} to {a + .1:.2f} s {((five >= a) & (five < a + .1)).sum()}" for a in np.arange(.2, 1.0, .1)))
name = {t: np.array([r[4] + ("q" if r[4][:1] == "5" and long[t][i] < .55 else "") for i, r in enumerate(v)]) for t, v in data.items()}
show("one kind, quick calls of five clicks (under 0.55 s) taken as a kind of their own", lambda t, v: name[t][:, None] == name[t])
show("1+1+3 of the rule from 0.55 s on", lambda t, v: both(main[t] & (long[t] >= .55)))


def nodrop(gone):
    return lambda t, v: (name[t][:, None] == name[t]) & (v[0][5] not in gone)


show("quick calls apart, without sw133 and sw091", nodrop(("sw133", "sw091")))
kinds = sorted({k for v in name.values() for k in v})
ms = {t: T.masks(v) for t, v in data.items()}
for label, codes in (("quick calls of five apart", {t: np.array([kinds.index(k) for k in v]) for t, v in name.items()}),
                     ("number of clicks and quick or not, no rhythm", {t: np.array([r[4][:2] == "11" and 11 or int(r[4][0]) if r[4][:2] != "10" else 10 for r in v]) * 2 + np.char.endswith(name[t], "q") for t, v in data.items()})):
    v, days = T.table(data, ms, codes)
    (s, m), sci, base, top, word, n = T.result(v, np.random.default_rng(20261233), T.DRAWS)
    print(f"FIRST SCORE, kinds with {label}: {n} days, {m[0]:.3f} {m[1]:.3f} {m[2]:.3f}, share {s:+.2f} ({sci[0]:+.2f} to {sci[1]:+.2f}) {word}")
    if label.startswith("quick"):
        print("   by day " + "; ".join(f"{d} {r[0]:.2f} {r[1]:.2f} {r[2]:.2f}" for d, r in zip(days, v) if np.isfinite(r).all()))

# T-1866 calls a gap long above 1.5 medians. Its steps for calls of one kind, our short count (no removal of copies on two tags, REC as episode, calls with a stage only)
theirs = {}
for t, v in data.items():
    g = [shape[t, r[0], r[2]] for r in v]
    theirs[t] = np.array([f"{len(z) + 1}" + "".join("L" if y > 1.5 * np.median(z) else "s" for y in z) for z in g])
plain = [(4 * np.exp(x[t][i]), r[4]) for t, v in data.items() for i, r in enumerate(v) if theirs[t][i] == "5ssss"]
print(f"its kind of five clicks without a long gap: {len(plain)} calls, {sum(a < .55 for a, _ in plain)} under 0.55 s, {sum(k == Q.MAIN for _, k in plain)} named 1+1+3 by our rule")
split = {t: np.array([k + ("q" if k[0] == "5" and long[t][i] < .55 else "") for i, k in enumerate(v)]) for t, v in theirs.items()}
found = {}
for label, kinds_of in (("its kinds", theirs), ("its kinds, quick calls of five apart", split)):
    day = {}
    for t, v in data.items():
        at = np.array([r[0] for r in v])
        rec, who = (np.array([r[i] for r in v]) for i in (1, 2))
        same = np.triu(kinds_of[t][:, None] == kinds_of[t], 1)
        one, d, far = rec[:, None] == rec, abs(at[:, None] - at), abs(x[t][:, None] - x[t])
        ms3 = same & one & (who[:, None] != who) & (d <= 5), same & one & (who[:, None] != who) & (d > 15), same & ~one
        day.setdefault(v[0][5], []).append([far[m].mean() if m.sum() >= 10 else np.nan for m in ms3])
    found[label] = np.array([np.nanmean(np.array(z), 0) if np.isfinite(np.array(z)).any() else [np.nan] * 3 for z in day.values()])
common = np.all([np.isfinite(v).all(1) for v in found.values()], 0)
for label, v in found.items():
    v = v[common]
    b = v[np.random.default_rng(20261234).integers(len(v), size=(T.DRAWS, len(v)))].mean(1)
    a = v.mean(0)
    print(f"AS IN T-1866, {label}: {len(v)} days, within 5 s {a[0]:.3f}, episode {a[1]:.3f}, other episodes of the tag {a[2]:.3f}; episode minus 5 s {a[1] - a[0]:+.3f} ({np.quantile(b[:, 1] - b[:, 0], .025):+.3f} to {np.quantile(b[:, 1] - b[:, 0], .975):+.3f}); other minus episode {a[2] - a[1]:+.3f} ({np.quantile(b[:, 2] - b[:, 1], .025):+.3f} to {np.quantile(b[:, 2] - b[:, 1], .975):+.3f})")

# The type names of the authors of the table in place of our rule and our cut
label = {}
for r in csv.DictReader(open(sys.argv[1], encoding="utf-8-sig")):
    label.setdefault((r["Tag"][2:].lstrip("0"), float(r["TsTo"]), r["Whale"]), r["guy_coda_type"])
typed = {t: np.array([label[t, r[0], r[2]] or "none" for r in v]) for t, v in data.items()}
quick = [typed[t][i] for t in data for i in range(len(data[t])) if main[t][i] and long[t][i] < .55]
slow = [typed[t][i] for t in data for i in range(len(data[t])) if main[t][i] and long[t][i] >= .55]
for what, z in (("under 0.55 s", quick), ("from 0.55 s on", slow)):
    k, n = np.unique(z, return_counts=True)
    print(f"AUTHORS' TYPES of our 5LLss {what}: " + ", ".join(f"{k[i]} {n[i]}" for i in np.argsort(-n)[:6]))
named = {t: np.array([not re.search("noise|none|nan", k, re.I) for k in v]) for t, v in typed.items()}
show("AUTHORS' TYPES, tempo within one type", lambda t, v: both(named[t]) & (typed[t][:, None] == typed[t]))
every = sorted({k for v in typed.values() for k in v})
v, days = T.table(data, {t: tuple(m & both(named[t]) for m in ms[t]) for t in data}, {t: np.array([every.index(k) for k in v]) for t, v in typed.items()})
(s, m), sci, base, top, word, n = T.result(v, np.random.default_rng(20261235), T.DRAWS)
print(f"FIRST SCORE with the AUTHORS' TYPES: {n} days, {m[0]:.3f} {m[1]:.3f} {m[2]:.3f}, share {s:+.2f} ({sci[0]:+.2f} to {sci[1]:+.2f}) {word}; {sum(z.sum() for z in named.values())} of {sum(map(len, named.values()))} calls have a type")
