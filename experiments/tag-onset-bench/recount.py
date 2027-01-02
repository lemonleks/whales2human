"""A second program for four cells of the tag onset bench.

Added on 2027-01-02 by the supervisor of the run, after the table was read. It was
written from plan.md alone and does not import tools/tag_onset_bench.py. It recounts:

- the census: tags, hunts, buzzes inside and outside a hunt, hours, encounters;
- studies of all 29 encounters with nothing there, in W0 and in W1, both scores, read
  against zero by the bootstrap (Zb) and by the sign test (Zs).

With 29 fixed listeners an encounter mean depends only on the pair of listener and
stranger, so a study is one stranger drawn for each listener. The random streams are
this file's own (numpy default_rng(20270102)), and the bootstrap draws fresh positions
for every study where the bench fixes one list. The rates therefore agree with
output.txt only within their sampling error, not to the digit. The census has to agree
exactly. No band is recounted here.

From the repository root:

    python3 -I experiments/tag-onset-bench/recount.py | diff experiments/tag-onset-bench/recount.txt -
"""
import csv
import gzip
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

W = 120
path = Path(__file__).resolve().parents[1] / "dc-blackfish-audit" / "extract" / "s2648r_audit_rc_buzz.csv.gz"

rows = defaultdict(list)
with gzip.open(path, "rt", newline="") as f:
    for r in csv.DictReader(f):
        rows[r["ind"]].append((float(r["GMTtime"]), float(r["duration"]), r["label"]))

tags = {}
for ind, rs in rows.items():
    rs.sort()
    t0 = min(a for a, d, l in rs)
    t1 = max(a + d for a, d, l in rs)
    g0 = math.floor(t0 + 0.5)
    g1 = math.floor(t1 + 0.5)
    n = g1 - g0 + 1
    buzz = np.zeros(n + 1, dtype=np.int64)
    bstarts = []
    for a, d, l in rs:
        if l == "BUZZ":
            s = math.floor(a + 0.5)
            buzz[s - g0] += 1
            bstarts.append((a, s))
    # clicking: union of RC intervals, fraction of each second covered
    rc = sorted((a, a + d) for a, d, l in rs if l == "RC" and d > 0)
    merged = []
    for a, b in rc:
        if merged and a <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], b)
        else:
            merged.append([a, b])
    click = np.zeros(n + 2, dtype=np.float64)
    for a, b in merged:
        sa, sb = math.floor(a), math.floor(b)
        if sa == sb:
            click[sa - g0] += b - a if 0 <= sa - g0 < n + 2 else 0
            continue
        if 0 <= sa - g0:
            click[sa - g0] += (sa + 1) - a
        lo, hi = max(sa + 1 - g0, 0), min(sb - g0, n + 1)
        if hi > lo:
            click[lo:hi] += 1.0
        if 0 <= sb - g0 < n + 2:
            click[sb - g0] += b - sb
    click = np.minimum(click, 1.0)
    # hunts: all intervals, zero-length rows kept
    iv = sorted((a, a + d) for a, d, l in rs)
    runs = []
    hs, he = iv[0]
    for a, b in iv[1:]:
        if a - he > 480:
            runs.append((hs, he))
            hs, he = a, b
        else:
            he = max(he, b)
    runs.append((hs, he))
    hunts = [h for h in runs if h[1] - h[0] >= 600]
    cues = []  # (raw time, integer second, hunt index)
    for a, s in bstarts:
        for k, (x, y) in enumerate(hunts):
            if x <= a <= y:
                cues.append((a, s, k))
                break
    tags[ind] = dict(t0=t0, t1=t1, g0=g0, g1=g1, nb=len(bstarts), hunts=hunts, cues=cues,
                     cb=np.concatenate([[0], np.cumsum(buzz)]),
                     cc=np.concatenate([[0.0], np.cumsum(click)]))

ids = sorted(tags)
print("tags", len(ids), "hunts", sum(len(t["hunts"]) for t in tags.values()),
      "buzz in", sum(len(t["cues"]) for t in tags.values()),
      "out", sum(t["nb"] - len(t["cues"]) for t in tags.values()),
      "hours %.2f" % (sum(t["t1"] - t["t0"] for t in tags.values()) / 3600))

