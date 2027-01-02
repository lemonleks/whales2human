#!/usr/bin/env python3
"""The verdicts of plan-real.md, from the tables of run_real.py: python3 count_real.py LIST FOLDER > FOLDER/count.txt      (numpy, no sound)"""
import collections, csv, gzip, pathlib, sys
import numpy as np

DRAWS, SAME, HARMED, LEAST = 10000, 4., 8., 3            # draws; ms; other lines in a mix, from here on a ship harms; ships that harm, or mark 2 stays open
LIST, F = sys.argv[1], pathlib.Path(sys.argv[2]); table = lambda p: list(csv.DictReader(gzip.open(p, "rt") if p.suffix == ".gz" else open(p))); key = lambda r: f"{r['recorder']}_{r['recording']}"
INFO = {key(r): r for r in table(pathlib.Path(LIST))}; REC = {key(r): r for r in table(F / "recordings.csv")}; V = "none", "first", "mended"; alone = collections.defaultdict(list); lines = collections.defaultdict(list)
for r in table(pathlib.Path("new/truth.csv")): alone[r["whale"]].append((float(r["mid"]), float(r["ms"]), r["backed"] == "1"))
for r in table(F / "lines.csv.gz"): lines[r["whale"], r["recording"], r["version"]].append((float(r["mid"]), float(r["ms"])))
same = lambda u, L: any(v[0] == u[0] and abs(v[1] - u[1]) <= SAME for v in L); C = {}
for m in table(F / "mixes.csv"):
    k = m["recording"]; o = C.setdefault(k, collections.Counter()); T = [u for u in alone[m["whale"]] if u[2] and u[0] + 15 <= float(m["seconds"])]; o["mixes"] += 1; o["asked"] += len(T); q = {v: lines[m["whale"], k, v] for v in V}
    for v in V: o[v] += sum(same(u, q[v]) for u in T); o["other_" + v] += sum(not same(u, alone[m["whale"]]) for u in q[v]); o["heard_" + v] += v != "none" and int(m["engine_" + v]) > 0
    for v in V[1:]: o["lost_" + v] += sum(same(u, q["none"]) and not same(u, q[v]) for u in T)


def ranged(K, f):
    """f of the sums over recordings, and 95 of 100 draws of whole dates."""
    G = collections.defaultdict(collections.Counter)
    for k in K: G[k.rsplit("_", 1)[1][:8]].update(C[k])
    names = sorted({n for g in G.values() for n in g}); X = np.array([[g[n] for n in names] for _, g in sorted(G.items())], float); D = np.random.default_rng(1).multinomial(len(X), np.full(len(X), 1 / len(X)), DRAWS) @ X; g = lambda M: f(dict(zip(names, M.T)))
    with np.errstate(all="ignore"): return float(g(X.sum(0)[None])[0]), *map(float, np.nanpercentile(g(D), [2.5, 97.5]))


say = lambda q, s="": f"{q[0]:{s}.1f} ({q[1]:{s}.1f} to {q[2]:{s}.1f})"; total = lambda K, n: sum(C[k][n] for k in K); yes = lambda q: "HELD" if q else "NOT HELD"
def gain(K, a="none", b="mended"): return ranged(K, lambda s: 100 * (s[b] - s[a]) / s["asked"])
def show(name, K):
    if not K: return print(f"{name}: none")
    print(f"{name}: {len(K)} recordings, {len({k.rsplit('_', 1)[1][:8] for k in K})} dates | known whale lines {total(K, 'asked')}: " + ", ".join(f"{v} {total(K, v)}" for v in V) + f"; mended less none {say(gain(K), '+')} points, lost {total(K, 'lost_mended')} (first: {total(K, 'lost_first')}) | other lines: " + ", ".join(f"{v} {total(K, 'other_' + v)}" for v in V))


