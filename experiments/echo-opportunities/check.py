"""Independent, standard-library recount from the two plans. Run at repository root.

python3 -I -B experiments/echo-opportunities/check.py
Add --pairs to print just the exact slot-level CSV instead of a summary.
"""
import csv
import random
import re
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from datetime import date, timedelta
from decimal import Decimal, localcontext
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from math import comb, fsum
from pathlib import Path
from statistics import mean, pvariance
from typing import NamedTuple

EXP = Path("experiments")
TABLES = EXP / "group-turns"
CONTROLS = [*range(-2880, -899, 180), *range(900, 3241, 180)]


def check_files():
    plans = [
        (EXP / "dual-echo-dive/plan.md", Path("."), 6,
         "ba94d404755263cfad769e02a0053d0be268ef8929c17c7e055b982c3f2f23f0"),
        (Path(__file__).with_name("plan.md"), TABLES / "known", 3,
         "b3f5abcd2f15bbd03b4c0c7269e144ba428519db626aeb3a7cf02d69c45b1652"),
    ]
    for path, root, expected, pin in plans:
        raw = path.read_bytes()
        assert sha256(raw).hexdigest() == pin, path
        refs = re.findall(r"^([a-f0-9]{64})  (\S+)", raw.decode(), re.M)
        assert len(refs) == expected
        for digest, rel in refs:
            assert sha256((root / rel).read_bytes()).hexdigest() == digest, rel


def read(path):
    with path.open(encoding="utf-8", newline="") as src:
        return list(csv.DictReader(src))


def groups(days):
    """Join inclusive date intervals by sweeping sorted left endpoints."""
    out = []
    for i in sorted(days, key=lambda key: days[key][0]):
        start, end = days[i]
        if not out or start > right:
            out.append([])
            right = end
        right = max(right, end)
        out[-1].append(i)
    return sorted(map(sorted, out))


