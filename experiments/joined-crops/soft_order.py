"""Post hoc check of the eight soft winning channels. No audio is saved."""
from bisect import bisect_left, bisect_right
from collections import Counter
from pathlib import Path
import random
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from recover import PRIMARY, TICKS, data, detect, make, template

POOL = [(478, 2), (479, 2), (480, 2), (485, 2), (494, 2), (513, 2), (515, 2), (518, 1)]
FLOOR = {2163: 14, 2451: 14, 2166: 14, 2453: 13}
RATES = [0, -4000, 4000, -1000, 1000, -2000, 2000, -3000, 3000]
DEN = 10**6*TICKS


def masks(n, hz, peaks, width):
    """Bits for integer frames and the open interval following each frame."""
    assert hz*width % 1000 == 0
    radius = hz*width//1000
    grid = np.zeros((2, n+1), dtype=np.uint8)
    for x in peaks:
        # Equality on the right occurs only at an integer frame.
        grid[0, max(0, x-radius):x+radius+1] = 1
        grid[1, max(0, x-radius):x+radius] = 1
    bits = [int.from_bytes(np.packbits(z, bitorder="little").tobytes(), "little") for z in grid]
    return n, hz, bits


def starts(trace, t, anchor, need, ppm):
    """One bit per admissible integer start. Allow zero, one or two misses."""
    n, hz, bits = trace
    factor = (10**6+ppm)*hz
    span = (t[-1]*factor+DEN-1)//DEN
    if span > n:
        return 0

    def covers(i):
        pos, rem = divmod(t[i]*factor, DEN)
        return bits[int(rem != 0)] >> pos

    misses = len(t)-need
    assert 0 <= misses <= 2
    zero = one = two = covers(anchor) & ((1 << (n-span+1))-1)
    for i in range(len(t)):
        if i == anchor:
            continue
        ok = covers(i)
        if misses == 2:
            two = (two & ok) | one
        if misses >= 1:
            one = (one & ok) | zero
        zero &= ok
        if not (zero, one, two)[misses]:
            return 0
    return (zero, one, two)[misses]


def solutions(trace, peaks, t, row):
    """Verify assignments from original frame numbers at ±2 ms."""
    n, hz, _ = trace
    scaled = [p*DEN for p in peaks]
    radius = hz*DEN//500
    result = Counter()
    for ppm in RATES:
        valid = starts(trace, t, PRIMARY[row], FLOOR[row], ppm)
        offsets = [v*(10**6+ppm)*hz for v in t]
        while valid:
            bit = valid & -valid
            valid -= bit
            start = (bit.bit_length()-1)*DEN
            assert 0 <= start and start+offsets[-1] <= n*DEN
            hit = {}
            for j, dt in enumerate(offsets):
                x = start+dt
                lo = bisect_left(scaled, x-radius)
                hi = bisect_right(scaled, x+radius)
                assert hi-lo <= 1
                if hi > lo:
                    hit[j] = peaks[lo]
            assert PRIMARY[row] in hit and len(hit) >= FLOOR[row]
            assert sorted(set(hit.values())) == list(hit.values())
            result[tuple(hit.items())] += 1
    return result


def orders(t, draws):
    gaps = [y-x for x, y in zip(t, t[1:])]
    rng = random.Random(5317)
    for j in range(1, len(gaps)+draws):
        rotate = j < len(gaps)
        values = gaps[j:]+gaps[:j] if rotate else rng.sample(gaps, len(gaps))
        times = [0]
        for v in values:
            times.append(times[-1]+v)
        yield "rotate" if rotate else "shuffle", times


def coverage(z):
    a = 0.002*z.hz
    return sum(min(z.frames, p+a)-max(0, p-a) for p in z.peaks)/z.frames


