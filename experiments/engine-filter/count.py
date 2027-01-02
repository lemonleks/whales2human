#!/usr/bin/env python3
"""The verdicts of plan.md, from the tables of run_test.py: python3 count.py LIST FOLDER > FOLDER/count.txt      (numpy, no sound)"""
import collections, csv, gzip, pathlib, sys
import numpy as np

DRAWS, SAME, NEVER = 10000, 4., 70.                       # draws of whole dates; ms; turns a second
LIST, F = sys.argv[1], pathlib.Path(sys.argv[2]); table = lambda p: list(csv.DictReader(gzip.open(p, "rt") if p.suffix == ".gz" else open(p)))
key = lambda r: f"{r['recorder']}_{r['recording']}"; INFO = {key(r): r for r in csv.DictReader(open(LIST))}; REC = {key(r): r for r in table(F / "recordings.csv")}
alone = collections.defaultdict(list); lines = collections.defaultdict(list)
for r in table(F / "truth.csv"): alone[r["whale"]].append((float(r["mid"]), float(r["ms"]), r["backed"] == "1"))
for r in table(F / "lines.csv.gz"): lines[r["whale"], r["recording"], r["version"]].append((float(r["mid"]), float(r["ms"])))
same = lambda u, L: any(v[0] == u[0] and abs(v[1] - u[1]) <= SAME for v in L)
M = []
for m in table(F / "mixes.csv"):
    T = [u for u in alone[m["whale"]] if u[2] and u[0] + 15 <= float(m["seconds"])]; o = dict(rec=m["recording"], day=m["recording"].rsplit("_", 1)[1][:8], kind=REC[m["recording"]]["kind"], asked=len(T), engine=int(m["engine"]) > 0)
    for v in ("old", "new"): L = lines[m["whale"], m["recording"], v]; o[v] = sum(same(u, L) for u in T); o["other_" + v] = [u for u in L if not same(u, alone[m["whale"]])]
    N = lines[m["whale"], m["recording"], "new"]; o["lost"] = sum(same(u, lines[m["whale"], m["recording"], "old"]) and not same(u, N) for u in T); o["gone"] = [u for u in o["other_old"] if not same(u, N)]; M.append(o)


def ranged(rows, what, seed=1):
    """rows: (date, numbers...). what(sums) -> value. The value, and the range of 95 of 100 draws of whole dates."""
    days = sorted({r[0] for r in rows}); X = np.array([np.sum([r[1:] for r in rows if r[0] == d], 0) for d in days], float); rng = np.random.default_rng(seed); v = [what(X[rng.integers(0, len(X), len(X))].sum(0)) for _ in range(DRAWS)]; return what(X.sum(0)), *np.nanpercentile(v, [2.5, 97.5])


share = lambda a, b: a / b if b else np.nan
def show(name, Q):
    if not Q: return print(f"{name}: none"), None
    g = ranged([(m["day"], m["old"], m["new"], m["asked"]) for m in Q], lambda s: 100 * share(s[1] - s[0], s[2])); z = [(m["day"], len(m["other_old"]), len(m["other_new"])) for m in Q]; k = ranged(z, lambda s: 100 * share(s[1], s[0])); n = [sum(m[q] for m in Q) for q in ("asked", "old", "new", "lost")]
    print(f"{name}: {len({m['rec'] for m in Q})} recordings, {len({m['day'] for m in Q})} dates, engine in {len({m['rec'] for m in Q if m['engine']})} | known whale lines {n[0]}: found {n[1]} old, {n[2]} new, {g[0]:+.1f} points ({g[1]:+.1f} to {g[2]:+.1f}), lost {n[3]} | other lines {sum(r[1] for r in z)} old, {sum(r[2] for r in z)} new, left {k[0]:.0f} of 100 ({k[1]:.0f} to {k[2]:.0f})"); return g, k


