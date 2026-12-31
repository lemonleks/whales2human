"""Does the listed order of two IPI fields fit adjacent WAV segments? Python 3.11+, NumPy."""
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from fractions import Fraction as F
from hashlib import sha256
from itertools import pairwise
from pathlib import Path
from statistics import mean, median
import csv
import sys
import wave

import numpy as np

FS = 120_000
SCALE = 32_768
TOL = F(1, 10**10)
S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
REPAIRS = "cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494"
MANIFEST = "1511145cda657fe198c5b96239d6ff5cba6b3770441ed182686dc362dab8f383"


def verify(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected input {path.name}")


def read_table(path, digest):
    verify(path, digest)
    with path.open(encoding="utf-8-sig", newline="") as src:
        return dict(enumerate(csv.DictReader(src), 2))


def groups(spans):
    """Half-open intervals. Transitive overlap is computed before screening."""
    component, right, result = 0, None, {}
    for start, end, line in sorted(spans):
        if right is None or start >= right:
            component += 1
            right = end
        right = max(right, end)
        result[line] = component
    return result


def roster(folder, manifest, rows):
    verify(manifest, MANIFEST)
    pins = {k: h for h, k in (s.split() for s in manifest.read_text().splitlines())}
    files = {}
    for i in range(1204, 1423):
        path = folder/f"{i}.wav"
        verify(path, pins[f"S07/{path.name}"])
        with wave.open(str(path), "rb") as f:
            assert (f.getframerate(), f.getnchannels(), f.getsampwidth()) == (FS, 2, 2)
            if i != 1390:
                files[path] = f.getnframes()
    first = {}
    for i in range(2, 220):
        assert rows[i]["Tag"] == "sw061b"
        first.setdefault(rows[i]["REC"], i)
    ordered = sorted(range(2, 220), key=lambda i: (first[rows[i]["REC"]], int(rows[i]["Whale"]), i))
    mapping = dict(zip(ordered, files, strict=True))
    spans = []
    for i, path in mapping.items():
        n = files[path]
        assert abs((1+F(rows[i]["Duration"]))*FS-n) <= 2
        start = F(rows[i]["TsTo"])-F(1, 2)
        spans.append((start, start+F(n, FS), i))
    return mapping, groups(spans)


def offsets(row):
    yield F()
    t = F()
    for j in range(1, int(row["nClicks"])):
        gap = F(row.get(f"ICI{j}") or 0)
        if gap <= 0:
            break
        t += gap
        yield t


def crowded(rows):
    marks = sorted((F(r["TsTo"])+t, i, j) for i, r in rows.items() if r["Tag"] == "sw061b"
                   for j, t in enumerate(offsets(r), 1))
    return {z[1:] for a, b in pairwise(marks) if b[0]-a[0] <= F(1, 20) for z in (a, b)}


@dataclass
class Mark:
    k: int
    peak: tuple
    centered: np.ndarray
    energy: tuple
    cache: dict = field(default_factory=dict)

    def at(self, k):
        if k not in self.cache:
            dots = (self.centered[:, :-k]*self.centered[:, k:]).sum(axis=1)
            self.cache[k] = tuple(F(abs(int(x)), e) for x, e in zip(dots, self.energy))
        return self.cache[k]


def mark(samples, cue, k):
    """Rows are current ch 1, ch 2, earlier ch 1, ch 2. Exact demeaning times 1920."""
    if cue < 3960 or cue+1560 > len(samples):
        return None
    windows = np.vstack([samples[c-360:c+1560].T for c in (cue, cue-3600)]).astype(np.int64)
    assert windows.shape == (4, 1920)
    peak = tuple(int(x) for x in np.abs(windows).max(axis=1))
    z = 1920*windows-windows.sum(axis=1, keepdims=True)
    # The sum of squares cannot exceed 1920^3 * 32768^2 < 2^63 on signed PCM16.
    energy = tuple(int(e) for e in (z*z).sum(axis=1))
    return Mark(k, peak, z, energy) if min(energy) > 0 else None


def credit(x):
    return F(1, 2) if abs(x) <= TOL else F(x > 0)


def order(u, v, k, l):
    delta = zip(u.at(k), v.at(l), u.at(l), v.at(k))
    return tuple(credit(a+b-c-d) for a, b, c, d in delta)


@dataclass
class Pair:
    line: int
    index: int
    cell: tuple
    u: Mark
    v: Mark
    near: bool
    clipped: bool
    scores: tuple


def audio(mapping, rows, flagged):
    near = crowded(rows)
    pairs, low = defaultdict(list), defaultdict(list)
    cuts = Counter()
    support = Counter()
    for i, path in sorted(mapping.items()):
        row = rows[i]
        n = int(row["nClicks"])
        ts = list(offsets(row))
        if i in flagged:
            cuts["repair"] += 1
            continue
        if not 3 <= n <= 40 or len(ts) != n or any(b-a < F(15, 1000) for a, b in pairwise(ts)):
            cuts["count or gaps"] += 1
            continue
        if row["Focal"] == "" or F(row["Focal"]) not in (0, 1):
            cuts["role"] += 1
            continue
        role = int(F(row["Focal"]))
        support[role, "lines"] += 1
        with wave.open(str(path), "rb") as f:
            pcm = np.frombuffer(f.readframes(f.getnframes()), dtype="<i2").reshape(-1, 2)
        lags = [F(row.get(f"IPI{j}") or 0) for j in range(1, n+1)]
        marks = [mark(pcm, round(FS*(F(1, 2)+t)), round(120*d)) for t, d in zip(ts, lags)]
        for j, (m, d) in enumerate(zip(marks, lags), 1):
            if 1 <= d < 2:
                support[role, "low"] += 1
                if m is not None:
                    low[role].append((i, j, m))
        for j, (u, v) in enumerate(pairwise(marks), 1):
            support[role, "adjacent"] += 1
            if not all(2 <= d <= 9 for d in lags[j-1:j+1]):
                support[role, "invalid"] += 1
                continue
            if u is None or v is None:
                support[role, "windows"] += 1
                continue
            clip = 1000*max(u.peak[:2]+v.peak[:2]) >= 999*SCALE
            crowded_pair = (i, j) in near or (i, j+1) in near
            cell = row["REC"], n, j  # each role is processed separately
            pairs[role].append(Pair(i, j, cell, u, v, crowded_pair, clip, order(u, v, u.k, v.k)))
    print("Excluded lines by repair, count or gaps, role", cuts["repair"], cuts["count or gaps"], cuts["role"])
    return pairs, low, support


def average(scores):
    return tuple(mean(col) for col in zip(*scores, strict=True))


def numbers(row):
    return " ".join(f"{float(x):.6f}" for x in row)


def report(name, scores, group, detailed=False):
    """Average pairs within line, lines within overlap group and groups equally."""
    lines, by_group = defaultdict(list), defaultdict(list)
    for i, score in scores:
        lines[i].append(score)
    print(name, "items", len(scores), "lines", len(lines), end=" ")
    for i, values in lines.items():
        by_group[group[i]].append(average(values))
    print("groups", len(by_group))
    if not by_group:
        return None
    if detailed:
        print("Group lines items current1 current2 earlier1 earlier2 delta1 delta2")
    results = []
    for g in sorted(by_group):
        x = average(by_group[g])
        values = (*x, x[0]-x[2], x[1]-x[3])
        results.append(values)
        if detailed:
            print(g, len(by_group[g]), sum(len(v) for i, v in lines.items() if group[i] == g), numbers(values))
    total = average(results)
    print("Mean", numbers(total))
    if len(results) < 2:
        return None
    n = len(results)
    omitted = [tuple((n*total[j]-r[j])/(n-1) for j in (4, 5)) for r in results]
    lower = tuple(map(min, zip(*omitted)))
    print("Omit one group, delta minima", numbers(lower), "maxima", numbers(map(max, zip(*omitted))))
    return len(lines), n, total, lower


def donors(pairs, group):
    pools = defaultdict(list)
    for p in pairs:
        pools[p.cell].append(p)
    result, count = [], 0
    for p in pairs:
        alternatives = [order(p.u, p.v, q.u.k, q.v.k)[:2]
                        for q in pools[p.cell] if group[p.line] != group[q.line]]
        if alternatives:
            count += len(alternatives)
            result.append((p.line, (*p.scores[:2], *average(alternatives))))
    print("Ordered donors", count)
    return result


def shorter(m):
    return tuple(credit(x-y) for x, y in zip(m.at(m.k), m.at(2*m.k)))


def summarize(pairs, low, group, role, support):
    print("Focal", role)
    print("Eligible lines, adjacent, invalid IPI, failed windows, low IPI marks",
          *(support[role, k] for k in ("lines", "adjacent", "invalid", "windows", "low")))
    distinct = [(p.line, p.scores) for p in pairs if p.u.k != p.v.k]
    clean = [(p.line, p.scores) for p in pairs if not (p.near or p.clipped)]
    print("Same lag, crowded, clipped, union", len(pairs)-len(distinct), sum(p.near for p in pairs),
          sum(p.clipped for p in pairs), len(pairs)-len(clean))
    peaks = {(p.line, p.index+j): m.peak for p in pairs for j, m in enumerate((p.u, p.v))}
    if peaks:
        print("Median peak fraction, unique marks", len(peaks),
              numbers(median(x)/SCALE for x in zip(*peaks.values())))
    base = report("Main", [(p.line, p.scores) for p in pairs], group, True)
    if role == 0:
        if base is None or base[0] < 30 or base[1] < 10 or len(distinct) < 60:
            print("Decision abstain")
        else:
            _, _, x, low_delta = base
            supported = min(x[:2]) >= F(3, 5) and min(x[4:]) >= F(1, 10) and min(low_delta) > 0
            print("Decision", "support" if supported else "fail")
    report("Unequal lags", distinct, group)
    report("Unclipped and isolated", clean, group)
    report("Short versus twice (single marks)", [(i, shorter(m)) for i, _, m in low], group)
    report("Current sound, listed versus donor", donors(pairs, group), group)


def inputs(source, changes, folder, manifest):
    rows = read_table(source, S19A)
    flagged = {int(r["line"]) for r in read_table(changes, REPAIRS).values()}
    mapping, group = roster(folder, manifest, rows)
    print("Verified 219 WAVs. Joined clips, overlap groups", len(mapping), len(set(group.values())))
    return rows, group, *audio(mapping, rows, flagged)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    if len(sys.argv) != 5:
        sys.exit("order.py S19A.csv rows.csv S07 stereo-caller-label.sha256")
    rows, group, pairs, low, support = inputs(*map(Path, sys.argv[1:]))
    for role in (0, 1):
        summarize(pairs[role], low[role], group, role, support)
