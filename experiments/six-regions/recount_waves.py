#!/usr/bin/env python3
"""Step 4 counted again by another way, all lines, with and without the half-minutes of ships: python3 recount_waves.py test.csv new

Shares no line with count_six.py or waves_clean.py. Made on 1 January 2027 after the review of T-5592, because recount_six.py does not count the waves.
Each recording with three tails or more: the mean of its tails without the highest and lowest fifth, on a log scale, less .51 times the log of the delay. Mean of a recorder's day. Only recorders with two days or more.
Ranks inside each recorder. Chance: how often days dealt out anew inside each recorder give as strong a tie, 200,000 times.
"""
import sys
import numpy as np, pandas as pd

F = sys.argv[2] + "/"; L = pd.read_csv(sys.argv[1]); L = L[L.kind == "whales"]; stamp = L.file.str.extract(r"(\d{6}_\d{6})[^/]*$")[0]; names = set("p_" + L.deployment + "_20" + stamp)
K = ["recording", "finder", "mid", "ms"]; T = pd.read_csv(F + "islands-tails.csv.gz"); S = pd.read_csv(F + "islands-said.csv.gz").drop_duplicates(K); W = pd.read_csv(F + "weather.csv").rename(columns={"call": "recording"}); W["steepness"] = W.height / W.period ** 2
T = T[T.recording.isin(names) & (T.out >= 8) & T.tail_ms.between(.35, 25, inclusive="neither")].merge(S[K + ["row"]], on=K, how="left"); T["y"] = np.log(T.tail_ms) - .51 * np.log(T.ms / 200); G = np.random.default_rng(2027)


def trimmed(v): v = v.sort_values(); k = len(v) // 5; return v.iloc[k:len(v) - k].mean()


def count(T):
    R = T.groupby("recording").y.agg(tail=trimmed, n="size"); R = R[R.n >= 3].reset_index().merge(W, on="recording"); p = R.recording.str.extract(r"^(.*)_(\d{8})_\d{6}$"); R["recorder"], R["day"] = p[0], p[1]
    D = R.groupby(["recorder", "day"])[["tail", "steepness", "height"]].mean().reset_index(); D = D[D.groupby("recorder").day.transform("size") > 1]; r = D.groupby("recorder")[["tail", "steepness", "height"]].rank(); n = D.groupby("recorder").day.transform("size"); r = r.div(n + 1, axis=0) - .5; o = []
    for k in ("steepness", "height"):
        real = r["tail"] @ r[k]; total = np.zeros(200000)
        for _, i in D.groupby("recorder").groups.items(): b = r.loc[i, k].to_numpy(); total += b[np.argsort(G.random((200000, len(b))), axis=1)] @ r.loc[i, "tail"].to_numpy()
        o.append(f"{k} {real / np.sqrt((r['tail'] ** 2).sum() * (r[k] ** 2).sum()):+.2f}, chance {(1 + (total >= real - 1e-9).sum()) / 200001:.3f}")
    return f"{len(D)} days of {D.recorder.nunique()} recorders; " + "; ".join(o)


for title, X in (("without the half-minutes of ships, as the plan asks", T[~(T.row >= 4.41)]), ("with them, as first counted", T)):
    print(title); [print(f"   {t}: {count(X[X.finder == f])}") for f, t in (("old", "version 3"), ("new", "newest version"))]
