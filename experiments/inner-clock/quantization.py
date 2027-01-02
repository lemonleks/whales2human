from __future__ import annotations

import csv
import hashlib
import math
import random
import sys
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from pathlib import Path

import numpy as np

EXPECTED_SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
SQRT_SCALE = 10**30
EPS_MS = Fraction(1)
NA = {"", "#N/A", "#N/A N/A", "#NA", "-1.#IND", "-1.#QNAN", "1.#IND", "1.#QNAN", "<NA>", "N/A", "NA", "NULL", "NaN", "n/a", "nan", "null"}


def frac_ms(text: str) -> Fraction:
    return Fraction(Decimal(text)) * 1000


def sqrt_interval(q: Fraction) -> tuple[Fraction, Fraction]:
    if q < 0:
        raise ValueError("negative square-root argument")
    if q == 0:
        return Fraction(0), Fraction(0)
    scaled = q.numerator * SQRT_SCALE * SQRT_SCALE // q.denominator
    floor = math.isqrt(scaled)
    exact = floor * floor * q.denominator == q.numerator * SQRT_SCALE * SQRT_SCALE
    return Fraction(floor, SQRT_SCALE), Fraction(floor if exact else floor + 1, SQRT_SCALE)


def corr_bounds(a: list[Fraction], b: list[Fraction]) -> tuple[Fraction, Fraction, bool]:
    if len(a) != len(b) or len(a) < 2:
        raise ValueError("correlation needs paired observations")
    n = len(a)
    ma = sum(a, Fraction(0)) / n
    mb = sum(b, Fraction(0)) / n
    u = [x - ma for x in a]
    v = [y - mb for y in b]
    xx = sum((x * x for x in u), Fraction(0))
    yy = sum((y * y for y in v), Fraction(0))
    xy = sum((x * y for x, y in zip(u, v)), Fraction(0))
    bx = 4 * sum(map(abs, u), Fraction(0)) + 4 * n
    by = 4 * sum(map(abs, v), Fraction(0)) + 4 * n
    bc = 4 * (sum(map(abs, u), Fraction(0)) + sum(map(abs, v), Fraction(0))) + 4 * n
    xlo, xhi = max(Fraction(0), xx - bx), xx + bx
    ylo, yhi = max(Fraction(0), yy - by), yy + by
    if xlo <= 0 or ylo <= 0:
        return Fraction(-1), Fraction(1), True
    nlo, nhi = xy - bc, xy + bc
    dlo = sqrt_interval(xlo * ylo)[0]
    dhi = sqrt_interval(xhi * yhi)[1]
    lo = nlo / (dhi if nlo >= 0 else dlo)
    hi = nhi / (dlo if nhi >= 0 else dhi)
    return max(Fraction(-1), lo), min(Fraction(1), hi), False


def corr_exact_inside(a: list[Fraction], b: list[Fraction], lo: Fraction, hi: Fraction) -> bool:
    """Compare rational bounds with an exact algebraic Pearson correlation."""
    n = len(a)
    ma = sum(a, Fraction(0)) / n
    mb = sum(b, Fraction(0)) / n
    u = [x - ma for x in a]
    v = [y - mb for y in b]
    xx = sum((x * x for x in u), Fraction(0))
    yy = sum((y * y for y in v), Fraction(0))
    xy = sum((x * y for x, y in zip(u, v)), Fraction(0))
    if xx <= 0 or yy <= 0:
        return lo == -1 and hi == 1
    den2 = xx * yy

    def lower_ok(q: Fraction) -> bool:
        if xy >= 0:
            return q <= 0 or q >= 0 and q * q * den2 <= xy * xy
        return q <= 0 and q * q * den2 >= xy * xy

    def upper_ok(q: Fraction) -> bool:
        if xy >= 0:
            return q >= 0 and q * q * den2 >= xy * xy
        return q >= 0 or q <= 0 and q * q * den2 <= xy * xy

    return lower_ok(lo) and upper_ok(hi)


def exact_corr_interval(a: list[Fraction], b: list[Fraction]) -> tuple[Fraction, Fraction]:
    n = len(a)
    u = [x - sum(a, Fraction(0)) / n for x in a]
    v = [y - sum(b, Fraction(0)) / n for y in b]
    xx = sum((x * x for x in u), Fraction(0))
    yy = sum((y * y for y in v), Fraction(0))
    xy = sum((x * y for x, y in zip(u, v)), Fraction(0))
    if xx <= 0 or yy <= 0:
        raise ValueError("exact-correlation test needs positive variances")
    den_lo, den_hi = sqrt_interval(xx * yy)
    if xy >= 0:
        return xy / den_hi, xy / den_lo
    return xy / den_lo, xy / den_hi


def pair_corr_matrix(x: np.ndarray) -> np.ndarray:
    return np.corrcoef(x.T)


def lag_bounds(x: list[list[Fraction]], lag: int) -> tuple[Fraction, Fraction, int]:
    width = len(x[0])
    pairs = [corr_bounds([r[j] for r in x], [r[j + lag] for r in x]) for j in range(width - lag)]
    return (sum((p[0] for p in pairs), Fraction(0)) / len(pairs),
            sum((p[1] for p in pairs), Fraction(0)) / len(pairs),
            sum(p[2] for p in pairs))


