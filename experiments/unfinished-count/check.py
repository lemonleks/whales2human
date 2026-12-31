"""Independent stream recount of the primary contrast and the five-click control."""
import csv
import hashlib
import sys
from bisect import bisect_left
from collections import defaultdict, deque
from fractions import Fraction
from math import log2
from pathlib import Path
from statistics import mean

U = 10**24  # exact integer ticks per second for these files
TAGS = "106a 106b 114a 114b 119a 119b 061b 078a 078b 078c 085a 090a 090b".split()


def read(name, digest):
    data = (Path(sys.argv[1]) / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(name)
    return csv.DictReader(data.decode("utf-8-sig").splitlines())


def tick(text):
    n = Fraction(text) * U
    assert n.denominator == 1
    return n.numerator


def category(n):
    return min(8, max(3, n))


rec = defaultdict(set)
for r in read("dialogues.csv", "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"):
    if r["REC"].startswith("sw061b"):
        rec[tick(r["TsTo"])].add(r["REC"])

timeline, donors = defaultdict(list), defaultdict(list)
final = {}
data = read("retag.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
for i, r in enumerate(data, 2):
    tag = r["Tag"][2:]
    if tag not in TAGS:
        continue
    t, section, n = tick(r["TsTo"]), r["REC"], int(Fraction(r["nClicks"]))
    if section == "sw061b00":
        (section,) = rec[t]
    final[i] = category(n)
    events = timeline[tag, section]
    focal = r["Focal"] == "1.0"
    if focal:
        events.append((t, 0, i, 0))  # issue before any marks at t
    gaps = []
    for k in range(1, min(n, 41) + 1):
        events.append((t, 1 if focal else 2, i, k))
        if k == n or k == 41:
            break
        gap = tick(r["ICI" + str(k)] or "0")
        if gap <= 0:
            break
        gaps.append(gap)
        t += gap
    if not focal and len(gaps) == n - 1:
        donors[tag[:3]].append((final[i], gaps))


def returns(events):
    own, latest, other = deque(), {}, None
    for t, kind, i, k in sorted(events):
        if kind == 1:
            latest[i] = t, k
        elif kind == 2:
            other = t, k
        else:
            while own and own[0][0] < t - 60*U:
                own.popleft()
            if own and (left := latest[own[-1][1]][0]) >= t - 30*U:
                h = [category(latest[j][1]) for _, j in own]
                y = final[i]
                p = ((h[-1] == y) + (1 + h.count(y))/(6 + len(h))) / 2
                cue = (other[1], t - other[0]) if other and other[0] > left else None
                yield y, p, cue
            own.append((t, i))


results = []
total = cued = fives = 0
for test in sorted(donors):
    # Index the next gap by ordinal and final class. A terminal mark
    # survives any possible wait here (at most 30 seconds).
    index = defaultdict(list)
    for day, training in donors.items():
        if day != test:
            for c, gaps in training:
                for k, gap in enumerate(gaps + [31*U], 1):
                    index[k, c].append(gap)
    for group in index.values():
        group.sort()
    scores = []
    for (tag, _), events in timeline.items():
        if tag[:3] != test:
            continue
        for y, p, cue in returns(events):
            total += 1
            fives += y == 5
            five = log2(.9*p + .1*(y == 5)) - log2(p)
            gain = 0
            if cue:
                cued += 1
                k, wait = cue
                counts = [len(g) - bisect_left(g, wait) for g in (index[k, c] for c in range(3, 9))]
                mass = counts[y-3] / sum(counts) if sum(counts) else category(k) == y
                gain = log2(.9*p + .1*mass) - log2(p)
            scores.append((gain, five if cue else 0, five))
    results.append(tuple(map(mean, zip(*scores))))
    print(test, len(scores), *(round(x, 7) for x in results[-1]))

means = [round(mean(v), 7) for v in zip(*results)]
print(total, cued, fives, "completion, five with cue, five always", means)
assert (total, cued, fives) == (991, 547, 807)
assert means == [.0094087, .0292991, .0630612]
