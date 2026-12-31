"""Opens the scores of the new networks, once.  python -P read_mixed.py verdict ARM...     Rule: rule.py. Reader: coda-ocean/three/array_read.py, imported."""
import sys, csv; from pathlib import Path; H = Path(__file__).resolve().parent; R0 = H.parents[2]; sys.path[:0] = [str(H), str(R0 / "coda-ocean/three")]
import numpy as np, array_read as R, inputs_read as I, rule; OLD = I.OUT; D18 = R.D18; f3 = lambda v: f"{v:+.3f}"; JUL = "1706_20170731"
def load(n): I.OUT = OLD if n[6:].startswith(("control", "planted", "real")) else H / "scores"; return R.load(n)
def study(c, a, drop=(None, None)):
    """one seed, arm less control, in the form rule.marks reads; drop: without this 10-minute block of 18 September, or this dolphin day"""
    real = lambda v: [r for r in v["real"] if drop[0] != "block" or int(r["key"].split("_")[2][:4]) // 10 != drop[1]]; D = lambda v: (v["D"][0], {k: {n: x for n, x in q.items() if drop[0] != "day" or k != "dolphin" or x[0] != drop[1]} for k, q in v["D"][1].items()})
    st = R.less(real(a), real(c), a["strict"], c["strict"]); lo = R.less(real(a), real(c), a["loose"], c["loose"]); fa, fc = R.false(D(a), c["gl"]), R.false(D(c), c["gl"])
    return dict(strict=st[0], low=st[1], high=st[2], loose=lo[0], loose_low=lo[1], loose_high=lo[2], **{s: R.planted(a["D"], s, a["gl"]) - R.planted(c["D"], s, c["gl"]) for s in ("hunting", "coda")}, **{f"{w}_{k}": float(v) for w, f in (("arm", fa), ("con", fc)) for k, v in f.items()})
def ratio(V, a, k):
    """false clicks of the arm over the control, both seeds together, range over recordings drawn again"""
    n = sorted(V["control", 1]["D"][1][k]); A, C = (np.array([sum(V[w, s]["D"][1][k][x][2][V["control", s]["gl"]] for s in (1, 2)) for x in n], float) for w in (a, "control")); i = np.random.default_rng(20261228).integers(0, len(n), (2000, len(n))); b = A[i].sum(1) / np.maximum(C[i].sum(1), 1); return A.sum() / C.sum(), *np.percentile(b, [2.5, 97.5]), int(A.sum()), int(C.sum())
def verdict(arms):
    V = {(a, s): load(f"array_{a}{s}") for a in ("control", "planted", "real", *arms) for s in (1, 2)}; rows = []
    for (a, s), v in V.items():
        c = V["control", s]; one = lambda w, d=D18: R.one(v["real"], v[w], d)[1]; row = dict(network=f"{a}{s}", cut_loose=v["loose"], cut_strict=v["strict"], sep18_loose=one("loose"), sep18_strict=one("strict"), jul31_loose=one("loose", JUL), jul31_strict=one("strict", JUL), planted_hunting=R.planted(v["D"], "hunting", v["gl"]), planted_coda=R.planted(v["D"], "coda", v["gl"]), **{f"false_{k}": x for k, x in R.false(v["D"], c["gl"]).items()}); rows.append({k: x if isinstance(x, str) else round(float(x), 4) for k, x in row.items()}); print(rows[-1])
    w = csv.DictWriter(open(H / "networks.csv", "w", newline=""), rows[0].keys()); w.writeheader(); w.writerows(rows)
    for a in ("planted", "real", *arms):
        S = [study(V["control", s], V[a, s]) for s in (1, 2)]; print(f"\n== {a} less control"); [print("  seed", s, {k: round(x, 3) for k, x in q.items()}) for s, q in zip((1, 2), S)]
        for k in ("dolphin", "quiet"): r = ratio(V, a, k); print(f"  false, {k}, both seeds, over control: {r[0]:.2f} times ({r[1]:.2f} to {r[2]:.2f}), {r[3]} against {r[4]}")
        print("  marks 1, 2, 3 (changed rule, decides):", rule.marks(S), "| old mark 3:", rule.marks(S, False)[2], "| VERDICT:", "PASSED, better on development sound only" if all(rule.marks(S)) else "FAILED")
        if a not in arms: continue
        print("  part of the gain of the arm real, strict:", [round(q["strict"] / study(V["control", s], V["real", s])["strict"], 2) for s, q in zip((1, 2), S)], "| strict, less the arm real:", [tuple(map(f3, R.less(V[a, s]["real"], V["real", s]["real"], V[a, s]["strict"], V["real", s]["strict"]))) for s in (1, 2)])
        blocks = sorted({x[4] for x in R.one(V["control", 1]["real"], .5)[0]}); L = [[study(V["control", s], V[a, s], ("block", b)) for s in (1, 2)] for b in blocks]; print("  without each 10-minute block, strict:", [f"{min(q[i]['strict'] for q in L):+.3f} to {max(q[i]['strict'] for q in L):+.3f}" for i in (0, 1)], "| same verdict in", sum(all(rule.marks(q)) == all(rule.marks(S)) for q in L), "of", len(L))
        for day in sorted({x[0] for x in V["control", 1]["D"][1]["dolphin"].values()}): q = [study(V["control", s], V[a, s], ("day", day)) for s in (1, 2)]; print("  without dolphin day", day, "false over control", round(sum(z["arm_dolphin"] for z in q) / sum(z["con_dolphin"] for z in q), 2), "| marks", rule.marks(q))
    if {"mixed", "second"} <= set(arms): print("\nsecond less mixed, strict (exploratory):", [tuple(map(f3, R.less(V["second", s]["real"], V["mixed", s]["real"], V["second", s]["strict"], V["mixed", s]["strict"]))) for s in (1, 2)])
if __name__ == "__main__": assert sys.argv[1] == "verdict"; verdict(sys.argv[2:])
