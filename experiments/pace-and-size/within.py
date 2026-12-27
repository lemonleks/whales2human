"""How often one whale clicks at both paces within one recording of nine minutes

    python3 within.py blocks.csv diary.csv

A whale is followed by its direction and cut into blocks of 30 clicks (blocks.py). Only blocks count that agree on the spacing of the pulses within 0.06 ms and have ten steady gaps or more.
Both paces: one of these blocks has a middle gap of 0.6 s or less, which the rule calls a social group, and another one 0.8 s or more, an adult male. Three blocks or more"""

import csv
import sys

import blocks as B
import numpy as np

HOME = {recorder: place for place, (recorders, _) in B.PLACES.items() for recorder in recorders}


def whales(path, *key):
    v = {}
    for r in csv.DictReader(open(path)):
        v.setdefault(tuple(r[k] for k in key), []).append(r)
    return v


def own(blocks):
    """The blocks of one whale that agree on the spacing, as in blocks.whale: spacing in ms, middle gaps in s"""
    s = np.array([round(1e3 * float(b["spacing"])) for b in blocks])
    if len(s) < 3:
        return
    k = abs(s[:, None] - s) <= 60
    k = k[k.sum(1).argmax()]
    gap = np.array([float(b["interval"]) for b, o in zip(blocks, k) if o and int(b["steady"]) >= B.STEADY])
    if k.sum() >= 3 and k.sum() > len(s) / 3 and len(gap) >= 3:
        return np.median(s[k]) / 1e3, gap


def line(name, v):
    both = [(g <= 0.6).any() and (g >= 0.8).any() for _, g in v]
    twofold = [g.max() / g.min() for _, g in v]
    print(f"  {name:45s} {len(v):4d} whales, both paces {sum(both):3d}{f' = {np.mean(both):4.0%}' if len(v) > 9 else ''}   slowest over fastest block {np.median(twofold):.2f}, 1.5 or more in {np.mean(np.array(twofold) >= 1.5):.0%}")


lot, days = whales(sys.argv[1], "recorder", "recording", "bearing"), whales(sys.argv[2], "recorder", "recording", "track")
read = [(HOME[k[0]], *o) for k, b in lot.items() if (o := own(b))]
for word, keep in (("12 m or longer", lambda ms: ms >= 5), ("shorter", lambda ms: ms < 5)):
    print(f"One whale a day by lot, {word}")
    for place in B.PLACES:
        if v := [(ms, g) for p, ms, g in read if p == place and keep(ms)]:
            line(place, v)
    line("all", [(ms, g) for _, ms, g in read if keep(ms)])
print("Every recording of twelve days in July 2022, 85 km inside the Gulf of Maine")
v = [o for b in days.values() if (o := own(b))]
line("12 m or longer", [o for o in v if o[0] >= 5])
large = [g for _, ms, g in read if ms >= 5]
pair = [((g <= 0.6).sum(), (g >= 0.8).sum()) for g in large if (g <= 0.6).any() and (g >= 0.8).any()]
both = lambda g: (g <= 0.6).any() and (g >= 0.8).any()
print("How firm is that? Of the large whales by lot who are at both paces")
print(f"  {sum(min(p) == 1 for p in pair)} of {len(pair)} have only a single block on one of the two sides. Two blocks or more on each: {sum(min(p) > 1 for p in pair)} of the {sum(len(g) > 3 for g in large)} whales with four blocks or more")
print(f"  A whale with more blocks has more chances. If only the first three count: {sum(both(g[:3]) for g in large)} of {len(large)}, the last three: {sum(both(g[-3:]) for g in large)}")
gap = np.array([g for b in days.values() for ms, g in [B.whale(b)] if abs(ms - 7.96) <= 0.05 and np.isfinite(g)])
print(f"The whale of 7.96 ms in these days, whole tracks: {len(gap)} readings, 0.6 s or less in {sum(gap <= 0.6)}, 0.8 s or more in {sum(gap >= 0.8)}, between in {sum((gap > 0.6) & (gap < 0.8))}. {gap.min():.2f} to {gap.max():.2f} s")
