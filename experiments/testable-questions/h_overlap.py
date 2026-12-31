"""Counts stretches with two calls from each of two putative voices, where calls could overlap or not. Opens no outcome: no gap between calls, no order, no answer.

Usage: python3 -B h_overlap.py IN
"""

from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from inputs import dates, path


def report(label, frame):
    print(label, len(frame), "on", frame.day.nunique(), "dates")


# Same call from two tags, not adjacent calls. Use one fixed receiver per pair.
ipis = [f"IPI{i}" for i in range(1, 41)]
c = pd.read_csv(path("s19a.csv"), usecols=["Tag", "REC", "Focal", "TsTo", "Duration", "nClicks", *ipis])
c.index += 2  # physical lines in S19A
c["day"] = c.Tag.str[2:].map(dates("S19A"))
assert c.day.notna().all()
report("S19A views", c)
p = pd.read_csv(path("coda-pairs.csv"), usecols=["table", "line", "other_line", "part"])
p = p[p.table == "S19A"]
# Do not choose two of three views or use a partial link. A row is admissible
# only in a single link, so each surviving call can enter only once.
lines = pd.concat([p.line, p.other_line]).value_counts()
print("T-3074 links", len(p), "on", c.loc[p.line, "day"].nunique(), "dates")
p = p[(p.part == 0) & (p.line.map(lines) == 1) & (p.other_line.map(lines) == 1)]
a = c.loc[np.minimum(p.line, p.other_line)].reset_index(drop=True)
b = c.loc[np.maximum(p.line, p.other_line)].reset_index(drop=True)
assert (a.day == b.day).all() and (a.Tag < b.Tag).all()
report("One whole link only", a)
known = a.Focal.isin([0, 1]) & b.Focal.isin([0, 1]) & (a.Focal != b.Focal)
report("Exactly one wearer credit", a[known])


def pulse(t):
    x = t[ipis].where(t[ipis].gt(0) & t[ipis].lt(65535))
    return x.median(axis=1).where(x.count(axis=1) >= 3)


a["x"], a["y"] = pulse(a), pulse(b)
a["other"], a["rec2"] = b.Tag, b.REC
ok = known & ((a.x - a.y).abs() <= 0.10) & (a.nClicks == b.nClicks) & ((a.Duration - b.Duration).abs() <= 0.005) & a.Duration.gt(0) & a.TsTo.notna()
s = a[ok].dropna(subset=["REC", "rec2"])
report("Same count, length within 5 ms, median pulse spacing within 0.10 ms (3+ per view)", s)


# Within a busy block only check that there are two repeatable sound classes.
# A run can be rigidly phase shifted on the block circle, retaining durations.
# We do not compute any relative phase. No mark means nothing about silence.
def support(title, frame, group, within, apart):
    counts = []
    for key, block in frame.groupby(group):
        pairs = list(combinations(block.itertuples(), 2))
        if any(apart(i, j) for i, j in pairs):
            twins = [(i, j) for i, j in pairs if within(i, j)]
            counts.append((key[0], any(all(apart(i, j) for i in u for j in v) for u, v in combinations(twins, 2))))
    print(title, "blocks with two signatures:", len(counts), "on", len({d for d, _ in counts}), "dates")
    keep = pd.Series([d for d, repeat in counts if repeat], dtype=str).value_counts()
    print("  two calls each, shifts possible:", int(keep.sum()), "blocks by date", keep.to_dict(), "; omit busiest:", max(0, len(keep) - 1), "dates")
    return set(keep.index)


def tags(width):
    # Fixed bins in the first receiver's elapsed seconds. Both recordings must
    # be the same throughout. Reserve room for the end and the 2 s window.
    t = s[s.TsTo % width + s.Duration + 2 <= width].copy()
    t["bin"] = t.TsTo // width
    return support(
        f"S19A {width}s",
        t,
        ["day", "Tag", "other", "REC", "rec2", "bin"],
        lambda i, j: i.Focal == j.Focal and max(abs(i.x - j.x), abs(i.y - j.y)) <= 0.10,
        lambda i, j: i.Focal != j.Focal and (min(i.x - j.x, i.y - j.y) >= 0.15 or max(i.x - j.x, i.y - j.y) <= -0.15),
    )


