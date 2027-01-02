"""Test opposed local arrival signs on fixed #5498 links."""

import argparse
from collections import Counter
from fractions import Fraction
from math import cos, radians, sqrt
from pathlib import Path
from statistics import mean
import sys
from typing import NamedTuple

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import side_windows as windows
sys.path.insert(0, str(HERE.parent / "layered-clock"))
import angle

SHIFTS = (0, -13700, 13700)
FLANKS = (0, -250, 250)
GROUPS = ("excluded", "feasible", "open")
ALTITUDE = .385 * sqrt(2 / 3)


class Mark(NamedTuple):
    side: bool
    lags: tuple | None

    @property
    def sign(self):
        # Positive means the sides led Top, consistent with a wave from below.
        if self.lags is None:
            return 0
        return int(sum(self.lags) <= -9) - int(sum(self.lags) >= 9)


def qualify(level, pairs):
    # This gate is invariant to the Top channel. Enforce the triangle on the
    # three side delays before asking for #4581's full direction estimate.
    if any(x < 3 for x in level[1:]):
        return Mark(False, None)
    ticks = []
    for edge in ((1, 2), (2, 3), (1, 3)):
        rho, lag = pairs[edge]
        if rho < .55 or abs(lag) > 28:
            return Mark(False, None)
        ticks.append(lag)
    if abs(ticks[0] + ticks[1] - ticks[2]) > 2:
        return Mark(False, None)
    return Mark(True, angle.usable(level, pairs, "primary"))


def measure(frame, offset):
    t = windows.HALF + offset
    x = frame[:, t-4000:t+4000].astype(float)
    if x.shape != (4, 8000):
        raise ValueError("incomplete window")
    x[~np.isfinite(x).all(axis=1)] = 0
    level, _ = angle.features(x)
    return qualify(level, angle.delays(x))


def unit(p):
    v = np.array([0., *p])
    v -= v.mean()
    return v / np.linalg.norm(v)


def prediction(mark, depth):
    if mark.sign != -1:
        return None
    p = np.array(mark.lags)
    delta = -float(p.mean())
    gap = -2 * depth * delta / ALTITUDE
    if 600 <= gap <= 3000:
        # Mean times move by gap. Top is displaced by 3 delta/4 from
        # the mean, with opposite displacements for the two fronts.
        return round(gap + 1.5 * delta), unit(p + 2 * delta), unit(p)
    return None


def earlier(frame, mark, depth):
    pred = prediction(mark, depth)
    if pred is None:
        return None
    step, flip, same = pred
    hits = []
    for flank in FLANKS:
        prev = measure(frame, flank - step)
        direction = unit(prev.lags) if prev.sign else None
        hits.append((prev.sign == 1 and direction @ flip >= cos(radians(10)),
                     prev.sign == -1 and direction @ same >= cos(radians(10))))
    return hits


class Event(NamedTuple):
    group: str
    block: int
    marks: tuple

    @property
    def complete(self):
        return all(m.side for m in self.marks)

    @property
    def mixed(self):
        signs = [m.sign for m in self.marks]
        return 1 in signs and -1 in signs

    @property
    def strict(self):
        return self.mixed and all(m.lags is not None for m in self.marks)

    @property
    def signed(self):
        return sum(bool(m.sign) for m in self.marks)


def contrast(events, score="mixed"):
    differences = {}
    for block in sorted({e.block for e in events}):
        rates = []
        for group in GROUPS[:2]:
            values = [getattr(e, score) for e in events if e.block == block and e.group == group]
            if values:
                rates.append(Fraction(sum(values), len(values)))
        if len(rates) == 2:
            differences[block] = rates[0] - rates[1]
    return differences


def decision(complete, main, shifted):
    if complete[0] < 20 or complete[0] <= max(complete[1:]):
        return "withheld"
    gain = mean(main.values())
    if gain <= 0:
        return "failed"
    if (gain >= Fraction(1, 5) and sum(main.values()) > max(main.values())
            and gain > max(shifted)):
        return "supported here"
    return "unresolved"


def describe(label, rows):
    indicators = [set(m.sign for m in e.marks) for e in rows]
    below = sum(1 in s and -1 not in s for s in indicators)
    above = sum(-1 in s and 1 not in s for s in indicators)
    both = sum(e.mixed for e in rows)
    signed = sum(e.signed >= 2 for e in rows)
    print(label, len(rows), sum(e.complete for e in rows), below, above, both,
          len(rows) - below - above - both, sum(e.strict for e in rows), signed,
          pp(Fraction(both, signed)) if signed else "NA")