close = [k for k in C if REC[k]["kind"] == "close"]; quiet = [k for k in C if REC[k]["kind"] == "quiet"]; bad = [k for k, r in REC.items() if r["error"]]; print(f"{len(REC)} recordings, could not be read: {bad or 'none'}; {total(C, 'mixes')} mixes of the sounds themselves\n")
show("SHIPS WITHIN 1 KM", close); g = gain(close); far = lambda k: int(INFO[k]["nearest_m"]); E = [k for k in close if int(REC[k]["engine_mended"] or 0)]
show("  within 500 m", [k for k in close if far(k) <= 500]); show("  500 m to 1 km", [k for k in close if far(k) > 500]); show("  the mended filter hears an engine", E); show("  it hears none", [k for k in close if k not in E])
for p in sorted({INFO[k]["place"] for k in close}): show(f"  without {p}", [k for k in close if INFO[k]["place"] != p])
most = max(close, key=lambda k: abs(C[k]["mended"] - C[k]["none"])); show(f"  without {most}, which weighs most", [k for k in close if k != most]); print(f"  mended less first filter: known lines {say(gain(close, 'first'), '+')} points")
show("QUIET", quiet); floor = total(quiet, "other_none") / total(quiet, "mixes"); worst = max(C[k]["other_none"] / C[k]["mixes"] for k in quiet); print(f"  other lines in a mix without a ship: {floor:.2f}, in the worst quiet recording {worst:.2f}; an engine heard in {sum(int(REC[k]['engine_mended'] or 0) > 0 for k in quiet)} of {len(quiet)}")
found = lambda K, v: 100 * total(K, v) / total(K, "asked"); print("\nWHALES HIDDEN, of 100 known lines found: " + "; ".join(f"{n} {found(K, 'none'):.1f} without a filter, {found(K, 'mended'):.1f} with the mended one" for n, K in (("beside a ship", close), ("beside a ship with an engine heard", E), ("beside a ship with none heard", [k for k in close if k not in E]), ("in a quiet recording", quiet)) if K))
H = [k for k in close if C[k]["other_none"] > HARMED * C[k]["mixes"]]; over = {v: total(H, "other_" + v) - floor * total(H, "mixes") for v in V}; print(f"\nSHIPS THAT HARM (more than {HARMED} other lines in a mix without a filter): {len(H)}")
for k in H: print(f"  {k}, {far(k)} m: other lines in a mix " + ", ".join(f"{v} {C[k]['other_' + v] / C[k]['mixes']:.2f}" for v in V))
def rest(limit):
    K = [k for k in close if C[k]["other_none"] > limit * C[k]["mixes"]]; Z = np.array([[C[k]["other_" + v] - floor * C[k]["mixes"] for v in ("none", "mended")] for k in K]); return K, Z, (100 * max(Z[:, 1].sum(), 0) / Z[:, 0].sum() if K else np.nan)
K, Z, left = rest(HARMED)
if K:
    S = Z[np.random.default_rng(1).integers(0, len(Z), (DRAWS, len(Z)))].sum(1); q = 100 * np.maximum(S[:, 1], 0) / S[:, 0]; print(f"  lines over those of quiet recordings: none {over['none']:.0f}, first {over['first']:.0f}, mended {over['mended']:.0f}; left {left:.1f} of 100, with the ships drawn again {np.percentile(q, 2.5):.0f} to {np.percentile(q, 97.5):.0f}, over 50 in {100 * (q > 50).mean():.0f} of 100 draws")
    print("  with another limit for a ship that harms: " + ", ".join(f"{x}: {rest(x)[2]:.0f} of 100 left, {len(rest(x)[0])} ships" for x in (4, 5, 6, 7, 9, 10, 11) if rest(x)[0]))
l = ranged(close, lambda s: 100 * s["lost_mended"] / s["none"]); print(f"\nknown lines found without a filter and lost with the mended one: {say(l)} of 100")
print(f"\nMARK 1 more known whale lines than without a filter, whole range above 0: {yes(g[1] > 0)}\nMARK 2 where a ship harms, at most half of the lines over those of quiet recordings are left: {'OPEN, too few ships that harm' if len(H) < LEAST else yes(left <= 50)}\nMARK 3 at most 5 of 100 found whale lines lost, also at the upper end: {yes(l[0] <= 5 and l[2] <= 5)}\n\nBESIDE, no vote")
for v in V[1:]: e = [k for k in close if int(REC[k]["engine_" + v] or 0)]; print(f"{v} filter: an engine in {len(e)} of {len(close)} ship recordings alone, and in {total(e, 'heard_' + v)} of {total(e, 'mixes')} mixes of these with a whale")
if (F.parent / "close" / "mixes.csv").exists() and F.name == "real":
    O = collections.defaultdict(list); old = collections.Counter()
    for r in table(F.parent / "close" / "lines.csv.gz"): O[r["whale"], r["recording"], r["version"]].append((float(r["mid"]), float(r["ms"])))
    for m in table(F.parent / "close" / "mixes.csv"):
        if m["recording"] in close:
            for v in ("none", "mended"): old[v] += sum(same(u, O[m["whale"], m["recording"], v]) for u in alone[m["whale"]] if u[2] and u[0] + 15 <= float(m["seconds"]))
    print(f"the same recordings with loudness curves added (second test): none {old['none']}, mended {old['mended']}")
print("\neach ship recording: known lines asked, found none, first, mended; other lines none, first, mended; blocks with an engine first, mended; loudness of the recording, dB; nearest m")
for k in close: c = C[k]; print(f"  {k:30s}{c['asked']:5d} {c['none']:4d}{c['first']:4d}{c['mended']:4d}  {c['other_none']:5d}{c['other_first']:5d}{c['other_mended']:5d}  {REC[k]['engine_first']:>4}{REC[k]['engine_mended']:>4}  {20 * np.log10(float(REC[k]['rms'])):6.1f}{far(k):5d}")
