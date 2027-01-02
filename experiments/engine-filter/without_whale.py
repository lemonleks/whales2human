#!/usr/bin/env python3
"""The third test without one known whale each, looked at after the review of #5435: python3 without_whale.py > real/without_whale.txt"""
import numpy as np, pandas as pd

mix = pd.read_csv("real/mixes.csv").reset_index(names="mix")
kind = pd.read_csv("real/recordings.csv")
kind = dict(zip(kind.recorder.astype(str) + "_" + kind.recording, kind.kind))
found = pd.read_csv("real/lines.csv.gz").merge(mix[["mix", "whale", "recording"]])
true = pd.read_csv("new/truth.csv").reset_index(names="line")
ask = mix[["mix", "whale", "recording", "seconds"]].merge(true[true.backed == 1], on="whale")
ask = ask[(ask.mid <= ask.seconds - 15) & (ask.recording.map(kind) == "close")]
for version in ("none", "mended"):
    f = ask[["mix", "line", "mid", "ms"]].merge(found[found.version == version][["mix", "mid", "ms"]], on=["mix", "mid"], suffixes=("", "_f"))
    ask[version] = ask.set_index(["mix", "line"]).index.isin(f[(f.ms - f.ms_f).abs() <= 4].set_index(["mix", "line"]).index)
ask["lost"] = ask["none"] & ~ask["mended"]
ask["day"] = ask.recording.str[-16:-8]


def tell(name, a):
    g = a.groupby("day")[["none", "mended", "lost"]].sum().assign(asked=a.groupby("day").size())
    b = np.random.default_rng(5435).multinomial(len(g), np.full(len(g), 1 / len(g)), 10000) @ g.to_numpy()
    s = g.sum()
    gain = 100 * (b[:, 1] - b[:, 0]) / b[:, 3]
    lost = 100 * b[:, 2] / b[:, 0]
    p, q = np.percentile(gain, [2.5, 97.5]), np.percentile(lost, [2.5, 97.5])
    print(f"{name}: known lines {s.asked}, none {s['none']}, mended {s.mended}, {100 * (s.mended - s['none']) / s.asked:+.1f} ({p[0]:+.1f} to {p[1]:+.1f}) points; lost {s.lost} = {100 * s.lost / s['none']:.1f} ({q[0]:.1f} to {q[1]:.1f}) of 100")


tell("all eight whales", ask)
for w in sorted(ask.whale.unique()):
    tell("without " + w, ask[ask.whale != w])
