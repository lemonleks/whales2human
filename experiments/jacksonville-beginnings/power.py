"""How often would the decision rules of plan.md give each answer if this recorder behaved like Blake Escarpment?

    python3 experiments/jacksonville-beginnings/power.py

Uses only the published results of T-3944 at BLE2018-384 and the number of beginnings in each week at JAX2020-495.
Each of the 27 weeks of JAX2020-495 gets the beginnings of one randomly drawn week of BLE2018-384, drawn with replacement
to the size of that week. `keep` is the share of finds that stay finds."""
import collections, csv, datetime, gzip
import numpy as np

P = "experiments/turn-to-starter/"
rows = lambda p: list(csv.DictReader(gzip.open(p, "rt")))
week = lambda n: (datetime.date(int(n[:4]), int(n[4:6]), int(n[6:8])) - datetime.date(1970, 1, 1)).days // 7
hit = lambda r: float(r["score"]) >= 3.6 and float(r["off"]) <= 5
key = lambda r: (r["recording"], round(float(r["begin"]), 2))

R, N = [], []
for h in ("odd", "even"):
    R += [r for r in rows(P + f"results/{h}/beginnings.csv.gz") if r["turned"] == "0"]
    N += rows(P + f"results/{h}/near.csv.gz")
B = rows(P + "begin.csv.gz")
known = {key(r): r for r in B if r["recorder"] == "BLE2018-384"}
at = {key(r): i for i, r in enumerate(R)}
f = np.array([hit(r) for r in R], float)
c, n = np.zeros(len(R)), np.zeros(len(R))
for r in N:
    if abs(int(r["degrees"])) in (12, 16):
        i = at[key(r)]; c[i] += hit(r); n[i] += 1
rule = np.array([float(r["loud"]) >= 18 and known[key(r)]["before60"] == "0" for r in R])
W = np.array([week(r["recording"]) for r in R]); ws = np.unique(W)
idx = {w: np.flatnonzero(W == w) for w in ws}
sizes = sorted(collections.Counter(week(r["recording"]) for r in B if r["recorder"] == "JAX2020-495").values(), reverse=True)


def stats(s):
    F, T, C, Nn, rf, rt = s.T
    with np.errstate(all="ignore"):
        b = C / Nn
        return (F / T - b) / (1 - b), rf / rt, (F - rf) / (T - rt) - rf / rt


g = np.random.default_rng(20261229)
for keep, drop in ((1.0, 0), (0.8, 0), (0.6, 0), (1.0, 1)):
    out, ok, failed = collections.Counter(), 0, 0
    for _ in range(300):
        S = []
        for m in sizes[drop:]:
            i = g.choice(idx[g.choice(ws)], m); ff = f[i] * (g.random(m) < keep); r = rule[i]
            S.append([ff.sum(), m, c[i].sum(), n[i].sum(), ff[r].sum(), r.sum()])
        S = np.array(S); x, ru, d = stats(S.sum(0))
        lo, hi = np.nanpercentile(stats(S[g.integers(len(S), size=(1000, len(S)))].sum(1))[0], (2.5, 97.5))
        out["repeats" if x >= .35 and lo >= .25 else "lower" if hi < .35 else "undecided"] += 1
        if np.isfinite(ru): ok += bool(ru < .35 and d >= .15 and ru <= .6 * (ru + d))
        else: failed += 1
    print(f"keep {keep}, largest week dropped {bool(drop)}: repeats {out['repeats']}, lower {out['lower']}, undecided {out['undecided']} of 300; rule of use passes {ok}, failed draws {failed}")

# No contrast: the rule of use is given to beginnings drawn at random within each week.
for level in (1.0, 0.5):
    ok = 0
    for _ in range(300):
        S = np.zeros(6)
        for m in sizes:
            i = g.choice(idx[g.choice(ws)], m); ff = f[i] * (g.random(m) < level); r = g.permutation(rule[i])
            S += [ff.sum(), m, c[i].sum(), n[i].sum(), ff[r].sum(), r.sum()]
        _, ru, d = stats(S)
        ok += bool(ru < .35 and d >= .15 and ru <= .6 * (ru + d))
    print(f"rule of use given at random, keep {level}: passes {ok} of 300")
