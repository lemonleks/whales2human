"""Recount the selection and main comparisons on the full single recording."""

from collections import defaultdict
from pathlib import Path
import sys

import numpy as np
import soundfile
from scipy.signal import sosfiltfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from witness import FS, LENGTH, SOS, exclusion, normalize, read, verify

WINDOW = FS * 0.002
SHIFTS = FS * 0.025 * np.r_[0, -100:0, 1:101]


def get_marks(path):
    chunks = []
    with soundfile.SoundFile(path) as f:
        for i in range((LENGTH + 59) // 60):
            chunks.append(read(f, i)[0])
    marks = [np.concatenate(rows) for rows in zip(*chunks)]
    assert all(min(np.diff(data)) >= 196 for data in marks)
    print("O N P75 P100 retained", *map(len, marks))
    return marks


def locate(a, b, n):
    L = (b - a) * 1500 / FS
    q = (n - a) * 1500 / FS
    det = 25 * L - 550 * q
    r = (275 * (2 * 275 * 25 - 625 + q * q) - 25 * L * L / 2) / np.where(
        det > 0, det, 1
    )
    z = L * (2 * r + L) / 1100
    rho = np.sqrt(np.maximum(0, r * r - (275 - z) ** 2))
    ok = (det > 0) & (r > 0) & (r + q > 0) & (z > 0) & (z <= 275) & (rho > 0)
    return ok, r, z, rho, L


def forecast(a, b, n, p):
    ok, r, z, rho, L = locate(a, b, n)
    first = (np.hypot(rho, 275 - z - p) - r) * FS / 1500
    image = (np.hypot(rho, 275 + z - p) - r - L) * FS / 1500
    delay = (np.hypot(rho, 275 + z - 3 * p) - r - L) * FS / 4500
    return np.array([a + first, b + image, b + delay, b + first])


def eligible(table):
    t, m, v, s = table
    return (
        (m > t + 2 * WINDOW)
        & (v > m + 2 * WINDOW)
        & (s > m + 2 * WINDOW)
        & (t >= FS + WINDOW)
        & (np.maximum(v, s) < (LENGTH - 1) * FS - WINDOW)
    )


def select(corner, N):
    pairs = []
    for j, t in enumerate(corner):
        for u in corner[j + 1 : j + 20]:
            if (u - t) * 1000 > 350 * FS:
                break
            if (u - t) * 1000 >= 40 * FS:
                pairs.append((t, u))
    starts, ends = np.array(pairs).T
    gap = ends - starts
    lo, hi = np.searchsorted(N, [starts - 162, starts + 163])
    select = hi == lo + 1
    i = np.flatnonzero(select)
    a, b, near = starts[i], ends[i], N[lo[i]]
    possible = locate(a, b, near)[0]
    ready = possible & eligible(forecast(a, b, near, 100))
    print(
        "O pairs, unique N, feasible geometry, distinct forecasts",
        len(pairs),
        len(a),
        sum(possible),
        sum(ready),
    )
    proposals = []
    for j in np.flatnonzero(ready):
        x, y = a[j], b[j]
        left, right = np.searchsorted(starts, [x - 5 * FS, x + 5 * FS + 1])
        t, u = starts[left:right], ends[left:right]
        apart = (t != x) & (u != x) & (t != y) & (u != y)
        close = 1000 * abs(gap[left:right] - (y - x)) <= FS + 4 * abs(t - x)
        proposals.append((-len(np.unique(t[apart & close])), x, y, near[j]))
    free = set(corner)
    other = set(N)
    keep = []
    for strength, t, u, n in sorted(proposals):
        if t in free and u in free and n in other:
            free.difference_update((t, u))
            other.remove(n)
            keep.append((t, u, n, -strength))
    first, second, n, support = np.array(sorted(keep)).T
    good = support >= 4
    print("Greedy total, support at least four", len(keep), sum(good))
    return first[good], second[good], n[good], np.flatnonzero(good), np.setdiff1d(N, n)


def claim(predictions, stream):
    lo, hi = np.searchsorted(
        stream, [predictions - WINDOW, np.nextafter(predictions + WINDOW, np.inf)]
    )
    candidates = hi == lo + 1
    # Mark spacing exceeds the 4 ms window, so counting candidate uses enforces uniqueness.
    multiplicity = np.bincount(lo[candidates], minlength=len(stream) + 1)
    valid = (
        candidates
        & (multiplicity[lo] == 1)
        & (predictions - WINDOW >= FS)
        & (predictions + WINDOW < (LENGTH - 1) * FS)
    )
    found = np.full(len(lo), -1)
    found[valid] = stream[lo[valid]]
    return found, np.unique(stream[lo[candidates]])


def ranks(predictions, stream):
    counts = [sum(claim(predictions + dt, stream)[0] >= 0) for dt in SHIFTS]
    return [
        int(counts[0]),
        float(np.median(counts[1:])),
        int(max(counts[1:])),
        int(sum(v >= counts[0] for v in counts)),
    ]


def test(table, stream):
    front, used = claim(table[0], stream)
    allowed = front >= 0
    rest = np.setdiff1d(stream, used)
    output = [front]
    numbers = [ranks(table[0], stream)]
    for target in table[1:]:
        late = np.full(len(front), -1)
        late[allowed] = claim(target[allowed], rest)[0]
        numbers.append(ranks(target[allowed], rest))
        output.append(late)
    print("hits/shift median/max/rank", *numbers)
    return np.array(output)


def samples(path, stamps):
    bysecond = defaultdict(list)
    clips = np.empty((*stamps.shape, 89))
    for event, ch, mark in np.ndindex(stamps.shape):
        t = stamps[event, ch, mark]
        bysecond[t // FS].append((event, ch, mark, t))
    with soundfile.SoundFile(path) as f:
        for second, items in sorted(bysecond.items()):
            start = (second - 1) * FS
            f.seek(start)
            block = sosfiltfilt(SOS, f.read(3 * FS).T[::-1], axis=1)
            for event, ch, mark, t in items:
                i = t - start
                clips[event, ch, mark] = block[ch, i - 44 : i + 45]
    corner = normalize(clips[:, 0, :, 4:-4])
    candidates = normalize(
        np.lib.stride_tricks.sliding_window_view(clips[:, 1:], 81, axis=-1)
    )

    def quality(offset):
        score = np.einsum(
            "ecmni,emi->ecmn", candidates, np.roll(corner, offset, axis=0)
        )
        return abs(score).max(-1).min((1, 2))

    observed = quality(0)
    rotated = [sum(quality(offset) >= 0.60) for offset in np.r_[-100:0, 1:101]]
    print(
        "Minimum of six correlations >=0.60, rotations median and maximum",
        sum(observed >= 0.6),
        np.median(rotated),
        max(rotated),
    )
    return observed >= 0.60


def body(first, second, near, index, available, p75, p100, path):
    outcomes = []
    matched = []
    for p, data in ((75, p75), (100, p100)):
        print("Separation", p)
        geometry = forecast(first, second, near, p)
        valid = eligible(geometry)
        print("Initial qualifying", sum(valid))
        trial = test(geometry[:, valid], data)
        outcomes.append(set(index[valid][trial[1] >= 0]))
        if p == 100:
            print("Opposite receiver direction")
            test(forecast(first, second, near, -p)[:, valid], data)
        print("Linear extrapolation, no new selection")
        times = np.stack([first, second]) + (p // 25) * (near - first)
        matched.append(test(times, data).T)
    print("Image hits shared by both sensors", len(outcomes[0] & outcomes[1]))
    late_N = claim(near + second - first, available)[0]
    raw = np.stack(
        [np.stack([first, second], 1), np.stack([near, late_N], 1), *matched], axis=1
    )
    joint = (raw[:, 2:, 1] >= 0).all(1)
    full = joint & (late_N >= 0)
    print(
        "Two extrapolated arrivals at both far receivers, also at N",
        sum(joint),
        sum(full),
    )
    stamps = raw[full]
    good = samples(path, stamps)
    far = abs(stamps[:, 2:] - stamps[:, 0:1]).min((1, 2)) * 1000 > 4 * FS
    ids = index[full]
    minute = stamps[:, 0, 0] // (60 * FS)
    for e in (0, 2000, 5000, 10000, 20000):
        result = []
        for j in (1, 3):
            result.append(
                np.array(
                    [
                        all(
                            exclusion(p, (*t[0], *t[ch]), e, j)
                            for ch, p in ((2, 75), (3, 100))
                        )
                        for t in stamps
                    ]
                )
            )
        mirror, other = result
        for label, sel in (
            ("all", np.ones(len(good), dtype=bool)),
            ("far", far),
            ("shape", good),
            ("both", good & far),
        ):
            passed = sel & mirror & other
            cells = np.unique(minute[passed], return_counts=True)[1]
            print(
                "us/group/n/not M/neither/minutes/min left",
                e,
                label,
                sum(sel),
                sum(sel & mirror),
                sum(passed),
                len(cells),
                sum(passed) - max(cells, default=0),
            )
            if label == "both" and e == 5000:
                i = np.flatnonzero(passed)[0]
                print("Earliest selected example index/sample", ids[i], stamps[i, 0, 0])


def run(path):
    verify(path)
    corner, N, p75, p100 = get_marks(path)
    body(*select(corner, N), p75, p100, path)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
