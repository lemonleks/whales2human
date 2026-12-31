"""Independent S07 assembly and exact lower-boundary search for T-5317."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction as F
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
import csv
import io
import sys
import wave

import numpy as np

ORDERED = "69315b65931c9075e6c6fc0040f745825bfaf19fcbe0377202300ec74f7571ea"
S19 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
REPAIR = "cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494"
U = 10**7
FIRST = F(249, 250)
LAST = F(251, 250)
TEMPLATES = ((2163, 12), (2166, 0), (2451, 12), (2453, 0))


def read(path, pin):
    assert sha256(path.read_bytes()).hexdigest() == pin
    with path.open(encoding="utf-8-sig", newline="") as f:
        return dict(enumerate(csv.DictReader(f), start=2))


def times(row):
    # Tenth-microsecond rounding after accumulation, with even ties.
    gaps = [Decimal(row["ICI" + str(i)]) for i in range(1, int(row["nClicks"]))]
    assert all(g.is_finite() and g > 0 for g in gaps)
    t = [round(x * U) for x in accumulate(gaps, initial=Decimal(0))]
    assert all((b - a) * 249 > 250 * 40000 for a, b in zip(t, t[1:]))
    return t


def collect(folders):
    files = {}
    for root in folders:
        for p in root.glob("*.wav"):
            if not p.stem.isdecimal() or str(int(p.stem)) != p.stem:
                continue
            key = int(p.stem)
            if 1 <= key <= 1501:
                if key in files:
                    assert files[key].read_bytes() == p.read_bytes(), key
                files[key] = p
    if sorted(files) != list(range(1, 1502)):
        raise ValueError(f"{len(files)} files, expected all 1501")
    total = sha256()
    formats = defaultdict(dict)
    for i, path in sorted(files.items()):
        raw = path.read_bytes()
        total.update(sha256(raw).digest())
        with wave.open(io.BytesIO(raw)) as w:
            f, ch = w.getframerate(), w.getnchannels()
            assert w.getsampwidth() == 2 and w.getcomptype() == "NONE"
            pcm = w.readframes(w.getnframes())
            assert len(pcm) == w.getnframes() * 2 * ch and f % 20 == 0
        formats[f, ch][i] = pcm
    if total.hexdigest() != ORDERED:
        raise ValueError("Different S07 release or order")
    return formats


def contacts(pcm, fs, ch):
    """Exact alignments by looking up an interior word on a regular grid."""
    width = ch * 2
    shortest = fs // 20
    step, word = shortest // 2, 24
    assert step - 1 + word <= shortest
    grid = defaultdict(list)
    for i, v in pcm.items():
        for k in range(0, len(v) // width - shortest + step, step):
            grid[v[k * width:(k + word) * width]].append((i, k))
    matches = {}
    for j, buf in pcm.items():
        if len(buf) < shortest * width:
            continue
        # Many stereo crops start with identical padding. A candidate
        # must include at least the prefix up to the 16th distinct
        # first-channel value. Find that length just once per crop.
        head = np.frombuffer(buf, dtype="<i2")[::ch]
        seen = set()
        for length, v in enumerate(head, start=1):
            seen.add(int(v))
            if len(seen) == 16:
                break
        else:
            continue
        limit = max(length, shortest) * width
        # Exactly one of these offsets reaches the first grid point
        # at or after the beginning of a valid overlap.
        for h in range(step):
            for i, k in grid.get(buf[h * width:(h + word) * width], ()):
                if i == j or h > k or (h == k and i > j):
                    continue
                offset = (k - h) * width
                span = min(len(pcm[i]) - offset, len(buf))
                if span < limit:
                    continue
                src = memoryview(pcm[i])
                if not buf.startswith(src[offset:offset + span]):
                    continue
                edge = (min(i, j), max(i, j))
                shift = (1 if i < j else -1) * (k - h)
                if edge in matches and matches[edge] != shift:
                    raise ValueError("Multiple translations for the same pair")
                matches[edge] = shift
    return matches


def components(pcm, links, ch):
    graph = defaultdict(list)
    for (i, j), shift in links.items():
        graph[i].append((j, shift))
        graph[j].append((i, -shift))
    used = set()
    for leader in sorted(pcm):
        if leader in used:
            continue
        stack = [leader]
        offsets = {leader: 0}
        while stack:
            i = stack.pop()
            for j, dt in graph[i]:
                start = offsets[i] + dt
                if j not in offsets:
                    offsets[j] = start
                    stack.append(j)
                assert offsets[j] == start, "cycle mismatch"
        used.update(offsets)
        origin = min(offsets.values())
        shifts = {i: v - origin for i, v in offsets.items()}
        frames = bytearray()
        for i in sorted(shifts, key=shifts.get):
            pos = shifts[i] * (2 * ch)
            assert pos <= len(frames), "gap"
            common = min(len(frames) - pos, len(pcm[i]))
            assert frames[pos:pos + common] == pcm[i][:common], "overlap"
            frames.extend(pcm[i][common:])
        for i, h in shifts.items():
            pos = h * (2 * ch)
            assert frames[pos:pos + len(pcm[i])] == pcm[i]
        yield leader, shifts, frames


def detect(data, fs, soft=False):
    """T-5235 energy maximum test, one channel only."""
    x = data.astype(np.float64)
    x -= x.mean()
    fft = np.fft.rfft(x)
    freq = np.fft.rfftfreq(len(x), d=1 / fs)
    fft *= np.minimum(1, np.maximum(0, np.minimum((freq - 1500) / 500,
                                                   (20000 - freq) / 2000)))
    z = np.fft.irfft(fft, n=len(x))
    size = 2 * round(fs / 10000) + 1
    env = np.sqrt(np.correlate(z * z, np.full(size, 1 / size), "same"))
    factor, part = (3, .02) if soft else (6, .05)
    cutoff = max(factor * np.median(env), part * env.max())
    local = np.where((env[1:-1] > cutoff) & (np.diff(env)[:-1] > 0)
                     & (np.diff(env)[1:] <= 0))[0] + 1
    peaks = []
    blocked = np.zeros(len(x), dtype=bool)
    skip = fs // 250
    for k in local[np.argsort(-env[local], kind="stable")]:
        if not blocked[k]:
            peaks.append(int(k))
            blocked[max(0, k - skip):k + skip + 1] = True
    return sorted(peaks)


def cut(interval, m, b):
    """Intersect a closed interval with m*s <= b."""
    if interval is None:
        return None
    lo, hi = interval
    if m > 0:
        if lo.numerator * m > b * lo.denominator:
            return None
        if hi.numerator * m > b * hi.denominator:
            hi = F(b, m)
    elif m < 0:
        if hi.numerator * m > b * hi.denominator:
            return None
        if lo.numerator * m > b * lo.denominator:
            lo = F(b, m)
    elif b < 0:
        return None
    return lo, hi


def interval_hit(interval, slope, intercept, tol):
    return cut(cut(interval, slope, tol - intercept), -slope, tol + intercept)


def exact(t, req, peaks, frames, fs, floor=0):
    """Return max(floor, best score), with closed constraints throughout."""
    if not peaks or t[-1] * fs * 249 > frames * U * 250:
        return floor
    assert t[0] == 0 and all((b - a) * 249 > 250 * 40000 for a, b in zip(t, t[1:]))
    assert all((b - a) * 250 > fs for a, b in zip(peaks, peaks[1:]))
    x = [i * fs for i in t]
    y = [p * U for p in peaks]
    full = frames * U
    tol = 20000 * fs
    best = floor
    # Distances from the required mark give outer ranges on possible
    # pairs without fixing a scale. Use exact integer ceil and floor.
    boxes = []
    for u in x:
        d = u - x[req]
        m, n = sorted((d * 249, d * 251))
        boxes.append((-((-m) // 250) - 2 * tol, n // 250 + 2 * tol))
    for anchor in y:
        if 250 * (anchor + tol) < x[req] * 249:
            continue
        if 250 * (full - anchor + tol) < (x[-1] - x[req]) * 249:
            break
        pairs = [(x[req], anchor)]
        possible = 1
        for k, (left, right) in enumerate(boxes):
            if k == req:
                continue
            a = bisect_left(y, anchor + left)
            b = bisect_right(y, anchor + right)
            if a < b:
                possible += 1
                for j in range(a, b):
                    pairs.append((x[k], y[j]))
        if possible <= best:
            continue
        # Among fits having the same matched edges and scale, move the
        # translation left until zero or a lower boundary is reached.
        # Write that translation as c - s*u.
        for u, c in [(0, 0)] + [(a, b - tol) for a, b in pairs]:
            domain = cut(cut((FIRST, LAST), u, c), x[-1] - u, full - c)
            domain = interval_hit(domain, x[req] - u, c - anchor, tol)
            if domain is None:
                continue
            lefts, rights = [], []
            for a, b in pairs:
                interval = interval_hit(domain, a - u, c - b, tol)
                if interval:
                    lefts.append(interval[0])
                    rights.append(interval[1])
            if len(lefts) <= best:
                continue
            # Each edge is a distinct vote: no two peaks can be hit
            # by one mark, and no two marks can hit the same peak.
            rights.sort()
            for count, left in enumerate(sorted(lefts), 1):
                best = max(best, count - bisect_left(rights, left))
            if best == len(t):
                return best
    return best


def scan(formats):
    shifts = {}
    records = []
    membership = {}
    pairs = 0
    samples = clipped = 0
    for (f, ch), pcm in sorted(formats.items()):
        links = contacts(pcm, f, ch)
        pairs += len(links)
        for leader, offsets, joined in components(pcm, links, ch):
            membership[leader] = tuple(sorted(offsets))
            for i, start in offsets.items():
                shifts[i] = (leader, i, start, len(pcm[i]) // (2 * ch), f, ch)
            y = np.frombuffer(joined, dtype="<i2").reshape((-1, ch))
            samples += y.size
            clipped += int(np.count_nonzero((y == -32768) | (y == 32767)))
            for number in range(ch):
                p = detect(y[:, number], f)
                records.append((leader, number + 1, p, len(y), f))
    lines = ''.join(' '.join(str(z) for z in shifts[i]) + '\n' for i in sorted(shifts))
    print("pairs components channels", pairs, len(membership), len(records))
    print("group sizes", sorted(Counter(map(len, membership.values())).items()))
    print("assembly hash", sha256(lines.encode('ascii')).hexdigest())
    print("merged samples integer limits", samples, clipped)
    print("total peaks", sum(len(p) for i, c, p, n, f in records))
    print("longest component seconds and leader", max((F(n, f), i) for i, _, _, n, f in records))
    return sorted(records), shifts, membership


def main_scores(data, records, membership):
    for row, req in TEMPLATES:
        t = times(data[row])
        results = {(i, ch): exact(t, req, p, n, f) for i, ch, p, n, f in records}
        best = max(results.values())
        winners = sorted((i, c) for (i, c), v in results.items() if v == best)
        groups = sorted({i for i, c in winners})
        print("target, marks, best, groups", row, len(t), best, len(groups))
        for c in [1, 2]:
            vals = [v for (i, ch), v in results.items() if ch == c]
            print("channel max histogram", c, max(vals), sorted(Counter(vals).items()))
        print("leaders and channels", winners)
        print("member IDs", [membership[i] for i in groups])
    for a, b in [(2163, 2166), (2451, 2453)]:
        gap = round(U * (Decimal(data[b]["TsTo"]) - Decimal(data[a]["TsTo"]))) - times(data[a])[12]
        minimum = (FIRST * gap - 40000) / U
        print("minimum separation", a, b, minimum, "eligible channels",
              sum(F(n, f) >= minimum for i, c, p, n, f in records))


def controls(data, rejected, shifts, records):
    order = {}
    for i in range(2, 220):
        order.setdefault(data[i]["REC"], i)
    idx = sorted(range(2, 220), key=lambda i: (order[data[i]["REC"]],
                                                int(data[i]["Whale"]), i))
    refs = sorted(set(range(1204, 1423)) - {1390})
    assert sorted(i for i in shifts if shifts[i][4] == 120000) == list(range(1204, 1423))
    roster = []
    for i, name in zip(idx, refs, strict=True):
        comp, _, start, size, f, ch = shifts[name]
        assert (f, ch) == (120000, 2)
        assert abs(size - (1 + Decimal(data[i]["Duration"])) * f) <= 2
        if i not in rejected and int(data[i]["nClicks"]) >= 14:
            roster.append((i, name, comp))
    tests = defaultdict(list)
    # Start each outside search from known matches of other long rows.
    # A global lower bound never changes the maximum of the full search.
    origins = {comp for _, _, comp in roster}
    remaining = sorted(records, key=lambda r: (r[0] not in origins, -len(r[2])))
    print("row ID component length linked other win")
    for i, name, comp in sorted(roster):
        for length, req in [(14, 12), (15, 0)]:
            t = times(data[i])[:length]
            if len(t) < length:
                continue
            linked = outside = 0
            for leader, _, p, n, f in remaining:
                if leader == comp:
                    if linked < length:
                        linked = exact(t, req, p, n, f, linked)
                elif outside < length:
                    outside = exact(t, req, p, n, f, outside)
            won = int(linked >= 12 and linked > outside)
            print(i, name, comp, length, linked, outside, won)
            tests[comp, i in (52, 129)].append(won)
    for flagged in [False, True]:
        scores = {i: int(all(v)) for (i, flag), v in tests.items() if flag == flagged}
        print("separate 52/129", flagged, "groups won, total", sum(scores.values()), len(scores))
        if len(scores) > 1:
            print("delete group, successes left, groups left",
                  [(i, sum(scores.values()) - v, len(scores) - 1) for i, v in sorted(scores.items())])
    return tests


def brute(t, req, peaks, n, f):
    """Independent small-case oracle using every possible ordered subset."""
    from itertools import combinations
    for count in range(min(len(t), len(peaks)), 0, -1):
        for rows in combinations(range(len(t)), count):
            if req not in rows:
                continue
            for cols in combinations(peaks, count):
                lower = [(F(0), F(0))]
                upper = [(F(n, f), -F(t[-1], U))]
                for i, j in zip(rows, cols):
                    lower.append((F(j, f) - F(1, 500), -F(t[i], U)))
                    upper.append((F(j, f) + F(1, 500), -F(t[i], U)))
                lo, hi = FIRST, LAST
                for a, b in lower:
                    for c, d in upper:
                        if b > d:
                            hi = min(hi, (c - a) / (b - d))
                        elif b < d:
                            lo = max(lo, (c - a) / (b - d))
                        elif a > c:
                            hi = lo - 1
                if lo <= hi:
                    return count
    return 0


def tests():
    # Containment, two exact 50 ms suffix overlaps, a shared cycle,
    # and a rejected silent/stereo mismatch.
    fs = 60000
    first = np.column_stack((np.arange(12000), np.arange(12000) + 1)).astype('<i2')
    same = {1: first[3000:9000].tobytes(), 2: first[:6000].tobytes(),
            3: first[3000:6000].tobytes(), 4: first[6000:].tobytes(),
            5: b'\0' * 18000, 6: b'\0' * 18000}
    mutated = first[:6000].copy()
    mutated[5999, 1] += 1
    same[7] = mutated.tobytes()
    links = contacts(same, fs, 2)
    assert links == {(1, 2): -3000, (1, 3): 0, (1, 4): 3000, (2, 3): 3000}
    assert next(components(same, links, 2))[2] == first.tobytes()
    # Exact tangencies at the allowed rate endpoints and file end.
    assert exact([0, U], 0, [0, 996], 996, 1000) == 2
    assert exact([0, U], 0, [0, 995], 995, 1000) == 0
    assert exact([0, U], 1, [0, 1008], 1010, 1000) == 2
    assert exact([0, U], 1, [0, 1009], 1010, 1000) == 1
    assert exact([0, U], 0, [950], 1010, 1000) == 0
    assert exact([0, U], 1, [1000], 1010, 1000) == 1
    # Search known asymmetric impulses, a reversal and missing marks.
    t = [0, 700000, 1700000, 3000000, 4500000]
    z = np.zeros(fs, dtype=np.float64)
    assert not detect(z, fs)
    z[[fs // 10 + x * fs // U for x in t]] = 1
    peaks = detect(z, fs)
    assert exact(t, 2, peaks, fs, fs) == 5
    assert exact([t[-1] - v for v in t[::-1]], 2, peaks, fs, fs) < 5
    assert exact(t, 2, peaks[:-1], fs, fs) == 4
    assert exact(t, 2, peaks[:-1], fs, fs, 5) == 5
    try:
        exact([0, 20000], 0, [1], 100, 1000)
    except AssertionError:
        pass
    else:
        raise ValueError("reused peak was not rejected")
    # Ordered subsets, random misses, extras, close neighbours and rates.
    rng = np.random.default_rng(5317)
    for _ in range(80):
        t = [0] + list(accumulate(map(int, rng.integers(100000, 500000, size=3))))
        req = int(rng.integers(0, 4))
        y = sorted(set(int(k) for k in rng.integers(0, 170, size=5)))
        p = []
        for k in y:
            if not p or k > p[-1] + 4:
                p.append(k)
        assert exact(t, req, p, 170, 1000) == brute(t, req, p, 170, 1000)
    print("Synthetic assembly, detector and matching checks passed")


def run(s19, repair, *roots):
    data = read(s19, S19)
    rejected = {int(r["line"]) for r in read(repair, REPAIR).values()}
    assert not any(i in rejected for i, _ in TEMPLATES)
    records, shifts, membership = scan(collect(roots))
    main_scores(data, records, membership)
    controls(data, rejected, shifts, records)


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Enable assertions")
    tests()
    if len(sys.argv) > 1:
        run(*map(Path, sys.argv[1:]))
