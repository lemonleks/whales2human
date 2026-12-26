"""Pulses of a sperm whale, or the echo of a click off the surface? python3 spacing.py rows.csv blake-codas.csv,company.csv,company-open.csv

A caller 10 to 40 m deep and some kilometres away has an echo off the surface 2 to 9 ms after each click, just where the pulse test looks for the second pulse, whoever clicks. But such an echo comes
later or sooner as the caller changes its depth, by a tenth for a metre at 10 m. The pulses of one whale keep their spacing. So: do calls from one direction keep it? Callers only."""

import collections
import csv
import itertools
import sys

import numpy as np

SIDE, UP = 5.0, 6.0  # degrees, calls from one direction


def main(rows, tables):
    spacing = {}
    for name in tables.split(","):
        with open(name) as f:
            for r in csv.DictReader(f):
                if r["spacing"]:
                    spacing.setdefault((r["recorder"], r["recording"], f"{float(r['times'].split()[0]):.3f}"), float(r["spacing"]))
    calls = collections.defaultdict(list)
    with open(rows) as f:
        for r in csv.DictReader(f):
            k = r["recorder"], r["recording"], r["first"]
            if not r["out"] and k in spacing:
                calls[k[:2]].append((float(r["first"]), float(r["bearing"]), float(r["height"]), spacing[k]))
    every = np.array([c[3] for v in calls.values() for c in v])
    apart = lambda a, b: abs((a[1] - b[1] + 180) % 360 - 180) < SIDE and abs(a[2] - b[2]) < UP
    pairs = np.array([(abs(b[0] - a[0]), abs(np.log(b[3] / a[3]))) for v in calls.values() for a, b in itertools.combinations(sorted(v), 2) if apart(a, b)])
    i, j = np.random.default_rng(0).integers(0, len(every), (2, 100000))
    say = lambda d: f"within 2% {100 * np.mean(d < 0.02):.0f}%, within 4% {100 * np.mean(d < 0.04):.0f}%"
    print(f"{len(every)} asked calls with a spacing, middle {np.median(every):.2f} ms")
    for lo, hi in ((0, 10), (10, 60), (60, 120), (120, 600)):
        d = pairs[(pairs[:, 0] >= lo) & (pairs[:, 0] < hi), 1]
        print(f"  two calls from one direction, {lo} to {hi} s apart: {len(d)} pairs, {say(d)}")
    print(f"  any two calls: {say(np.abs(np.log(every[i] / every[j])))}")
    print("Recordings with most calls: second, bearing/height, spacing in ms")
    for k, v in sorted(calls.items(), key=lambda kv: -len(kv[1]))[:12]:
        print(f"  {k[0]} {k[1]}: " + ", ".join(f"{c[0]:.0f} {c[1]:.0f}/{c[2]:.0f} {c[3]:.2f}" for c in sorted(v)))


if __name__ == "__main__":
    main(*sys.argv[1:]) if len(sys.argv) == 3 else sys.exit(__doc__)
