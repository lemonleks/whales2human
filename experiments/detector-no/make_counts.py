"""Writes the grouped counts that replay.py reads, from our own score files (not public, so others can only read this).  python -P make_counts.py ROOT OUT
No file names, no click times: minutes, blocks, days and recordings are numbered. 18 September and 31 July 2017 are days of S08."""
import csv, pickle, sys
from pathlib import Path
import numpy as np
R0, OUT = Path(sys.argv[1]), Path(sys.argv[2]); T = R0 / "esp-papers/try/detector"; sys.path[:0] = [str(T), str(R0 / "coda-ocean/three")]
import array_gate as G, array_read as R, read_mixed as M
I = M.I; NAMES = [f"{a}{s}" for a in ("control", "planted", "real", "mixed", "second") for s in (1, 2)]; DAYS = {"1706_20170918": "18 September", "1706_20170731": "31 July"}
V = {n: M.load("array_" + n) for n in NAMES}
GATE = [r for r in pickle.load(open(R0 / "cache/three/array_gate.pkl", "rb")) if r["day"] == R.D18]
said = lambda rows, c: int(sum((r["s"] >= c).sum() for r in rows if r["day"] == R.D18))
def at(rows, total):
    """the cut at which these rows make `total` reports on 18 September"""
    return float(np.sort(np.concatenate([r["s"] for r in rows if r["day"] == R.D18]))[::-1][total - 1])
def matches(rows, cut):
    """as array_gate.share, but whole counts: a row for each minute with a click of 12 dB or more"""
    out = []
    for r in rows:
        p = np.sort(r["t"][r["s"] >= cut]); L = r["L"]; u = L[(L[:, 2] > 0) & (L[:, 1] >= 12), 0]; a = np.sort(L[:, 0])
        if r["day"] not in DAYS or not len(u): continue
        asked, hit = [], []
        for h in G.SHIFT:
            w = u + h; w = w[(w > 0) & (w < r["sec"])]
            if len(w): w = w[np.min(np.abs(a[np.clip(np.searchsorted(a, w)[:, None] + [-1, 0], 0, len(a) - 1)] - w[:, None]), axis=1) > .01]
            asked.append(len(w)); hit.append(int(G.near(p, w).sum()) if len(w) else 0)
        out.append((DAYS[r["day"]], int(r["key"].split("_")[2][:4]) // 10, len(u), int(G.near(p, u).sum()), len(p), asked, hit))
    return out
def save(name, head, rows):
    with open(OUT / name, "w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(rows)
sp = lambda v: " ".join(map(str, v)); minutes, found = None, []
jobs = [(n, k, V[n]["real"], V[n][k]) for n in NAMES for k in ("strict", "loose")]
jobs += [(n, "as control", V[n]["real"], at(V[n]["real"], said(V["control" + n[-1]]["real"], V["control" + n[-1]]["strict"]))) for n in NAMES if n[:-1] != "control"]
jobs += [(n, "as in use", V[n]["real"], at(V[n]["real"], said(GATE, .9612))) for n in NAMES] + [("in use", "strict", GATE, .9612), ("in use", "loose", GATE, .4123)]
for n, k, rows, c in jobs:
    A = matches(rows, c); blocks = {d: sorted({a[1] for a in A if a[0] == d}) for d in DAYS.values()}
    if minutes is None: minutes = [(i + 1, a[0], blocks[a[0]].index(a[1]) + 1, a[2], *a[5]) for i, a in enumerate(A)]; at18 = [m for m in minutes if m[1] == "18 September"]
    use = minutes if n != "in use" else at18; A = A if n != "in use" and not k.startswith("as") else [a for a in A if a[0] == "18 September"]; use = use if len(use) == len(A) else at18
    if n == "in use": first = [(m[1], m[3]) for m in use]; assert first == [(a[0], a[2]) for a in A], "other minutes"
    assert [(m[1], m[2], m[3], *m[4:]) for m in use] == [(a[0], blocks[a[0]].index(a[1]) + 1, a[2], *a[5]) for a in A], (n, k)
    found += [(n, k, f"{c:.7g}", m[0], a[3], a[4], sp(a[6])) for m, a in zip(use, A)]
save("minutes.csv", ["minute", "day", "block", "clicks", *[f"asked_{h:+.1f}" for h in G.SHIFT]], minutes)
save("matches.csv", ["network", "cut_name", "cut", "minute", "found", "reports", "found_shifted"], found)
# other sound: one row a recording for S08 and SanctSound, one row in all for killer whales, whose file terms are unclear
rows = []; N = V["control1"]["D"][1]
for k in ("dolphin", "quiet", "sonar", "shrimp", "orca"):
    names = sorted(N[k]); days = sorted({x[0] for x in N[k].values()}); group = [[x] for x in names] if k != "orca" else [names]
    for i, g in enumerate(group):
        day = "all" if k == "orca" else ({d[-8:]: v for d, v in DAYS.items() if k == "dolphin"}.get(N[k][g[0]][0], f"day {days.index(N[k][g[0]][0]) + 1}")); f = lambda n, c: int(sum(V[n]["D"][1][k][x][2][c] for x in g))
        rows.append((k, day, i + 1 if k != "orca" else "all", f"{sum(N[k][x][1] for x in g):.7g}", *[f(n, c) for n in NAMES for c in (V["control" + n[-1]]["gl"], V[n]["gl"], V[n]["gl"] - 1, V[n]["gs"], V[n]["gs"] - 1)]))
save("false.csv", ["kind", "day", "recording", "minutes", *[f"{n} {c}" for n in NAMES for c in ("control loose", "loose", "loose step below", "strict", "strict step below")]], rows)
rows = []
for n in NAMES:
    for (sound, sea), v in sorted(V[n]["D"][0].items()):
        if sound == "hunting":
            for i, d in enumerate(sorted(v)): rows.append((n, sea, i + 1, *[int(v[d][V[n][g]][j]) for g in ("gl", "gs") for j in (0, 1)]))
save("planted.csv", ["network", "sea", "sea_day", "found_loose", "clicks_loose", "found_strict", "clicks_strict"], rows)
