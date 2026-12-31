"""Recheck printed witnesses independently, then test smooth A-only paths."""

import csv
import hashlib
import math
import sys
from itertools import combinations
from pathlib import Path

from scipy.io import loadmat
from scipy.optimize import linprog

HERE = Path(__file__).resolve().parent
PINS = (HERE.parent / "inputs.sha256").read_text().splitlines()


def source(name, key):
    path = Path(sys.argv[1]) / name
    with path.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    if digest + "  " + key not in PINS:
        raise ValueError(name)
    return path


def clock(marks):
    """Residuals are v_i - c - d*t_i. Cross-check LP by pairwise elimination."""
    matrix, rhs = [], []
    for t, v in marks:
        for sign in (-1, 1):
            matrix.append([sign, sign * t, -1])
            rhs.append(sign * v)
    res = linprog(
        [0, 0, 1], matrix, rhs, bounds=[(None, None), (-0.075, 0.075), (0, None)]
    )
    assert res.success
    c, d, e = res.x
    assert abs(max(abs(v - c - d * t) for t, v in marks) - e) < 1e-7
    # For each trial error, every pair imposes a closed interval for d.
    left, right = 0.0, max(abs(v) for t, v in marks) + 1
    for _ in range(60):
        trial = (left + right) / 2
        a, b = -0.075, 0.075
        for (t, x), (s, y) in combinations(marks, 2):
            a = max(a, (y - x - 2 * trial) / (s - t))
            b = min(b, (y - x + 2 * trial) / (s - t))
        if a <= b:
            right = trial
        else:
            left = trial
    assert abs(e - right) < 1e-7
    print(
        f"{len(marks)} marks c={c:+.8f} d={d:+.9f} error={e:.6f} m ({e / 1.5:.6f} ms)"
    )


def verify(lines, t, z, y):
    # Reconstruct the two alternatives at all knots. Check every pair, not
    # just adjacent speeds. Printed horizontal positions have 12 decimals.
    n = len(y)
    for k, line in enumerate(lines):
        if not line.startswith("joint "):
            continue
        _, name, c, d, _, *values = line.split()
        speed = {"both": 1, "A": 0.5}[name]
        c, d = float(c[2:]), float(d[2:])
        assert abs(d) <= 0.075
        positions = []
        errors = []
        for r in range(2):
            h = list(map(float, lines[k + 1 + r].split()[1:]))
            assert h[0] == 10 and min(h) >= 0 and len(h) == len(t)
            assert all(
                abs(h[i] - h[j]) <= speed * abs(t[i] - t[j]) + 1e-10
                for i, j in combinations(range(len(h)), 2)
            )
            dist = list(map(math.hypot, h, z))
            err = max(
                abs(dist[i] - dist[0] - v - c - d * t[i]) for i, v in enumerate(y)
            )
            assert err <= 1.5
            errors.append(err)
            for j in range(2):
                start = n + 3 * j + 1
                change = dist[start + 1] - dist[start]
                assert abs(change - float(values[2 * r + j])) < 0.0000051
                assert (2 * r - 1) * change > 1e-6
            positions.append(h)
        assert all(
            abs(x - y) < 1e-10
            for i, (x, y) in enumerate(zip(*positions))
            if i not in (n + 2, n + 5)
        )
        print(f"  {name} verified two paths, max lag residual {max(errors):.6f} m")


def smooth(t, z, n):
    ends = [n + 2, n + 5]
    widths = [min(abs(t[j] - s) for i, s in enumerate(t) if i != j) for j in ends]
    assert sum(widths) < t[ends[1]] - t[ends[0]]
    for j, w in zip(ends, widths):
        start = math.hypot(10, z[j - 1])
        values = [math.hypot(10 + sign * w / math.pi, z[j]) - start for sign in (-1, 1)]
        print(
            f"  w={w:.4f} s acceleration={math.pi / (2 * w):.4f} m/s² changes {values[0]:+.5f} {values[1]:+.5f} m"
        )


def main():
    with source("codas.csv", "S19A/dswp-2014-2016-retagged-maor-2025.csv").open(
        encoding="utf-8-sig"
    ) as f:
        rows = list(csv.DictReader(f))
    p = []
    for tag in "ab":
        mat = f"sw15_091{tag}prh10.mat"
        p.append(
            loadmat(source(mat, "S06/" + mat), squeeze_me=True, variable_names=["p"])[
                "p"
            ]
        )
    reports = (HERE / "output.txt").read_text().split("block ")[1:]
    all_marks = []
    for report, ids, offset in zip(
        reports,
        [
            [2609, 2610, 2611, 2612, 2616, 2621],
            [2687, 2689, 2691, 2693, 2695, 2697, 2699],
        ],
        [91, 70],
        strict=True,
    ):
        print(ids[0], ids[-2])
        # Integer ten-thousandths on each instrument.
        marks = [
            tuple(round(10000 * float(rows[i + k - 2]["TsTo"])) for k in (0, offset))
            for i in ids
        ]
        knots = marks + [
            tuple(x + s * 10000 for x in mark)
            for mark in (marks[0], marks[-2])
            for s in [-5, 2, 7]
        ]
        t = [(a - marks[0][0]) / 10000 for a, b in knots]
        z = []
        for knot in knots:
            a, b = [
                math.fsum(tag[x // 1000 - u] for u in range(10)) / 10
                for x, tag in zip(knot, p)
            ]
            z.append(abs(a - b))
        y = [0.15 * ((b - a) - (marks[0][1] - marks[0][0])) for a, b in marks]
        lines = report.splitlines()
        assert sum(line.startswith("  joint ") for line in lines) == 2
        verify([line.strip() for line in lines], t, z, y)
        smooth(t, z, len(ids))
        all_marks.extend(
            (a, b, math.hypot(10, height)) for (a, b), height in zip(marks, z)
        )
    for group in (all_marks[:6], all_marks[6:], all_marks):
        a0, b0, r0 = group[0]
        clock(
            [
                ((a - a0) / 10000, r - r0 - 0.15 * ((b - a) - (b0 - a0)))
                for a, b, r in group
            ]
        )


if __name__ == "__main__":
    main()
