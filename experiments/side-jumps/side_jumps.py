"""Resolved changes in the three local delays on each of four buoys."""

import argparse
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path
from statistics import mean, median
import sys
from typing import NamedTuple

import numpy as np
from scipy.signal import butter, sosfiltfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jump_windows as windows

SOS = butter(4, (2000, 20000), fs=100000, btype="bandpass", output="sos")
GROUPS = ("excluded", "feasible", "open")
LAGS = np.arange(-45, 46)


def correlation(u, v):
    ref = u[3750:4250]
    ref = ref - ref.mean()
    rows = np.lib.stride_tricks.sliding_window_view(v[3705:4295], 500)
    rows = rows - rows.mean(axis=1, keepdims=True)
    norm = np.linalg.norm(rows, axis=1) * np.linalg.norm(ref)
    return np.divide(rows @ ref, norm, out=np.full(91, -np.inf), where=norm > 0)


def closed(p):
    ab, ac, bc = p
    return abs(ab + bc - ac) <= 2


def choose(scores):
    candidates = []
    best = []
    for row in scores:
        j = int(row.argmax())
        if row[j] < .55 or abs(LAGS[j]) > 28:
            return None
        best.append(int(LAGS[j]))
        inside = (abs(LAGS) <= 28) & (row >= .55) & (row >= row[j] - .05)
        candidates.append(LAGS[inside].tolist())
    if not closed(best):
        return None
    # Project the set of closing triangles onto each edge. Each projection
    # still contains the winning lag. Combining edges later gives outer bounds.
    choices = [set() for _ in best]
    for p in product(*candidates):
        if closed(p):
            for edge, lag in zip(choices, p):
                edge.add(lag)
    return tuple(best), choices


def measure(cut):
    if not np.isfinite(cut).all() or np.any(np.ptp(cut, axis=1) == 0):
        return None
    y = sosfiltfilt(SOS, cut.astype(float), axis=1)
    rms = np.sqrt(np.mean(y.reshape(3, 160, 50)**2, axis=2))
    noise = np.median(np.hstack((rms[:, :70], rms[:, 90:])), axis=1)
    if np.any(noise <= 0) or np.any(rms[:, 77:83].max(axis=1) < 3 * noise):
        return None
    return choose([correlation(a, b) for a, b in combinations(y, 2)])


def step(a, b):
    # Lower and upper J with the winners, then with competing peaks allowed.
    if a is None or b is None:
        return 0, 56, 0, 56
    value = median(abs(x - y) for x, y in zip(a[0], b[0]))
    ranges = []
    for left, right in zip(a[1], b[1]):
        diffs = [abs(x - y) for x, y in product(left, right)]
        ranges.append((min(diffs), max(diffs)))
    return value, value, *map(median, zip(*ranges))


def excess(steps):
    def largest(k):
        other = k ^ 1  # reverse lower and upper for the subtracted terms
        return max(row[2][k] - max(row[0][other], row[1][other],
                                   *(r[2][other] for j, r in enumerate(steps) if j != i))
                   for i, row in enumerate(steps))
    return tuple(largest(k) for k in range(4))


class History(NamedTuple):
    group: str
    block: int
    steps: list
    e: tuple

    @property
    def complete(self):
        return all(j[0] == j[1] for row in self.steps for j in row)


