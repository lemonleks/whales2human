"""T-5217. Post hoc check of the inclusive regularity band, from the pinned clicks."""
from bisect import bisect_left
from collections import defaultdict
from datetime import date
from hashlib import sha256
from itertools import pairwise, permutations
from math import degrees, isfinite, log, nan, radians, remainder
from pathlib import Path
from statistics import median
import cmath
import csv
import gzip

import numpy as np


def inputs():
    data = Path("experiments/pacific-pace-follow/inputs.sha256").read_text(encoding="utf-8")
    assert sha256(data.encode()).hexdigest() == "1365552818711eca361a6ebfe38321957481c797723be8ee7cb36a0fa6c1952b"
    files = [s.split() for s in data.splitlines() if s and not s.startswith("#")]
    assert len(files) == 31 and all(sha256(Path(p).read_bytes()).hexdigest() == h for h, p in files)
    groups = defaultdict(lambda: defaultdict(list))
    for _, p in files:
        site = Path(p).name.split("-")[1]
        with gzip.open(p, "rt", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["what"] == "kept":
                    key = site, r["stretch"]
                    groups[key][int(r["track"])].append(
                        (round(float(r["second"])*1000), cmath.exp(1j*radians(float(r["bearing"])))))
    return groups


def intervals(ms, key, changed):
    """Keep the conversion to seconds for log pace. Change only the band test."""
    d = [y-x for x, y in pairwise(ms) if 300 <= y-x <= 2000]
    if not d:
        return (0, nan), (0, nan)
    m = median(x*.001 for x in d)
    old = [x for x in d if .75*m <= x*.001 <= 1.25*m]
    z = sorted(d)
    twice = z[(len(z)-1)//2] + z[len(z)//2]
    new = [x for x in d if 3*twice <= 8*x <= 5*twice]
    if old != new:
        # Print each restored interval in ms and its effect on the retained median.
        extra = [x for x in new if x*.001 < .75*m or x*.001 > 1.25*m]
        assert len(new) == len(old)+len(extra) and len(extra) == 1
        assert 8*extra[0] in (3*twice, 5*twice)
        changed.append((*key, twice/2, extra[0], len(old), len(new), median(old), median(new)))
    return tuple((len(v), log(median(x*.001 for x in v)) if v else nan) for v in (old, new))


def echo(u, v, t):
    """Prefix check in integer units of 1/10000 ms, shared between both runs."""
    if min(bisect_left(u, t), bisect_left(v, t)) < 12:
        return False
    first = max(u[0], v[0])
    flagged = eligible = 0
    for h in range(max(1, (t-first)//60000)):
        s = first+h*60000
        end = min(t, s+60000)
        a = np.array(u[bisect_left(u, s):bisect_left(u, end)], dtype=np.int64)
        n = min(len(a), bisect_left(v, end)-bisect_left(v, s))
        if n < 12:
            continue
        eligible += 1
        b = np.array(v[bisect_left(v, s-8000):bisect_left(v, min(t, end+8000))], dtype=np.int64)
        lag = b-a[:, None]
        i, j = np.where(abs(lag) < 8000)
        width = (2*n+4)//5-1  # ceil(40% of n) points, counting both ends
        for k in range(-5, 6):
            offset = np.sort(10000*lag[i, j]-3*k*(a[i]-s))
            if np.any(offset[width:]-offset[:-width] <= 200000):
                flagged += 1
                break
    return eligible > 0 and 2*flagged >= eligible


def rebuild():
    groups = inputs()
    runs, prev = {}, -1
    for day in sorted({s[:8] for _, s in groups}):
        ordinal = date.fromisoformat(day).toordinal()
        if ordinal-prev > 1:
            start = day
        runs[day], prev = start, ordinal
    print("Dates, runs before screening", len(runs), len(set(runs.values())))
    changes = []
    variants = [{}, {}]
    for (site, stamp), tracks in groups.items():
        clean, az, bins = {}, {}, {}
        for i, raw in tracks.items():
            clean[i] = []
            times, direction = defaultdict(list), defaultdict(complex)
            prev = None
            for ms, unit in sorted(raw, key=lambda r: r[0]):
                if prev is None or ms-prev > 120:
                    clean[i].append(ms)
                    times[ms//10000].append(ms)
                    direction[ms//10000] += unit
                prev = ms
            for b in range(60):
                bins[i, b] = intervals(times[b], (site, stamp, i, b), changes)
                az[i, b] = degrees(cmath.phase(direction[b-2]+direction[b-1]))
        for b in range(2, 60):
            t = b*10000
            for a, j in permutations(tracks, 2):
                if abs(remainder(az[a, b]-az[j, b], 360)) < 15:
                    continue
                for v, table in enumerate(variants):
                    (na, a0), (nj, p0) = bins[a, b-2][v], bins[j, b-2][v]
                    (ma, a1), (mj, p1) = bins[a, b-1][v], bins[j, b-1][v]
                    if min(na, nj, ma, mj) < 5 or max(abs(a1-a0), abs(p1-p0)) > .30:
                        continue
                    u, w = clean[a], clean[j]
                    ua = u[bisect_left(u, t-20000):bisect_left(u, t)]
                    wb = w[bisect_left(w, t-20000):bisect_left(w, t)]
                    if any(abs(x-y) <= 5 for x in ua for y in wb) or echo(u, w, t):
                        continue
                    n, p = bins[j, b][v]
                    m, later = bins[j, b+1][v] if b < 59 else (0, nan)
                    d = later-p1 if m >= 5 else nan
                    key = site, stamp, j, b
                    table.setdefault(key, (n, p-p1, d, p1-p0, p1, {}))[5][a] = a1-a0
    print("Site stretch track bin median_ms restored_ms n_before n_after kept_median_ms_before after")
    for row in sorted(changes):
        print(*row)
    return runs, variants


def design(table, keys):
    """Direct fit with one unit of weight per target, split among its companions."""
    counts = [len(table[k][5]) for k in keys]
    index = np.repeat(np.arange(len(keys)), counts)
    weight = 1/np.array(counts)[index]
    x = np.array([[1., *table[k][3:5], step] for k in keys for step in table[k][5].values()])
    gram = x.T @ (weight[:, None]*x)
    influence = np.linalg.solve(gram, [0., 0., 0., 1.])
    coef = np.bincount(index, weight*(x@influence))

    def fit(y):
        root = np.sqrt(weight)
        return np.linalg.lstsq(root[:, None]*x, root*y[index], rcond=None)[0][3]

    return coef, fit


def limits(table, keys):
    c, fit = design(table, keys)
    n, y, d, _, base = np.array([table[k][:5] for k in keys]).T

    def endpoints(q):
        lo = np.maximum.reduce([np.full_like(d, -.30), log(.30)-base, d-.30, np.minimum(d, 0)-q])
        hi = np.minimum.reduce([np.full_like(d, .30), log(2.)-base, d+.30, np.maximum(d, 0)+q])
        fixed = np.clip(y, -.30, .30)
        return np.where(n >= 3, fixed, lo), np.where(n >= 3, fixed, hi)

    lo, hi = endpoints(0)
    assert np.all(lo <= hi)
    low, high = [fit(np.where(s*c > 0, hi, lo)) for s in (-1, 1)]

    def upper(q):
        a, b = endpoints(q)
        return c@np.where(c > 0, b, a)

    assert abs(high-upper(0)) < 1e-12
    left, right = 0., .30
    assert high < .044 <= upper(right)
    for _ in range(50):
        q = (left+right)/2
        if upper(q) < .044:
            left = q
        else:
            right = q
    a, b = endpoints(.30)
    gains = np.sort(np.where(c > 0, c*(b-hi), c*(a-lo)))[::-1]
    needed = np.searchsorted(high+np.cumsum(gains), .044)+1
    return low, high, right, needed


def report(table, runs):
    replay = [k for k, (n, y, *_) in table.items() if n >= 5 and abs(y) <= .30]
    masked = [(table[k][1], table[k][2]) for k in replay if abs(table[k][2]) <= .60]
    missed = sum(y < min(d, 0)-1e-12 or y > max(d, 0)+1e-12 or abs(d-y) > .30+1e-12
                 for y, d in masked)
    main = [k for k, (n, _, d, *_) in table.items() if n >= 3 or abs(d) <= .60]
    run = {k: runs[k[1][:8]] for k in main}
    print("Before outcome screen, primary, replay (targets and pairs)")
    for keys in (table, main, replay):
        print(len(keys), sum(len(table[k][5]) for k in keys))
    print("Masked, missed", len(masked), missed)
    slope = design(table, replay)[1](np.array([table[k][1] for k in replay]))
    print("Replay", f"{slope:+.10f}")
    low, high, q, needed = limits(table, main)
    print("Primary low, high", f"{low:+.10f}", f"{high:+.10f}")
    beyond = sum(max(0., min(d, 0)-y, y-max(d, 0)) > q+1e-10 for y, d in masked)
    print("Both caps, required q, masked distances above q, minimum departures at q=.30",
          f"{q:.10f}", beyond, needed)
    omit = [(limits(table, [k for k in main if run[k] != r])[1], r) for r in sorted(set(run.values()))]
    print("Contributing runs", len(omit))
    for high, day in (min(omit), max(omit)):
        print("Omit", day, "upper", f"{high:+.10f}")
    return set(main), set(replay)


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    runs, (before, after) = rebuild()
    assert before.keys() == after.keys()
    print("Site stretch target bin field before after")
    for key, record in sorted(before.items()):
        assert record[5].keys() == after[key][5].keys()
        for i, name in enumerate(("n", "step", "flank", "prior", "base")):
            x, y = record[i], after[key][i]
            if isfinite(x) or isfinite(y):
                assert isfinite(x) and isfinite(y)
                if x != y:
                    print(*key, name, f"{x:+.8f}", f"{y:+.8f}")
        for a, x in record[5].items():
            y = after[key][5][a]
            if x != y:
                print(*key, "companion", a, f"{x:+.8f}", f"{y:+.8f}")
    print("Seconds, T-5205 convention")
    original = report(before, runs)
    print("Integer milliseconds for the inclusive band")
    revised = report(after, runs)
    assert original == revised
    print("Same eligible pairs and same primary and replay target sets")


if __name__ == "__main__":
    main()
