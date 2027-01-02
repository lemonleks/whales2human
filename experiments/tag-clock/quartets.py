"""Recheck the three fixed pairs and all energy quartets without identifying callers."""

from fractions import Fraction as Q
from itertools import combinations
from statistics import mean

import pulses

ROWS = {
    1378: ((48386, 103106, 155869, 206869), (51617, 104455, 158344, 212190)),
    1374: ((28128, 78893, 130444, 182192), (6198, 61970, 117315, 173649)),
    1380: ((137503, 192548, 246690, 300998), (117545, 171207, 224875, 277689)),
}


def ranges(points, times):
    windows = []
    for y in times:
        xs = [(y - a) / b for a, b in points]
        windows.append((min(xs), max(xs)))
    return windows


def center(points):
    return tuple(mean(axis) for axis in zip(*points))


def all_rows(active, prefix=()):
    if len(prefix) == 4:
        yield prefix
        return
    for p in active:
        if not prefix or 48000 <= p - prefix[-1] <= 60000:
            yield from all_rows(active, prefix + (p,))


def admissible(points, marks, row, r):
    # Intersect the convex calibration polygon with each gate in turn.
    # All cross-side chords suffice, including interior points on the cut.
    for y, x in zip(marks, row):
        for side in (-1, 1):

            def distance(p, side=side, x=x, y=y):
                a, b = p
                return b * r - side * (y - a - b * x)

            good = {p: distance(p) for p in points if distance(p) >= 0}
            bad = {p: distance(p) for p in points if distance(p) < 0}
            points = set(good)
            for p, d in good.items():
                if d == 0:
                    continue
                for q, e in bad.items():
                    points.add(tuple((d * v - e * u) / (d - e) for u, v in zip(p, q)))
            if not points:
                return set()
    return points


def reachable(p, windows, r):
    return [i for i, (l, h) in enumerate(windows) if l <= p + r and h >= p - r]


def catalogue(active, rows, times, points, windows, r=300):
    where = {p: set(reachable(p, windows, r)) for p in active}
    feasible = []
    for row in rows:
        for i in where[row[0]]:
            if all(i + j in where[p] for j, p in enumerate(row)):
                marks = times[i : i + 4]
                vertices = admissible(points, marks, row, r)
                if vertices:
                    feasible.append((row, marks, vertices))
    # A largest collection of simultaneous hits has a vertex at two
    # crossing boundaries (possibly supplied by different rows).
    probes = set(points)
    for row, marks, vertices in feasible:
        probes.update(vertices)
    for (row, marks, vertices), (other, ys, _) in combinations(feasible, 2):
        probes.update(admissible(vertices, ys, other, r))
    max_rows = 0
    pair = False
    for a, b in probes:
        full = {
            row
            for row, marks, _ in feasible
            if all(abs(y - a - b * p) <= b * r for y, p in zip(marks, row))
        }
        max_rows = max(max_rows, len(full))
        pair |= any(set(h).isdisjoint(l) for h, l in combinations(full, 2))
    hits = {row for row, _, _ in feasible}
    return hits, max_rows, pair


def shift_intervals(p, windows):
    for x, y in windows:
        for low, high in ((-12000, -1200), (1200, 12000)):
            lo = max(low, x - p - 300)
            hi = min(high, y - p + 300)
            if lo <= hi:
                yield lo, hi


def upper_shift(banks, windows):
    unique = {p for rows in banks for row in rows for p in row}
    choices = {p: list(shift_intervals(p, windows)) for p in unique}
    starts = {l for spans in choices.values() for l, h in spans}
    best = 0
    for t in starts:
        hit = {p for p, spans in choices.items() if any(l <= t <= h for l, h in spans)}
        best = max(
            best, sum(max(sum(p in hit for p in row) for row in rows) for rows in banks)
        )
    return best