def histories(events, groups, marks):
    out = []
    for event, group in zip(events, groups, strict=True):
        rows = []
        for buoy, times in zip(windows.BUOYS, event, strict=True):
            seq = [marks[buoy, t] for t in times]
            rows.append([step(x, y) for x, y in zip(seq, seq[1:])])
        block = 5 + 29 * ((event[0][-1] - 500000) // 2900000)
        out.append(History(group, block, rows, excess(rows)))
    return out


def hits(rows, threshold=13, start=0):
    return tuple(sum(r.e[i] >= threshold for r in rows) for i in (start, start + 1))


def blocks(rows, threshold=13, start=0):
    diff = {}
    for k in sorted({r.block for r in rows}):
        sets = [[r for r in rows if r.group == g and r.block == k] for g in GROUPS[:2]]
        if all(sets):
            a, b = [tuple(Fraction(n, len(s)) for n in hits(s, threshold, start)) for s in sets]
            diff[k] = a[0] - b[1], a[1] - b[0]
    return diff


def average(diff, omit=None):
    return tuple(map(mean, zip(*(p for k, p in diff.items() if k != omit))))


def decision(coverage, main, alternate):
    if coverage < 2:
        return "unresolved"
    lo, hi = average(main)
    if hi <= 0:
        return "failed"
    if (lo >= Fraction(1, 5) and all(average(main, k)[0] > 0 for k in main)
            and average(alternate)[0] > 0):
        return "supported here"
    return "unresolved"


def percentages(pair):
    return " ".join(f"{float(x * 100):.4f}" for x in pair)


def describe(name, rows):
    complete = [r for r in rows if r.complete]
    e = [r.e[0] for r in complete]
    print(name, len(rows), len(complete), min(e) if e else "-", max(e) if e else "-",
          hits(complete)[0], *hits(rows), *hits(rows, 9), *hits(rows, 22), *hits(rows, 13, 2))


def compare(name, rows):
    main = blocks(rows)
    alt = blocks(rows, 13, 2)
    print("group n complete minE maxE complete_hits main_lo hi cut9_lo hi cut22_lo hi rivals_lo hi")
    for group in GROUPS:
        describe(name + "_" + group, [r for r in rows if r.group == group])
    for b in sorted({r.block for r in rows}):
        for g in GROUPS:
            selected = [r for r in rows if r.group == g and r.block == b]
            if selected:
                describe(f"{name}_{b}_{g}", selected)
    coverage = sum(any(r.group != "open" and r.block == b and r.e[0] >= 13 for r in rows)
                   for b in main)
    print("comparison blocks with_guaranteed_hit", name, len(main), coverage)
    print("rule low_pp high_pp")
    for key, d in (("primary", main), ("cut9", blocks(rows, 9)),
                   ("cut22", blocks(rows, 22)), ("rivals", alt)):
        print(key, percentages(average(d)) if d else "NA NA")
    if len(main) >= 2:
        print("block low_pp high_pp omit_low_pp omit_high_pp")
        for b, pair in main.items():
            print(b, percentages(pair), percentages(average(main, b)))
    return decision(coverage, main, alt) if main else "unresolved"


def report(events, labels, kept, marks):
    ends = [[marks[b, seq[-1]] is not None for b, seq in zip(windows.BUOYS, event)]
            for event in events]
    if sum(map(sum, ends)) != 389 or sum(map(all, ends)) != 95:
        raise ValueError("changed #5500 endpoint gate")
    ok = [p for p in marks.values() if p is not None]
    print("unique_marks supported with_alternatives", len(marks), len(ok),
          sum(any(len(edge) > 1 for edge in p[1]) for p in ok))
    print("supported_final 389 complete_final 95")
    rows = histories(events, labels, marks)
    print("group step uses unique measured median_J max_J at_least_7")
    all_uses = set()
    for group in GROUPS:
        for k in range(3):
            values, uses = [], []
            for event, r in zip(events, rows):
                if r.group != group:
                    continue
                for b, seq, steps in zip(windows.BUOYS, event, r.steps):
                    uses.append((b, seq[k], seq[k+1]))
                    if steps[k][0] == steps[k][1]:
                        values.append(steps[k][0])
            all_uses.update(uses)
            print(group, ("12", "23", "34")[k], len(uses), len(set(uses)), len(values),
                  median(values) if values else "-", max(values, default="-"),
                  sum(x >= 7 for x in values))
    measured = sum(marks[b, x] is not None and marks[b, y] is not None for b, x, y in all_uses)
    print("transition_uses distinct measured_distinct", len(rows) * 12, len(all_uses), measured)
    if len(blocks(rows)) != 5:
        raise ValueError("changed comparable blocks")
    verdict = compare("full", rows)
    compare("disjoint", [rows[i] for i in kept])
    print("Resolved excess prediction", verdict)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="original S87M WAV and CSVs")
    parser.add_argument("experiments", type=Path, help="pinned #5493 and #5498 dependencies")
    parser.add_argument("track", type=Path, help="decoded tracks from #5498")
    parser.add_argument("cache", type=Path, help="new or verified external f32 file")
    parser.add_argument("--local", type=Path, help="read this S09 HDF5 instead of HTTP ranges")
    args = parser.parse_args()
    panel, labels, kept = windows.panel(args.directory, args.experiments, args.track)
    keys = windows.roster(panel)
    data = windows.frames(keys, args.cache, args.local)
    report(panel, labels, kept, {k: measure(x) for k, x in zip(keys, data, strict=True)})