def lag_point(x: np.ndarray, lag: int) -> float:
    c = pair_corr_matrix(x)
    return float(np.diag(c, lag).mean())


def contrast_bounds(x: list[list[Fraction]], lag_a: int, lag_b: int) -> tuple[Fraction, Fraction, int]:
    a, b = lag_bounds(x, lag_a), lag_bounds(x, lag_b)
    return a[0] - b[1], a[1] - b[0], a[2] + b[2]


def add_weighted(bounds: list[tuple[int, tuple[Fraction, Fraction]]]) -> tuple[Fraction, Fraction]:
    total = sum(n for n, _ in bounds)
    return (sum((n * v[0] for n, v in bounds), Fraction(0)) / total,
            sum((n * v[1] for n, v in bounds), Fraction(0)) / total)


def read_groups(path: Path):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != EXPECTED_SHA:
        raise ValueError(f"unexpected S02 SHA-256: {digest}")
    candidates: dict[tuple, list[tuple[list[float], list[Fraction]]]] = defaultdict(list)
    excluded: Counter = Counter()
    excluded_date: Counter = Counter()
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        required = {"loc", "date", "clan_name", "coda_type", "nclicks"}
        if not required.issubset(reader.fieldnames or ()) or "ICI1" not in (reader.fieldnames or ()):
            raise ValueError("S02 columns differ from the pinned table")
        for row in reader:
            day = row.get("date", "")
            shown_day = day if day not in NA else "undated"
            if day in NA or len(day) != 10:
                excluded["date_length"] += 1
                excluded_date[(shown_day, "date_length")] += 1
                continue
            try:
                n = int(float(row["nclicks"]))
            except (ValueError, TypeError):
                excluded["click_count"] += 1
                excluded_date[(day, "click_count")] += 1
                continue
            if not 5 <= n <= 10:
                excluded["click_count"] += 1
                excluded_date[(day, "click_count")] += 1
                continue
            try:
                raw = [row[f"ICI{k}"] for k in range(1, n)]
                fvals = [float(s) for s in raw]
                evals = [frac_ms(s) for s in raw]
                if not all(math.isfinite(v) and v > 0 for v in fvals):
                    raise ValueError
            except (ValueError, TypeError, KeyError, InvalidOperation, ZeroDivisionError):
                excluded["invalid_gap_row"] += 1
                excluded_date[(day, "invalid_gap_row")] += 1
                continue
            key = tuple(None if row.get(k, "") in NA else row.get(k) for k in ("loc", "date", "clan_name", "coda_type")) + (n,)
            candidates[key].append((fvals, evals))

    groups = []
    for key, rows in candidates.items():
        arr = np.asarray([x for x, _ in rows], dtype=float)
        med = np.median(arr, axis=0)
        keep_idx = [i for i, x in enumerate(arr) if bool(np.all(np.abs(x / med - 1) <= .5))]
        ntrim = len(rows) - len(keep_idx)
        if ntrim:
            excluded["median_outlier"] += ntrim
            excluded_date[(key[1], "median_outlier")] += ntrim
        if not keep_idx:
            continue
        arr = arr[keep_idx]
        exact = [rows[i][1] for i in keep_idx]
        n_keep = len(arr)
        if n_keep < 8:
            excluded["group_under_8"] += n_keep
            excluded_date[(key[1], "group_under_8")] += n_keep
            continue
        if not bool((np.std(arr, axis=0, ddof=1) > 0).all()):
            excluded["constant_position"] += n_keep
            excluded_date[(key[1], "constant_position")] += n_keep
            continue
        means = np.mean(arr, axis=0)
        if arr.shape[1] < 6 or float(np.max(means) / np.min(means)) >= 1.3:
            excluded["not_long_even"] += n_keep
            excluded_date[(key[1], "not_long_even")] += n_keep
            continue
        groups.append({"key": key, "n": n_keep, "float": arr, "exact": exact})
    return groups, excluded, excluded_date


