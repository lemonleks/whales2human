"""Counts codas that two tags recorded while both were worn, one by its wearer and one not. Opens no outcome: no range and no movement.

Usage: python3 -B b_return.py IN
"""

from collections import defaultdict

import pandas as pd
from inputs import dates, path

day = dates("S06")
times = pd.read_csv(path("tags-deployments.csv"), usecols=["tag", "on_whale_s", "off_whale_s"])
wear = {r.tag[-4:]: (r.on_whale_s, r.off_whale_s) for r in times.itertuples()}
calls = pd.read_csv(path("s19a.csv"), usecols=["Tag", "TsTo", "Duration", "Focal"])
calls.index += 2  # physical lines in S19A
calls.Tag = calls.Tag.str[-4:]
assert set(calls.Tag) <= wear.keys() == day.keys()
links = pd.read_csv(path("coda-pairs.csv"), usecols=["table", "line", "other_line", "part"])
links = links[links.table == "S19A"]
# Connect repeated views on a third tag; never count a split mark as a whole coda.
groups, split = {}, set()
for row in links.itertuples():
    group = groups.get(row.line, {row.line}) | groups.get(row.other_line, {row.other_line})
    groups.update(dict.fromkeys(group, group))
    if row.part:
        split.update([row.line, row.other_line])
components = set(map(frozenset, groups.values()))
print("S19A aab40e2 / T-3074 links:", len(links), "multi-recorder components:", len(components))
whole = [c for c in components if c.isdisjoint(split)]
print("Without split-mark components:", len(whole))
known = []
for c in whole:
    rows = calls.loc[sorted(c)]
    assert len({day[t] for t in rows.Tag}) == 1
    if rows.Focal.notna().all() and rows.Focal.sum() == 1:
        known.append(rows)
print("Exactly one credited wearer, all other views explicitly non-focal:", len(known))


def count(w):
    pair_times = defaultdict(list)
    eligible = 0
    for rows in known:
        ok = [r for r in rows.itertuples() if wear[r.Tag][0] <= r.TsTo - w and wear[r.Tag][1] >= r.TsTo + r.Duration + w]
        caller = next((r for r in ok if r.Focal == 1), None)
        if caller and len(ok) >= 2:
            eligible += 1
            for r in ok:
                if r.Focal == 0:
                    pair = tuple(sorted([caller.Tag, r.Tag]))
                    # One clock per unordered pair, even when the credited speaker switches.
                    pair_times[pair].append(caller.TsTo if caller.Tag == pair[0] else r.TsTo)
    days = sorted({day[a] for a, b in pair_times})
    blocks = sum(not i or (pd.Timestamp(d) - pd.Timestamp(days[i - 1])).days > 3 for i, d in enumerate(days))
    bouts = sum(1 + sum(b - a > 120 for a, b in zip(sorted(t), sorted(t)[1:])) for t in pair_times.values())
    print(f"Both attached, {w}s before start and after end: {eligible} cues; {bouts} pair runs (gap >120s starts another), {len(pair_times)} deployment pairs, {len(days)} dates, {blocks} blocks joining dates <=3 days apart.")
    print("Dates:", ", ".join(days))
    if 0 < blocks < 6:
        print("Even if all blocks yielded valid contrasts, minimum two-sided exact sign p:", min(1, 2 ** (1 - blocks)))


count(60)
count(120)
print("Credits are not verified callers. Independent range in quiet and complete coda coverage missing.")
print("Separated pairs not already closing, quiet matches, eligible encounters and fresh subset unknown.")
