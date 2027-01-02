#!/usr/bin/env python3
"""The numbers with a vote of count_six.py once more, by a program that shares no line with it: python3 recount_six.py test.csv FOLDER

Pandas and plain loops instead of sums over weeks; the ranges by drawing the names of the weeks one after the other, 2,000 times. The numbers must be the same, the ranges nearly.
"""
import random, sys
import numpy as np, pandas as pd

L = pd.read_csv(sys.argv[1], dtype={"deployment": str}); F = sys.argv[2] + "/islands-"; stamp = L.file.str.extract(r"_(\d{6})_(\d{6})\.x"); L["recording"] = "p_" + L.deployment + "_20" + stamp[0] + "_" + stamp[1]; L["week"] = L.deployment + " " + pd.to_datetime("20" + stamp[0]).dt.strftime("%G %V"); L = L[L.kind == "whales"]
R0 = pd.read_csv(F + "recordings.csv.gz"); R0 = R0[R0.error.isna()].merge(L[["recording", "week", "region"]], on="recording"); S0 = pd.read_csv(F + "said.csv.gz").merge(R0[["recording", "week", "region"]], on="recording"); C0 = pd.read_csv(F + "cleaned.csv.gz").merge(R0[["recording", "week", "region"]], on="recording")
S0["yes"] = (S0.follow >= .15) & ~(S0.twice > .5); S0["late"] = (S0.wrong >= .15) & ~(S0.wrong_twice > .5); S0 = S0[~(S0.row >= 4.41) & S0.finder.isin(["old", "new"])]


def ranges(T, f, runs=2000):
    weeks, a = list(T.index), T.to_numpy(float); rnd = random.Random(7); d = [f(pd.Series(a[[rnd.randrange(len(weeks)) for _ in weeks]].sum(0), T.columns)) for _ in range(runs)]; return f"{f(T.sum()):+.1f} ({np.nanpercentile(d, 2.5):+.1f} to {np.nanpercentile(d, 97.5):+.1f})"


def part(name, R, S, C):
    weeks = sorted(R.week.unique()); T = pd.DataFrame(0., index=weeks, columns=[a + b for a in ("old", "new") for b in ("_yes", "_late", "_lines", "_sure")])
    for f in ("old", "new"):
        q = S[S.finder == f]
        for c in ("yes", "late"): T[f"{f}_{c}"] = q[q[c]].drop_duplicates(["recording", "mid"]).week.value_counts().reindex(weeks).fillna(0)
        T[f + "_lines"] = q.week.value_counts().reindex(weeks).fillna(0); T[f + "_sure"] = q[q.yes].week.value_counts().reindex(weeks).fillna(0)
    print(f"{name}: half-minutes confirmed {T.old_yes.sum():.0f} and {T.new_yes.sum():.0f}, 73 ms later {T.old_late.sum():.0f} and {T.new_late.sum():.0f}, more less those", ranges(T, lambda x: 100 * ((x.new_yes - x.new_late) / max(x.old_yes - x.old_late, 1e-9) - 1)))
    print("   lines confirmed: old", ranges(T, lambda x: 100 * x.old_sure / max(x.old_lines, 1e-9)), "new", ranges(T, lambda x: 100 * x.new_sure / max(x.new_lines, 1e-9)), "| shaken, of 100:", round(100 * R.shaken_new.sum() / max(R.lines_new.sum(), 1), 1))
    q, o = S[S.finder == "new"], S[S.finder == "old"]; found = None
    for limit in sorted(q.score.unique()):
        k = q[q.score >= limit]
        if len(k) >= 20 and k.yes.mean() >= o.yes.mean() - 1e-9: found = limit, len(k[k.yes].drop_duplicates(["recording", "mid"])); break
    print("   as reliable as the old one:", found and f"limit {found[0]}, half-minutes {found[1]}, {100 * (found[1] / max(T.old_yes.sum(), 1e-9) - 1):+.1f} of 100")
    if len(C): C = C.groupby("week").sum(numeric_only=True); g = lambda k, v: lambda x: 100 * x[f"{k}_18_{v}"] / max(x[f"{k}_18"], 1e-9); print("   take out at a confirmed line: old", ranges(C, g("line", "old")), "new", ranges(C, g("line", "new")), "| at no line: old", ranges(C, g("neither", "old")), "new", ranges(C, g("neither", "new")), "difference", ranges(C, lambda x: g("neither", "new")(x) - g("neither", "old")(x))); print("   more gone, less 40 ms later:", ranges(C, lambda x: g("line", "new")(x) - g("line", "old")(x) - g("later", "new")(x) + g("later", "old")(x)))


part("all", R0, S0, C0); [part(k, *(t[t.region == k] for t in (R0, S0, C0))) for k in sorted(R0.region.unique())]