def score(path: Path) -> None:
    groups, excluded, excluded_date = read_groups(path)
    if not groups:
        raise ValueError("no eligible long-even groups")
    by_date = defaultdict(list)
    for g in groups:
        by_date[g["key"][1]].append(g)
    dates = sorted(by_date)
    contrasts = {"lag1-lag5": [], "lag1-lag2": []}
    point = {"lag1-lag5": [], "lag1-lag2": []}
    date_bounds = {}
    for day in dates:
        gs = by_date[day]
        for name, lag in (("lag1-lag5", 5), ("lag1-lag2", 2)):
            group_bounds = [contrast_bounds(g["exact"], 1, lag) for g in gs]
            weighted = add_weighted([(g["n"], b[:2]) for g, b in zip(gs, group_bounds)])
            uncertain_denominators = sum(b[2] for b in group_bounds)
            date_bounds[(day, name)] = weighted
            date_bounds[(day, name, "uncertain")] = uncertain_denominators
            dpoint = sum(g["n"] * (lag_point(g["float"], 1) - lag_point(g["float"], lag)) for g in gs) / sum(g["n"] for g in gs)
            point[name].append(dpoint)
            contrasts[name].append(weighted)
    print(f"input sha256 {EXPECTED_SHA}")
    print(f"eligible groups {len(groups)}; calls {sum(g['n'] for g in groups)}; dates {len(dates)}")
    for reason, count in sorted(excluded.items()):
        print(f"excluded {reason}: {count}")
    for name in contrasts:
        farther = 5 if name == "lag1-lag5" else 2
        lo = sum((b[0] for b in contrasts[name]), Fraction(0)) / len(dates)
        hi = sum((b[1] for b in contrasts[name]), Fraction(0)) / len(dates)
        est = sum(point[name]) / len(dates)
        terms = sum((len(g["exact"][0]) - 1) + (len(g["exact"][0]) - farther) for g in groups)
        omit_lo = []
        omit_hi = []
        for i in range(len(dates)):
            remain = contrasts[name][:i] + contrasts[name][i + 1:]
            omit_lo.append(sum((b[0] for b in remain), Fraction(0)) / len(remain))
            omit_hi.append(sum((b[1] for b in remain), Fraction(0)) / len(remain))
        print(f"{name}: point {est:+.8f}; certified [{float(lo):+.8f}, {float(hi):+.8f}]")
        print(f"  pair correlations without a certified positive denominator: {sum(date_bounds[(d, name, 'uncertain')] for d in dates)}/{terms}")
        print(f"  leave-one-date-out lower range [{float(min(omit_lo)):+.8f}, {float(max(omit_lo)):+.8f}]; upper range [{float(min(omit_hi)):+.8f}, {float(max(omit_hi)):+.8f}]")
    for day in dates:
        print(f"date {day}: lag1-lag5 [{float(date_bounds[(day, 'lag1-lag5')][0]):+.8f}, {float(date_bounds[(day, 'lag1-lag5')][1]):+.8f}]; lag1-lag2 [{float(date_bounds[(day, 'lag1-lag2')][0]):+.8f}, {float(date_bounds[(day, 'lag1-lag2')][1]):+.8f}]")
    for (day, reason), count in sorted(excluded_date.items()):
        if count:
            print(f"excluded on {day} {reason}: {count}")


def self_test() -> None:
    a = [Fraction(0), Fraction(100), Fraction(300), Fraction(500)]
    b = [Fraction(550), Fraction(330), Fraction(100), Fraction(0)]
    lo, hi, uncertain = corr_bounds(a, b)
    assert not uncertain and corr_exact_inside(a, b, lo, hi)
    for bits in range(2**8):
        aa, bb = [], []
        for i in range(4):
            aa.append(a[i] + (EPS_MS if bits & (1 << i) else -EPS_MS))
            bb.append(b[i] + (EPS_MS if bits & (1 << (i + 4)) else -EPS_MS))
        assert corr_exact_inside(aa, bb, lo, hi), ("corner", bits)
    rng = random.Random(1374)
    for _ in range(1000):
        aa = [a[i] + Fraction(rng.randrange(0, 2_000_001), 1_000_000) - 1 for i in range(4)]
        bb = [b[i] + Fraction(rng.randrange(0, 2_000_001), 1_000_000) - 1 for i in range(4)]
        assert corr_exact_inside(aa, bb, lo, hi)
    flat = [Fraction(1000), Fraction(1000), Fraction(1000), Fraction(1000)]
    assert corr_bounds(flat, b) == (Fraction(-1), Fraction(1), True)
    near = [Fraction(1000), Fraction(1000) + Fraction(1, 100), Fraction(1000) + Fraction(2, 100), Fraction(1000) + Fraction(3, 100)]
    assert corr_bounds(near, b) == (Fraction(-1), Fraction(1), True)
    other_a = [Fraction(20), Fraction(130), Fraction(290), Fraction(510)]
    other_b = [Fraction(0), Fraction(120), Fraction(310), Fraction(520)]
    lo2, hi2, uncertain2 = corr_bounds(other_a, other_b)
    agglo = (2 * lo + 3 * lo2) / 5
    agghi = (2 * hi + 3 * hi2) / 5
    true1 = exact_corr_interval(a, b)
    true2 = exact_corr_interval(other_a, other_b)
    true_agglo = (2 * true1[0] + 3 * true2[0]) / 5
    true_agghi = (2 * true1[1] + 3 * true2[1]) / 5
    assert not uncertain2 and corr_exact_inside(a, b, lo, hi) and corr_exact_inside(other_a, other_b, lo2, hi2)
    assert agglo <= true_agglo <= true_agghi <= agghi
    print("self-test passed: exact enclosure, 256 corners, 1000 interiors, denominator fallback, weighted bounds")


def main(argv: list[str]) -> None:
    if argv == ["--self-test"]:
        self_test()
    elif len(argv) == 1:
        score(Path(argv[0]))
    else:
        raise SystemExit("usage: quantization.py S02.csv | --self-test")


if __name__ == "__main__":
    main(sys.argv[1:])
