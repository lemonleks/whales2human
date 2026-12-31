"""Recount the sw061b rises and distinguish depth returns from shallow exits."""

import csv
import hashlib
import sys
from bisect import bisect_right
from collections import Counter
from decimal import Decimal
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.io import loadmat


def inputs(root):
    manifest = Path(__file__).resolve().parents[1] / "inputs.sha256"
    hashes = {name: h for h, name in map(str.split, manifest.read_text().splitlines())}

    def checked(name):
        path = root / name
        with path.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != hashes[name]:
                raise ValueError(f"Unexpected digest for {name}")
        return path

    times = {True: [], False: []}
    clicks = {}
    with checked("S01/sperm-whale-dialogues.csv").open(newline="") as f:
        for line, row in enumerate(csv.DictReader(f), 2):
            if row["REC"][2:6] != "061b":
                continue
            marks = [Decimal(row["TsTo"])]
            for j in range(1, int(row["nClicks"])):
                marks.append(marks[-1] + Decimal(row[f"ICI{j}"]))
            times[int(row["Whale"]) == 1].append(marks[-1])
            clicks[line] = (int(row["Whale"]) != 1, marks)

    raw = loadmat(checked("S06/sw15_061bprh10.mat"), variable_names=["p"])
    p = raw["p"].astype(float).ravel()
    if not np.isfinite(p).all():
        raise ValueError("Missing depth")
    p[0] = p[1]
    d = np.full(len(p), np.nan)
    d[4:] = np.median(np.lib.stride_tricks.sliding_window_view(p, 5), axis=1)
    return d, sorted(times[True]), sorted(times[False]), clicks


def window(ends, t, seconds=30):
    return ends[bisect_right(ends, t - seconds):bisect_right(ends, t)]


def clean_cue(clicks, t):
    # Only marks observed through issue can disqualify an earlier call.
    seen = sorted((x, row) for row, (_, marks) in clicks.items()
                  for x in marks if x <= t)
    bad = set()
    for (a, r), (b, s) in zip(seen, seen[1:]):
        if r != s and b - a <= Decimal("0.002"):
            bad.update((r, s))
    return any(other and row not in bad and t - 30 < marks[-1] <= t
               for row, (other, marks) in clicks.items())


def select(d, own, other):
    end = min(268000, int(np.flatnonzero(d > 10)[-1]) + 1)
    excluded = Counter()
    history = {}
    for i in range(0, len(d), 100):
        t = i // 10
        if i < 304 or i + 600 >= end:
            excluded["coverage"] += 1
        elif d[i] < 50:
            excluded["shallow"] += 1
        elif (v30 := (d[i] - d[i - 300]) / 30) < -0.1:
            excluded["rising"] += 1
        elif not (window(own, t, 120) or window(other, t, 120)):
            excluded["unmarked"] += 1
        else:
            history[t] = d[i], (d[i] - d[i - 100]) / 10, v30, bool(window(own, t))
    print("grid", len(range(0, len(d), 100)), dict(excluded), "duplicate 0")
    return history


def match(level):
    edges = []
    for a, b in combinations(level, 2):
        x, y = level[a], level[b]
        if x[3] != y[3] or not 60 <= b - a <= 300:
            continue
        dist = [abs(m - n) / scale for m, n, scale in zip(x, y, (30, .3, .3))]
        if max(dist) <= 1:
            edges.append((sum(dist) + (b - a) / 300, a, b))
    free = set(level)
    pairs = []
    for _, a, b in sorted(edges):
        if a in free and b in free:
            free.difference_update((a, b))
            pairs.append((a, b))
    print("unmatched", sorted(free))
    return pairs


def rank(pairs, hits, other):
    points = Counter()
    print("t,hit,recent,lag vs t,hit,recent,lag")
    for a, b in pairs:
        x, y = [(t, int(t in hits), len(window(other, t)), len(window(other, t - 30)))
                for t in (a, b)]
        print(x, y)
        if x[1] == y[1]:
            continue
        points["discordant"] += 1
        for j, label in [(2, "recent"), (3, "lag")]:
            diff = (x[1] - y[1]) * (x[j] - y[j])
            points[label] += 1 if diff > 0 else .5 if diff == 0 else 0
    print("ranking", dict(points), "baseline", points["discordant"] / 2)


def first(mask, start):
    where = np.flatnonzero(mask)
    return start + int(where[0]) if where.size else None


def follow(d, hits, other, clicks):
    shallow = set()
    print("issue cross shallow return(+0,+10) up(issue,first end) cue(-1,+1,clean)")
    for t, cross in hits.items():
        i = 10 * t
        trace = d[cross:267380]
        top = first(trace <= 10, cross)
        if top is not None:
            shallow.add(top)
        returns = [first(trace >= d[i] + extra, cross) for extra in (0, 10)]
        j = int(window(other, t)[0] * 10)
        rising = [int(d[k] < d[k - 100]) for k in (i, j)]
        guards = [int(bool(window(other, t - shift))) for shift in (-1, 1)]
        guards.append(int(clean_cue(clicks, t)))
        print(t, *(k / 10 if k is not None else "-" for k in (cross, top, *returns)),
              rising, guards)
    print("distinct first shallow crossings", len(shallow))


def main(root):
    d, own, other, clicks = inputs(root)
    history = select(d, own, other)
    level = {t: x for t, x in history.items() if x[2] <= .3}
    pairs = match(level)
    hits = {}
    for t in history:
        i = 10 * t
        if (k := first(d[i + 1:i + 601] <= d[i] - 10, i + 1)) is not None:
            hits[t] = k
        prefix = other[:bisect_right(other, t)]
        for lag in (0, 30):
            if window(prefix, t - lag) != window(other, t - lag):
                raise ValueError("Future mark in count")
    for cohort, expected in [(history, (229, 145, 12, 12)), (level, (40, 40, 11, 11))]:
        cued = {t for t in cohort if window(other, t)}
        counts = len(cohort), len(cued), len(hits.keys() & cohort.keys()), len(cued & hits.keys())
        print("ticks, cued, hits, cued hits", counts)
        if counts != expected:
            raise ValueError("Parent counts differ")
    if list(hits) != [a + j for a in (15760, 15930, 17780) for j in range(0, 40, 10)]:
        raise ValueError("Different hit runs")
    follow(d, hits, other, clicks)
    rank(pairs, hits, other)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
