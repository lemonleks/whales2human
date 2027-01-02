#!/usr/bin/env python3
"""The four marks of plan-close.md once more, with pandas; shares no line with count_close.py: python3 recount_close.py FOLDER > FOLDER/recount.txt"""
import sys
import numpy as np, pandas as pd
D = sys.argv[1] + "/"; X = pd.read_csv(D + "mixes.csv").reset_index(names="mix"); L = pd.read_csv(D + "lines.csv.gz").merge(X[["mix", "whale", "recording"]]).reset_index(names="echo"); W = pd.read_csv("new/truth.csv").reset_index(names="line"); I = pd.read_csv(D + "recordings.csv"); I["recording"] = I.recorder.astype(str) + "_" + I.recording
A = X[["mix", "whale", "seconds"]].merge(W, on="whale"); J = A.merge(L[["mix", "version", "mid", "ms", "echo"]], on=["mix", "mid"], suffixes=("", "_l")); J = J[(J.ms - J.ms_l).abs() <= 4]; A = A[(A.backed == 1) & (A.mid <= A.seconds - 15)]; U = ["none", "first", "mended"]
Y = J.drop_duplicates(["mix", "line", "version"]).assign(y=1).pivot(index=["mix", "line"], columns="version", values="y").reindex(columns=U); Y = A.set_index(["mix", "line"])[[]].join(Y).fillna(0); Y["lost"] = Y["none"] * (1 - Y["mended"]); Y["asked"] = 1; P = X.set_index("mix")[["recording"]].join(Y.groupby("mix").sum())
Z = L[~L.echo.isin(J.echo)].groupby(["mix", "version"]).size().unstack(fill_value=0).reindex(columns=U, fill_value=0).add_prefix("x_"); P = P.join(Z).fillna(0).assign(mixes=1); R = P.groupby("recording").sum().join(I.set_index("recording")[["kind"]]); R["day"] = R.index.str[-16:-8]; S, Q = R[R.kind == "close"], R[R.kind == "quiet"]
G = S.drop(columns="kind").groupby("day").sum(); w = np.random.default_rng(77).multinomial(len(G), np.full(len(G), 1 / len(G)), 10000); B = pd.DataFrame(w @ G.to_numpy(), columns=G.columns)
def boot(f): return f(G.sum()), *f(B).quantile([.025, .975])
print("ships:", S[["asked", *U, "lost", "x_none", "x_first", "x_mended"]].sum().astype(int).to_dict()); floor = Q.x_none.sum() / Q.mixes.sum(); print(f"quiet: {floor:.2f} other lines in a mix, worst {(Q.x_none / Q.mixes).max():.2f}")
a = boot(lambda s: 100 * (s["mended"] - s["none"]) / s["asked"]); c = boot(lambda s: 100 * s["lost"] / s["none"]); N = S[S.x_none / S.mixes > 8]; left = 100 * max((N.x_mended - floor * N.mixes).sum(), 0) / (N.x_none - floor * N.mixes).sum() if len(N) else np.nan
O = I[I.kind == "close"]; h = {k: 100 * (1 - O[k + "_left_mended"].sum() / O[k + "_heard"].sum()) for k in ("quick", "steady")}
print("mark 1 gain", *(f"{x:.2f}" for x in a), "held" if a[1] > 0 else "not held"); print(f"mark 2 ships that harm {len(N)}, left {left:.1f}", "open" if len(N) < 3 else "held" if left <= 50 else "not held"); print("mark 3 lost", *(f"{x:.2f}" for x in c), "held" if c[0] <= 5 and c[2] <= 5 else "not held"); print("mark 4 rows", {k: round(float(v), 2) for k, v in h.items()}, "held" if max(h.values()) <= 5 else "not held")