def panels():
    depth = {r["deployment"]: int(r["depth_m"]) for r in read(EXP / "gulf-fast-start/deployments.csv")}
    depth["dep01_s6"] = 685
    recorder = {r["deployment"]: r["instrument"] for r in read(EXP / "deep-gulf/positions.csv")}
    days, deployment = {}, {}
    for arm, count in [("new", 73), ("known", 87)]:
        slots = defaultdict(list)
        for r in read(TABLES / arm / "moments.csv"):
            assert r["whole"] == "1"
            slots[int(r["encounter"])].append(int(r["moment"]))
        assert len(slots) == count
        for r in read(TABLES / arm / "encounters.csv"):
            i, dep = int(r["encounter"]), r["deployment"]
            assert sorted(slots.pop(i)) == sorted([0] + CONTROLS)
            assert not r["holes"].strip() and dep in depth and recorder[dep]
            deployment[arm, i] = dep
            day = (F(r["clock"]) + offset for offset in (-4080, 4320))
            span = tuple(date(1970, 1, 1) + timedelta(days=t // 86400) for t in day)
            assert "s9" not in dep or span[1] < date(2020, 4, 2)
            days[arm, i] = span
        assert not slots
    keep = {key for g in groups(days) if all(arm == "known" for arm, _ in g) for key in g}
    for arm in ("new", "known"):
        spans = {i: days[a, i] for a, i in days if a == arm and (arm == "new" or (a, i) in keep)}
        dates = groups(spans)
        labels, bottoms = {}, {}
        for g in dates:
            for i in g:
                dep = deployment[arm, i]
                labels[i] = (g[0], dep, recorder[dep], dep.split("_")[1])
                bottoms[i] = depth[dep]
        assert (len(labels), len(dates)) == ((73, 59) if arm == "new" else (69, 57))
        yield arm, bottoms, dates, labels


def fit_table(arm, ids):
    points = {i: [] for i in ids}
    for r in read(TABLES / arm / "pieces.csv"):
        i = int(r["encounter"])
        if i in points:
            y, v = 10 * F(r["ms"]), 10 * F(r["way"])
            assert y.denominator == v.denominator == 1
            points[i].append((int(r["at"]), int(y), int(v)))
    return {i: sorted(ps) for i, ps in points.items()}


def matched(points, variance):
    # Prefix sums of signed movements at the *ends* of all fitted minutes.
    f = {}
    for i, ps in points.items():
        ends, cum = [], [0]
        for t, y, v in ps:
            ends.append(t + 30)
            cum.append(cum[-1] + (v >= 3) - (v <= -3))
        for m in [0] + CONTROLS:
            a, b, c = [bisect_right(ends, m - dt) for dt in (900, 360, 0)]
            f[i, m] = F(cum[c] - cum[a], 3 + c - a), F(c - b)
    if variance is None:
        variance = [pvariance(f[i, m][j] for i in points for m in CONTROLS) for j in range(2)]

    def distance(i, m):
        return sum((x - y)**2 / s for x, y, s in zip(f[i, m], f[i, 0], variance) if s)

    nearest = {i: sorted(CONTROLS, key=lambda m: (distance(i, m), m))[:3] for i in points}
    return nearest, variance


def steep(fit, bottom):
    # Work in tenths of ms. Invert the log bound with a decimal exponential.
    t, y, v = fit
    h, lo, hi = bottom - 10, y - 30*v, y + 30*v
    if v < 3 or lo <= 30 or 1450*(hi + 30) >= 20000*h or hi - lo <= 60:
        return False
    with localcontext() as ctx:
        ctx.prec = 42
        limit = (Decimal(60*1450) / (1448*h)).exp() * (lo + 30)
        assert abs(limit - (hi - 30)) > Decimal("1e-30")
        return hi - 30 > limit


def hit(n, edges):
    """All sample sizes at once. Count subsets avoiding the given edges."""
    bans = [0] * n
    for i, j in edges:
        bans[i] |= 1 << (j - i - 1)
    # Merging past choices with the same future bans preserves every continuation.
    states = {(0, 0): 1}
    for neighbours in bans:
        nxt = defaultdict(int)
        for (mask, k), count in states.items():
            nxt[mask >> 1, k] += count                    # skip this vertex
            if mask % 2 == 0:
                nxt[(mask >> 1) | neighbours, k + 1] += count
        states = nxt
    return [1 - F(states[0, k], comb(n, k)) for k in range(n + 1)]


def exhaustive():
    # All 1,100 labelled graphs with zero to five vertices.
    for n in range(6):
        pairs = list(combinations(range(n), 2))
        for mask in range(1 << len(pairs)):
            edges = [e for j, e in enumerate(pairs) if (mask >> j) & 1]
            for k, p in enumerate(hit(n, edges)):
                found = sum(any(i in s and j in s for i, j in edges) for s in combinations(range(n), k))
                assert p == F(found, comb(n, k))


class Window(NamedTuple):
    n: int
    m: int
    e: int
    q: list
    t: list


def window(points, start):
    end = start + 720
    ps = [p for p in points if start < p[0] <= end]
    temporal, separated = [], []
    for (i, (t, y, v)), (j, (u, z, w)) in combinations(enumerate(ps), 2):
        left, right = max(u - 30, start), min(t + 30, end)
        if right - left >= 30:
            temporal.append((i, j))
            # Twice the signed gap at overlap midpoint. Subtract the possible
            # drift to either end to check both signs and both endpoints.
            gap = 2*(y-z) + v*(left+right-2*t) - w*(left+right-2*u)
            if abs(gap) > 560 + abs(v-w)*(right-left):
                separated.append((i, j))
    n = len(ps)
    return Window(n, len(temporal), len(separated), hit(n, separated), hit(n, temporal))


def probabilities(x, k, j):
    q, t = x.q[k], x.t[k]
    assert q <= t
    if k >= 2:
        assert x.q[2] == F(x.e, comb(x.n, 2))
    edge = 1 - F(comb(x.m - x.e, j), comb(x.m, j))
    return int(x.e > 0), q, t, x.q[min(k, 2)], edge


def slots(points, controls, bottoms, offset):
    for i in sorted(points):
        fits = [p for p in points[i] if steep(p, bottoms[i])]
        a = window(fits, offset)
        for m in controls[i]:
            b = window(fits, m + offset)
            k, j = min(a.n, b.n), min(a.m, b.m)
            left, right = probabilities(a, k, j), probabilities(b, k, j)
            yield (i, m, *a[:3], *b[:3], *left, *right)


def ci(dates, ys):
    counts, sums = zip(*[(len(g), float(sum(ys[i] for i in g))) for g in dates])
    rng = random.Random(43864404)
    draws = []
    for _ in range(20000):
        ids = [rng.randrange(len(dates)) for _ in dates]
        draws.append(fsum(sums[j] for j in ids) / sum(counts[j] for j in ids))
    draws.sort()
    for p in (.025, .975):
        rank = 19999*p
        i = int(rank)
        yield draws[i] + (rank-i)*(draws[i+1] - draws[i])


def pp(*xs):
    return " ".join(f"{float(x)*100:+.9f}" for x in xs)


def report(arm, dates, labels, after, prior):
    # One encounter has three fixed slots, even when neither side can score.
    def diff(r):
        return r[9] - r[14]

    votes = defaultdict(list)
    shared, edge_shared = [], []
    missing, access, conversion = F(), F(), F()
    for row in after:
        i, m, n1, m1, e1, n2, m2, e2, r1, q1, t1, _, _, r2, q2, t2, _, _ = row
        votes[i].append(q1 - q2)
        if min(n1, n2) >= 2:
            shared.append(row)
        if min(m1, m2):
            edge_shared.append(row)
            h1, h2 = q1 / t1, q2 / t2
            access += (t1-t2)*(h1+h2)/2
            conversion += (h1-h2)*(t1+t2)/2
        else:
            missing += q1 - q2
    ys = {i: mean(v) for i, v in votes.items()}
    total = len(after)
    assert missing + access + conversion == total * mean(ys.values())
    raw = mean(r[8] - r[13] for r in after)
    loss = F(sum(r[8] - r[13] for r in after if min(r[2], r[5]) < 2), total)
    d = mean(ys.values())
    print(arm, len(ys), "encounters", len(dates), "date groups", total, "slots")
    print("R minus control, split into no support, count and D", pp(raw, loss, raw - loss - d, d))
    print("D split into missing overlap, availability and conditional", pp(*(x/total for x in (missing, access, conversion))))
    for j, name in enumerate(["raw", "fits", "time", "two", "edges"], 8):
        subset = edge_shared if name == "edges" else shared
        a, b = [mean(r[k] for r in after) for k in (j, j+5)]
        print(name, "call control difference", pp(a, b, a-b), "conditional", len(subset),
              pp(mean(r[j]-r[j+5] for r in subset)))
    far = [r for r in after if abs(r[1]) >= 1260]
    print("prior D", pp(mean(map(diff, prior))), "far D", len(far), pp(mean(map(diff, far))))
    print("sign counts", Counter((y > 0) - (y < 0) for y in ys.values()))
    lo, hi = ci(dates, ys)
    print("date interval", pp(lo, hi))
    passes = lo > 0
    eligible = any(map(diff, after))
    for col, field in enumerate(["date", "deployment", "recorder", "site"]):
        keys = {v[col] for v in labels.values()}
        if len(keys) < 2:
            eligible = False
            continue
        omitted = [mean(y for i, y in ys.items() if labels[i][col] != key) for key in keys]
        passes &= min(omitted) > 0
        print("omit", field, pp(min(omitted), max(omitted)))
    print("INCONCLUSIVE" if not eligible else "FAIL" if d <= 0 else "PASS" if passes else "INCONCLUSIVE")


def main():
    if not __debug__ or sys.argv[1:] not in ([], ["--pairs"]):
        raise SystemExit("Run without optimization. Only --pairs is optional.")
    check_files()
    exhaustive()
    variance = None
    if len(sys.argv) > 1:
        writer = csv.writer(sys.stdout, lineterminator="\n")
        writer.writerow("panel window id moment n1 m1 e1 n2 m2 e2 R1 Q1 T1 two1 edge1 R2 Q2 T2 two2 edge2".split())
    for arm, bottoms, dates, labels in panels():
        ps = fit_table(arm, bottoms)
        matches, variance = matched(ps, variance)
        after = list(slots(ps, matches, bottoms, 360))
        if arm == "new":
            assert [sum(r[j] for r in after) for j in [2, 5, 4, 7, 8, 13]] == [3*571, 921, 3*260, 213, 3*25, 37]
        prior = list(slots(ps, matches, bottoms, -1080))
        if len(sys.argv) > 1:
            for name, table in [("after", after), ("prior", prior)]:
                writer.writerows((arm, name, *r) for r in table)
        else:
            report(arm, dates, labels, after, prior)


if __name__ == "__main__":
    main()
