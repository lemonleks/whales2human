"""Recount every number of T-CLICK-LETTERS that comes from clicks.csv.gz. Needs numpy. About a minute."""
import csv, gzip
from collections import Counter, defaultdict
import numpy as np
from check_tools import centres
from letters import HERE, NAMES, PITCH, marks, nearest, vector

R = list(csv.DictReader(gzip.open(HERE / "clicks.csv.gz", "rt")))
Z = np.array([[int(v) for v in r["shape"].split()] for r in R]) / 50; L = np.array([NAMES.index(r["letter"]) for r in R])
SEA = {"S04": "Dominica", "S62R": "Dominica", "S07": "Dominica", "S08": "Hawaii", "SanctSound": "Hawaii", "SADEON": "US Atlantic"}
sea = np.array([SEA[r["source"]] for r in R]); rng = np.random.default_rng(0); K = PITCH[:23] / 1000
print(f"{len(R)} clicks; letters given again from the rounded shapes: {(nearest(Z) == L).mean():.3f} the same")

print("\n1. Every sea uses all five letters: share of clicks, %")
print("   " + " " * 12 + "".join(f"{n:>6}" for n in NAMES))
for s in ("Dominica", "US Atlantic", "Hawaii"): print(f"   {s:12s}" + "".join(f"{v:6.0f}" for v in np.bincount(L[sea == s], minlength=5) / (sea == s).sum() * 100))
print("   strongest pitch, kHz")
for s in ("Dominica", "US Atlantic", "Hawaii"): print(f"   {s:12s}" + "".join(f"{K[Z[(sea == s) & (L == j)].mean(0).argmax()]:6.1f}" for j in range(5)))

print("\n2. Known callers off Dominica: how much of a call's mix of letters does the whale explain? Shuffled inside a day")
G = defaultdict(list)
for i, r in enumerate(R):
    if r["whale"]: G[r["recording"], r["call"], r["whale"], r["date"], r["type"]].append(i)
C = [(k[2], k[3], k[4], np.bincount(L[v], minlength=5) / len(v), len(v)) for k, v in G.items() if len(v) >= 3]
many = {w for w, n in Counter(c[0] for c in C).items() if n >= 4}; C = [c for c in C if c[0] in many]
for w in sorted(many):
    q = [c for c in C if c[0] == w]; print(f"   {w}: {len(q):3d} calls on {len({c[1] for c in q})} dates, " + " ".join(f"{n} {v:.2f}" for n, v in zip(NAMES, np.mean([c[3] for c in q], 0))))
def whales(C, name):
    m = np.array([c[3] for c in C]); w = np.unique([c[0] for c in C], return_inverse=True)[1]; d = np.unique([c[1] for c in C], return_inverse=True)[1]
    for i in range(d.max() + 1): m[d == i] -= m[d == i].mean(0)
    f = lambda w: sum((w == i).sum() * (m[w == i].mean(0) ** 2).sum() for i in range(w.max() + 1)) / (m ** 2).sum()
    o, n = f(w), []
    for _ in range(2000):
        v = w.copy()
        for i in range(d.max() + 1): j = np.flatnonzero(d == i); v[j] = v[rng.permutation(j)]
        n.append(f(v))
    print(f"   {name}: {o:.3f}, shuffled {np.mean(n):.3f}, p {(1 + (np.array(n) >= o - 1e-12).sum()) / 2001:.4f} ({len(C)} calls)")
whales(C, "all known callers"); whales([c for c in C if c[0] != "5727"], "without 5727"); whales([c for c in C if c[2] == "1+1+3"], "only the 1+1+3 rhythm")
q = [c[3][4] for c in C if c[0] == "5727"]; print("   5727: calls with every click I:", sum(v == 1 for v in q), "of", len(q))

print("\n3. Sorting again from other random starts (2,000 clicks from each large source): share of clicks with the same letter")
V = vector(Z); src = np.array([r["source"] for r in R])
def order(c): l = (V @ c.T * 2 - (c ** 2).sum(1)).argmax(1); b = [(Z[l == j][:, 12:].mean() - Z[l == j][:, :11].mean()) for j in range(len(c))]; return np.argsort(np.argsort(b))[l]
for k in (4, 5, 6):
    s = [order(centres(np.concatenate([V[r.choice(np.flatnonzero(src == q), min(2000, (src == q).sum()), replace=False)] for q in ("S04", "S07", "S08", "S62R", "SADEON")]), k, r)) for r in (np.random.default_rng(i) for i in range(5))]
    a = [(s[i] == s[j]).mean() for i in range(5) for j in range(i)]; print(f"   {k} letters: mean {np.mean(a):.2f}, worst {min(a):.2f}")

print("\n4. Atwood (5586) on tag sw061b, calls deeper than 60 m: share of clicks by letter, %. Old recipe has six letters, A O U dull")
T = list(csv.DictReader(open(HERE / "atwood.csv")))
for name, up in (("going down", False), ("going up", True)):
    q = [r for r in T if float(r["depth_m"]) >= 60 and (float(r["vertical_ms"]) < -.5 if up else float(r["vertical_ms"]) > .5)]
    a, b = "".join(r["old_letters"] for r in q), "".join(r["new_letters"] for r in q)
    print(f"   {name:10s} {len(q)} calls; old: dull {sum(a.count(c) for c in 'AOU') / len(a) * 100:.0f}; new: " + " ".join(f"{c} {b.count(c) / len(b) * 100:.0f}" for c in NAMES))
