"""Point-source compatibility bounds for the 99 locked Norway endpoints."""

import argparse
from collections import Counter
from fractions import Fraction
import hashlib
from itertools import product
import json
from math import dist
from pathlib import Path
from statistics import mean
import sys
from typing import NamedTuple

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import top_tracks
sys.path.insert(0, str(HERE.parent / "s09-tdoa-branches"))
from score import roots  # #4923's full quadratic, including the second root

ORDER = [1, 2, 3, 0]  # ABCD navigation to BCDA histories
SPEEDS = (1469.1, 1450, 1500)
ERRORS = [(0,) * 4] + [v for v in product((-0.9, 0, 0.9), repeat=4) if len(set(v)) > 1]
WEIGHTS = np.array([w for w in product(range(11), repeat=3) if sum(w) == 10]) / 10
EPS = 1e-6  # metres


def locked(root, ref):
    pins = {
        "receiver-sign/receiver_sign.py": "bca9d3c1a15e9ebc68b9bbe2c82b6d71e5c795cc13a140aa5ff9481823eb7692",
        "receiver-sign/links.py": "b1c0d24d81d419f0a1872057e2484d9c263defc0725f3e02518229f79ac7153b",
        "close_lead.py": "dfb970eb2e8e09e99a918e73cdcb0dfa8a535af5d5cd1f3a521a7e30e43325d5",
        "close-lead.sha256": "c7e6f84aa17241fe5dc0b166a73761785de3896f06bd480d595c6394db8c6f37",
    }
    for name, digest in pins.items():
        if hashlib.sha256((ref / name).read_bytes().replace(b"\r\n", b"\n")).hexdigest() != digest:
            raise ValueError(f"changed #5493 input: {name}")
    sys.path.insert(0, str(ref.resolve() / "receiver-sign"))
    import receiver_sign as base
    events = base.links.lock(root)
    digest = hashlib.sha256(json.dumps(events, separators=(",", ":")).encode()).hexdigest()
    if digest != "081b451efa0e0242e73c9ef32893668dca85a8f54dbb1626947135bb6eb78256":
        raise ValueError("history mismatch")
    kept = base.disjoint(events)
    if len(kept) != 39:
        raise ValueError("changed disjoint selection")
    return events, [events.index(e) for e in kept]


def sample(tracks, ticks, nearest=False):
    positions = []
    for k, t in zip(ORDER, ticks, strict=True):
        sec = Fraction(132514030 + t, 100000)
        if not 0 <= sec < len(tracks) - 1:
            raise ValueError("outside the track")
        if nearest:
            positions.append(tracks[round(sec), k])
        else:
            i = int(sec)
            p = tracks[i, k]
            positions.append(p + float(sec - i) * (tracks[i + 1, k] - p))
    return np.array(positions)


def violations(points, times, factor=1):
    # Convexity gives one necessary inequality for every weighted combination.
    # Vertices alone recover the ordinary two-receiver constraints.
    worst = []
    for i in range(4):
        others = [k for k in range(4) if k != i]
        dt = WEIGHTS @ (times[i] - times[others])
        offset = WEIGHTS @ (points[i] - points[others])
        worst.append(1450 * (dt - 2 * factor * .001001)
                     - np.linalg.norm(offset, axis=1) - 4 * factor)
    margins = np.max(worst, axis=0)
    return float(margins[WEIGHTS.max(axis=1) == 1].max()), float(margins.max())


def witness(points, times, factor=1):
    # Proposal failures do not exclude an event. Verify every accepted
    # point against the original times, including a common emission time.
    center = [mean(col) for col in zip(*points)]
    nominal = None
    for c in SPEEDS:
        budget = factor * (2 + c * .001001)
        for errors in ERRORS:
            delays = [(times[i] - times[0] + (errors[i] - errors[0]) * budget / c)
                      * 1000 for i in (1, 2, 3)]
            solutions = roots(points, delays, c, 600)
            if c == SPEEDS[0] and errors == ERRORS[0]:
                nominal = -1 if solutions is None else len(solutions)
            for x in solutions or ():
                if not -600 <= x[2] <= -1 or any(abs(x[i] - center[i]) > 25000 for i in (0, 1)):
                    continue
                origins = [c * t - dist(x, p) for t, p in zip(times, points, strict=True)]
                lo = max(origins) - budget + EPS
                hi = min(min(origins) + budget - EPS, c * min(times))
                if lo <= hi:
                    return nominal, True
    return nominal, False


