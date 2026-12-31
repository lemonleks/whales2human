"""Independent scalar walk from T-362's hit locators and count-based rematch."""

import csv
import hashlib
import sys
from fractions import Fraction
from pathlib import Path
from statistics import median

from scipy.io import loadmat


def read(root):
    calls = root / "S01/sperm-whale-dialogues.csv"
    track = root / "S06/sw15_061bprh10.mat"
    for path, digest in [
        (calls, "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"),
        (track, "3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861"),
    ]:
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(path.name)
    ends = []
    with calls.open() as f:
        for row in csv.DictReader(f):
            if row["REC"].startswith("sw061b"):
                end = Fraction(row["TsTo"]) + sum(
                    Fraction(row[f"ICI{k}"]) for k in range(1, int(row["nClicks"])))
                ends.append((end, row["Whale"] == "1"))
    p = loadmat(track)["p"].flatten().tolist()
    return ends, lambda k: median(p[k - 4:k + 1])


def walk(depth, t):
    i = 10 * t
    z = depth(i)
    crossing = next(j for j in range(i + 1, i + 601) if depth(j) <= z - 10)
    path = []
    for j in range(crossing, 267380):
        value = depth(j)
        if value <= 10:
            break
        path.append(value)
    else:
        raise ValueError("No shallow exit")
    first = next((crossing + n for n, x in enumerate(path) if x >= z), None)
    print(t, crossing / 10, j / 10, first / 10 if first else "-", round(max(path) - z, 2))
    return j, first is not None, max(path) >= z + 10


def main(root):
    ends, depth = read(root)
    locators = [s + offset for s in (15760, 15930, 17780) for offset in (0, 10, 20, 30)]
    print("issue cross shallow return-before-shallow maximum excess depth (m)")
    results = [walk(depth, t) for t in locators]
    assert len({top for top, _, _ in results}) == 2
    assert [r for _, r, _ in results] == [True] * 4 + [False] * 8
    assert not any(extra for _, _, extra in results)

    # Rebuild level histories from grid samples, then repeatedly remove the
    # shortest eligible edge. Use raw changes instead of velocities.
    rows = {}
    for t in range(40, 26740, 10):
        i = t * 10
        z = depth(i)
        if z < 50 or not -3 <= (long := z - depth(i - 300)) <= 9:
            continue
        past = [(t - end, own) for end, own in ends if t - 120 < end <= t]
        if past:
            rows[t] = (z, z - depth(i - 100), long, any(o and a < 30 for a, o in past),
                       sum(a < 30 and not o for a, o in past),
                       sum(30 <= a < 60 and not o for a, o in past))
    assert len(rows) == 40
    total = recent = lag = n = 0
    while rows:
        possible = []
        for t, x in rows.items():
            for u, y in rows.items():
                if 60 <= u - t <= 300 and x[3] == y[3]:
                    dz, short, long = [abs(x[k] - y[k]) for k in range(3)]
                    if dz <= 30 and short <= 3 and long <= 9:
                        possible.append((30 * dz + 300 * short + 100 * long + 3 * (u - t), t, u))
        if not possible:
            break
        _, a, b = min(possible)
        x, y = rows.pop(a), rows.pop(b)
        total += 1
        if (a in locators) == (b in locators):
            continue
        if b in locators:
            x, y = y, x
        recent += (x[4] > y[4]) + .5 * (x[4] == y[4])
        lag += (x[5] > y[5]) + .5 * (x[5] == y[5])
        n += 1
        print(a, b, "hit vs miss", x[4:], y[4:])
    print(total, n, recent, n / 2, lag)
    assert (total, n, recent, lag) == (16, 4, 1.5, 0)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
