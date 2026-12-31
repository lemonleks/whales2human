"""Independent recount for experiments/match_latency.py.

Separate implementation of the original calculation and the forward audit.
Use integer nanoseconds for forward case selection. No imports from either scorer.
"""
import csv
import hashlib
import math
from bisect import bisect_left
from collections import defaultdict
from decimal import Decimal
from itertools import product
from statistics import mean

S01_SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DEV = {
    "106a": "20140416", "114b": "20140424", "119b": "20140429",
    "061b": "20150302", "078a": "20150319", "085a": "20150326",
    "090b": "20150331",
}
TAG_DATE = {
    "106a": "20140416", "106b": "20140416",
    "114a": "20140424", "114b": "20140424",
    "119a": "20140429", "119b": "20140429",
    "061b": "20150302", "078a": "20150319", "078b": "20150319",
    "078c": "20150319", "085a": "20150326", "090a": "20150331",
    "090b": "20150331", "091a": "20150401", "091b": "20150401",
    "097a": "20150407", "100a": "20150410", "100b": "20150410",
    "115b": "20160424", "133a": "20160512", "133b": "20160512",
    "134a": "20160513",
}
LAM = 1.0
MARGIN = 0.5
HORIZON = 10.0
MAX_AGE = 30.0


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load(path):
    if sha(path) != S01_SHA:
        raise SystemExit("S01 checksum differs")
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


class Coda:
    def __init__(self, row, role, start, gaps, unit=1):
        self.row, self.role, self.start, self.gaps = row, role, start, gaps
        self.n = len(gaps) + 1
        self.end = start + sum(gaps)
        self.ok = 3 <= self.n <= 12 and all(0.02 * unit <= g <= 1.5 * unit for g in gaps)


