"""Two retrospective checks at the start of an annotated focal return.
Usage: python3 -IB check.py s19a.csv MAY_SHEETS_DIRECTORY
"""

import sys
from math import comb, floor, log
from pathlib import Path
from statistics import mean, median

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import switches
from records import group, read, select


def fit(rows):
    eligible = [r for r in rows if r.use and not r.disputed and r.m and 4 <= r.n <= 7]
    for r in eligible:
        r.span = float(sum(r.gaps[-2:]))
        r.q = float(r.gaps[-1] / sum(r.gaps[-2:]))
        r.coord = np.log([float(g) for g in r.gaps[:-2]] + [r.span])
        r.base = None
    donors = [
        r for r in eligible if r.panel == "S19A" and not r.multiple and not r.shared
    ]
    bins = group(eligible, lambda r: (r.cluster, r.n, r.f))
    for (cluster, n, f), targets in bins.items():
        train = sorted(
            (r for r in donors if r.cluster != cluster and r.n == n and r.f == f),
            key=lambda r: r.i,
        )
        if len(train) < 5:
            continue
        coords = np.array([r.coord for r in train])
        for r in targets:
            ranking = np.argsort(
                np.linalg.norm(coords - r.coord, axis=1), kind="stable"
            )
            r.base = median(train[i].q for i in ranking[:25])
            r.res = r.q - r.base


def controls(cases, duration):
    def key(c):
        extra = floor(log(float(c.x.e - c.x.s), 1.25)) if duration else 0
        return c.x.scope, c.x.role, c.x.n, c.y.n, extra

    for cell in group(cases, key).values():
        for c in cell:
            values = [d.x.q - c.x.base for d in cell]
            assert all(min(d.x.q, 1 - d.x.q) * c.x.span >= 0.01 for d in cell)
            linear = 2 * c.err * (c.x.res - mean(values))
            quadratic = c.x.res**2 - mean(v * v for v in values)
            if duration:
                c.tight = (linear, quadratic)
            else:
                gains = [0.2 * c.err * v - 0.01 * v * v for v in values]
                c.movable = max(gains) - min(gains) > 1e-12
                c.excess = c.gain - mean(gains)
                c.normal = linear, quadratic


def average(cases, stat):
    return mean(
        mean(stat(c) for c in day) for day in group(cases, lambda c: c.date).values()
    )


def terminal(panel, cases):
    for c in cases:
        y, x, z = c.y.res, c.x.res, c.z.res
        c.err = z - 0.5 * y
        c.base = c.err**2
        c.updated = (c.err - 0.1 * x) ** 2
        c.gain = c.base - c.updated
        c.direction = 0.2 * x * (z - y)
    controls(cases, False)
    controls(cases, True)
    base = average(cases, lambda c: c.base)
    new = average(cases, lambda c: c.updated)
    excess = average(cases, lambda c: c.excess)
    delta = average(cases, lambda c: c.direction)
    days = group(cases, lambda c: c.date)
    print(
        panel,
        "scored",
        len(cases),
        "dates",
        len(days),
        "movable",
        sum(c.movable for c in cases),
        "on",
        len({c.date for c in cases if c.movable}),
        "dates",
    )
    print(
        "base updated gain excess post-minus-pre:",
        *[f"{v:.12f}" for v in (base, new, base - new, excess, delta)],
    )
    print("date weight: pct MSE change", f"{100 * (new / base - 1):+.4f}")
    print(
        "pooled gain and excess:",
        f"{mean(c.gain for c in cases):.12f}",
        f"{mean(c.excess for c in cases):.12f}",
    )
    disjoint = [c for c in cases if c.disjoint]
    print(
        "disjoint n, gain and excess:",
        len(disjoint),
        f"{average(disjoint, lambda c: c.gain):.12f}",
        f"{average(disjoint, lambda c: c.excess):.12f}",
    )
    print("date n gain excess")
    for date, day in sorted(days.items()):
        print(
            date,
            len(day),
            f"{mean(c.gain for c in day):.12f}",
            f"{mean(c.excess for c in day):.12f}",
        )
    clusters = group(cases, lambda c: c.cluster)
    stats = [average(cell, lambda c: c.gain) for cell in clusters.values()]
    n = sum(abs(v) > 1e-12 for v in stats)
    wins = sum(v > 1e-12 for v in stats)
    tail = sum(comb(n, k) for k in range(wins, n + 1)) / 2**n
    print("linked groups positive, non-tied and tail:", wins, n, tail)
    if panel == "S19A":
        print(
            "minimum gain after deleting a linked group:",
            f"{min(average([c for c in cases if c.cluster != g], lambda c: c.gain) for g in clusters):.12f}",
        )
        assert (len(cases), wins, n) == (118, 3, 6) and new > base and delta < 0
    else:
        assert len(cases) == 24 and all(
            mean(c.gain for c in day) > 0 for day in days.values()
        )
    assert excess < 0
    for label in ("normal", "tight"):
        u, v = (
            average(cases, lambda c, i=i, label=label: getattr(c, label)[i])
            for i in (0, 1)
        )
        print(label, "excess = b*u - b*b*v, u and v:", f"{u:.12f}", f"{v:.12f}")
        if panel == "S19A":
            assert u < 0 < v


def main(table, folder):
    rows = read(table, folder)
    fit(rows)
    cases, flow = select(rows)
    liberal, _ = select(rows, True)
    keys = [
        "rows",
        "focal",
        "credit",
        "prior",
        "scope",
        "form",
        "time",
        "kept",
        "size",
        "scored",
    ]
    print("date", *keys)
    for day, counts in sorted(flow.items()):
        assert counts["focal"] == sum(counts[k] for k in keys[2:8])
        print(day, *(counts[k] for k in keys))
    for panel in ("S19A", "S04"):
        terminal(panel, [c for c in cases if c.score and c.panel == panel])
    switches.check(cases, liberal)


if __name__ == "__main__":
    if len(sys.argv) != 3 or not __debug__:
        raise SystemExit(__doc__)
    main(*sys.argv[1:])
