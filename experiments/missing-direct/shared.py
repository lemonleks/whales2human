"""A four-inequality exclusion plus explicit counterexamples on the same WAV."""

import sys
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from screen import merge
from verify import measure, rows

A = Q(1450 - 6, 1450 + 6)
B = 1 / A
LATE = (3, 6, 9, 11, 12, 13)
RATIO = 10000


def earlier(power, mark, m):
    energy, first, last = power
    left = mark["frame"] - 54000 - m
    right = mark["frame"] - 1200 + m
    pad = 60 + m
    return merge(
        (max(left, j - pad), min(right, j + pad))
        for j in range(left - pad, right + pad + 1)
        if not first <= j <= last or RATIO * energy[j] >= mark["energy"]
    )


def exclude_two(power, marks, m):
    """Smaller margins have subsets of these domains."""
    y = {i: earlier(power, marks[i], m) for i in (*LATE, 2)}
    assert y[2] == []  # forces a direct event in the negative-lag group
    t = {i: marks[i]["frame"] for i in LATE}

    def pairs(i, j):
        dt = t[j] - t[i]
        assert dt > 2 * m
        return [
            (x, z)
            for x in y[i]
            for z in y[j]
            if z[1] - x[0] >= A * A * (dt - 2 * m)
            and z[0] - x[1] <= B * B * (dt + 2 * m)
        ]

    # With just two return paths, 3, 9 and 11 must share the path opposite 6.
    assert not pairs(3, 6) and not pairs(6, 9) and not pairs(6, 11)
    [(y3, y11)] = pairs(3, 11)
    for j in (12, 13):
        assert all(x != y3 for x, _ in pairs(3, j))
    # Now 12 and 13 are on the same path as 6.
    [(y6, y12)] = pairs(6, 12)
    # e12-e11, e6-e12, e3-e6, e11-e3 telescope to zero.
    args = (y12[1] - y11[0], t[6] - t[12] + 2 * m, y3[1] - y6[0], t[11] - t[3] + 2 * m)
    total = sum(max(A * d, B * d) for d in args)
    assert total < 0
    print(m, "frames. Arguments", args, "sum of upper bounds", total, float(total))


def witness(power, marks, m, branches):
    energy, first, last = power
    data = [r for r in rows("clocks.tsv") if int(r["slack"]) == m]
    assert [int(r["id"]) for r in data] == list(LATE)
    assert len({r["branch"] for r in data}) == branches
    times = []
    for row in data:
        i, j = int(row["id"]), int(row["centre"])
        t, y, e = map(Q, (row["later"], row["earlier"], row["emission"]))
        assert e <= y and 1200 <= t - y <= 54000
        assert abs(t - marks[i]["frame"]) <= m and abs(y - j) <= 60 + m
        assert first <= j <= last and energy[j] * RATIO >= marks[i]["energy"]
        times.append((e, y, t, row["branch"]))
    for (e1, y1, t1, g1), (e2, y2, t2, g2) in combinations(sorted(times), 2):
        lo, hi = A * (e2 - e1), B * (e2 - e1)
        assert lo <= y2 - y1 <= hi
        if g1 == g2:
            assert lo <= t2 - t1 <= hi
    print(m, "frames.", branches, "delayed paths pass the scalar checks")


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit("Use python3 -IB shared.py PATH_TO_1387.wav")
    _, power, detected = measure(Path(sys.argv[1]))
    marks = dict(enumerate(detected, 1))
    for m in (0, 11):
        exclude_two(power, marks, m)
    witness(power, marks, 0, 3)
    witness(power, marks, 12, 2)