def inspect(rows, traces):
    soft = {(z.component, z.channel): z for z in traces[True]}
    core = {(z.component, z.channel): list(map(int, z.peaks)) for z in traces[False]}
    peaks = {k: list(map(int, soft[k].peaks)) for k in POOL}
    all_cover = [coverage(z) for z in soft.values()]
    print("Channels, median soft coverage", len(all_cover), f"{np.median(all_cover):.6f}")
    print("Group channel coverage rank primary count median primary gap ms")
    for k in POOL:
        z = soft[k]
        assert z.hz == 48000 and set(core[k]) <= set(peaks[k])
        c = coverage(z)
        print(*k, f"{c:.6f}", 1+sum(v > c for v in all_cover), len(core[k]),
              f"{1000*np.median(np.diff(core[k]))/z.hz:.4f}")
    t = {i: template(rows[i]) for i in PRIMARY}
    assert min(y-x for seq in t.values() for x, y in zip(seq, seq[1:]))*249 > TICKS
    print("Width ms, row, target groups, rotations reaching floor, shuffles reaching floor")
    for width, draws in [(2, 999), (1, 199)]:
        bank = {k: masks(soft[k].frames, soft[k].hz, peaks[k], width) for k in POOL}
        for i in PRIMARY:
            def reaches(k, seq):
                return any(starts(bank[k], seq, PRIMARY[i], FLOOR[i], r) for r in RATES)
            target = [k for k in POOL if reaches(k, t[i])]
            wins = Counter(kind for kind, seq in orders(t[i], draws)
                           if any(reaches(k, seq) for k in POOL))
            print(width, i, [k[0] for k in target], wins["rotate"], "/", len(t[i])-2,
                  wins["shuffle"], "/", draws)
            if width == 2:
                for k in target:
                    placements = solutions(bank[k], peaks[k], t[i], i)
                    base = core[k]
                    counts = [sum(p in base for _, p in match) for match in placements]
                    anchors = sum(dict(match)[PRIMARY[i]] in base for match in placements)
                    print("  group, starts/rates, assignments, primary min/max, primary anchors",
                          k[0], sum(placements.values()), len(placements), min(counts), max(counts), anchors)
                    if len(t[i]) == 14:
                        for match in placements:
                            nearest = [min(range(len(base)), key=lambda j: abs(base[j]-p))
                                       for _, p in match]
                            assert [y-x for x, y in zip(nearest, nearest[1:])] == [4]+[2]*11+[3]
                        print("  all nearest primary steps 4, eleven 2s, 3")
        if width == 2:
            paired(t, bank[518, 1], peaks[518, 1])


def paired(t, trace, peaks):
    print("518 channel 1, late rows reach both floors, also share first peak and >=12 assignments")
    counts = Counter()
    # Both generators start at the same seed, preserving the pairs of gaps.
    a = [("target", t[2166]), *orders(t[2166], 999)]
    b = [("target", t[2453]), *orders(t[2453], 999)]
    for (kind, x), (other, y) in zip(a, b, strict=True):
        assert kind == other
        u = solutions(trace, peaks, x, 2166)
        v = solutions(trace, peaks, y, 2453) if u else []
        counts[kind, "total"] += 1
        if u and v:
            counts[kind, "both"] += 1
            if any(c[0] == d[0] and len(set(c) & set(d)) >= 12 for c in u for d in v):
                counts[kind, "shared"] += 1
    for kind in ("target", "rotate", "shuffle"):
        print(kind, counts[kind, "total"], counts[kind, "both"], counts[kind, "shared"])


def tests():
    rng = random.Random(14)
    for _ in range(60):
        n = rng.randint(40, 105)
        hz = 1000
        p = sorted({rng.randrange(n)//5*5 for _ in range(12)})
        t = [0, 110030, 225000, 351020]
        mark, w, ppm = rng.randrange(4), rng.randint(1, 2), rng.choice(RATES)
        for k in (2, 3, 4):
            actual = starts(masks(n, hz, p, w), t, mark, k, ppm)
            expected = 0
            for j in range(n+1):
                times = [j*DEN+y*(10**6+ppm)*hz for y in t]
                if times[-1] > n*DEN:
                    break
                hits = [any(abs(u-v*DEN) <= w*DEN for v in p) for u in times]
                if hits[mark] and sum(hits) >= k:
                    expected |= 1 << j
            assert actual == expected
    print("Synthetic checks passed")


def run(table, repairs, *directories):
    rows, _ = data(table, repairs)
    _, _, _, joined = make(directories)
    inspect(rows, detect(joined, True))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Leave assertions enabled")
    tests()
    if len(sys.argv) > 1:
        run(*map(Path, sys.argv[1:]))