tag_days, tags_wide = tags(30), tags(60)
print("Tag coverage outside listed marks and independent localisation missing; proxy only.")

# NOAA HICEAS, from #1475, zero-based indices into #1090. Require different
# directions AND different reliable pulse spacing. Discard both ends of all
# three possible echoes listed in theories/failed/hawaii-within-group-join.md:73.
measure = pd.read_csv(path("hawaii-within-group-ipis.csv"), usecols=["row_idx", "group", "leg", "bearing_deg", "ipi_34_ms", "reliable"])
raw = pd.read_csv(path("far-groups-codas.csv"), usecols=["start", "end"])
h = measure.set_index("row_idx").join(raw, validate="one_to_one")
h["day"] = "2017-07-19"
report("S08 straight-leg group assignments", h)
h = h[h.reliable == 1]
report("Reliable pulse spacing", h)
h = h[~h.index.isin([988, 989, 947, 948, 949]) & (h.end > h.start)]
report("After possible echo exclusions", h)
# File names give UTC, one-minute files. Use only a block entirely inside
# one listed file and one straight leg (leg limits from #1475, minutes UTC).
legs = {"1": (37.6, 44.2), "2": (46, 51), "3": (52, 56), "4": (59, 68), "5a": (86, 96), "5b": (96, 106), "5c": (106, 117)}
starts = []
for line in path("hawaii-within-group-join.sha256").read_text().splitlines():
    if line.endswith(".flac"):
        _, date, time, ms = Path(line.split()[1]).stem.split("_")
        assert date == "20170719"
        starts.append(int(time[:2]) * 3600 + int(time[2:4]) * 60 + int(time[4:]) + int(ms) / 1000)


def array(width):
    blocks = []
    for t in (start + k * width for start in starts for k in range(60 // width)):
        leg = next((name for name, (lo, hi) in legs.items() if lo * 60 <= t and t + width <= hi * 60), None)
        if leg:
            blocks.append(h[(h.leg == leg) & (h.start >= t) & (h.end + 2 <= t + width)].assign(bin=t))
    z = pd.concat(blocks)
    assert z.index.is_unique
    report(f"S08 {width}s interior with follow-up room", z)
    return support(
        f"S08 {width}s",
        z,
        ["day", "group", "leg", "bin"],
        lambda i, j: abs(i.bearing_deg - j.bearing_deg) <= 1.2 and abs(i.ipi_34_ms - j.ipi_34_ms) <= 0.20,
        lambda i, j: abs(i.bearing_deg - j.bearing_deg) >= 1.5 and abs(i.ipi_34_ms - j.ipi_34_ms) >= 0.25,
    )


array_days, wide_days = array(30), array(60)
near = pd.read_csv(path("near-join-calls.csv"), usecols=["encounter", "start", "end", "delay_ms"]).rename(columns={"encounter": "day"})
report("S08 #1437 directions only, no second pulse measure in the table", near)
near["bin"] = near.start // 30
near = near[(near.end > near.start) & (near.end + 2 <= (near.bin + 1) * 30)]
near_dates = support("Provisional only, no gap or echo mask: #1437 30s", near, ["day", "bin"], lambda i, j: abs(i.delay_ms - j.delay_ms) <= 0.15, lambda i, j: abs(i.delay_ms - j.delay_ms) >= 1)
# #124 and #1408 use the tags; #1437 and #1475 use these Hawaiian dates.
for name, found in [("30 s", tag_days | array_days), ("60 s", tags_wide | wide_days), ("30 s plus near directions only", tag_days | array_days | near_dates)]:
    print(name, "proxy dates (not proven animals):", len(found), "; new: none;", "minimum two-sided exact sign p:", min(1, 2 / 2 ** len(found)) if found else "undefined")
print("Schulz pp. 5–6 PDF, adjacent shares from printed counts:", f"{21 / 318:.1%}", f"{40 / 575:.1%}")
