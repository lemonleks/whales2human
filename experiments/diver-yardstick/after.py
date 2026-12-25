"""Attempts to break the result, all chosen after the score.    python -I after.py INPUTS"""
import copy
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import yardstick as y  # noqa: E402

c = y.c
folder = sys.argv[1]
Z, X = y.ziphius(folder)
y.window(Z, 48), y.window(X, 48)
fresh = [w for w in Z if w.group in y.FRESH]
S = y.sperm(folder)
rng = np.random.default_rng(1)

print("1. The planned score with other seeds for the moved companions and the redraws")
for s in range(1, 6):
    r = y.measure(fresh, np.random.default_rng(s), 999, 10000, 150.0)
    print(f"  seed {s}: {r['gain']:+.1f} ({r['range'][0]:+.1f} to {r['range'][1]:+.1f}), p {r['p']:.3f}", flush=True)
print("2. The planned score without one encounter")
for g in y.FRESH:
    r = y.measure([w for w in fresh if w.group != g], rng, 199, 4000, 150.0)
    print(f"  without {g}: {r['cases']} cases, {r['gain']:+.1f} ({r['range'][0]:+.1f} to {r['range'][1]:+.1f}), p {r['p']:.3f}", flush=True)


def moves(W, reach, shift=None, km=None, keep=None):
    """for each encounter: moves with a companion on record, and those within `reach` minutes of the same move of a companion"""
    out = {}
    for i, w in enumerate(W):
        for j, b in enumerate(W):
            if i == j or w.group != b.group:
                continue
            d = (0 if shift is None else int(shift[j])) + b.t0 - w.t0
            for s in (0, 1):
                f = lambda q: np.flatnonzero((q.down[1:] == s) & (q.down[:-1] == 1 - s)) + 1
                e, o = f(w), f(b) + d
                k = e - d
                ok = (k >= reach) & (k < len(b.down) - reach)
                e, k = e[ok], k[ok]
                ok = c.near(w, b, e, np.clip(e + w.t0 - b.t0, 0, len(b.down) - 1), km) & ~np.isnan(b.down[k - reach]) & ~np.isnan(b.down[k + reach])
                if keep is not None:
                    ok &= keep(w, e)
                e = e[ok]
                g = w.group
                if g == "gulf07":
                    g += " March" if (w.t0 + (e[0] if len(e) else 0)) * 60 < 1175385600 else " April"
                a = out.setdefault(g, np.zeros(2))
                a += len(e), (np.abs(e[:, None] - o[None]).min(1) <= reach).sum() if len(o) and len(e) else 0
    return out


def scale(W, reach=2, draws=199, boot=10000, **how):
    A = moves(W, reach, **how)
    M = [moves(W, reach, c.shifts(W, rng), **how) for _ in range(draws)]
    g = [k for k in A if A[k][0] > 0]
    n, h = np.array([A[k] for k in g]).T
    q = np.array([np.sum([m[k] for m in M if k in m], 0) for k in g])
    q = q[:, 1] / np.maximum(q[:, 0], 1)
    C = rng.integers(0, len(g), (boot, len(g)))
    f = lambda n, h, q: 100 * (h.sum(-1) / n.sum(-1) - (q * n).sum(-1) / n.sum(-1)) / (1 - (q * n).sum(-1) / n.sum(-1))
    again = f(n[C], h[C], q[C])
    alike = 100 * (h / n - q) / (1 - q)
    return dict(n=int(n.sum()), joint=f(n, h, q), range=np.percentile(again, [2.5, 97.5]), again=again, each=list(zip(g, n.astype(int), h.astype(int), alike)))


def tell(name, r):
    print(f"  {name:52s} {r['n']:5d} moves, {len(r['each']):2d} encounters: joint beyond chance {r['joint']:+5.1f}% ({r['range'][0]:+.1f} to {r['range'][1]:+.1f})", flush=True)


