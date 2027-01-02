"""Check every pair and test support for both routes. Python standard library only.
Run python3 -IB check.py /data/1378.wav from this directory.
"""

import hashlib
import math
import struct
import sys
import wave
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path

F = (48386, 51617, 103106, 104455, 155869, 158344, 206869, 212190)
FS = 120000
C, V, W = 1400, 10, 15
B = Q(1, 20)
D = Q(1, 1000)
A = B / (C - W)
E = 483
SCALE = 10**6
MANIFEST = Path(__file__).with_name("inputs.sha256")
SHA = {
    name: digest
    for digest, name in (r.split() for r in MANIFEST.read_text().splitlines())
}


def verify(path, key):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != SHA[key]:
        raise ValueError(f"Input differs from manifest: {key}")


def pcm(file):
    verify(file, "1378.wav")
    with wave.open(str(file), "rb") as w:
        assert w.getparams()[:4] == (2, 2, FS, 216695)
        return tuple(zip(*struct.iter_unpack("<hh", w.readframes(w.getnframes()))))


def taps(a=4000, b=30000):
    return [
        (
            (math.sin(2 * math.pi * b * j / FS) - math.sin(2 * math.pi * a * j / FS))
            / (math.pi * j)
            if j
            else 2 * (b - a) / FS
        )
        * (0.5 + 0.5 * math.cos(j * math.pi / 120))
        for j in range(-120, 121)
    ]


def estimate(X, t, K=None, search=15, r=None):
    if r is None:
        r = 60 if K is None else 120

    def transform(A, i):
        if K is None:
            return A[i] - A[i - 1]
        return math.fsum(u * v for u, v in zip(K, A[i - 120 : i + 121]))

    x = [transform(X[0], j) for j in range(t - r, t + r + 1)]
    y = [transform(X[1], j) for j in range(t - r - search, t + r + search + 1)]

    def dot(a, b):
        return math.fsum(u * v for u, v in zip(a, b))

    def corr(j):
        z = y[j : j + len(x)]
        return dot(x, z) / math.sqrt(dot(x, x) * dot(z, z))

    scores = [corr(i) for i in range(2 * search + 1)]
    j = scores.index(max(scores))
    assert 0 < j < 2 * search and scores.count(scores[j]) == 1
    a, b, c = scores[j - 1 : j + 2]
    dx = (a - c) / (2 * (a + c - 2 * b))
    assert abs(dx) <= 0.5
    return (j - search + dx) * 1e6 / FS, scores[j]


def energies(x):
    prefix = [0, 0]
    for i in range(1, len(x[0])):
        prefix.append(prefix[-1] + sum((ch[i] - ch[i - 1]) ** 2 for ch in x))
    return (
        [0] * 31
        + [prefix[j + 31] - prefix[j - 30] for j in range(31, len(x[0]) - 30)]
        + [0] * 30
    )


def measured(x, energy):
    values = []
    print("frame power low_us high_us")
    for f in F:
        assert energy[f - 1] < energy[f] >= energy[f + 1]
        estimates = [estimate(x, f, K) for K in (taps(), None)]
        assert all(m > 0.8 for z, m in estimates)
        delays = [z for z, m in estimates]
        hull = (
            Q(math.floor(min(delays) * SCALE) - 1, SCALE),
            Q(math.ceil(max(delays) * SCALE) + 1, SCALE),
        )
        print(f, energy[f], *(f"{float(v):.6f}" for v in hull))
        values.append(hull)
    return values


def contrast(hulls, i, j):
    a, b = hulls[i]
    c, d = hulls[j]
    return max(a - d, c - b, 0)


def caps(frames, depth=240, pick=480):
    t = Q(frames + 2 * pick, FS)
    p = C * A
    image = Q(591, 1000) * ((C + V) * t + 2 * p)
    old = (D + B * ((image + V * t + p) / depth + Q(2 * W, C - W))) / C
    m = D + B * (image + V * t + D / 2) / depth
    if m / (C - W) >= A:
        # The two signed delays can have opposite signs and differ by > A.
        return old * SCALE, min(2 * A, m / (C - W)) * SCALE
    return old * SCALE, (m + 2 * W * A) * SCALE / (C + W)