def shape(c):
    g = sorted(c.gaps)
    m = len(g)
    med = g[m // 2] if m % 2 else (g[m // 2 - 1] + g[m // 2]) / 2
    top = max(c.gaps)
    return (c.n, "R" if top <= 1.5 * med else c.gaps.index(top) + 1)


def duplicates(rows):
    day_rows = defaultdict(list)
    for i, r in enumerate(rows):
        tag = r["REC"][2:6]
        day = TAG_DATE.get(tag)
        n = int(r["nClicks"])
        if day is None or n < 2:
            continue
        gaps = tuple(float(r[f"ICI{k}"]) for k in range(1, n))
        day_rows[day].append((tag, i + 2, n, gaps))
    flagged = set()
    for entries in day_rows.values():
        for i in range(len(entries)):
            t1, r1, n1, g1 = entries[i]
            for t2, r2, n2, g2 in entries[i + 1:]:
                if t1 != t2 and n1 == n2 and max(abs(a - b) for a, b in zip(g1, g2)) <= 0.002:
                    flagged.add(r1)
                    flagged.add(r2)
    return flagged


def build(rows, dup, raw=False):
    groups = defaultdict(list)
    for i, r in enumerate(rows):
        tag = r["REC"][2:6]
        if tag not in DEV:
            continue
        n = int(r["nClicks"])
        groups[(DEV[tag], r["REC"])].append(
            Coda(i + 2, r["Whale"], float(r["TsTo"]),
                 [float(r[f"ICI{k}"]) for k in range(1, n)]))
    ops = []
    for (day, rec), codas in sorted(groups.items()):
        codas = sorted(codas, key=lambda c: (c.start, c.row))
        roles = defaultdict(list)
        for c in codas:
            roles[c.role].append(c)
        tmap = {c.row: shape(c) for c in codas if c.ok}

        def typ(c):
            return tmap[c.row]

        def share(window_end, ty):
            cell = [c for c in codas if c.ok and window_end - 120.0 <= c.end <= window_end]
            return (sum(1 for c in cell if tmap[c.row] == ty) + 0.5) / (len(cell) + 1.0)

        for x in codas:
            if not x.ok:
                continue
            mine = roles[x.role]
            k = mine.index(x)
            if k == 0:
                continue
            pb = mine[k - 1]
            if not pb.ok or x.start - pb.start > MAX_AGE:
                continue
            past = [c for c in codas if c.role != x.role and c.end <= x.start - MARGIN]
            if not past:
                continue
            ca = sorted(past, key=lambda c: (c.end, c.row))[-1]
            if not ca.ok or ca.start <= pb.end or x.start - ca.end > HORIZON:
                continue
            if any(c is not x and x.start - MARGIN <= c.start < x.start for c in codas):
                continue
            ca_role = roles[ca.role]
            j = ca_role.index(ca)
            pa = ca_role[j - 1] if j else None
            if pa is None or not pa.ok or pa.end > ca.start or ca.start - pa.start > MAX_AGE:
                continue
            if any(c.row in dup for c in (pb, ca, x, pa)):
                continue
            pbb = mine[k - 2] if k >= 2 else None
            if pbb is not None and pbb.end > ca.end:
                raise ValueError("Check unfinished older history before reproducing this fit")
            pbb_ok = pbb is not None and pbb.ok and 0 < pb.start - pbb.start <= MAX_AGE
            previous_other = [c for c in codas if c.role != x.role and c.end <= pb.start]
            previous_other = max(previous_other, key=lambda c: (c.end, c.row)) if previous_other else None
            if previous_other is not None and (raw or pb.start - previous_other.end <= HORIZON):
                prev_delay = pb.start - previous_other.end
                prev_missing = 0.0
            else:
                prev_delay = HORIZON
                prev_missing = 1.0
            b_recent = sum(1 for c in codas if c.role == x.role and ca.end - 30 <= c.end <= ca.end)
            all_recent = sum(1 for c in codas if ca.end - 10 <= c.end <= ca.end)
            features = [
                math.log(pb.start - pbb.start) if pbb_ok else math.log(MAX_AGE),
                0.0 if pbb_ok else 1.0,
                math.log(max(1e-3, ca.end - pb.end)),
                prev_delay if raw else math.log(max(1e-3, prev_delay)), prev_missing,
                math.log1p(b_recent), math.log1p(all_recent),
                float(ca.n), math.log(max(1e-3, ca.end - ca.start)),
                math.log(max(1e-3, sum(ca.gaps) / len(ca.gaps))),
                share(ca.end, typ(ca)), share(ca.end, typ(pb)),
                float(typ(pbb) != typ(pb)) if pbb_ok else 0.5,
            ]
            ops.append({"date": day, "rec": rec, "rows": (pb.row, ca.row, x.row),
                        "latency": x.start - ca.end, "y": math.log(x.start - ca.end),
                        "match": float(typ(ca) == typ(pb)), "features": features})
    return ops


def solve(a, b):
    """Cholesky factorization and two triangular solves for the ridge system."""
    n = len(b)
    lower = [[0.0] * n for _ in b]
    x = list(b)
    for i in range(n):
        for j in range(i + 1):
            v = a[i][j] - sum(lower[i][k] * lower[j][k] for k in range(j))
            lower[i][j] = math.sqrt(v) if i == j else v / lower[j][j]
        x[i] = (x[i] - sum(lower[i][j] * x[j] for j in range(i))) / lower[i][i]
    for i in reversed(range(n)):
        x[i] = (x[i] - sum(lower[j][i] * x[j] for j in range(i+1, n))) / lower[i][i]
    return x


def fit(rows, cue):
    X = [o["features"] + ([o[cue]] if cue else []) for o in rows]
    y = [o["y"] for o in rows]
    p = len(X[0])
    mu = [sum(row[j] for row in X) / len(X) for j in range(p)]
    sd = [math.sqrt(sum((row[j] - mu[j]) ** 2 for row in X) / len(X)) or 1.0 for j in range(p)]
    Z = [[1.0] + [(row[j] - mu[j]) / sd[j] for j in range(p)] for row in X]
    G = [[sum(z[a] * z[b] for z in Z) + (LAM if a == b and a else 0.0)
          for b in range(p + 1)] for a in range(p + 1)]
    rhs = [sum(z[a] * yy for z, yy in zip(Z, y)) for a in range(p + 1)]
    return solve(G, rhs), mu, sd


def predict(model, rows, cue):
    w, mu, sd = model
    preds = []
    for o in rows:
        raw = o["features"] + ([o[cue]] if cue else [])
        z = [1.0] + [(raw[j] - mu[j]) / sd[j] for j in range(len(raw))]
        preds.append(sum(a * b for a, b in zip(w, z)))
    return preds


def mse(p, rows):
    return sum((v - o["y"]) ** 2 for v, o in zip(p, rows)) / len(rows)


def by_date(ops):
    gains = {}
    for d in sorted({o['date'] for o in ops}):
        tr = [o for o in ops if o["date"] != d]
        te = [o for o in ops if o["date"] == d]
        eb = mse(predict(fit(tr, None), te, None), te)
        ef = mse(predict(fit(tr, "match"), te, "match"), te)
        gains[d] = eb - ef
    return gains


def forward(rows):
    """Find the bracket surrounding each decision on a per-role timeline."""
    second = 10**9

    def ns(s):
        return round(Decimal(s) * second)

    records = defaultdict(list)
    for i, r in enumerate(rows, 2):
        tag = r['REC'][2:6]
        if tag not in DEV or i in (52, 129, 3514):
            continue
        start = ns(r['TsTo'])
        stop = 30625 * second if tag == '106a' else math.inf
        if start > stop:
            continue
        times = [start]
        clock = start
        for j in range(1, int(r['nClicks'])):
            clock += ns(r[f'ICI{j}'])
            if clock - times[-1] >= second // 1000:
                times.append(clock)
        if clock > stop:
            raise ValueError('unresolved tag-off straddle')
        gaps = [b-a for a, b in zip(times, times[1:])]
        c = Coda(i, r['Whale'], start, gaps, unit=second)
        records[DEV[tag], r['REC'], stop].append(c)

    keys, ops = [], []
    for (day, rec, stop), calls in records.items():
        tracks = defaultdict(list)
        for c in sorted(calls, key=lambda v: (v.start, v.row)):
            tracks[c.role].append(c)
        for role, own in tracks.items():
            starts = [c.start for c in own]
            for sender, other in tracks.items():
                if sender == role:
                    continue
                for pa, a in zip(other, other[1:]):
                    u = a.end
                    t = u + second // 2
                    k = bisect_left(starts, t)
                    if t > stop or k == 0 or not (pa.ok and a.ok) or pa.end > a.start:
                        continue
                    p = own[k-1]
                    if not p.ok or p.end >= a.start or max(t-p.start, a.start-pa.start) > 30*second:
                        continue
                    match = int(shape(a) == shape(p))
                    x = own[k] if k < len(own) and starts[k] <= u + 10*second else None
                    keys.append((a.row, p.row, pa.row, x.row if x else 0, match))
                    if x is None:
                        continue
                    q = own[k-2] if k > 1 else None
                    known = q and q.ok and q.end <= u and 0 < p.start - q.start <= 30*second
                    delays = [(p.start-c.end)/second for c in calls
                              if c.role != role and 0 <= p.start-c.end <= 10*second]
                    recent = [c for c in calls if 0 <= u-c.end <= 120*second]
                    types = [shape(c) for c in recent if c.ok]
                    def share(c):
                        return (types.count(shape(c)) + .5)/(len(types)+1)
                    features = [
                        math.log((p.start-q.start)/second if known else 30), int(not known),
                        math.log((u-p.end)/second), math.log(max(.001, min(delays, default=10))),
                        int(not delays), math.log1p(sum(c.role == role and u-c.end <= 30*second for c in recent)),
                        math.log1p(sum(u-c.end <= 10*second for c in recent)), a.n,
                        math.log((u-a.start)/second), math.log(mean(a.gaps)/second), share(a), share(p),
                        int(shape(q) != shape(p)) if known else .5,
                        int(shape(a) == (5, 'R')), int(shape(p) == (5, 'R')),
                    ]
                    ops.append(dict(date=day, features=features, match=match,
                                    y=math.log((x.start-u)/second), x=x.row))
    data = ''.join('%d,%d,%d,%d,%d\n' % key for key in sorted(keys))
    digest = hashlib.sha256(data.encode('ascii')).hexdigest()
    print('forward keys', digest)
    if digest != 'ff448825d7f8a1becfbc53b8f15a1e0e86cfb145fd70f72e6dc5366585770bbb':
        raise ValueError('Forward opportunity ledger differs')
    return keys, ops


def main():
    import sys
    path = sys.argv[1]
    rows = load(path)
    dup = duplicates(rows)
    ops = build(rows, dup)
    dates = sorted({o["date"] for o in ops})
    n = len(ops)
    matched = sum(o["match"] for o in ops)
    base = fit(ops, None)
    full = fit(ops, "match")
    gains = by_date(ops)
    mean_gain = sum(gains.values()) / len(gains)
    gains_list = [gains[d] for d in dates]
    obs = abs(sum(gains_list))
    p = sum(1 for signs in product((1, -1), repeat=len(dates))
            if abs(sum(s * g for s, g in zip(signs, gains_list))) >= obs - 1e-15) / (2 ** len(dates))
    coef = full[0][len(ops[0]["features"]) + 1]
    mse_b = mse(predict(base, ops, None), ops)
    mse_f = mse(predict(full, ops, "match"), ops)
    print(f"opportunities {n} matched {int(matched)} dates {len(dates)}")
    for d in dates:
        print(f"date {d} n={sum(1 for o in ops if o['date'] == d)} gain={gains[d]:+.8f}")
    print(f"mean gain {mean_gain:+.8f} signflip p={p:.4f} coef {coef:+.6f}")
    print(f"in-sample MSE base {mse_b:.8f} full {mse_f:.8f}")

    keys, observed = forward(rows)
    forward_gains = by_date(observed)
    checks = [
        ("opportunities", n, 282),
        ("matched", int(matched), 143),
        ("dates", len(dates), 6),
        ("positive dates", sum(g > 0 for g in gains_list), 1),
        ("coef", coef, -0.064817),
        ("mean gain", mean_gain, -0.02869242),
        ("signflip p", p, 0.15625),
        ("MSE base", mse_b, 0.38969042),
        ("MSE full", mse_f, 0.38854062),
        ("refit without March 2", mean(by_date([o for o in ops if o['date'] != '20150302']).values()), 0.00082932),
        ("raw uncapped", mean(by_date(build(rows, dup, raw=True)).values()), -0.00943985),
        ("forward issued", len(keys), 1256),
        ("forward scored", len(observed), 598),
        ("forward matched", sum(o['match'] for o in observed), 292),
        ("distinct returns", len({o['x'] for o in observed}), 397),
        ("forward positive dates", sum(g > 0 for g in forward_gains.values()), 3),
        ("forward gain", mean(forward_gains.values()), -0.00159491),
    ]
    ok = True
    for name, got, want in checks:
        if isinstance(want, int):
            good = got == want
        else:
            good = abs(got - want) <= 5e-7
        print(("OK " if good else "MISMATCH ") + f"{name}: {got!r} vs {want!r}")
        ok &= good
    print("CHECK", "OK" if ok else "FAILED")
    if not ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
