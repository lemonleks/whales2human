"""Independent grid and interval checks using the same T-749 pulse extractor."""

from itertools import product
from math import ceil
from pathlib import Path
from types import SimpleNamespace
import sys

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check as ch  # noqa: E402


def startup(y, end):
    amp = np.sqrt(
        np.correlate(np.pad(y[:end] ** 2, (11, 0)), np.ones(12) / 12, mode="valid")
    )
    t = []
    for start in range(60000, end - 24000, 60000):
        threshold = 8 * np.median(amp[start - 60000 : start])
        for k in (
            np.flatnonzero(amp[start : min(start + 60000, end - 24000)] >= threshold)
            + start
        ):
            if not t or k - t[-1] >= 15000:
                t.append(k)
    grid = np.array(
        [
            (m, s)
            for m, s in product(range(40, 241), range(-30, 31))
            if all(
                300 * 60000 <= m * 600000 + s * (i - 1380000) <= 2600 * 60000
                for i in (60000, end)
            )
        ]
    )
    m, s = grid.T
    total = np.zeros(len(m), int)
    for i in t:
        z = np.correlate(y[i : i + 17000] ** 2, np.ones(240), mode="valid")
        k = (
            np.rint((i * 10000 + 600000 * m + s * (i - 1380000)) / 10000).astype(int)
            - i
        )
        energy = z[k - 120]
        threshold = 4 * np.median(z[1080:16681:60])
        total += (energy > 0) & (energy >= threshold)
    best = min(zip(-total, abs(s), m, s, strict=True))
    count, _, centre, step = best
    return len(t), int(centre), int(step), int(-count)


def independent(folder):
    for key, (_, y, end) in zip(("A", "B"), ch.inputs(folder), strict=True):
        size, m, s, count = startup(y, end)
        coef = SimpleNamespace(intercept=m / 1000 - 23 * s / 10000, slope=s / 10000)
        events = list(ch.watcher(y, end, coef))
        line = [ch.hitmask(y, round(row[1]))[8] for row in events]
        hit = np.stack([ch.hitmask(y, row[2]) for row in events])
        print(
            key,
            "training size m slope hits",
            size,
            m,
            s / 10,
            count,
            "test length line corrected shift",
            len(line),
            sum(line),
            hit[:, 8].sum(),
            np.delete(hit.sum(0), 8).max(),
        )


def combinations(folder):
    x, y = [
        ch.source.detect(sf.read(folder / (name + ".flac"))[0], ch.RATE)
        for name in ["sw140a_Coda_15", "sw140b_Coda_19"]
    ]
    acc, raw = ch.source.match(x, y, 1.190)
    trs = ch.source.echo_screen(acc, raw, x, y)[0]

    def train(i):
        return np.array([(acc[k][2], acc[k][2] + acc[k][3]) for k in trs[i]])

    chosen, any_pair = [], []
    for i, j in [(0, 3), (13, 16)]:
        early, late = train(i), train(j)
        _, lag = ch.path(early, late)
        chosen.append(lag)
        any_pair.append(
            [
                (a[0], b[0], *(b - a))
                for a, b in product(early, late)
                if min(b - a) >= 0.0005 and max(b - a) <= 0.300
            ]
        )
    return chosen, any_pair


def exhaustive(pairs):
    # A collision-free set can keep at most one edge incident to a given mark.
    for side in (0, 1):
        seen = set()
        for xy in pairs:
            key = xy[side]
            if key in seen:
                rest = [p for p in pairs if p[side] != key]
                best = exhaustive(rest)
                for x, y in pairs:
                    if (x, y)[side] == key:
                        best = max(
                            best,
                            1
                            + exhaustive(
                                [(a, b) for a, b in rest if a != x and b != y]
                            ),
                        )
                return best
            seen.add(key)
    return len(pairs)


def bounds(chosen, edges, w, e, r, body):
    def constraint(a, b):
        if body:
            return max(0, min(a, b) - e - 2 * r / (1500 - w)), max(a, b) + e + r / (
                1500 - w
            )
        return max(0, min(a, b) - e - 2 * r / (1500 - w)), (e + min(a, b)) * (
            1500 + w
        ) / (1500 - w)

    pool = [(*constraint(a, b), x, y) for x, y, a, b in edges]
    # A unique assignment needs at least as many distinct marks on both sides.
    raw = limit = witness = 0
    for _, q, _, _ in pool:
        pairs = [(x, y) for lower, u, x, y in pool if lower <= q <= u]
        raw = max(raw, len(pairs))
        limit = max(limit, min(len({x for x, y in pairs}), len({y for x, y in pairs})))
        left, right = set(), set()
        for x, y in sorted(pairs):
            if x not in left and y not in right:
                left.add(x)
                right.add(y)
        witness = max(witness, len(left))
    if limit != witness:
        best = max(
            exhaustive([(x, y) for lower, u, x, y in pool if lower <= q <= u])
            for _, q, _, _ in pool
        )
        assert witness <= best <= limit
        print("greedy lower, distinct upper, exhaustive", witness, limit, best)
        witness = best
    point = [constraint(a, b) for a, b in chosen]
    width = []
    for fraction in [0.75, 0.90, 1.0]:
        goal = ceil(fraction * len(point))
        width.append(
            min(
                max(0, left - right)
                for left, _ in point
                for _, right in point
                if sum(a <= left and b >= right for a, b in point) >= goal
            )
        )
    print(
        "edges with repeats",
        raw,
        "distinct limit",
        limit,
        "unique witness",
        witness,
        "range ms",
        *(f"{1000 * z:.4f}" for z in width),
    )


def main(folder, body):
    if not body:
        independent(folder)
    chosen, edges = combinations(folder)
    for w, e, r in [(5, 0.002, 20), (15, 0.004, 20), (15, 0.004, 40)]:
        print("speed error radius", w, e, r)
        for group in [[0], [1], [0, 1]]:
            bounds(
                np.concatenate([chosen[i] for i in group]),
                [item for i in group for item in edges[i]],
                w,
                e,
                r,
                body,
            )


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2:] == ["--body"])