def pair_test(frames, hulls, depth=(240, 275), pick=480, residual=2, mirrored=False):
    """Report each pair. Use exact inputs, frames for pick error and us for lag error."""
    assert C * A / (2 * (C - V)) < Q(3, FS)
    low, high = depth
    assert 0 < low <= high and len(frames) == len(hulls) and pick >= 0 and residual >= 0
    for i, j in combinations(range(len(frames)), 2):
        delta = frames[j] - frames[i]
        assert delta > 0
        delay = max(0, Q(delta - 2 * (pick + 3), FS))
        too_late = (
            delay**2 * (C * C - V * V) > (2 * high) ** 2
            if mirrored
            else delay * (C - V) > 2 * high
        )
        if too_late:
            yield i, j, "time", None
            continue
        _, bound = caps(delta, low, pick)
        margin = contrast(hulls, i, j) - 2 * residual - bound
        yield i, j, "lag" if margin > 0 else "unresolved", margin


def pairs(hulls):
    primary = list(pair_test(F, hulls))
    close = [(i, j) for i, j, kind, _ in primary if kind != "time"]
    assert close == [(0, 1), (2, 3), (4, 5), (6, 7)]
    print("frames contrast_us old_us refined_us margin_us residual_limit_us")
    for i, j in close:
        gap = contrast(hulls, i, j)
        old, bound = caps(F[j] - F[i])
        assert gap > old + 4 > bound + 4
        print(
            F[i],
            F[j],
            *(
                f"{float(v):.6f}"
                for v in (gap, old, bound, gap - bound - 4, (gap - bound) / 2)
            ),
        )
    for allowance, expected in [(2, 4), (Q(5, 2), 3)]:
        outcomes = [r[2] for r in pair_test(F, hulls, residual=allowance)]
        timing, lag = outcomes.count("time"), outcomes.count("lag")
        assert timing == 24 and lag == expected
        print(f"At {float(allowance)} us: {timing} by time and {lag} by lag")


def geometry(hulls, residual=2, e=E, report=False):
    # Equivalent lengths. The 26 mm covers any point on the chord.
    p = Q(26, 1000)
    assert C * A / 2 + Q(3 * V, FS) < p
    r = 10 * Q(141, 139)

    def terms(i, j, change):
        t = Q(F[j] - F[i] + 2 * e, FS)
        m = (r + V) * t + 2 * p
        z = (
            (contrast(hulls, i, j) - 2 * residual) * C / (SCALE * B)
            - Q(2 * W, C - W)
            - change / B
        )
        return m, z

    def limit(m, z):
        return p + m / z if z > 0 else math.inf

    limits = [limit(*terms(i, i + 1, D)) for i in range(0, 8, 2)]
    switches = [
        limit(*terms(i, j, Q(75, 10000)))
        for k in range(0, 6, 2)
        for i, j in [(k, k + 3), (k + 1, k + 2)]
    ]
    m, z = terms(0, 1, D)
    floor = (240 * z - 3 * m) / (C + V + 3 * r)
    valid = max(limits) < 6 and max(switches) < 240
    if report:
        assert valid and floor * FS >= 4500
        print("Common-route range caps (m)", *(f"{float(v):.6f}" for v in limits))
        print(
            "Six changes of surface label excluded. First-pair delay floor (ms)",
            f"{float(floor * 1000):.6f}",
        )
    return max(0, math.floor(floor * FS)), max(limits), valid


def merge(parts):
    out = []
    for x, y in sorted(parts):
        if x > y:
            continue
        if not out or x > out[-1][1]:
            out.append((x, y))
        else:
            out[-1] = (out[-1][0], max(out[-1][1], y))
    return out


def allowed(energy, f, direct, threshold, e):
    # Continuous offsets, not just integer arrival times. Each high
    # sample permits a closed interval. File margins always pass.
    n = len(energy)
    windows = [(-math.inf, 31 + e), (n - 32 - e, math.inf)]
    windows.extend((i - e, i + e) for i, v in enumerate(energy) if v >= threshold)
    for x, y in merge(windows):
        yield (x - f, y - f) if direct else (f - y, f - x)


