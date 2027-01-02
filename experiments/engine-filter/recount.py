#!/usr/bin/env python3
"""The four marks once more, with pandas and other ways to match and to draw; shares no line with count.py: python3 recount.py FOLDER > FOLDER/recount.txt"""
import sys
import numpy as np, pandas as pd
D = sys.argv[1] + "/"; L = pd.read_csv(D + "lines.csv.gz"); W = pd.read_csv(D + "truth.csv"); X = pd.read_csv(D + "mixes.csv").reset_index(names="mix"); I = pd.read_csv(D + "recordings.csv"); I["recording"] = I.recorder.astype(str) + "_" + I.recording
L = L.merge(X[["mix", "whale", "recording"]]); W = W.reset_index(names="line"); A = X[["mix", "whale", "seconds"]].merge(W, on="whale"); J = A.merge(L[["mix", "version", "mid", "ms"]].reset_index(names="echo"), on=["mix", "mid"], suffixes=("", "_l")); J = J[(J.ms - J.ms_l).abs() <= 4]
ask = A[(A.backed == 1) & (A.mid <= A.seconds - 15)]; hits = J.merge(ask[["mix", "line"]]).drop_duplicates(["mix", "line", "version"]); wide = hits.assign(y=1).pivot_table(index=["mix", "line"], columns="version", values="y", fill_value=0).reindex(columns=["old", "new"], fill_value=0).reset_index()
P = X.set_index("mix").join(ask.groupby("mix").size().rename("asked")).join(wide.groupby("mix")[["old", "new"]].sum()).join(wide[(wide.old == 1) & (wide.new == 0)].groupby("mix").size().rename("lost")); own = set(J.echo); Z = L.reset_index(names="echo"); Z = Z[~Z.echo.isin(own)].groupby(["mix", "version"]).size().unstack(fill_value=0).reindex(columns=["old", "new"], fill_value=0).add_prefix("x_"); P = P.join(Z).fillna(0).merge(I[["recording", "kind"]], on="recording"); P["day"] = P.recording.str[-16:-8]
def boot(q, f, n=10000):
    G = q.groupby("day")[["asked", "old", "new", "lost", "x_old", "x_new"]].sum(); w = np.random.default_rng(77).multinomial(len(G), np.full(len(G), 1 / len(G)), n); s = pd.DataFrame(w @ G.to_numpy(), columns=G.columns); return f(G.sum()), *f(s).quantile([.025, .975])
S, Q = P[P.kind.isin(["deep", "shallow"])], P[P.kind == "quiet"]
print("ships:", S[["asked", "old", "new", "x_old", "x_new"]].sum().astype(int).to_dict()); a = boot(S, lambda s: 100 * (s.new - s.old) / s.asked); b = boot(S, lambda s: 100 * s.x_new / s.x_old); print("quiet:", Q[["asked", "old", "new", "lost"]].sum().astype(int).to_dict()); c = boot(Q, lambda s: 100 * s.lost / s.old)
H = {k: 100 * (1 - I[k + "_left"].sum() / I[k + "_heard"].sum()) for k in ("quick", "steady")}
for n, v, ok in (("1 gain", a, a[1] > 0), ("2 left", b, b[0] <= 50 and b[2] <= 50), ("3 lost", c, c[0] <= 1 and c[2] <= 3)): print("mark", n, *(f"{x:.2f}" for x in v), "held" if ok else "not held")
print("mark 4 rows", {k: round(float(v), 2) for k, v in H.items()}, "held" if max(H.values()) <= 5 else "not held")
