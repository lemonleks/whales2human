"""Replays the decision of T-4477 from the grouped counts in counts/, with the locked rule of rule.py.
Usage: uv run --with numpy python replay.py        (some seconds; compares itself with networks.csv and stops if they differ)
Not from counts: the shares of planted coda clicks, read from networks.csv."""
import csv, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H)]; sys.dont_write_bytecode = True
from rule import marks
read = lambda f: list(csv.DictReader(open(H / f))); NET = {r["network"]: r for r in read("networks.csv")}; ARMS = ("control", "planted", "real", "mixed", "second"); D18, JUL = "18 September", "31 July"
M = {r["minute"]: r for r in read("counts/minutes.csv")}; ASK = {k: np.array([int(v) for c, v in r.items() if c.startswith("asked")]) for k, r in M.items()}; S = defaultdict(list); CUT = {}
for r in read("counts/matches.csv"):
    m = M[r["minute"]]; a = ASK[r["minute"]]; h = np.array([int(v) for v in r["found_shifted"].split()]); luck = float((h[a > 0] / a[a > 0]).mean()) if (a > 0).any() else 0.
    S[r["network"], r["cut_name"]].append((int(m["clicks"]), int(r["found"]), luck, int(r["reports"]), int(m["block"]), m["day"], h.sum(), a.sum())); CUT[r["network"], r["cut_name"]] = float(r["cut"])
F = read("counts/false.csv"); P = read("counts/planted.csv")
def share(A):
    """found, with the share that shifted times find taken off"""
    n, f, c = (np.array([a[i] for a in A], float) for i in range(3)); e = (n * c).sum() / n.sum(); return (f.sum() / n.sum() - e) / (1 - e)
day = lambda k, d=D18: [a for a in S[k] if a[5] == d]
def less(k, c, drop=None):
    """gain on 18 September and its 95% range over 10-minute blocks drawn again, the same for both"""
    A, B = ([a for a in day(x) if a[4] != drop] for x in (k, c)); g = defaultdict(list); [g[a[4]].append(i) for i, a in enumerate(A)]; q = list(g.values()); r = np.random.default_rng(20261225); d = []
    for _ in range(2000): j = [i for z in r.integers(0, len(q), len(q)) for i in q[z]]; d.append(share([A[i] for i in j]) - share([B[i] for i in j]))
    return share(A) - share(B), *np.percentile(d, [2.5, 97.5])
def rate(kind, column, drop=None): v = [r for r in F if r["kind"] == kind and not (kind == "dolphin" and r["day"] == drop)]; return sum(int(r[column]) for r in v) / sum(float(r["minutes"]) for r in v)
def hunting(n): return np.mean([sum(int(r["found_loose"]) for r in P if r["network"] == n and r["sea"] == s) / sum(int(r["clicks_loose"]) for r in P if r["network"] == n and r["sea"] == s) for s in ("atlantic", "hawaii")])
def study(a, s, block=None, dolphins=None):
    n, c = f"{a}{s}", f"control{s}"; st, lo = less((n, "strict"), (c, "strict"), block), less((n, "loose"), (c, "loose"), block); q = dict(strict=st[0], low=st[1], high=st[2], loose=lo[0], hunting=hunting(n) - hunting(c), coda=float(NET[n]["planted_coda"]) - float(NET[c]["planted_coda"]))
    for k in ("dolphin", "quiet"): q["arm_" + k] = rate(k, n + " control loose", dolphins); q["con_" + k] = rate(k, c + " control loose", dolphins)
    return q
def ratio(a, kind):
    v = [r for r in F if r["kind"] == kind]; A, C = (np.array([sum(int(r[f"{x}{s} control loose"]) for s in (1, 2)) for r in v], float) for x in (a, "control")); out = f"{A.sum() / C.sum():.2f} times, {A.sum():.0f} against {C.sum():.0f}"
    if len(v) < 2: return out + ", no range: one total only"
    i = np.random.default_rng(20261228).integers(0, len(v), (2000, len(v))); b = A[i].sum(1) / np.maximum(C[i].sum(1), 1); return out + " (%.2f to %.2f)" % tuple(np.percentile(b, [2.5, 97.5]))
