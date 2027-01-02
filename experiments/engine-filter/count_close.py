#!/usr/bin/env python3
"""The verdicts of plan-close.md, from the tables of run_close.py: python3 count_close.py LIST FOLDER > FOLDER/count.txt      (numpy, no sound)"""
import collections, csv, gzip, pathlib, sys
import numpy as np

DRAWS, SAME, HARMED, LEAST = 10000, 4., 8., 3            # draws of whole dates; ms; other lines in a mix, more than in any quiet recording of the rehearsal; ships that harm, or mark 2 stays open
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


close = [k for k in C if REC[k]["kind"] == "close"]; quiet = [k for k in C if REC[k]["kind"] == "quiet"]; bad = [k for k, r in REC.items() if r["error"]]; print(f"{len(REC)} recordings, could not be read: {bad or 'none'}; {total(C, 'mixes')} mixes\n")
show("SHIPS WITHIN 1 KM", close); g = gain(close); far = lambda k: int(INFO[k]["nearest_m"]); E = [k for k in close if int(REC[k]["mended_engine"] or 0)]
show("  within 500 m", [k for k in close if far(k) <= 500]); show("  500 m to 1 km", [k for k in close if far(k) > 500]); show("  the mended filter hears an engine", E); show("  it hears none", [k for k in close if k not in E])
for p in sorted({INFO[k]["place"] for k in close}): show(f"  without {p}", [k for k in close if INFO[k]["place"] != p])
most = max(close, key=lambda k: abs(C[k]["mended"] - C[k]["none"])); show(f"  without {most}, which weighs most", [k for k in close if k != most]); print(f"  mended less first filter: known lines {say(gain(close, 'first'), '+')} points")
show("QUIET", quiet); floor = total(quiet, "other_none") / total(quiet, "mixes"); worst = max(C[k]["other_none"] / C[k]["mixes"] for k in quiet); print(f"  other lines in a mix without a ship: {floor:.2f}, in the worst quiet recording {worst:.2f}; an engine heard in {sum(int(REC[k]['mended_engine'] or 0) > 0 for k in quiet)} of {len(quiet)}")
H = [k for k in close if C[k]["other_none"] > HARMED * C[k]["mixes"]]; over = {v: total(H, "other_" + v) - floor * total(H, "mixes") for v in V}; print(f"\nSHIPS THAT HARM (more than {HARMED} other lines in a mix without a filter): {len(H)}")
for k in H: print(f"  {k}, {far(k)} m: other lines in a mix " + ", ".join(f"{v} {C[k]['other_' + v] / C[k]['mixes']:.1f}" for v in V))
left = 100 * max(over["mended"], 0) / over["none"] if H else np.nan
if H: print(f"  lines over those of quiet recordings: none {over['none']:.0f}, first {over['first']:.0f}, mended {over['mended']:.0f}; left {left:.0f} of 100" + (f"; without the recording with the most of them {100 * max(sum(C[k]['other_mended'] - floor * C[k]['mixes'] for k in H if k != max(H, key=lambda k: C[k]['other_none'])), 0) / sum(C[k]['other_none'] - floor * C[k]['mixes'] for k in H if k != max(H, key=lambda k: C[k]['other_none'])):.0f}" if len(H) > 1 else ""))
l = ranged(close, lambda s: 100 * s["lost_mended"] / s["none"]); print(f"\nknown lines found without a filter and lost with the mended one: {say(l)} of 100"); h = {}
for q in ("quick", "steady"): s = {n: sum(int(REC[k][f"{q}_{n}"]) for k in close if REC[k][q + "_made"]) for n in ("made", "heard", "left_first", "left_mended")}; h[q] = 100 * (1 - s["left_mended"] / s["heard"]); print(f"made-up hunting rows while a ship passes, {q}: {s['made']} clicks, {s['heard']} heard, lost: first {100 * (1 - s['left_first'] / s['heard']):.2f}, mended {h[q]:.2f} of 100; worst recording {max(100 * (1 - int(REC[k][q + '_left_mended']) / max(int(REC[k][q + '_heard']), 1)) for k in close if REC[k][q + '_made']):.1f}")
print(f"\nMARK 1 more known whale lines than without a filter, whole range above 0: {yes(g[1] > 0)}\nMARK 2 where a ship harms, at most half of the lines over those of quiet recordings are left: {'OPEN, too few ships that harm' if len(H) < LEAST else yes(left <= 50)}\nMARK 3 at most 5 of 100 found whale lines lost, also at the upper end: {yes(l[0] <= 5 and l[2] <= 5)}\nMARK 4 made-up hunting rows while a ship passes, at most 5 of 100 clicks lost, for both kinds: {yes(max(h.values()) <= 5)}\n\nBESIDE, no vote")
for v in V[1:]: e = [k for k in close if int(REC[k][v + "_engine"] or 0)]; print(f"{v} filter: an engine in {len(e)} of {len(close)} ship recordings alone, and in {total(e, 'heard_' + v)} of {total(e, 'mixes')} mixes of these with a whale; whole turns a second " + ", ".join(sorted((REC[k][v + "_turn"] for k in e), key=float)))
for a in ("kept", "gone"): i, j = (sum(int(REC[k][f"{a}_{x}"] or 0) for k in E) for x in ("with_direction", "from_ship")); print(f"sounds {a} by the mended filter where it hears an engine, with a direction: {i}, from within 20 degrees of the ship {j}" + (f" = {100 * j / i:.0f} of 100 (chance 11)" if i else ""))
print("\neach ship recording: known lines asked, found none, first, mended; other lines none, first, mended; blocks with an engine first, mended; nearest m")
for k in close: c = C[k]; print(f"  {k:30s}{c['asked']:5d} {c['none']:4d}{c['first']:4d}{c['mended']:4d}  {c['other_none']:5d}{c['other_first']:5d}{c['other_mended']:5d}  {REC[k]['first_engine']:>4}{REC[k]['mended_engine']:>4} of {REC[k]['blocks']:4s}{far(k):5d}")
