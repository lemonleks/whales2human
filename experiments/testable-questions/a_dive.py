"""Counts exchanges of one long coda pattern by one putative voice or several, with both whales tagged long enough to see a dive. Opens no outcome: no depth and no dive.

Usage: python3 -B a_dive.py IN
Views of several recorders are never added up as separate follows.
"""

from collections import defaultdict

import pandas as pd
from inputs import dates, path

day = dates("S06")
times = pd.read_csv(path("tags-deployments.csv"), usecols=["tag", "on_whale_s", "off_whale_s"])
wear = {r.tag[-4:]: (r.on_whale_s, r.off_whale_s) for r in times.itertuples()}
calls = pd.read_csv(path("s19a.csv"), usecols=["Tag", "TsTo", "Duration", "guy_coda_type", "Focal", "Whale"])
calls.index += 2  # physical lines in S19A
calls.Tag = calls.Tag.str[-4:]
assert set(calls.Tag) <= wear.keys() == day.keys()
links = pd.read_csv(path("coda-pairs.csv"), usecols=["table", "line", "other_line", "part"])
links = links[links.table == "S19A"]
# A cross-tag match links two views, not two voices. Split codas cannot certify a caller.
partners = defaultdict(list)
for r in links[links.part == 0].itertuples():
    partners[r.line].append(r.other_line)
    partners[r.other_line].append(r.line)


def screen(gap):
    print(f"\nS19A aab40e2; start gaps <= {gap}s. Counts below are tag views, not independent observations.")
    buckets = defaultdict(list)
    role_dates, coverage_dates = [set(), set()], [set(), set()]
    pair_types = defaultdict(set)
    # Collapse views connected by a shared mark before counting distinct exchanges.
    membership, groups = {}, []
    for tag, rows in calls.groupby("Tag"):
        rows = rows.sort_values("TsTo")
        for _, b in rows.groupby((rows.TsTo.diff() > gap).cumsum()):
            if len(b) < 3:
                continue
            buckets["3+ marks"].append(tag)
            if not (b.guy_coda_type == "1+1+3").all():
                continue
            buckets["All 1+1+3"].append(tag)
            if not (b.Duration >= 1.075).all():
                continue
            buckets["All long (T-474 proxy)"].append(tag)
            start = b.TsTo.min()
            close = max(b.TsTo.max() + gap, (b.TsTo + b.Duration).max())
            on, off = wear[tag]
            if not (on <= start and close <= off):
                continue
            buckets["Worn through closure"].append(tag)
            membership.update(dict.fromkeys(b.index, len(groups)))
            groups.append({len(groups)})
            multi = int(b.Whale.nunique() >= 2)
            kind = ["one role", "multiple roles"][multi]
            role_dates[multi].add(day[tag])
            buckets["Local " + kind].append(tag)
            if on > start - 60 or off < close + 900:
                continue
            buckets["One track -60/+900 s: " + kind].append(tag)
            # Anchor the second clock to at least one actual matched mark in this exchange.
            # A 2 s margin protects the boundaries; a clock anchor does not imply reception.
            tracks = defaultdict(set)
            for i, row in b.iterrows():
                for j in partners[i]:
                    other = calls.loc[j]
                    offset = other.TsTo - row.TsTo
                    a, z = wear[other.Tag]
                    if a > start + offset - 62 or z < close + offset + 902:
                        continue
                    roles = tracks[other.Tag]
                    if {row.Focal, other.Focal} == {0, 1}:
                        roles.add(tag if row.Focal == 1 else other.Tag)
            if tracks:
                buckets["Two tracks anchored: " + kind].append(tag)
                coverage_dates[multi].add(day[tag])
                for t in tracks:
                    pair_types[tuple(sorted([t, tag]))].add(multi)
            if multi and any(len(roles) == 2 for roles in tracks.values()):
                buckets["Multiple roles plus opposite wearer credits"].append(tag)
    for r in links.itertuples():
        if r.line in membership and r.other_line in membership:
            union = groups[membership[r.line]] | groups[membership[r.other_line]]
            for i in union:
                groups[i] = union
    for label in ("Two tracks anchored: one role", "Two tracks anchored: multiple roles", "Multiple roles plus opposite wearer credits"):
        buckets.setdefault(label, [])
    for label, tags in buckets.items():
        print(f"{label}: {len(tags)} views on {len({day[t] for t in tags})} dates")
    both_roles, both_covered = len(set.intersection(*role_dates)), len(set.intersection(*coverage_dates))
    print("Worn long exchange components linked across views:", len(set(map(frozenset, groups))))
    print("Dates with both role counts before checking tracks:", both_roles)
    print("Dates with both role counts after paired coverage:", both_covered)
    print("Same track pairs with both counts before matching motion:", sum(len(k) == 2 for k in pair_types.values()))
    if not both_covered:
        print("No date, hence no fresh date, with both anchored role classes. No sign test.")
    if 0 < both_roles < 6:
        print("Before paired coverage, minimum two-sided p treating dates as independent:", 2 ** (1 - both_roles))
    print("Verified caller identities and exhaustive voice coverage missing. True contrast count unknown.")


screen(60)
screen(30)