print("3. The second scale, whole encounters drawn again")
z, x, s = scale(fresh), scale(X), scale(S)
for n, r in (("goose-beaked whales tagged together, 6 new", z), ("strangers", x), ("sperm whales", s)):
    tell(n, r)
    print("     " + "; ".join(f"{g} {h}/{m}, {a:+.0f}%" for g, m, h, a in r["each"]))
d = z["again"] - rng.permutation(s["again"])
print(f"  goose-beaked less sperm whales {z['joint'] - s['joint']:+.1f} points ({np.percentile(d, 2.5):+.1f} to {np.percentile(d, 97.5):+.1f})")
for k in (1, 5, 10):
    tell(f"goose-beaked, within {k} min", scale(fresh, k)), tell(f"strangers, within {k} min", scale(X, k)), tell(f"sperm whales, within {k} min", scale(S, k))
print("4. Closer sperm whales (Gulf of California by satellite positions; Dominica and Bahamas have none and are left out)")
G = [w for w in S if w.group == "gulf07"]
for km in (10, 5, 2, 1, .5):
    tell(f"Gulf, companions within {km} km", scale(G, km=km))
print("5. Sperm whales in the first 48 hours after tagging, as for the others")
T = []
for w in S:
    if w.group == "gulf07":                                           # two taggings, in March and in April
        w = copy.copy(w)
        same = [q for q in G if (q.t0 * 60 < 1175385600) == (w.t0 * 60 < 1175385600)]
        t = max(q.t0 for q in same)
        m = w.t0 + np.arange(len(w.down))
        w.x = np.where((m >= t) & (m < t + 2880), w.x, np.nan)
    T.append(w)
tell("sperm whales, first 48 hours", scale(T))
print("6. Goose-beaked whales, times with sonar on record left out")
tell("second scale", scale(fresh, keep=lambda w, e: ~w.sonar[np.clip(e, 0, len(w.sonar) - 1)] & ~w.sonar[np.clip(e - 1, 0, len(w.sonar) - 1)]))
print("7. Is it one record filed twice? Deep dives of two whales begun within 2 minutes of each other: how far apart in length and start")
F, _ = y.california(folder)
import csv  # noqa: E402
depth = {}
for r in csv.DictReader(open(Path(folder) / "falcone-2017-ziphius-socal/Falcone_ZcPaperMetaData/qR-FD-AB.txt", encoding="latin1")):
    t = y.dt.datetime.strptime(r["StartTime"], "%m/%d/%Y %H:%M:%S").replace(tzinfo=y.UTC).timestamp()
    depth.setdefault(r["TagID"], []).append((t, float(r["DurAvg"]), float(r["DepthAvg"])))
for a, b in (("14", "15"), ("14", "16"), ("15", "16"), ("19", "20"), ("22", "23"), ("24", "25"), ("36", "37")):
    P = [(abs(p[0] - q[0]), abs(p[1] - q[1]) * 60, abs(p[2] - q[2])) for p in depth[a] for q in depth[b] if abs(p[0] - q[0]) <= 120]
    if P:
        P = np.array(P)
        print(f"  {a} and {b}: {len(P)} dives; median difference in start {np.median(P[:, 0]):.0f} s, in length {np.median(P[:, 1]):.0f} s, in depth {np.median(P[:, 2]):.0f} m; the same to 1 s and 1 m: {((P[:, 1] < 1) & (P[:, 2] < 1)).sum()}")
    else:
        print(f"  {a} and {b}: none")
print("8. How long they stay in step: joint share by day after the last tag, new encounters")
for lo in (0, 1, 2, 4, 7, 14):
    hi = {0: 1, 1: 2, 2: 4, 4: 7, 7: 14, 14: 60}[lo]
    W = [copy.copy(w) for w in fresh]
    y.window(W, 24 * hi)
    for w in W:
        m = np.flatnonzero(~np.isnan(w.x))
        w.x = w.x.copy()
        w.x[m[:1440 * lo]] = np.nan
        w.y = w.x
    r = scale(W, draws=99, boot=100)
    print(f"  day {lo} to {hi}: " + "; ".join(f"{g} {h}/{m}, {a:+.0f}%" for g, m, h, a in r["each"]), flush=True)
