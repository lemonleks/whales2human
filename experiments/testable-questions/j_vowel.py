"""Counts answers between two tagged whales where the vowel of each coda has a label. Opens no outcome: it reads that a label is there, never which vowel.

Usage: python3 -B j_vowel.py IN
"""

from collections import Counter, defaultdict
from itertools import combinations
from statistics import median

import pandas as pd
from inputs import dates, path

day = {"sw" + tag: date for tag, date in dates("S19A").items()}
c = pd.read_csv(path("s19a.csv"), usecols=["Tag", "Focal", "TsTo", "Duration", "nClicks", "codaNUM2018"])
c.index += 2  # physical lines in S19A
assert c.Tag.isin(day).all()
# Convert at parse time to one bit of coverage. No class, comparison or runs.
m = pd.read_csv(path("codamd.csv"), usecols=["codanum", "focal", "Duration", "codatype", "handv"], converters={"handv": lambda value: value in ("a", "i")}).set_index("codanum")
assert m.index.is_unique and c.codaNUM2018.is_unique
c = c.join(m.rename(columns={"Duration": "Duration_md"}), on="codaNUM2018")
c["available"] = c.focal.eq(True) & c.handv.eq(True) & ((c.Duration - c.Duration_md).abs() <= 0.001)
print("S58B metadata records:", len(m), "; focal:", int(m.focal.sum()))
print("S19A views:", len(c), "; wearer:", int(c.Focal.eq(1).sum()), "; wearer with manual category and duration check:", int((c.Focal.eq(1) & c.available).sum()))

# T-3074 links rather than a free search for repeated rhythms. A common time
# base is relative to each pair, not the unreliable printed deployment hour.
p = pd.read_csv(path("coda-pairs.csv"), usecols=["table", "line", "other_line", "part"])
rows = dict(zip(c.index, c.itertuples()))
disputed, anchors = set(), defaultdict(list)
for r in p[p.table == "S19A"].itertuples():
    a, b = sorted((rows[r.line], rows[r.other_line]), key=lambda row: row.Tag)
    if r.part or a.Focal == b.Focal == 1:
        disputed.update((a.Index, b.Index))
    if not r.part and a.nClicks == b.nClicks >= 3 and abs(a.Duration - b.Duration) <= 0.001:
        anchors[a.Tag, b.Tag].append(b.TsTo - a.TsTo)

wearers = {tag: list(t[t.Focal == 1].sort_values("TsTo").itertuples()) for tag, t in c.groupby("Tag")}
pairs = [(x, y) for x, y in combinations(sorted(wearers), 2) if day[x] == day[y]]
print("Same-day tag pairs:", len(pairs), "on", len({day[x] for x, y in pairs}), "dates")
print("At least five whole, equal-click links with lengths within 1 ms:", [x + "/" + y for x, y in pairs if len(anchors[x, y]) >= 5])

STAGES = [
    "pair-direction endpoints",
    "relative clock",
    "A ended in preceding 10 s",
    "no B active during A or since",
    "prior B in 60 s",
    "no disputed credit",
    "A and prior B labelled",
    "next B label present",
    "same named rhythm A and next B",
    "also same-rhythm A decoy 2–10 min away",
]


def end(a):
    return a.TsTo + a.Duration


def passed(A, B, shift, margin):
    """For each call of B, how many of the stages after the first it passes. Clock of A plus shift is the clock of B."""
    ordered = sorted(A, key=end)
    j, prior = 0, None
    for k, b in enumerate(B):
        if k and (prior is None or end(B[k - 1]) > end(prior)):
            prior = B[k - 1]
        if shift is None:
            yield b, 0
            continue
        while j < len(ordered) and end(ordered[j]) + shift < b.TsTo:
            j += 1
        a = ordered[j - 1] if j else None
        # Each rule is asked only when all before it hold.
        rules = [
            lambda: a is not None and margin <= b.TsTo - (end(a) + shift) <= 10,
            lambda: prior is None or end(prior) <= a.TsTo + shift,
            lambda: prior is not None and a.TsTo + shift - end(prior) <= 60,
            lambda: not disputed.intersection((a.Index, prior.Index, b.Index)),
            lambda: a.available and prior.available,
            lambda: b.available,
            lambda: isinstance(a.codatype, str) and "NOISE" not in a.codatype and a.codatype == b.codatype,
            lambda: any(u.Index not in disputed and u.available and u.codatype == a.codatype and 120 <= abs(u.TsTo - a.TsTo) <= 600 for u in A),
        ]
        yield b, 1 + next((i for i, rule in enumerate(rules) if not rule()), len(rules))


# As in #323, begin with every candidate next call, before requiring its label.
# At each step also report unique endpoint rows, apart from partner choices.
def screen(margin):
    counts = [set() for _ in STAGES]
    for x, y in pairs:
        lab = anchors[x, y]
        shift = median(lab) if len(lab) >= 5 else None
        for sender, receiver, move in [(x, y, shift), (y, x, shift and -shift)]:
            for b, n in passed(wearers[sender], wearers[receiver], move, margin):
                for ids in counts[: n + 1]:
                    ids.add((day[receiver], sender, b.Index))
    print("Minimum gap", margin, "s; counts are nested; endpoints repeat across possible partners.")
    for name, ids in zip(STAGES, counts):
        by_date = Counter(d for d, _, _ in ids)
        print(name, len(ids), "; unique B rows", len({i for _, _, i in ids}), "; dates", len(by_date), dict(sorted(by_date.items())) if len(by_date) <= 3 else "")
    n = len(by_date)
    print("Decoy dates without largest:", max(0, n - 1), "; minimum two-sided exact sign p:", min(1, 2 / 2**n) if n else "undefined")


screen(0)
screen(1)
print("No calibrated aspect or complete audibility in these tables. Decoys match rhythm, not depth or aspect.")
print("Prior use: compare date list to theories/current/vowel-match.md:74–75. No new recordings in this join.")