class Case(NamedTuple):
    roots: int
    witness: bool
    pair: bool
    excluded: bool


def classify(tracks, ticks, nearest=False, factor=1):
    points = sample(tracks, ticks, nearest)
    times = (np.array(ticks) - ticks[0]) / 100000
    pair, all_weights = violations(points, times, factor)
    number, found = witness(points.tolist(), times.tolist(), factor)
    if found and all_weights > EPS:
        raise ValueError("contradictory certificates")
    return Case(number, found, pair > EPS, all_weights > EPS)


def panel(tracks, events):
    endpoints = [[ts[-1] for ts in e] for e in events]
    blocks = [(row[0] // 100000 - 5) // 29 for row in endpoints]
    cases = {}
    for i, row in enumerate(endpoints):
        for j, donor in enumerate(endpoints):
            if blocks[i] == blocks[j]:
                ticks = row[:3] + [row[0] + donor[3] - donor[0]]
                cases[i, j] = classify(tracks, ticks)
    return blocks, endpoints, cases


def fractions(rows):
    return (Fraction(sum(c.witness for c in rows), len(rows)),
            1 - Fraction(sum(c.excluded for c in rows), len(rows)))


def bounds(cases, indices):
    actual = [cases[i, i] for i in indices]
    controls = [[cases[i, j] for j in indices if i != j and (i, j) in cases] for i in indices]
    if not actual or not all(controls):
        raise ValueError("empty comparison")
    low, high = fractions(actual)
    a, b = map(mean, zip(*(fractions(row) for row in controls)))
    return low, high, a, b, low - b, high - a


def describe(label, rows):
    counts = Counter(c.roots for c in rows)
    w = sum(c.witness for c in rows)
    e = sum(c.excluded for c in rows)
    pair = sum(c.pair for c in rows)
    print(label, len(rows), *(counts[k] for k in (0, 1, 2, -1)),
          w, pair, e - pair, e, len(rows) - w - e)


def decision(main, checks):
    if main[-1] <= 0:
        return "failed"
    if main[-2] > 0 and all(row[-2] > 0 for row in checks):
        return "supported here"
    return "unresolved"


def report(tracks, events, kept):
    blocks, endpoints, cases = panel(tracks, events)
    indices = list(range(len(events)))
    print("set n roots0 roots1 roots2 singular witness pair additional excluded unresolved")
    describe("linked", [cases[i, i] for i in indices])
    describe("controls", [v for (i, j), v in cases.items() if i != j])
    describe("disjoint", [cases[i, i] for i in kept])
    describe("disjoint_controls", [cases[i, j] for i in kept for j in kept
                                   if i != j and (i, j) in cases])
    describe("nearest", [classify(tracks, t, nearest=True) for t in endpoints])
    describe("double", [classify(tracks, t, factor=2) for t in endpoints])

    def show(name, ids):
        row = bounds(cases, ids)
        print(name, len(ids), *(f"{float(x * 100):.4f}" for x in row))
        return row

    print("set events linked_min_pct linked_max_pct control_min_pct control_max_pct min_pp max_pp")
    main = show("main", indices)
    checks = [show("disjoint", kept)]
    for k in sorted(set(blocks)):
        name = str(5 + k * 29)
        show(name, [i for i in indices if blocks[i] == k])
        checks.append(show("omit_" + name, [i for i in indices if blocks[i] != k]))
    print("Linked compatibility advantage", decision(main, checks))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="original WAV and two CSVs")
    parser.add_argument("experiments", type=Path, help="pinned experiments directory from #5493")
    parser.add_argument("track", type=Path, help="private file from top_tracks.py")
    args = parser.parse_args()
    report(top_tracks.read(args.track), *locked(args.directory, args.experiments))