parent = {i: i for i in ids}
def find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x
for i, a in enumerate(ids):
    for b in ids[i + 1:]:
        A, B = tags[a], tags[b]
        if (A["t0"] < B["t1"] and B["t0"] < A["t1"]) or abs(A["t0"] - B["t0"]) <= 12 * 3600:
            parent[find(b)] = find(a)
comp = defaultdict(list)
for i in ids:
    comp[find(i)].append(i)
qual = [i for i in ids if tags[i]["nb"] >= 50]
enc = []
for g in comp.values():
    q = [i for i in g if tags[i]["nb"] >= 50]
    if q:
        enc.append((sorted(q, key=lambda i: (-tags[i]["nb"], i))[0], set(g)))
enc.sort()
print("components", len(comp), "qualifying", len(enc), "qualifying tags", len(qual))


def scores(L, cs):
    """cue seconds -> (buzz deltas, click deltas), windows on the grid only"""
    cs = np.asarray(cs, dtype=np.int64)
    cs = cs[(cs - W >= L["g0"]) & (cs + W <= L["g1"])]
    i = cs - L["g0"]
    out = []
    for c in (L["cb"], L["cc"]):
        after = c[i + W + 1] - c[i + 1]
        before = c[i] - c[i - W]
        out.append(after - before)
    return out


def w0(L, S):
    day0 = (L["g0"] // 86400) * 86400
    mid = (L["g0"] + L["g1"]) / 2
    out = []
    for a, s, k in S["cues"]:
        sod = s % 86400
        best = None
        for j in range(0, 3):
            c = day0 + sod + 86400 * j
            if c - W >= L["g0"] and c + W <= L["g1"]:
                if best is None or abs(c - mid) < abs(best - mid):
                    best = c
        if best is not None:
            out.append(best)
    return out


def w1(L, S):
    out = []
    for a, s, k in S["cues"]:
        if k >= len(L["hunts"]):
            continue
        x, y = S["hunts"][k]
        lx, ly = L["hunts"][k]
        out.append(math.floor(lx + (a - x) / (y - x) * (ly - lx) + 0.5))
    return out


def sign_p(v):
    v = v[v != 0]
    n = len(v)
    if n == 0:
        return 1.0
    k = int((v > 0).sum())
    tot = 2 ** n
    lo = sum(math.comb(n, j) for j in range(0, k + 1)) / tot
    hi = sum(math.comb(n, j) for j in range(k, n + 1)) / tot
    return min(1.0, 2 * min(lo, hi))


def wilson(k, n, z=1.959964):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return 100 * (c - h), 100 * (c + h)


rng = np.random.default_rng(20270102)
N = 2000
for world, mapper in (("W0", w0), ("W1", w1)):
    means = {}
    for lis, grp in enc:
        for s in qual:
            if s in grp:
                continue
            b, c = scores(tags[lis], mapper(tags[lis], tags[s]))
            means[lis, s] = (b.mean(), c.mean(), len(b)) if len(b) else None
    for si, name in ((0, "buzz"), (1, "click")):
        zb = zs = 0
        study_means = []
        for _ in range(N):
            v = []
            for lis, grp in enc:
                pool = [s for s in qual if s not in grp]
                m = means[lis, pool[rng.integers(len(pool))]]
                if m is not None:
                    v.append(m[si])
            v = np.array(v)
            study_means.append(v.mean())
            draws = v[rng.integers(len(v), size=(1000, len(v)))].mean(axis=1)
            p = min(1.0, 2 * min((draws <= 0).sum(), (draws >= 0).sum()) / 1000)
            zb += p <= 0.05
            zs += sign_p(v) <= 0.05
        print(f"{world} size=29 {name}: mean of study scores {np.mean(study_means):+.3f}"
              f"  Zb {zb}/{N} {100*zb/N:.2f}% ({wilson(zb,N)[0]:.1f}-{wilson(zb,N)[1]:.1f})"
              f"  Zs {zs}/{N} {100*zs/N:.2f}% ({wilson(zs,N)[0]:.1f}-{wilson(zs,N)[1]:.1f})")