def describe_marks(label, marks):
    below = sum(m.sign == 1 for m in marks)
    above = sum(m.sign == -1 for m in marks)
    missing = sum(m.lags is None for m in marks)
    print(label, len(marks), sum(m.side for m in marks), below, above,
          len(marks) - below - above - missing, missing)


def pp(rate):
    return f"{float(rate * 100):.4f}"


def describe_contrast(label, diff):
    print(label, len(diff), pp(mean(diff.values())) if diff else "NA")


def fronts(data, events):
    print("earlier: each column is marks/events, in order centre, -250, +250")
    print("group eligible flip0 flip- flip+ same0 same- same+")

    def count(values):
        return f"{sum(values)}/{sum(x > 0 for x in values)}"

    for group in GROUPS:
        eligible = []
        for frame, e in zip(data, events, strict=True):
            if e.group == group:
                hits = [earlier(x, m, windows.DEPTH[key])
                        for x, m, key in zip(frame, e.marks, windows.BUOYS, strict=True)]
                eligible.append([z for z in hits if z is not None])
        cells = [count([sum(int(z[k][j]) for z in row) for row in eligible])
                 for j in range(2) for k in range(3)]
        print(group, count(list(map(len, eligible))), *cells)


def report(ticks, labels, kept, data):
    complete, contrasts = [], []
    for shift in SHIFTS:
        rows = [Event(g, 5 + 29 * ((t[0] - 500000) // 2900000),
                      tuple(measure(x, shift) for x in frame))
                for t, g, frame in zip(ticks, labels, data, strict=True)]
        sub = [rows[i] for i in kept]
        diff = contrast(rows)
        if len(diff) != 5:
            raise ValueError("changed comparison blocks")
        complete.append(sum(e.complete for e in rows))
        contrasts.append(diff)
        print("shift_ticks", shift)
        print("events n sides4 below_only above_only mixed neither strict signed2 mixed_given_signed2_pct")
        describe("all", rows)
        for group in GROUPS:
            describe(group, [e for e in rows if e.group == group])
        print("marks n sides below above neutral unusable")
        for k, key in enumerate(windows.BUOYS):
            describe_marks(key, [e.marks[k] for e in rows])
        for group in GROUPS:
            describe_marks(group, [m for e in rows if e.group == group for m in e.marks])
        print("contrast blocks pp")
        describe_contrast("main", diff)
        describe_contrast("strict", contrast(rows, "strict"))
        describe_contrast("disjoint", contrast(sub))
        if not shift:
            print("events n sides4 below_only above_only mixed neither strict signed2 mixed_given_signed2_pct")
            for group in GROUPS:
                describe("disjoint_" + group, [e for e in sub if e.group == group])
            for block in sorted({e.block for e in rows}):
                for group in GROUPS:
                    selected = [e for e in rows if e.group == group and e.block == block]
                    if selected:
                        describe(f"{block}_{group}", selected)
            print("block difference_pp omit_pp")
            for block, value in diff.items():
                print(block, pp(value), pp(mean(x for k, x in diff.items() if k != block)))
            fronts(data, rows)
            # Post-score coverage check. Keep the original three-tick rule.
            triples = [m.lags for e in rows for m in e.marks if m.lags is not None]
            counts = Counter(-sum(p) for p in triples)
            print("usable distinct_lag_triples", len(triples), len(set(triples)))
            print("3*delta_ticks count")
            for value, n in sorted(counts.items()):
                print(value, n)
    print("Mixed direction prediction", decision(complete, contrasts[0],
                                                 [mean(d.values()) for d in contrasts[1:]]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="verified S87M release inputs")
    parser.add_argument("experiments", type=Path, help="pinned #5493 and #5498 dependencies")
    parser.add_argument("track", type=Path, help="decoded tracks from #5498")
    parser.add_argument("output", type=Path, help="external .f32 cache to create or check")
    parser.add_argument("--local", type=Path, help="read this S09 HDF5 instead of HTTP ranges")
    args = parser.parse_args()
    ticks, labels, kept = windows.panel(args.directory, args.experiments, args.track)
    data = windows.frames(ticks, args.output, args.local)
    windows.align(args.directory, ticks, data)
    report(ticks, labels, kept, data)
