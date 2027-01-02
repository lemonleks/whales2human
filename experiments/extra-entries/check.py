"""Independent check from the three pinned originals. Run after checking hashes."""

import csv
import hashlib
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys


def read(path):
    with open(path) as f:
        return list(csv.DictReader(f))


raw = Path(sys.argv[2]).read_bytes()
assert (
    hashlib.sha256(raw).hexdigest()
    == "8e37ba3e6ee9938286cc255be0a5fd07067fd8aa4b0393c8978e9968c1655f1d"
)
flags = [n[0] for n in raw.split(b"K")[1:]]
assert len(flags) == 3840 and set(flags) == {0, 1}
calls = {i: r for i, r in enumerate(read(sys.argv[1]), 2)}
time = {i: F(r["TsTo"]) for i, r in calls.items()}
by_rec = defaultdict(list)
for i, r in calls.items():
    by_rec[r["REC"]].append(i)
adj = {i: set() for i in calls}
blocks = {}
for lines in by_rec.values():
    last = None
    for i in sorted(lines, key=lambda j: (time[j], j)):
        if last is None or time[i] - time[last] >= 12:
            block = []
        else:
            adj[last].add(i)
            adj[i].add(last)
        block.append(i)
        blocks[i] = block
        last = i
for row in read(sys.argv[3]):
    if row["table"] == "dialogues":
        a, b = int(row["line"]), int(row["other_line"])
        adj[a].add(b)
        adj[b].add(a)


def arrival(ids, lo):
    vals = [j for j in ids if lo < time[j] < lo + 5]
    for j in vals:
        prior = {calls[k]["Whale"] for k in vals if 0 < time[j] - time[k] < 2}
        if len(prior) == 1 and calls[j]["Whale"] not in prior:
            return 1
    return 0


def measure(g):
    all_scores = {}
    for i, row in calls.items():
        n = int(row["nClicks"])
        if not 3 <= n <= 29 or i in (52, 129):
            continue
        gaps = [F(row[f"ICI{k}"]) for k in range(1, n)]
        if min(gaps) < F(15, 1000):
            continue
        group = blocks[i]
        start = time[i] - g - 5
        after = time[i] + sum(gaps) + g
        hi = after + 5
        if start < time[group[0]] or hi > time[group[-1]]:
            continue
        skip = {"sw078c": 16346, "sw091a": 6432}.get(row["REC"][:6])
        if skip is not None and start <= skip <= hi:
            continue
        mids = [j for j in group if start <= time[j] <= hi]
        if len({time[j] for j in mids}) < len(mids):
            continue
        assert all(int(calls[j]["Whale"]) > 0 for j in mids)
        if flags[i - 2]:
            gaps.pop()
        all_scores[i] = (
            [z / sum(gaps) for z in gaps],
            arrival(mids, after) - arrival(mids, start),
        )
    visited = set()
    scenes = []
    for i in calls:
        if i in visited:
            continue
        options = defaultdict(list)
        stack = [i]
        while stack:
            j = stack.pop()
            if j in visited:
                continue
            visited.add(j)
            stack.extend(adj[j])
            options[calls[j]["REC"][:6]].append(j)
        choices = set()
        for lines in options.values():
            base = []
            paired = []
            for j in lines:
                if not flags[j - 2] or j not in all_scores:
                    continue
                rhythm, value = all_scores[j]
                base.append(value)
                refs = []
                for k in blocks[j]:
                    if flags[k - 2] or k not in all_scores:
                        continue
                    other, y = all_scores[k]
                    if len(rhythm) == len(other) and max(
                        abs(a - b) for a, b in zip(rhythm, other)
                    ) <= F(1, 20):
                        refs.append(y)
                if refs:
                    paired.append(value - F(sum(refs), len(refs)))
            choices.add((len(base), sum(base), len(paired), sum(paired, F(0))))
        scenes.append(choices)
    assert len(scenes) == 211
    limits = [[], []]
    for combo in product(*scenes):
        n, a, m, b = map(sum, zip(*combo))
        limits[0].append(F(a, n))
        limits[1].append(b / m)
    return tuple((min(s), max(s)) for s in limits), len(limits[0])


for guard, expected in [
    (
        F(0),
        ((F(5, 86), F(7, 83)), (F(340375843, 116794477800), F(544413431, 22900878000))),
    ),
    (
        F(205, 1000),
        ((F(1, 42), F(4, 81)), (F(-7906541, 127627500), F(-1111639, 25014990))),
    ),
]:
    values, n = measure(guard)
    assert values == expected
    print(
        guard,
        n,
        "joint scene combinations after merging equivalent alternatives",
        values,
    )
