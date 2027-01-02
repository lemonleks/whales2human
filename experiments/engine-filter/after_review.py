#!/usr/bin/env python3
"""Three looks after @cheack's recount in #5337, on 31 December 2026. None was planned, none changes a verdict: python3 after_review.py > close/after_review.txt

1. The known lines past the end of a shorter ship recording: with the cut of the counts, and without it.
2. Mark 2 of the second test with the eight harmful ships drawn again.
3. Mark 2 with another limit for "harms".
"""
import collections, csv, gzip
import numpy as np

DRAWS = 10000; table = lambda p: list(csv.DictReader(gzip.open(p, "rt") if p.endswith(".gz") else open(p))); alone = collections.defaultdict(list)
for r in table("new/truth.csv"): alone[r["whale"]].append((float(r["mid"]), float(r["ms"]), r["backed"] == "1"))
same = lambda u, L: any(v[0] == u[0] and abs(v[1] - u[1]) <= 4 for v in L)


def count(folder, kinds, a, b, cut):
    """For each recording of these kinds: known lines asked, found by a, found by b, other lines of a, of b, mixes."""
    kind = {f"{r['recorder']}_{r['recording']}": r["kind"] for r in table(f"{folder}/recordings.csv")}; L = collections.defaultdict(list); C = {}
    for r in table(f"{folder}/lines.csv.gz"): L[r["whale"], r["recording"], r["version"]].append((float(r["mid"]), float(r["ms"])))
    for m in table(f"{folder}/mixes.csv"):
        w, k = m["whale"], m["recording"]
        if kind[k] not in kinds: continue
        T = [u for u in alone[w] if u[2] and (not cut or u[0] + 15 <= float(m["seconds"]))]; q = [L[w, k, v] for v in (a, b)]
        C[k] = C.get(k, 0) + np.array([len(T), *(sum(same(u, x) for u in T) for x in q), *(sum(not same(u, alone[w]) for u in x) for x in q), 1])
    return C


print("1. KNOWN LINES, with and without those past the end of the ship recording")
for name, folder, kinds, a, b in (("first test", "new", ("deep", "shallow"), "old", "new"), ("second test", "close", ("close",), "none", "mended")):
    for cut in (True, False):
        C = count(folder, kinds, a, b, cut); G = collections.defaultdict(int)
        for k, c in C.items(): G[k.rsplit("_", 1)[1][:8]] = G[k.rsplit("_", 1)[1][:8]] + c
        X = np.array([G[d] for d in sorted(G)], float); D = np.random.default_rng(1).multinomial(len(X), np.full(len(X), 1 / len(X)), DRAWS) @ X; s = X.sum(0); r = np.percentile(100 * (D[:, 2] - D[:, 1]) / D[:, 0], [2.5, 97.5])
        print(f"  {name}, {'as counted' if cut else 'all lines  '}: asked {s[0]:.0f}, found {s[1]:.0f} and {s[2]:.0f}, {100 * (s[2] - s[1]) / s[0]:+.1f} points ({r[0]:+.1f} to {r[1]:+.1f})")

Q = sum(count("close", ("quiet",), "none", "mended", True).values()); floor = Q[3] / Q[5]; C = count("close", ("close",), "none", "mended", True)
def harmful(limit): return np.array([(c[3] - floor * c[5], c[4] - floor * c[5]) for c in C.values() if c[3] > limit * c[5]])
H = harmful(8); S = H[np.random.default_rng(1).integers(0, len(H), (DRAWS, len(H)))].sum(1); left = 100 * np.maximum(S[:, 1], 0) / S[:, 0]
print(f"\n2. MARK 2, the {len(H)} harmful ships drawn again {DRAWS} times: {100 * H[:, 1].sum() / H[:, 0].sum():.0f} of 100 left ({np.percentile(left, 2.5):.0f} to {np.percentile(left, 97.5):.0f}), over 50 in {100 * (left > 50).mean():.0f} of 100 draws")
print("\n3. MARK 2 with another limit for a ship that harms, other lines in a mix without a filter")
for limit in (4, 5, 6, 7, 8, 9, 10, 11): h = harmful(limit); print(f"  more than {limit:2d}: {len(h):2d} ships, {100 * h[:, 1].sum() / h[:, 0].sum():.0f} of 100 left" + ("   (the plan)" if limit == 8 else ""))
