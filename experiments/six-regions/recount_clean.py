#!/usr/bin/env python3
"""count_clean.py once more, by a program that shares no line with it: python3 recount_clean.py test.csv clicks.csv.gz"""
import random, sys
import numpy as np, pandas as pd

D = pd.read_csv(sys.argv[2]); T = pd.read_csv(sys.argv[1], dtype={"deployment": str}); s = T.file.str.extract(r"_(\d{6})_(\d{6})\.x"); T["recording"] = "p_" + T.deployment + "_20" + s[0] + "_" + s[1]; T["week"] = T.deployment + " " + pd.to_datetime("20" + s[0]).dt.strftime("%G %V")
D = D[D.ship == 0].merge(T[["recording", "week", "region"]], on="recording"); D["kind"] = np.select([D.line == 1, D["any"] == 1, D.later == 1], ["line", "other line", "later"], "no line")


def share(d, kind, way): q = d[d.kind == kind]; return 100 * q[way].mean()
def part(name, d):
    W = {w: g.groupby("kind")[["old", "new"]].agg(["sum", "size"]) for w, g in d.groupby("week")}; names = sorted(W); rnd = random.Random(3); A = {k: np.array([[W[w].loc[k, (v, a)] if k in W[w].index else 0 for v in ("old", "new") for a in ("sum", "size")] for w in names], float) for k in ("line", "later", "no line")}; draws = []
    for _ in range(2000): i = [rnd.randrange(len(names)) for _ in names]; q = {k: a[i].sum(0) for k, a in A.items()}; p = {k: (100 * v[0] / max(v[1], 1), 100 * v[2] / max(v[3], 1)) for k, v in q.items()}; draws.append([p["line"][1] - p["line"][0], p["line"][1] - p["line"][0] - p["later"][1] + p["later"][0], p["no line"][1] - p["no line"][0]])
    a = {k: (share(d, k, "old"), share(d, k, "new")) for k in ("line", "later", "no line")}; lo, hi = np.percentile(draws, [2.5, 97.5], axis=0); g = a["line"][1] - a["line"][0]; print(f"{name}: at a line {(d.kind == 'line').sum()}, old {a['line'][0]:.1f}, new {a['line'][1]:.1f}, {g:+.1f} ({lo[0]:+.1f} to {hi[0]:+.1f}), less 40 ms later {g - a['later'][1] + a['later'][0]:+.1f} ({lo[1]:+.1f} to {hi[1]:+.1f}); at no line {(d.kind == 'no line').sum()}, old {a['no line'][0]:.1f}, new {a['no line'][1]:.1f}, {a['no line'][1] - a['no line'][0]:+.1f} ({lo[2]:+.1f} to {hi[2]:+.1f})")


part("all", D); [part(g, d) for g, d in D.groupby("region")]