def scores(rows, times, points, fixed, r):
    windows = ranges(points, times)
    a, b = center(points)
    result = []
    for row in rows:
        z = [reachable(p, windows, r) for p in row]
        assert all(len(entry) <= 1 for entry in z)
        ids = [i for entry in z for i in entry]
        assert ids == sorted(set(ids))
        sure = sum(
            p - r <= windows[i][0] and windows[i][1] <= p + r
            for p, entry in zip(row, z)
            for i in entry
        )
        mid = sum(
            abs(times[i] - a - b * p) <= b * r
            for p, entry in zip(row, z)
            for i in entry
        )
        result.append((sure, mid, len(ids)))
    print(
        fixed,
        "gate",
        r,
        "frames, guaranteed / center / possible by peak (H, L):",
        *result,
    )
    return result


def error_witness(outer, times, expanded):
    # Exhibiting a single map suffices. For each B pick choose a sign
    # that misses every mark. Archive times stay fixed.
    for a, b in expanded:
        if all(
            any(
                all(abs(y - a - b * (p + sign * 30)) > 300 * b for y in times)
                for sign in (-1, 1)
            )
            for row in outer
            for p in row
        ):
            return True
    return False


def variable_rate(h, times, anchors, width):
    """Lower feasible envelope through the same anchors, rate variable within 1%."""

    def value(p):
        return max(
            y - width + min(8250 * (p - x), Q(25250, 3) * (p - x)) for x, y in anchors
        )

    assert all(abs(value(x) - y) <= width for x, y in anchors)
    gates = [(value(p - 120), value(p + 120)) for p in h]
    assert not any(left <= y <= right for y in times for left, right in gates)
    print("1378 H at ±1 ms with variable rate: a zero-hit example.")


def test(blocks, times, points, expanded, anchors, width):
    banks = []
    nominated = []
    windows = ranges(points, times)
    expected = {
        1378: (320, 1, 1, False),
        1374: (51, 1, 1, False),
        1380: (7976, 9, 7, True),
    }
    for k, (h, l) in ROWS.items():
        offset, _, pcm = blocks[k]
        if k == 1380:
            assert len(pcm) == 416818 * 4
        stereo, active = pulses.maxima(pcm, 240)
        high, low = ([pulses.lag(stereo, p)[0] for p in row] for row in (h, l))
        assert all(u > v for u, v in zip(high, low))
        assert all((u < v) == (k == 1378) for u, v in zip(h, l))
        print(
            k,
            "H and L lag ranges (us):",
            *[f"{min(d):.2f} to {max(d):.2f}" for d in (high, low)],
        )
        active = [p + offset for p in active]
        rows = list(all_rows(active))
        pair = [tuple(p + offset for p in row) for row in (h, l)]
        H, L = pair
        assert H in rows and L in rows
        for r in (120, 300, 600):
            hstat, lstat = scores(pair, times, points, k, r)
            assert lstat == (0, 0, 0)
            if r == 300:
                assert hstat == (4 - (k == 1380), 4, 4)
            if r == 600 or k == 1378:
                assert hstat == (4, 4, 4)
        hits, n, pair_ok = catalogue(active, rows, times, points, windows)
        result = len(rows), len(hits), n, pair_ok
        print(k, "rows, feasible, simultaneous, two disjoint:", *result)
        assert result == expected[k] and H in hits and L not in hits
        if k == 1378:
            variable_rate(H, times, anchors, width)
        if k == 1380:
            _, short = pulses.maxima(pcm[: -50439 * 4], 240)
            short = [p + offset for p in short]
            old = list(all_rows(short))
            possible, nshort, disjoint = catalogue(short, old, times, points, windows)
            assert (len(old), len(possible), nshort, disjoint) == (7067, 6, 5, False)
            print(
                "1380 without final 50439 frames:",
                len(old),
                len(possible),
                nshort,
                disjoint,
            )
        if k != 1378:
            banks.append(rows)
            nominated.extend(pair)
    cap = upper_shift(banks, windows)
    assert cap == 3
    print("Outer pair of fragments, translated and reselected cap:", cap, "of 8")
    assert error_witness(nominated, times, expanded)
    print("Outer H and L can both score zero with ±30-frame errors throughout.")
