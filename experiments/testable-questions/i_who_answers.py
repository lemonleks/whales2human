"""Counts codas that reached two tagged whales, with a third tagged whale as caller. Opens no outcome: not who called next, not when.

Usage: python3 -B i_who_answers.py IN
"""

import pandas as pd
from inputs import dates, path

c = pd.read_csv(path("s19a.csv"), usecols=["Tag", "Focal", "Whale", "nClicks"])
c.index += 2  # physical lines in S19A
c["day"] = c.Tag.str[2:].map(dates("S19A"))
assert c.day.notna().all()
print("S19A views, tags, dates:", len(c), c.Tag.nunique(), c.day.nunique())
print("Days with at least three annotated tags (not evidence of synchrony):", int((c.groupby("day").Tag.nunique() >= 3).sum()))
p = pd.read_csv(path("coda-pairs.csv"), usecols=["table", "line", "other_line", "part"])
p = p[p.table == "S19A"]
print("T-3074 links:", len(p), "on", c.loc[p.line, "day"].nunique(), "days")
# A cue on three tags is one occasion, not three. Exclude ambiguous components
# containing a row covering two calls. Never use a later coda to establish presence.
linked, split = {}, set()
for row in p.itertuples():
    group = linked.get(row.line, {row.line}) | linked.get(row.other_line, {row.other_line})
    linked.update(dict.fromkeys(group, group))
    if row.part:
        split.update([row.line, row.other_line])
groups = [c.loc[sorted(g)] for g in set(map(frozenset, linked.values())) if g.isdisjoint(split)]
assert all(g.day.nunique() == 1 and g.Tag.is_unique for g in groups)


def show(name, groups):
    counts = pd.Series([g.day.iloc[0] for g in groups], dtype=str).value_counts()
    print(name, len(groups), "on", len(counts), "dates:", counts.to_dict())
    return counts


show("Whole shared cues", groups)
# Two wearers are candidate listeners only if BOTH tags mark the cue external.
# A third tagged caller check is possible only if another tag claims that cue.
for clicks in [5, 3]:
    print("Minimum clicks on every view:", clicks)
    size = [g for g in groups if g.nClicks.min() >= clicks]
    show("Long enough", size)
    two = [g for g in size if ((g.Focal == 0) & (g.Whale > 1)).sum() >= 2]
    counts = show("External on at least two tags", two)
    show("Also one wearer credit on another tag", [g for g in two if (g.Focal == 1).sum() == 1])
    print("Omit largest day, external cues:", len(two) - max(counts, default=0))
print("Independent caller localisation, three-whale presence and range, continuous response coverage and matched quiet: missing.")
print("Eligible and fresh trio-follows: unknown. Four dates in the weaker T02 #1063 screen: minimum two-sided exact sign p =", 2 / 2**4)