print("1. The cuts: at most 10 (loose) or 1 (strict) false a minute in the worst of four kinds, and one step lower is over the limit")
for n in NET:
    for c, top in (("loose", 10), ("strict", 1)):
        w = {k: rate(k, f"{n} {c}") for k in ("dolphin", "orca", "sonar", "shrimp")}; b = max(rate(k, f"{n} {c} step below") for k in w); assert max(w.values()) <= top < b, (n, c); print(f"   {n:9s} {c:6s} {CUT[n, c]:.4f}  worst: {max(w, key=w.get)} {max(w.values()):.2f}, one step lower {b:.2f}")
print("2. The shares of networks.csv, from the counts")
for n, r in NET.items():
    got = dict(sep18_loose=share(day((n, "loose"))), sep18_strict=share(day((n, "strict"))), jul31_loose=share(day((n, "loose"), JUL)), jul31_strict=share(day((n, "strict"), JUL)), planted_hunting=hunting(n), **{"false_" + k: rate(k, f"{n} control loose") for k in ("orca", "sonar", "dolphin", "quiet", "shrimp")}); bad = {k: (v, r[k]) for k, v in got.items() if abs(v - float(r[k])) > 6e-5}; assert not bad, (n, bad)
print("   all 10 networks, 10 columns each: the same")
print("3. 18 September, strict cut: clicks, found, reports, shifted times found of asked, share after luck")
for n in [*NET, "in use"]: A = day((n, "strict")); print(f"   {n:9s} {sum(a[0] for a in A)} {sum(a[1] for a in A):6d} {sum(a[3] for a in A):6d} {sum(a[6] for a in A):6d} of {sum(a[7] for a in A)}  {share(A):.3f}")
print("4. The rule (three marks, all must hold)")
for a in ARMS[1:]:
    Q = [study(a, s) for s in (1, 2)]; print(f"   {a}: strict", "; ".join(f"{q['strict']:+.3f} ({q['low']:+.3f} to {q['high']:+.3f})" for q in Q), "| loose", " ".join(f"{q['loose']:+.3f}" for q in Q), "| marks", marks(Q), "PASSED" if all(marks(Q)) else "FAILED", "| older mark 3:", marks(Q, False)[2])
    for k in ("dolphin", "quiet", "orca", "sonar", "shrimp"): print(f"      false, {k}, both seeds: {ratio(a, k)}")
    if a in ("planted", "real"): continue
    L = {b: [study(a, s, block=b) for s in (1, 2)] for b in sorted({x[4] for x in day(("control1", "strict"))})}; print("      without each 10-minute block, strict:", "; ".join(f"seed {s + 1} {min(q[s]['strict'] for q in L.values()):+.3f} to {max(q[s]['strict'] for q in L.values()):+.3f}" for s in (0, 1)), "| passes in", sum(all(marks(q)) for q in L.values()), "of", len(L))
    for d in (JUL, D18): q = [study(a, s, dolphins=d) for s in (1, 2)]; print(f"      without the dolphins of {d}: {sum(z['arm_dolphin'] for z in q) / sum(z['con_dolphin'] for z in q):.2f} times | marks", marks(q))
print("5. Each block of 18 September alone, strict: clicks, control 1, mixed 1, control 2, mixed 2")
for b in sorted({x[4] for x in day(("control1", "strict"))}): B = [[a for a in day((n, "strict")) if a[4] == b] for n in ("control1", "mixed1", "control2", "mixed2")]; print(f"   {b:2d} {sum(a[0] for a in B[0]):5d}", " ".join(f"{share(x):.3f}" for x in B))
print("6. Equal numbers of reports on 18 September. Looked up after the score, decides nothing")
for a in ARMS[1:]: print(f"   {a} with the control's number:", "; ".join(f"seed {s}: {sum(x[3] for x in day((f'{a}{s}', 'as control')))} reports, {share(day((f'{a}{s}', 'as control'))):.3f}, " + "gain %+.3f (%+.3f to %+.3f)" % less((f"{a}{s}", "as control"), (f"control{s}", "strict")) for s in (1, 2)))
print("   with the number of the detector in use at its counting cut:", "; ".join(f"{n} {share(day((n, 'as in use'))):.3f}" for n in NET), f"; in use {share(day(('in use', 'strict'))):.3f}")