def trace(energy, chain, floor, e, ratio, limit=None, verbose=False):
    assert Q(97, 100) < Q(139, 141) ** 2
    previous = None
    intervals = []
    for f, role in chain:
        direct = role == "D"
        u, v = (100, 97) if direct else (97, 100)
        if previous is None:
            assert f == 51617
            projection = [(floor - e, (limit or 47491) + e)]
        else:
            a, b, prev, prev_direct = previous
            assert f > prev + 2 * e
            if prev_direct and not direct:
                assert prev + max(y for x, y in intervals) < f - e
            offset = 3 * (f - prev)
            projection = merge(
                (
                    (a * x - (b + v) * e - offset) // u,
                    -(-(b * y + (a + u) * e + offset) // v),
                )
                for x, y in intervals
            )
        if limit is not None:
            projection = merge((max(-e, x), min(limit + e, y)) for x, y in projection)
        threshold = energy[f] * ratio.denominator // ratio.numerator + 1
        intervals = merge(
            (max(i, x), min(j, y))
            for i, j in allowed(energy, f, direct, threshold, e)
            for x, y in projection
        )
        previous = u, v, f, direct
        if not verbose:
            if not intervals:
                return []
            continue
        print(f, role, threshold, projection, intervals)
        if f == chain[-1][0]:
            assert not intervals
            for x, y in projection:
                l, h = (f + x - e, f + y + e) if direct else (f - y - e, f - x + e)
                assert 31 < l <= h < len(energy) - 32
                peak = max(energy[l : h + 1])
                assert peak < threshold
                print("terminal centers and maximum", l, h, peak)
        else:
            assert intervals
    return intervals


CHAINS = (
    [(51617, "S"), (155869, "D")],
    [(51617, "D"), (103106, "S"), (104455, "D"), (155869, "S"), (206869, "S")],
)


def check_energy(energy, hulls, residual=2, e=E, ratio=Q(3234, 31), mirrored=False):
    floor, cap, valid = geometry(hulls, residual, e)
    if not valid:
        return floor, cap, "inconclusive"
    limit = None
    if mirrored:
        limit = 47145
        assert limit**2 * (C * C - V * V) > (550 * FS) ** 2
    branches = [trace(energy, chain, floor, e, ratio, limit) for chain in CHAINS]
    return floor, cap, "empty" if branches == [[], []] else "inconclusive"


def sensitivity(x, energy, hulls):
    print(
        "Review checks: pick_ms residual_us time lag margin_us floor_frames cap_m energy"
    )
    for pick, residual in [(480, Q(n, 100)) for n in [200, 205, 220, 225, 250]] + [
        (600, Q(2))
    ]:
        mirrored = pick == 600
        rows = list(
            pair_test(F, hulls, pick=pick, residual=residual, mirrored=mirrored)
        )
        status = [r[2] for r in rows]
        margin = min(r[-1] for r in rows if r[-1] is not None)
        floor, cap, result = check_energy(
            energy, hulls, residual, pick + 3, mirrored=mirrored
        )
        print(
            pick // 120,
            f"{float(residual):.2f}",
            status.count("time"),
            status.count("lag"),
            f"{float(margin):.6f}",
            floor,
            f"{float(cap):.6f}",
            result,
        )
        assert result == ("empty" if residual <= Q(22, 10) else "inconclusive")
    # Change one sample in memory, far from the measurement windows.
    j = 142898
    assert x[0][j] == -2004 and min(abs(j - f) for f in F) > 255
    edited = energies((x[0][:j] + (-2005,) + x[0][j + 1 :], x[1]))
    assert (energy[j], edited[j]) == (124, 128)
    print("One-sample check: input energy_at_142898 exact_ratio round_20dB")
    for data, tag in [(energy, "original"), (edited, "modified")]:
        exact = check_energy(data, hulls)[-1]
        lower = check_energy(data, hulls, ratio=Q(100))[-1]
        print(tag, data[j], exact, lower)
        assert (
            exact == ("empty" if tag == "original" else "inconclusive")
            and lower == "empty"
        )


def main(file):
    x = pcm(file)
    energy = energies(x)
    assert len(energy) == 216695
    hulls = measured(x, energy)
    pairs(hulls)
    geometry(hulls, report=True)
    assert Q(550 * FS, C - V) < 47491
    print("frame route threshold projected retained")
    for chain in CHAINS:
        assert trace(energy, chain, 4500, E, Q(3234, 31), verbose=True) == []
    print(
        "Conditional lower bound on largest selected/partner energy ratio: 3234/31,",
        f"{10 * math.log10(3234 / 31):.6f} dB",
    )

    sensitivity(x, energy, hulls)


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
