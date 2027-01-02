"""Recheck two known within-day motifs, the 79-window fit and the 71-window bound.

python3 -IB check.py AUDIO_DIR s19a.csv clall.txt [s01.csv]
All statistics are aggregated. Never writes source data or individual clock matches.
"""

import csv
import struct
import sys
from array import array
from collections import defaultdict, deque
from fractions import Fraction as Q
from itertools import combinations, islice
from math import ceil, floor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pulses
import quartets

F = 120000
W = 500000  # allowable residual per calibration mark, ns
SHIFTS = [s * t * 120 for s in (-1, 1) for t in (25, 50, 100, 150, 200)]
DENSE = [s * t * 120 for s in (-1, 1) for t in range(20, 201)]
R = 600  # half-width of a 5 ms search, frames
GUARD = 210 * 120 + 180
SHA = {
    k: h
    for h, k in (v.split() for v in (HERE / "inputs.sha256").read_text().splitlines())
}


def inputs(directory, table):
    pulses.digest(table, SHA["s19a.csv"])
    with open(table, newline="", encoding="utf-8-sig") as f:
        rows = list(enumerate(islice(csv.DictReader(f), 218), 2))
    order = list(dict.fromkeys(r["REC"] for i, r in rows))
    rows.sort(key=lambda t: (order.index(t[1]["REC"]), int(t[1]["Whale"])))
    grouped = defaultdict(list)
    for k, (i, r) in zip((j for j in range(1204, 1423) if j != 1390), rows):
        assert r["Tag"] == "sw061b"
        rec = int(r["REC"].split("_")[-1])
        if rec not in (124, 7071):
            continue
        filename = str(k) + ".wav"
        pcm = pulses.audio(Path(directory) / filename, SHA[filename])
        duration = Q(r["Duration"])
        assert abs(len(pcm) // 4 - (duration + 1) * F) <= Q(201, 100)
        n = int(r["nClicks"])
        gaps = [Q(r["ICI" + str(z)] or 0) for z in range(1, 41)]
        valid = (
            2 <= n <= 41
            and min(gaps[: n - 1]) >= Q(1, 100)
            and abs(sum(gaps[: n - 1]) - duration) <= Q(1, 1000)
            and not any(gaps[n - 1 :])
            and i not in (52, 129, 156)
        )
        grouped[rec].append((round((Q(r["TsTo"]) - Q(1, 2)) * F), k, valid, pcm))
    assert [len(grouped[k]) for k in (124, 7071)] == [54, 32]
    return grouped


def components(rows):
    # Propose order from the table, accept only bit-exact overlaps.
    blocks = []
    for start, k, ok, raw in sorted(rows):
        if blocks:
            o, h, valid, sound = blocks[-1]
            j = sound.find(raw[:128])
            if j != -1:
                assert abs(start - o - j // 4) <= 3
                assert j % 4 == 0 and sound.find(raw[:128], j + 1) == -1
                length = min(len(raw), len(sound) - j)
                assert sound[j : j + length] == raw[:length]
                blocks[-1] = (o, h, valid and ok, sound + raw[length:])
                continue
            assert start - o > len(sound) // 4 - 2
        blocks.append((start, k, ok, raw))
    for (a, i, _, x), (b, j, _, y) in combinations(blocks, 2):
        assert y[:128] not in x and x[:128] not in y
    return {i: (o, v, r) for o, i, v, r in blocks}


def questions(raw):
    def audio(k):
        return next(v for block in raw.values() for o, j, ok, v in block if j == k)

    out = {}
    for i, j, z in ((1243, 1218, 1244), (1377, 1384, 1385)):
        samples, _, _ = pulses.stitch(audio(i), audio(j))
        out[i] = pulses.leaders(samples)
        out[z] = pulses.leaders(audio(z))
    assert [len(a) for a in out.values()] == [5, 5, 7, 5]
    return out


def starts(seq, x):
    n = len(x) - 1
    dx = x[n] - x[0]
    for i in range(len(seq) - n):
        if abs(3 * (seq[i + n] - seq[i]) - 25000 * dx) > 250 * dx + 6 * W:
            continue
        if pulses.feasible(seq[i : i + n + 1], x, W):
            yield i


def locate(path, qs):
    """Scan all consecutive windows of all 150 labels. No identity hint."""
    pulses.digest(path, SHA["clall.txt"])
    data = defaultdict(lambda: array("q"))
    with open(path, "rb") as f:
        assert next(f).split() == [b'"sss"', b'"tag"', b'"z"']
        for line in f:
            _, t, key, _ = line.split()
            data[key].append(round(float(t) * 10**9))
    assert len(data) == 150
    found = defaultdict(list)
    unanchored = [0, 0]
    for tag in data:
        seq = sorted(set(data[tag]))
        for z, row in enumerate(quartets.ROWS[1378]):
            unanchored[z] += sum(1 for _ in starts(seq, row))
        for k, x in qs.items():
            found[k].extend((tag, i) for i in starts(seq, x))
    print("Local options in 150 lists:", *(len(found[k]) for k in qs))
    assert all(len(found[i]) == 1 for i in (1243, 1377))
    tag = found[1243][0][0]
    assert found[1377][0][0] == tag
    print("Common list from separate first motifs:", tag.decode("ascii").strip('"'))
    print("1378 alone, free placements of H and L:", *unanchored)
    assert unanchored == [233, 1153]
    return sorted(set(data[tag])), found


def joint(qs, blocks, i, j, seq, found):
    p = qs[i]
    x = [z - p[0] for z in p] + [z - p[0] + blocks[j][0] - blocks[i][0] for z in qs[j]]
    ((tag, u),) = found[i]
    ys = []
    for other, v in found[j]:
        if other != tag or v < u + len(p):
            continue
        y = [z - seq[u] for z in seq[u : u + len(p)] + seq[v : v + len(qs[j])]]
        if pulses.feasible(y, x, W):
            ys.append(y)
    (y,) = ys
    order = [z - seq[u] for z in seq if abs(z - seq[u]) <= 45 * 10**9]
    rest = {
        k: (o - blocks[i][0] - p[0], valid, sound)
        for k, (o, valid, sound) in blocks.items()
        if k != i
    }
    return x, y, order, rest


def vertices(x, y, w, error=0):
    # Use A ns = a + b * B frames and intersect all closed strips.
    left, right = Q(8250), Q(25250, 3)
    lines = [
        (v + sign * w, -u + sign * error) for u, v in zip(x, y) for sign in (-1, 1)
    ]
    points = set()
    for c, m in lines:
        slopes = {left, right}
        slopes.update(Q(z - c, m - n) for z, n in lines if n != m)
        for b in slopes:
            if not left <= b <= right:
                continue
            a = c + m * b
            if all(abs(a + b * u - v) <= w + error * b for u, v in zip(x, y)):
                points.add((a, b))
    assert points
    return points


def ols(x, y):
    n = len(x)
    slope = Q(
        n * sum(u * v for u, v in zip(x, y)) - sum(x) * sum(y),
        n * sum(u * u for u in x) - sum(x) ** 2,
    )
    a = Q(sum(y) - slope * sum(x), n)
    assert Q(8250) <= slope <= Q(25250, 3) and all(
        abs(a + slope * u - v) <= W for u, v in zip(x, y)
    )
    return {(a, slope)}


def gates(mid, blocks, times, points, skip=None, uncertainty=0):
    # Extrema of a linear fractional function over the clock polygon
    # occur at vertices since the slope stays positive.
    result = []
    for t in times:
        lo = min((t - uncertainty - a) / b for a, b in points)
        hi = max((t + uncertainty - a) / b for a, b in points)
        if lo < mid - 30 * F or hi > mid + 30 * F:
            continue
        for k, (o, valid, sound) in blocks.items():
            if k != skip and lo - o >= GUARD and hi - o <= len(sound) // 4 - 1 - GUARD:
                result.append((k, lo - o, hi - o))
    return result


def energy(pcm):
    # At center i compare samples i−30…i+30 with the preceding ones.
    partial = array("q", [0])
    x0 = y0 = 0
    for x, y in struct.iter_unpack("<hh", pcm):
        partial.append(partial[-1] + (x - x0) ** 2 + (y - y0) ** 2)
        x0, y0 = x, y
    return array(
        "q",
        [0] * 30
        + [max(1, partial[j + 61] - partial[j]) for j in range(len(partial) - 61)]
        + [0] * 30,
    )


def median2(values):
    z = sorted(values)
    i = len(z) // 2
    return z[i - 1] + z[i]


def peak(e, a, b):
    # Max possible in [a−R,b+R]. Reversing a and b yields the max
    # in the common intersection when it is nonempty.
    v = e[ceil(a) - R : floor(b) + R + 1]
    return max(v) if v else 0


def sparse(test, E):
    wins = best = 0
    for k, a, b in test:
        e = E[k]
        v = peak(e, b, a)
        controls = [peak(e, a + dt, b + dt) for dt in SHIFTS]
        wins += 2 * v > median2(controls)
        best += v > max(controls)
    return wins, best


def sliding(e, width):
    """Streaming maximum of each width-long window, indexed by its start."""
    q = deque()
    for i, x in enumerate(e):
        while q and q[0][0] <= i - width:
            q.popleft()
        while q and q[-1][1] <= x:
            q.pop()
        q.append((i, x))
        if i >= width - 1:
            yield q[0][1]


def dense(e, a, b):
    # At a center equal to integer n include n−R. Inside the open
    # interval (n,n+1), the first allowed center is n−R+1.
    left = floor(a) - R - 24000
    right = floor(b) + R + 24000
    u = e[left : right + 1]
    high = list(sliding(u, 2 * R))
    first = 2 * floor(a) + int(a != floor(a))
    last = 2 * floor(b) + int(b != floor(b))
    smallest = None
    guaranteed = True
    for k in range(first, last + 1):
        p = k // 2 - R - left
        if k % 2:
            val = high[p + 1]
            ref = median2(high[p + 1 + d] for d in DENSE)
        else:
            val = max(u[p], high[p + 1])
            ref = median2(max(u[p + d], high[p + d + 1]) for d in DENSE)
        smallest = ref if smallest is None else min(smallest, ref)
        if 2 * val <= 4 * ref:
            guaranteed = False
    # Give the rival every common displacement d of magnitude
    # 20…200 ms. For d in [k,k+1] take the union of possible samples.
    # Also grant it the smallest reference over all allowed clocks.
    start = ceil(a) - R
    end = floor(b) + R + 1
    w = end - start + 1
    upper = bytearray()
    for lo, hi in ((-24000, -2400), (2400, 24000)):
        q = e[start + lo : end + hi]
        upper.extend(2 * x > 4 * smallest for x in sliding(q, w))
    assert len(upper) == 43200
    return guaranteed, upper


def marked(path, rec):
    if path is None:
        return []
    pulses.digest(path, SHA["s01.csv"])
    marks = []
    with open(path, newline="") as f:
        for v in csv.DictReader(f):
            if v["REC"] != "sw061b001_" + str(rec):
                continue
            u = Q(v["TsTo"]) * F
            marks.append(u)
            for i in range(1, int(v["nClicks"])):
                u += Q(v["ICI" + str(i)] or 0) * F
                marks.append(u)
    assert marks
    return marks


def compare(test, E, blocks, marks):
    score = [0, 0]
    n = [0, 0]
    counts = [defaultdict(lambda: bytearray(43200)) for _ in range(2)]
    flexible = [0, 0]
    for k, a, b in test:
        v, ctrl = dense(E[k], a, b)
        origin, valid, _ = blocks[k]
        clean = (
            valid
            and marks
            and all(t < origin + a - 3000 or t > origin + b + 3000 for t in marks)
        )
        for i in [0, 1] if clean else [0]:
            n[i] += 1
            score[i] += v
            acc = counts[i][k]
            flexible[i] += int(any(ctrl))
            for j, q in enumerate(ctrl):
                acc[j] += q
    return [
        (
            v,
            h,
            max(map(sum, zip(*ctrl.values()))),
            len(ctrl),
            sum(map(max, ctrl.values())),
            each,
        )
        for v, h, ctrl, each in zip(n, score, counts, flexible)
        if v
    ]


def main(directory, table, archive, s01=None):
    raw = inputs(directory, table)
    qs = questions(raw)
    seq, found = locate(archive, qs)
    for rec, i, j in [(124, 1243, 1244), (7071, 1377, 1385)]:
        blocks = components(raw[rec])
        assert len(blocks) == (36 if rec == 124 else 21)
        x, y, times, rest = joint(qs, blocks, i, j, seq, found)
        n = len(qs[i])
        mid = Q(x[n - 1], 2)
        nominal = gates(mid, rest, times, ols(x[:n], y[:n]))
        full = gates(mid, rest, times, vertices(x, y, W), j)
        precise = gates(mid, rest, times, vertices(x, y, 180000), j, 180000)
        assert [k for k, a, b in full] == [k for k, a, b in precise]
        need = {k for k, a, b in nominal + full}
        E = {k: energy(blocks[k][2]) for k in need}
        wins, best = sparse(nominal, E)
        small, _ = sparse(precise, E)
        print(
            "REC",
            rec,
            "| ordinary fit:",
            wins,
            "of",
            len(nominal),
            "above median,",
            best,
            "above all.",
        )
        print(
            "Two fragments, 180 us on calibration and validation:",
            small,
            "of",
            len(precise),
            "guaranteed.",
        )
        result = compare(full, E, blocks, marked(s01, rec))
        for mode, (total, lower, cap, nparts, partial, each) in zip(
            ("all", "clean"), result
        ):
            print(
                "500 us,",
                mode,
                ": ≥",
                lower,
                "of",
                total,
                "above fourfold, shift cap",
                cap,
                "or",
                partial,
                "with separate shifts in",
                nparts,
                "components, per event cap",
                each,
            )
        assert (wins, best, small) == ((47, 7, 42) if rec == 124 else (32, 13, 29))
        expected = (
            [(42, 32, 21, 13, 31, 42), (32, 24, 15, 11, 26, 32)]
            if rec == 124
            else [(29, 28, 16, 9, 27, 29), (19, 18, 12, 8, 18, 19)]
        )
        assert result == expected[: len(result)]
        if rec == 7071:
            quartets.test(
                rest,
                times,
                vertices(x, y, W),
                vertices(x, y, W, 30),
                list(zip(x, y)),
                W,
            )
    print(
        "All checks passed. One day only. No emitter, path or response labels inferred."
    )


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) not in (4, 5):
        raise SystemExit(__doc__)
    main(*sys.argv[1:])