for name, f in (("deeper than 60 m", lambda d: d >= 60), ("above 20 m", lambda d: d < 20)):
    q = [[int(v) for v in r["shape"].split()] for r in T if f(float(r["depth_m"]))]; print(f"   strongest pitch {name}: {K[np.mean(q, 0).argmax()]:.1f} kHz ({len(q)} calls)")

print("   the old alphabet, one change at a time, all 28 calls: share of dull letters down / up, %")
for name, col in (("our first recipe", "old_letters"), ("only the 48 dB cut removed", "old_no_cut"), ("only one background per recording", "old_shared_background"), ("both", "old_both")):
    v = []
    for up in (False, True):
        a = "".join(r[col] for r in T if float(r["depth_m"]) >= 60 and (float(r["vertical_ms"]) < -.5 if up else float(r["vertical_ms"]) > .5)); v.append(sum(a.count(c) for c in "AOU") / len(a) * 100)
    print(f"   {name:34s} {v[0]:.0f} / {v[1]:.0f}")

print("\n5. Sound and rhythm together: a symbol is a letter plus a mark, 5 x 6 = 30 in calls of three clicks or more")
U = defaultdict(list)
for i, r in enumerate(R): U[r["source"], r["recording"], r["call"]].append(i)
U = list(U.values()); MK = list("bsml.+"); M = np.array([MK.index(r["mark"]) for r in R]); S = L * 6 + M; call = np.empty(len(R), int)
for k, v in enumerate(U): call[v] = k
print(f"   marks given again from the times: {np.mean([a == R[i]['mark'] for v in U for a, i in zip(marks([float(R[i]['t']) for i in v]), v)]):.3f} the same (a click shared by two calls is listed once)")
H = {s: np.bincount(S[sea == s], minlength=30) for s in ("Dominica", "US Atlantic", "Hawaii")}
for s, h in H.items(): print(f"   {s:12s} symbols used at least five times: {(h >= 5).sum()} of 30")
print("   in all three:", (np.array(list(H.values())) >= 5).all(0).sum(), "; expected if letter and mark were independent:", sum(all(np.bincount(L[sea == s], minlength=5)[j] * np.bincount(M[sea == s], minlength=6)[m] / (sea == s).sum() >= 5 for s in H) for j in range(5) for m in range(6)))
import re; from datetime import date
def day(r):
    m = re.search(r"_(\d{2})(\d{2})(\d{2})\d{6}\.", r["recording"]) if r["source"] == "SanctSound" else re.search(r"20(\d{2})(\d{2})(\d{2})", r["recording"]); return date(2000 + int(m[1]), int(m[2]), int(m[3])).toordinal()
print("   encounters (recording days at most one day apart count once), and in how many each letter is used at least five times")
for s in ("US Atlantic", "Hawaii"):
    D = np.array([day(r) for r in R if SEA[r["source"]] == s]); l = L[sea == s]; u = np.unique(D); e = np.searchsorted(u[np.r_[True, np.diff(u) > 1]], D, "right")
    print(f"   {s:12s} {len(set(e))} encounters on {len(u)} days; " + " ".join(f"{n} {sum((l[e == k] == j).sum() >= 5 for k in set(e))}" for j, n in enumerate(NAMES)))
print("   share of clicks by mark, %" + "".join(f"{m:>6}" for m in MK))
for s in H: print(f"   {s:26s}" + "".join(f"{v:6.0f}" for v in np.bincount(M[sea == s], minlength=6) / (sea == s).sum() * 100))
def info(a, b):
    p = np.bincount(a * 6 + b, minlength=30).reshape(5, 6) / len(a); e = p.sum(1, keepdims=True) * p.sum(0); return (p[p > 0] * np.log2(p[p > 0] / e[p > 0])).sum()
def within(l, c): o = np.lexsort((rng.random(len(c)), c)); q = np.argsort(c, kind="stable"); n = l.copy(); n[q] = l[o]; return n
print("   does the mark tell the sound? bits per click; chance keeps each call's letters and shuffles their places")
for s in H:
    k = sea == s; o = info(L[k], M[k]); n = np.array([info(within(L[k], call[k]), M[k]) for _ in range(1000)]); print(f"   {s:12s} {o:.3f}, shuffled {n.mean():.3f}, p {(1 + (n >= o).sum()) / 1001:.3f}; the sound alone carries {-(lambda p: (p * np.log2(p)).sum())(np.bincount(L[k], minlength=5) / k.sum()):.2f} bits")
print("   calls written the same way in rhythm, two recordings of one source: how often is the sound of the click in the same place the same?")
for s in H:
    W = defaultdict(list)
    for v in U:
        if sea[v[0]] == s: W[R[v[0]]["source"], "".join(R[i]["mark"] for i in v)].append(v)
    a = b = n = 0; src_l = {q: np.bincount(L[src == q], minlength=5) / (src == q).sum() for q in set(src)}
    for (q, w), g in W.items():
        for x in range(len(g)):
            for y in range(x):
                if R[g[x][0]]["recording"] != R[g[y][0]]["recording"]: a += (L[g[x]] == L[g[y]]).mean(); n += 1; b += (src_l[q] ** 2).sum()
    print(f"   {s:12s} {a / n:.2f}, any two clicks of the source {b / n:.2f} ({n} pairs of calls)")