ship = [m for m in M if m["kind"] in ("deep", "shallow")]; quiet = [m for m in M if m["kind"] == "quiet"]; yes = lambda q: "HELD" if q else "NOT HELD"
bad = [k for k, r in REC.items() if r["error"]]; print(f"{len(REC)} recordings, could not be read: {bad or 'none'}; {len(M)} mixes\n")
print("SHIPS"); g, k = show("all", ship)
for n, f in (("deep", lambda m: m["kind"] == "deep"), ("shallow", lambda m: m["kind"] == "shallow"), ("an engine was found", lambda m: m["engine"]), ("no engine was found", lambda m: not m["engine"]), ("ship within 2 km", lambda m: INFO[m["rec"]].get("nearest_m") and float(INFO[m["rec"]]["nearest_m"]) < 2000), ("ship farther off", lambda m: INFO[m["rec"]].get("nearest_m") and float(INFO[m["rec"]]["nearest_m"]) >= 2000)): show("  " + n, [m for m in ship if f(m)])
print("\nQUIET"); show("all", quiet); l = ranged([(m["day"], m["lost"], m["old"]) for m in quiet], lambda s: 100 * share(s[0], s[1])); print(f"lost of the lines found before: {l[0]:.2f} of 100 ({l[1]:.2f} to {l[2]:.2f})")
R = {q: [r for r in REC.values() if r[q + "_made"]] for q in ("quick", "steady")}; h = {}
for q in R: a, b = (sum(int(r[f"{q}_{x}"]) for r in R[q]) for x in ("heard", "left")); h[q] = 100 * share(a - b, a); print(f"made-up hunting rows, {q}: {sum(int(r[q + '_made']) for r in R[q])} clicks, {a} heard, {b} left, lost {h[q]:.2f} of 100; taken for an engine in {sum(int(r[q + '_engine']) > 0 for r in R[q])} of {len(R[q])} recordings")
print(f"\nMARK 1 more known whale lines found, whole range above 0: {yes(g[1] > 0)}\nMARK 2 at most half of the other lines left, also at the upper end: {yes(k[0] <= 50 and k[2] <= 50)}\nMARK 3 without a ship at most 1 of 100 found whale lines lost, upper end at most 3: {yes(l[0] <= 1 and l[2] <= 3)}\nMARK 4 made-up hunting rows, at most 5 of 100 clicks lost, for both kinds: {yes(max(h.values()) <= 5)}")
print("\nBESIDE, no vote")
E = [r for r in REC.values() if r["kind"] in ("deep", "shallow")]; e = [r for r in E if int(r["engine"] or 0)]; print(f"engine found in {len(e)} of {len(E)} ship recordings, {sum(int(r['engine']) for r in e)} of {sum(int(r['blocks'] or 0) for r in E)} blocks; whole turns a second: {', '.join(sorted((r['turn'] for r in e), key=float))}"); print(f"engine found in {sum(int(r['engine'] or 0) > 0 for r in REC.values() if r['kind'] == 'quiet')} of {len({m['rec'] for m in quiet})} quiet recordings")
c = sorted({m["rec"] for m in ship if share(sum(x["new"] for x in ship if x["rec"] == m["rec"]), sum(x["asked"] for x in ship if x["rec"] == m["rec"])) < 1 / 3}); print(f"cannot tell (the new version finds under a third of the known whale lines): {len(c)} of {len({m['rec'] for m in ship})} ship recordings")
n = on = 0; w = 0.
for m in ship:
    if not m["engine"] or not REC[m["rec"]]["beat"]: continue
    t = 1e3 / float(REC[m["rec"]]["beat"]); q = [u[1] for u in m["gone"]]; n += len(q); on += sum(abs(x / t - round(x / t)) * t <= 1.5 for x in q); w += len(q) * min(1, 3 / t)
print(f"other lines that went where an engine was found: {n}, on a whole number of beats {on}, by chance {w:.0f}")
for a in ("kept", "gone"): i, j = (sum(int(r[f"{a}_{x}"] or 0) for r in e) for x in ("with_direction", "from_ship")); print(f"sounds {a} where an engine was found, with a direction: {i}, from within 20 degrees of the ship {j} = {100 * share(j, i):.0f} of 100 (chance 11)")
if (F / "real_whales.csv").exists():
    print("real whales while a ship passes:"); Q = table(F / "real_whales.csv")
    for r in REC.values():
        if r["kind"] == "whale": print(f"  {key(r)}: engine blocks {r['engine']} of {r['blocks']}; straight clicks by four microphones {r['straight']}, in the list {r['in_list']}, left {r['left']}; " + ", ".join(f"{v}: {sum(x['version'] == v for x in q)} lines, {sum(x['version'] == v and x['backed'] == '1' for x in q)} backed" for q in [[x for x in Q if x["recording"] == key(r)]] for v in ("old", "new")))
print("\neach ship recording: known lines asked, found old, new; other lines old, new; engine blocks; whole turns a second; nearest m")
for r in E: q = [m for m in ship if m["rec"] == key(r)]; print(f"  {r['kind']:8s}{key(r):30s}{sum(m['asked'] for m in q):4d}{sum(m['old'] for m in q):4d}{sum(m['new'] for m in q):4d}  {sum(len(m['other_old']) for m in q):4d}{sum(len(m['other_new']) for m in q):4d}  {r['engine'] or 0:>4}/{r['blocks']:4s} {r['turn'] or '-':>6} {INFO[key(r)].get('nearest_m', ''):>6}")
