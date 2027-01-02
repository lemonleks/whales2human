"""Analyze pairwise bearing-shift coordination of separated neighbours after T-4258 rapid runs.

Standard library only (Python 3.11+). Strictly implements experiments/buzz-pair-coordination/plan.md.
Run from repository root:
    python3 -I experiments/buzz-pair-coordination/analyze.py
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import math
import random
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from fractions import Fraction
from pathlib import Path
from runpy import run_path
as_published = run_path(str(Path(__file__).resolve().parents[2] / 'tools/as_published.py'))['as_published']

ROOT = Path(__file__).resolve().parents[2]
OUT_SUMMARY = Path(__file__).resolve().parent / "summary.txt"

EXPECTED_SHA256 = {
    "experiments/turn-to-hunter/minutes.csv": "4aace657af55a490e94b0aa9767f7eb5203352ba5b83f72771f0da766f43cad3",
    "experiments/whale-minutes/days.csv": "9a61e5c85bd87e064be5030c5e51b713e939624bb27d5ac643f7237a7854d308",
    "tools/known-faults.csv": "ed537ed2999cc279830cafca421fe6d26ceda0210f13296c2ba57771d68d4049",
}

BLAKE_RECORDERS = frozenset({"BLE2018-384", "BLE2019-705"})
BOOT_REPS = 10_000
SHUF_REPS = 2_000

SEEDS = {
    "primary_bc": 20261231,
    "event_locked": 20261232,
    "both_toward": 20261233,
    "both_away": 20261234,
    "both_rev": 20261235,
    "firm_bc": 20261236,
    "silent_calm": 20261237,
    "buzz_silent": 20261238,
    "sep30": 20261239,
    "sep0": 20261240,
    "week7": 20261241,
    "no_hum": 20261242,
    "nonzero_delta": 20261243,
    "rsym_raw": 20261244,
    "rsym_clip": 20261245,
    "unpaired_boot": 20261246,
    "event_shuffle": 2026123101,
}


@dataclass(frozen=True)
class Row:
    row_id: int
    what: str
    recorder: str
    recording: str
    day: str
    second_raw: str
    a_raw: str
    b: Fraction
    before: Fraction
    after: Fraction
    delta: Fraction
    rev: int
    both_say_buzz: str
    a_stops: str
    first_heard: str

    @property
    def event_key(self) -> tuple[str, str, str, str, str]:
        return (self.what, self.recorder, self.recording, self.second_raw, self.a_raw)


def verify_and_read_csv(rel_path: str) -> list[dict[str, str]]:
    path = as_published(ROOT / rel_path, EXPECTED_SHA256[rel_path])
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    expected = EXPECTED_SHA256[rel_path]
    if digest != expected:
        raise ValueError(f"SHA-256 mismatch for {rel_path}: got {digest}, expected {expected}")
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def parse_exact_decimal(text: str, field: str, row_id: int) -> Fraction:
    s = text.strip()
    if not s:
        raise ValueError(f"Empty {field} at row {row_id}")
    val = float(s)
    if not math.isfinite(val):
        raise ValueError(f"Non-finite {field}={text!r} at row {row_id}")
    return Fraction(s)


def circ_sep(b1: Fraction, b2: Fraction) -> Fraction:
    raw = abs(b1 - b2) % Fraction(360)
    return min(raw, Fraction(360) - raw)


def build_stretches(sorted_dates: list[str], gap: int) -> dict[str, str]:
    mapping: dict[str, str] = {}
    prev: date | None = None
    start = ""
    for d in sorted_dates:
        cur = date.fromisoformat(d)
        if prev is None or (cur - prev).days > gap:
            start = d
        mapping[d] = start
        prev = cur
    return mapping


def frac_mean(values: list[Fraction]) -> Fraction:
    return sum(values, Fraction(0)) / len(values)


def linear_quantile(sorted_vals: list[float], q: float) -> float:
    m = len(sorted_vals)
    pos = q * (m - 1)
    lo = math.floor(pos)
    hi = math.ceil(pos)
    return sorted_vals[lo] + (pos - lo) * (sorted_vals[hi] - sorted_vals[lo])


def exact_sign_flip(diffs: list[Fraction]) -> tuple[Fraction, Fraction]:
    """Exact paired sign-flip test for n <= 20 using scaled integer arithmetic."""
    n = len(diffs)
    if n > 20:
        raise ValueError(f"Exact sign-flip enumeration expects n <= 20, got {n}")
    denom_lcm = 1
    for d in diffs:
        denom_lcm = math.lcm(denom_lcm, d.denominator)
    scaled = [int(d * denom_lcm) for d in diffs]
    obs = sum(scaled)
    abs_obs = abs(obs)
    sums = [0]
    for v in scaled:
        sums = [s + v for s in sums] + [s - v for s in sums]
    total = 1 << n
    ge_one = sum(1 for s in sums if s >= obs)
    ge_two = sum(1 for s in sums if abs(s) >= abs_obs)
    return Fraction(ge_one, total), Fraction(ge_two, total)


def paired_bootstrap_ci(diffs: list[Fraction], seed: int, reps: int = BOOT_REPS) -> tuple[float, float]:
    n = len(diffs)
    denom_lcm = 1
    for d in diffs:
        denom_lcm = math.lcm(denom_lcm, d.denominator)
    scaled = [int(d * denom_lcm) for d in diffs]
    rng = random.Random(seed)
    scale_div = float(n * denom_lcm)
    means: list[float] = []
    for _ in range(reps):
        s = 0
        for _ in range(n):
            s += scaled[rng.randrange(n)]
        means.append(s / scale_div)
    means.sort()
    return linear_quantile(means, 0.025), linear_quantile(means, 0.975)


def unpaired_bootstrap_ci(
    vals1: list[Fraction],
    vals2: list[Fraction],
    seed: int,
    reps: int = BOOT_REPS,
) -> tuple[float, float]:
    """Unpaired stretch-level bootstrap 95% CI for mean(vals1) - mean(vals2)."""
    n1, n2 = len(vals1), len(vals2)
    lcm1 = 1
    for v in vals1:
        lcm1 = math.lcm(lcm1, v.denominator)
    lcm2 = 1
    for v in vals2:
        lcm2 = math.lcm(lcm2, v.denominator)
    s1 = [int(v * lcm1) for v in vals1]
    s2 = [int(v * lcm2) for v in vals2]
    div1 = float(n1 * lcm1)
    div2 = float(n2 * lcm2)
    rng = random.Random(seed)
    diffs: list[float] = []
    for _ in range(reps):
        m1 = sum(s1[rng.randrange(n1)] for _ in range(n1)) / div1
        m2 = sum(s2[rng.randrange(n2)] for _ in range(n2)) / div2
        diffs.append(m1 - m2)
    diffs.sort()
    return linear_quantile(diffs, 0.025), linear_quantile(diffs, 0.975)


def unpaired_loso_range(
    map1: dict[str, Fraction],
    map2: dict[str, Fraction],
) -> tuple[Fraction, Fraction]:
    """Leave-one-stretch-out range omitting each stretch in the union of both arms."""
    union_stretches = sorted(set(map1) | set(map2))
    omitted: list[Fraction] = []
    for drop in union_stretches:
        v1 = [v for k, v in map1.items() if k != drop]
        v2 = [v for k, v in map2.items() if k != drop]
        omitted.append(frac_mean(v1) - frac_mean(v2))
    return min(omitted), max(omitted)


def exact_r_sym_stats(
    pairs: list[tuple[Row, Row]],
    clip_limit: Fraction | None = None,
) -> tuple[int, Fraction, Fraction, Fraction]:
    """Exact sufficient statistics (count, sum(x+y), sum(x^2+y^2), sum(x*y)) for double-entry r_sym."""
    cnt = 0
    s_sum = Fraction(0)
    s_sq = Fraction(0)
    s_prod = Fraction(0)
    for b, c in pairs:
        db = b.delta
        dc = c.delta
        if clip_limit is not None:
            if db > clip_limit:
                db = clip_limit
            elif db < -clip_limit:
                db = -clip_limit
            if dc > clip_limit:
                dc = clip_limit
            elif dc < -clip_limit:
                dc = -clip_limit
        cnt += 1
        s_sum += db + dc
        s_sq += db * db + dc * dc
        s_prod += db * dc
    return cnt, s_sum, s_sq, s_prod


def r_sym_from_exact_stats(cnt: int, s_sum: Fraction, s_sq: Fraction, s_prod: Fraction) -> Fraction:
    if cnt == 0:
        raise ValueError("Empty pairs in r_sym_from_exact_stats")
    mu = s_sum / (2 * cnt)
    var = s_sq / (2 * cnt) - mu * mu
    if var <= 0:
        raise ValueError("Zero variance in r_sym_from_exact_stats")
    cov = s_prod / cnt - mu * mu
    return cov / var


def r_sym_sign_flip_and_loso(
    buzz_by_stretch: dict[str, list[tuple[Row, Row]]],
    calm_by_stretch: dict[str, list[tuple[Row, Row]]],
    shared_stretches: list[str],
    clip_limit: Fraction | None = None,
) -> tuple[Fraction, Fraction, float, float]:
    """Exact paired arm-swap sign-flip p-values (2^n) and LOSO range for r_sym(buzz) - r_sym(calm)."""
    n = len(shared_stretches)
    b_stats = [exact_r_sym_stats(buzz_by_stretch[s], clip_limit) for s in shared_stretches]
    c_stats = [exact_r_sym_stats(calm_by_stretch[s], clip_limit) for s in shared_stretches]

    # Scale exact Fractions to integers for fast exact 2^n enumeration
    def scale_stats(stats_list: list[tuple[int, Fraction, Fraction, Fraction]], denom: int) -> list[tuple[int, int, int, int]]:
        d2 = denom * denom
        return [(cnt, int(s1 * denom), int(s2 * d2), int(sp * d2)) for cnt, s1, s2, sp in stats_list]

    # Find common denominator of all deltas (10 or 100 in practice)
    base_denom = 1
    for s in shared_stretches:
        for b, c in buzz_by_stretch[s] + calm_by_stretch[s]:
            base_denom = math.lcm(base_denom, b.delta.denominator, c.delta.denominator)
    bs = scale_stats(b_stats, base_denom)
    cs = scale_stats(c_stats, base_denom)

    def r_exact_int(cnt: int, s1: int, s2: int, sp: int) -> Fraction:
        # 4*cnt^2 * cov = 4*cnt*sp - s1^2 ; 4*cnt^2 * var = 2*cnt*s2 - s1^2
        num = 4 * cnt * sp - s1 * s1
        den = 2 * cnt * s2 - s1 * s1
        return Fraction(num, den)

    tot_b = [sum(x[i] for x in bs) for i in range(4)]
    tot_c = [sum(x[i] for x in cs) for i in range(4)]
    obs_diff = r_exact_int(*tot_b) - r_exact_int(*tot_c)
    abs_obs = abs(obs_diff)

    # LOSO over the 13 shared stretches
    loso_diffs: list[float] = []
    for k in range(n):
        rb_k = r_exact_int(*(tot_b[i] - bs[k][i] for i in range(4)))
        rc_k = r_exact_int(*(tot_c[i] - cs[k][i] for i in range(4)))
        loso_diffs.append(float(rb_k - rc_k))

    # Exact 2^n paired arm-swap enumeration
    ge_one = 0
    ge_two = 0
    total_masks = 1 << n
    for mask in range(total_masks):
        a_cnt = a_s1 = a_s2 = a_sp = 0
        b_cnt = b_s1 = b_s2 = b_sp = 0
        for k in range(n):
            if (mask >> k) & 1:
                x, y = bs[k], cs[k]
            else:
                x, y = cs[k], bs[k]
            a_cnt += x[0]
            a_s1 += x[1]
            a_s2 += x[2]
            a_sp += x[3]
            b_cnt += y[0]
            b_s1 += y[1]
            b_s2 += y[2]
            b_sp += y[3]
        d_mask = r_exact_int(a_cnt, a_s1, a_s2, a_sp) - r_exact_int(b_cnt, b_s1, b_s2, b_sp)
        if d_mask >= obs_diff:
            ge_one += 1
        if abs(d_mask) >= abs_obs:
            ge_two += 1

    return Fraction(ge_one, total_masks), Fraction(ge_two, total_masks), min(loso_diffs), max(loso_diffs)


def loso_range(diffs: list[Fraction]) -> tuple[Fraction, Fraction]:
    n = len(diffs)
    total = sum(diffs, Fraction(0))
    omitted = [(total - d) / (n - 1) for d in diffs]
    return min(omitted), max(omitted)


def pair_metric_same_sign(b: Row, c: Row) -> Fraction:
    return Fraction(1) if b.delta * c.delta > 0 else Fraction(0)


def pair_metric_both_toward(b: Row, c: Row) -> Fraction:
    return Fraction(1) if (b.delta > 0 and c.delta > 0) else Fraction(0)


def pair_metric_both_away(b: Row, c: Row) -> Fraction:
    return Fraction(1) if (b.delta < 0 and c.delta < 0) else Fraction(0)


def pair_metric_both_rev(b: Row, c: Row) -> Fraction:
    return Fraction(1) if (b.rev == 1 and c.rev == 1) else Fraction(0)


def build_event_pairs(
    rows: list[Row],
    min_sep: Fraction,
    exclude_zero_delta: bool = False,
) -> dict[tuple[str, str, str, str, str], tuple[list[Row], list[tuple[Row, Row]]]]:
    by_event: dict[tuple[str, str, str, str, str], list[Row]] = defaultdict(list)
    for r in rows:
        by_event[r.event_key].append(r)
    result: dict[tuple[str, str, str, str, str], tuple[list[Row], list[tuple[Row, Row]]]] = {}
    for key, ev_rows in by_event.items():
        ev_rows.sort(key=lambda r: r.row_id)
        pairs: list[tuple[Row, Row]] = []
        m = len(ev_rows)
        for i in range(m):
            for j in range(i + 1, m):
                rb, rc = ev_rows[i], ev_rows[j]
                if circ_sep(rb.b, rc.b) < min_sep:
                    continue
                if exclude_zero_delta and (rb.delta == 0 or rc.delta == 0):
                    continue
                pairs.append((rb, rc))
        if pairs:
            result[key] = (ev_rows, pairs)
    return result


def aggregate_arm(
    event_pairs: dict[tuple[str, str, str, str, str], tuple[list[Row], list[tuple[Row, Row]]]],
    stretch_map: dict[str, str],
    metric_fn,
) -> tuple[dict[str, Fraction], dict[str, Fraction], int, int]:
    """Return (stretch_scores, date_scores, n_events, n_pairs)."""
    by_date: dict[str, list[Fraction]] = defaultdict(list)
    n_events = 0
    n_pairs = 0
    for key, (_, pairs) in event_pairs.items():
        day = key[2][:8]
        ev_score = frac_mean([metric_fn(b, c) for b, c in pairs])
        by_date[day].append(ev_score)
        n_events += 1
        n_pairs += len(pairs)
    date_scores = {d: frac_mean(vals) for d, vals in by_date.items()}
    by_stretch: dict[str, list[Fraction]] = defaultdict(list)
    for d, val in date_scores.items():
        by_stretch[stretch_map[d]].append(val)
    stretch_scores = {s: frac_mean(vals) for s, vals in by_stretch.items()}
    return stretch_scores, date_scores, n_events, n_pairs


@dataclass
class ContrastResult:
    name: str
    n_stretches: int
    n_events_1: int
    n_pairs_1: int
    n_events_2: int
    n_pairs_2: int
    mean_1: Fraction
    mean_2: Fraction
    diff: Fraction
    ci_lo: float
    ci_hi: float
    p_flip_1s: Fraction
    p_flip_2s: Fraction
    loso_lo: Fraction
    loso_hi: Fraction
    stretches: list[str]
    stretch_vals: dict[str, tuple[Fraction, Fraction, Fraction]]


def paired_contrast(
    name: str,
    s1: dict[str, Fraction],
    s2: dict[str, Fraction],
    ev1: int,
    p1: int,
    ev2: int,
    p2: int,
    seed: int,
) -> ContrastResult:
    shared = sorted(set(s1) & set(s2))
    v1 = [s1[s] for s in shared]
    v2 = [s2[s] for s in shared]
    diffs = [s1[s] - s2[s] for s in shared]
    m1 = frac_mean(v1)
    m2 = frac_mean(v2)
    diff = frac_mean(diffs)
    ci_lo, ci_hi = paired_bootstrap_ci(diffs, seed)
    p1s, p2s = exact_sign_flip(diffs)
    lo_min, lo_max = loso_range(diffs)
    detail = {s: (s1[s], s2[s], s1[s] - s2[s]) for s in shared}
    return ContrastResult(
        name=name,
        n_stretches=len(shared),
        n_events_1=ev1,
        n_pairs_1=p1,
        n_events_2=ev2,
        n_pairs_2=p2,
        mean_1=m1,
        mean_2=m2,
        diff=diff,
        ci_lo=ci_lo,
        ci_hi=ci_hi,
        p_flip_1s=p1s,
        p_flip_2s=p2s,
        loso_lo=lo_min,
        loso_hi=lo_max,
        stretches=shared,
        stretch_vals=detail,
    )


def compute_r_sym(pairs: list[tuple[Row, Row]], clip_limit: float | None = None) -> tuple[float, bool]:
    if not pairs:
        return 0.0, False
    xs: list[float] = []
    ys: list[float] = []
    for b, c in pairs:
        db = float(b.delta)
        dc = float(c.delta)
        if clip_limit is not None:
            db = max(-clip_limit, min(clip_limit, db))
            dc = max(-clip_limit, min(clip_limit, dc))
        xs.append(db)
        ys.append(dc)
    n = len(xs)
    mu = (sum(xs) + sum(ys)) / (2.0 * n)
    var = sum((x - mu) ** 2 + (y - mu) ** 2 for x, y in zip(xs, ys)) / (2.0 * n)
    if var == 0.0:
        return 0.0, False
    cov = sum((x - mu) * (y - mu) for x, y in zip(xs, ys)) / n
    return cov / var, True


def bootstrap_r_sym_diff(
    buzz_by_stretch: dict[str, list[tuple[Row, Row]]],
    calm_by_stretch: dict[str, list[tuple[Row, Row]]],
    shared_stretches: list[str],
    seed: int,
    clip_limit: float | None = None,
    reps: int = BOOT_REPS,
) -> tuple[float, float, float, float, float, int]:
    obs_b_pairs = [p for s in shared_stretches for p in buzz_by_stretch[s]]
    obs_c_pairs = [p for s in shared_stretches for p in calm_by_stretch[s]]
    rb, ok_b = compute_r_sym(obs_b_pairs, clip_limit)
    rc, ok_c = compute_r_sym(obs_c_pairs, clip_limit)
    if not (ok_b and ok_c):
        raise ValueError("Degenerate variance in observed r_sym")
    obs_diff = rb - rc
    rng = random.Random(seed)
    n = len(shared_stretches)
    # Pre-extract per-stretch (dx, dy) lists for speed
    b_vals: list[list[tuple[float, float]]] = []
    c_vals: list[list[tuple[float, float]]] = []
    for s in shared_stretches:
        bl = []
        for b, c in buzz_by_stretch[s]:
            db, dc = float(b.delta), float(c.delta)
            if clip_limit is not None:
                db = max(-clip_limit, min(clip_limit, db))
                dc = max(-clip_limit, min(clip_limit, dc))
            bl.append((db, dc))
        b_vals.append(bl)
        cl = []
        for b, c in calm_by_stretch[s]:
            db, dc = float(b.delta), float(c.delta)
            if clip_limit is not None:
                db = max(-clip_limit, min(clip_limit, db))
                dc = max(-clip_limit, min(clip_limit, dc))
            cl.append((db, dc))
        c_vals.append(cl)

    def r_from_idx(idx_list: list[int], table: list[list[tuple[float, float]]]) -> tuple[float, bool]:
        s_sum = 0.0
        s_sq = 0.0
        s_prod = 0.0
        cnt = 0
        for idx in idx_list:
            for x, y in table[idx]:
                s_sum += x + y
                s_sq += x * x + y * y
                s_prod += x * y
                cnt += 1
        if cnt == 0:
            return 0.0, False
        mu = s_sum / (2.0 * cnt)
        var = s_sq / (2.0 * cnt) - mu * mu
        if var <= 0.0:
            return 0.0, False
        cov = s_prod / cnt - mu * mu
        return cov / var, True

    diffs: list[float] = []
    for _ in range(reps):
        drawn = [rng.randrange(n) for _ in range(n)]
        r1, ok1 = r_from_idx(drawn, b_vals)
        r2, ok2 = r_from_idx(drawn, c_vals)
        if ok1 and ok2:
            diffs.append(r1 - r2)
    diffs.sort()
    ci_lo = linear_quantile(diffs, 0.025)
    ci_hi = linear_quantile(diffs, 0.975)
    return rb, rc, obs_diff, ci_lo, ci_hi, len(diffs)


def run_event_locked(
    buzz_event_pairs: dict[tuple[str, str, str, str, str], tuple[list[Row], list[tuple[Row, Row]]]],
    stretch_map: dict[str, str],
    min_sep: Fraction,
) -> dict[str, object]:
    by_stratum: dict[tuple[str, str], list[tuple[tuple[str, str, str, str, str], list[Row], list[tuple[Row, Row]]]]] = defaultdict(list)
    for key, (ev_rows, pairs) in sorted(buzz_event_pairs.items()):
        rec = key[1]
        st = stretch_map[key[2][:8]]
        by_stratum[(rec, st)].append((key, ev_rows, pairs))

    eligible_items: list[tuple[tuple[str, str, str, str, str], str, str, Row, Row, list[Row], list[Row]]] = []
    for (rec, st), stratum_events in sorted(by_stratum.items()):
        if len(stratum_events) < 2:
            continue
        for key, _, pairs in stratum_events:
            other_rows = [r for k2, rows2, _ in stratum_events if k2 != key for r in rows2]
            other_rows.sort(key=lambda r: r.row_id)
            day = key[2][:8]
            for rb, rc in pairs:
                cands_b = [o for o in other_rows if circ_sep(rb.b, o.b) >= min_sep]
                cands_c = [o for o in other_rows if circ_sep(rc.b, o.b) >= min_sep]
                if cands_b and cands_c:
                    eligible_items.append((key, day, st, rb, rc, cands_b, cands_c))

    # Canonical order specified in plan.md: (event_key, row_id_B, row_id_C)
    eligible_items.sort(key=lambda item: (item[0], item[3].row_id, item[4].row_id))

    # Hierarchical aggregation of observed and exact symmetric cross-event expectation
    obs_by_event: dict[tuple[str, str, str, str, str], list[Fraction]] = defaultdict(list)
    null_by_event: dict[tuple[str, str, str, str, str], list[Fraction]] = defaultdict(list)
    event_day: dict[tuple[str, str, str, str, str], str] = {}
    for key, day, _, rb, rc, cb, cc in eligible_items:
        event_day[key] = day
        obs_by_event[key].append(pair_metric_same_sign(rb, rc))
        eb = frac_mean([pair_metric_same_sign(rb, o) for o in cb])
        ec = frac_mean([pair_metric_same_sign(rc, o) for o in cc])
        null_by_event[key].append((eb + ec) / 2)

    obs_by_date: dict[str, list[Fraction]] = defaultdict(list)
    null_by_date: dict[str, list[Fraction]] = defaultdict(list)
    for key in sorted(obs_by_event):
        day = event_day[key]
        obs_by_date[day].append(frac_mean(obs_by_event[key]))
        null_by_date[day].append(frac_mean(null_by_event[key]))

    obs_by_stretch: dict[str, list[Fraction]] = defaultdict(list)
    null_by_stretch: dict[str, list[Fraction]] = defaultdict(list)
    for day in sorted(obs_by_date):
        st = stretch_map[day]
        obs_by_stretch[st].append(frac_mean(obs_by_date[day]))
        null_by_stretch[st].append(frac_mean(null_by_date[day]))

    stretches = sorted(obs_by_stretch)
    s_obs = {s: frac_mean(obs_by_stretch[s]) for s in stretches}
    s_null = {s: frac_mean(null_by_stretch[s]) for s in stretches}
    diffs = [s_obs[s] - s_null[s] for s in stretches]

    obs_mean = frac_mean([s_obs[s] for s in stretches])
    null_mean = frac_mean([s_null[s] for s in stretches])
    excess_mean = frac_mean(diffs)
    ci_lo, ci_hi = paired_bootstrap_ci(diffs, SEEDS["event_locked"])
    p_flip_1s, p_flip_2s = exact_sign_flip(diffs)
    lo_min, lo_max = loso_range(diffs)

    # Exact linear hierarchical weights for bit-exact Monte Carlo event shuffle
    n_s = len(stretches)
    dates_in_stretch = {s: len(obs_by_stretch[s]) for s in stretches}
    events_in_date = {d: len(obs_by_date[d]) for d in obs_by_date}
    pairs_in_event = {k: len(obs_by_event[k]) for k in obs_by_event}

    weights_frac: list[Fraction] = []
    denom_lcm = obs_mean.denominator
    for key, day, st, _, _, _, _ in eligible_items:
        w = Fraction(1, n_s * dates_in_stretch[st] * events_in_date[day] * pairs_in_event[key])
        weights_frac.append(w)
        denom_lcm = math.lcm(denom_lcm, w.denominator)

    weights_int = [int(w * denom_lcm) for w in weights_frac]
    obs_scaled_2l = int(obs_mean * 2 * denom_lcm)

    # Precompute integer outcomes (0 or 1) for every candidate for fast exact MC
    mc_spec: list[tuple[int, list[int], list[int]]] = []
    check_obs_2l = 0
    for idx, (_, _, _, rb, rc, cb, cc) in enumerate(eligible_items):
        w_int = weights_int[idx]
        check_obs_2l += 2 * w_int * int(pair_metric_same_sign(rb, rc))
        s_cb = [1 if rb.delta * o.delta > 0 else 0 for o in cb]
        s_cc = [1 if rc.delta * o.delta > 0 else 0 for o in cc]
        mc_spec.append((w_int, s_cb, s_cc))
    if check_obs_2l != obs_scaled_2l:
        raise AssertionError("Hierarchical linear weight check failed")

    rng = random.Random(SEEDS["event_shuffle"])
    shuf_nums: list[int] = []
    ge_count = 0
    for _ in range(SHUF_REPS):
        acc = 0
        for w_int, s_cb, s_cc in mc_spec:
            acc += w_int * (rng.choice(s_cb) + rng.choice(s_cc))
        shuf_nums.append(acc)
        if acc >= obs_scaled_2l:
            ge_count += 1

    scale_2l = float(2 * denom_lcm)
    shuf_means = sorted(x / scale_2l for x in shuf_nums)
    shuf_mean_avg = sum(shuf_nums) / (SHUF_REPS * scale_2l)
    shuf_lo = linear_quantile(shuf_means, 0.025)
    shuf_hi = linear_quantile(shuf_means, 0.975)
    p_shuf = Fraction(1 + ge_count, SHUF_REPS + 1)

    return {
        "n_pairs": len(eligible_items),
        "n_events": len(obs_by_event),
        "n_dates": len(obs_by_date),
        "n_stretches": n_s,
        "stretches": stretches,
        "s_obs": s_obs,
        "s_null": s_null,
        "obs_mean": obs_mean,
        "null_mean": null_mean,
        "excess_mean": excess_mean,
        "ci_lo": ci_lo,
        "ci_hi": ci_hi,
        "p_flip_1s": p_flip_1s,
        "p_flip_2s": p_flip_2s,
        "loso_lo": lo_min,
        "loso_hi": lo_max,
        "shuf_mean": shuf_mean_avg,
        "shuf_lo": shuf_lo,
        "shuf_hi": shuf_hi,
        "shuf_ge": ge_count,
        "p_shuf": p_shuf,
    }


def fmt_pp(val: float | Fraction) -> str:
    return f"{float(val) * 100.0:+6.2f}"


def fmt_pct(val: float | Fraction) -> str:
    return f"{float(val) * 100.0:6.2f}%"


def run_analysis() -> str:
    verify_and_read_csv("tools/known-faults.csv")
    days_raw = verify_and_read_csv("experiments/whale-minutes/days.csv")
    minutes_raw = verify_and_read_csv("experiments/turn-to-hunter/minutes.csv")

    sperm_days = {(r["recorder"], r["day"]) for r in days_raw if r["kind"] == "sperm"}

    excluded = Counter()
    all_ble_dates: set[str] = set()
    retained: list[Row] = []

    for row_id, r in enumerate(minutes_raw, 1):
        rec = r["recorder"]
        day = r["recording"][:8]
        if rec not in BLAKE_RECORDERS:
            excluded["other_site"] += 1
            continue
        all_ble_dates.add(day)
        if (rec, day) not in sperm_days:
            excluded["day_screen"] += 1
            continue
        # Validate exact decimal fields
        parse_exact_decimal(r["second"], "second", row_id)
        parse_exact_decimal(r["a"], "a", row_id)
        b_val = parse_exact_decimal(r["b"], "b", row_id)
        before_val = parse_exact_decimal(r["before"], "before", row_id)
        after_val = parse_exact_decimal(r["after"], "after", row_id)
        delta_val = after_val - before_val
        rev_val = 1 if before_val * after_val < 0 else 0
        retained.append(
            Row(
                row_id=row_id,
                what=r["what"],
                recorder=rec,
                recording=r["recording"],
                day=day,
                second_raw=r["second"],
                a_raw=r["a"],
                b=b_val,
                before=before_val,
                after=after_val,
                delta=delta_val,
                rev=rev_val,
                both_say_buzz=r["both_say_buzz"],
                a_stops=r["a_stops"],
                first_heard=r["first_heard"],
            )
        )

    sorted_dates = sorted(all_ble_dates)
    stretch_1 = build_stretches(sorted_dates, 1)
    stretch_7 = build_stretches(sorted_dates, 7)

    buzz_rows = [r for r in retained if r.what == "buzz"]
    calm_rows = [r for r in retained if r.what == "calm"]
    silent_rows = [r for r in retained if r.what == "silent"]
    firm_rows = [r for r in buzz_rows if r.both_say_buzz == "yes"]

    sep20 = Fraction(20)
    ev_buzz_20 = build_event_pairs(buzz_rows, sep20)
    ev_calm_20 = build_event_pairs(calm_rows, sep20)
    ev_silent_20 = build_event_pairs(silent_rows, sep20)
    ev_firm_20 = build_event_pairs(firm_rows, sep20)

    # Zero-delta diagnostics at sep >= 20
    def count_zero_delta(ev_map) -> tuple[int, int]:
        total = 0
        zero = 0
        for _, pairs in ev_map.values():
            for b, c in pairs:
                total += 1
                if b.delta == 0 or c.delta == 0:
                    zero += 1
        return zero, total

    zd_buzz = count_zero_delta(ev_buzz_20)
    zd_calm = count_zero_delta(ev_calm_20)
    zd_silent = count_zero_delta(ev_silent_20)

    # Primary & secondary contrasts on sep >= 20, gap = 1
    s_buzz_ss, d_buzz_ss, n_ev_b, n_p_b = aggregate_arm(ev_buzz_20, stretch_1, pair_metric_same_sign)
    s_calm_ss, _, n_ev_c, n_p_c = aggregate_arm(ev_calm_20, stretch_1, pair_metric_same_sign)
    s_silent_ss, _, n_ev_s, n_p_s = aggregate_arm(ev_silent_20, stretch_1, pair_metric_same_sign)
    s_firm_ss, _, n_ev_f, n_p_f = aggregate_arm(ev_firm_20, stretch_1, pair_metric_same_sign)

    c_primary = paired_contrast("primary_buzz_vs_calm", s_buzz_ss, s_calm_ss, n_ev_b, n_p_b, n_ev_c, n_p_c, SEEDS["primary_bc"])
    el = run_event_locked(ev_buzz_20, stretch_1, sep20)

    # Secondary (a): both_toward & both_away
    s_b_tw, _, _, _ = aggregate_arm(ev_buzz_20, stretch_1, pair_metric_both_toward)
    s_c_tw, _, _, _ = aggregate_arm(ev_calm_20, stretch_1, pair_metric_both_toward)
    c_toward = paired_contrast("both_toward", s_b_tw, s_c_tw, n_ev_b, n_p_b, n_ev_c, n_p_c, SEEDS["both_toward"])

    s_b_aw, _, _, _ = aggregate_arm(ev_buzz_20, stretch_1, pair_metric_both_away)
    s_c_aw, _, _, _ = aggregate_arm(ev_calm_20, stretch_1, pair_metric_both_away)
    c_away = paired_contrast("both_away", s_b_aw, s_c_aw, n_ev_b, n_p_b, n_ev_c, n_p_c, SEEDS["both_away"])

    # Secondary (b): both_rev
    s_b_rv, _, _, _ = aggregate_arm(ev_buzz_20, stretch_1, pair_metric_both_rev)
    s_c_rv, _, _, _ = aggregate_arm(ev_calm_20, stretch_1, pair_metric_both_rev)
    c_rev = paired_contrast("both_rev", s_b_rv, s_c_rv, n_ev_b, n_p_b, n_ev_c, n_p_c, SEEDS["both_rev"])

    # Secondary (d): firm buzzes vs calm
    c_firm = paired_contrast("firm_both_say_buzz", s_firm_ss, s_calm_ss, n_ev_f, n_p_f, n_ev_c, n_p_c, SEEDS["firm_bc"])

    # Secondary (e): silent vs calm, buzz vs silent
    c_silent_calm = paired_contrast("silent_vs_calm", s_silent_ss, s_calm_ss, n_ev_s, n_p_s, n_ev_c, n_p_c, SEEDS["silent_calm"])
    c_buzz_silent = paired_contrast("buzz_vs_silent", s_buzz_ss, s_silent_ss, n_ev_b, n_p_b, n_ev_s, n_p_s, SEEDS["buzz_silent"])

    # Secondary (c): symmetric correlation r_sym (shared stretches + all stretches)
    buzz_pairs_by_st: dict[str, list[tuple[Row, Row]]] = defaultdict(list)
    for k, (_, ps) in ev_buzz_20.items():
        buzz_pairs_by_st[stretch_1[k[2][:8]]].extend(ps)
    calm_pairs_by_st: dict[str, list[tuple[Row, Row]]] = defaultdict(list)
    for k, (_, ps) in ev_calm_20.items():
        calm_pairs_by_st[stretch_1[k[2][:8]]].extend(ps)

    shared_bc = c_primary.stretches
    # Raw pooled pair proportions on the 13 shared stretches (for transparency vs equal-stretch means)
    sh_buzz_pairs = [p for s in shared_bc for p in buzz_pairs_by_st[s]]
    sh_calm_pairs = [p for s in shared_bc for p in calm_pairs_by_st[s]]
    sh_buzz_hits = sum(int(pair_metric_same_sign(b, c)) for b, c in sh_buzz_pairs)
    sh_calm_hits = sum(int(pair_metric_same_sign(b, c)) for b, c in sh_calm_pairs)
    sh_buzz_pooled = Fraction(sh_buzz_hits, len(sh_buzz_pairs))
    sh_calm_pooled = Fraction(sh_calm_hits, len(sh_calm_pairs))
    sh_pooled_diff = sh_buzz_pooled - sh_calm_pooled

    r_raw = bootstrap_r_sym_diff(buzz_pairs_by_st, calm_pairs_by_st, shared_bc, SEEDS["rsym_raw"], None)
    r_raw_p1, r_raw_p2, r_raw_loso_lo, r_raw_loso_hi = r_sym_sign_flip_and_loso(
        buzz_pairs_by_st, calm_pairs_by_st, shared_bc, None
    )
    r_clip = bootstrap_r_sym_diff(buzz_pairs_by_st, calm_pairs_by_st, shared_bc, SEEDS["rsym_clip"], 5.0)
    r_clip_p1, r_clip_p2, r_clip_loso_lo, r_clip_loso_hi = r_sym_sign_flip_and_loso(
        buzz_pairs_by_st, calm_pairs_by_st, shared_bc, Fraction(5)
    )
    all_b_pairs = [p for ps in buzz_pairs_by_st.values() for p in ps]
    all_c_pairs = [p for ps in calm_pairs_by_st.values() for p in ps]
    r_raw_all_b, _ = compute_r_sym(all_b_pairs, None)
    r_raw_all_c, _ = compute_r_sym(all_c_pairs, None)
    r_clip_all_b, _ = compute_r_sym(all_b_pairs, 5.0)
    r_clip_all_c, _ = compute_r_sym(all_c_pairs, 5.0)

    # Sensitivity checks (f)
    # 1. sep >= 30
    ev_b30 = build_event_pairs(buzz_rows, Fraction(30))
    ev_c30 = build_event_pairs(calm_rows, Fraction(30))
    s_b30, _, eb30, pb30 = aggregate_arm(ev_b30, stretch_1, pair_metric_same_sign)
    s_c30, _, ec30, pc30 = aggregate_arm(ev_c30, stretch_1, pair_metric_same_sign)
    c_sep30 = paired_contrast("sep_ge_30", s_b30, s_c30, eb30, pb30, ec30, pc30, SEEDS["sep30"])

    # 2. sep >= 0
    ev_b0 = build_event_pairs(buzz_rows, Fraction(0))
    ev_c0 = build_event_pairs(calm_rows, Fraction(0))
    s_b0, _, eb0, pb0 = aggregate_arm(ev_b0, stretch_1, pair_metric_same_sign)
    s_c0, _, ec0, pc0 = aggregate_arm(ev_c0, stretch_1, pair_metric_same_sign)
    c_sep0 = paired_contrast("sep_ge_0", s_b0, s_c0, eb0, pb0, ec0, pc0, SEEDS["sep0"])

    # 3. week stretches (gap <= 7)
    s_b7, _, eb7, pb7 = aggregate_arm(ev_buzz_20, stretch_7, pair_metric_same_sign)
    s_c7, _, ec7, pc7 = aggregate_arm(ev_calm_20, stretch_7, pair_metric_same_sign)
    c_week7 = paired_contrast("week_gap_7", s_b7, s_c7, eb7, pb7, ec7, pc7, SEEDS["week7"])

    # 4. no-hum (exclude BLE2018-384 minute 46)
    is_not_hum = lambda r: not (r.recorder == "BLE2018-384" and r.recording[11:13] == "46")
    ev_b_nh = build_event_pairs([r for r in buzz_rows if is_not_hum(r)], sep20)
    ev_c_nh = build_event_pairs([r for r in calm_rows if is_not_hum(r)], sep20)
    s_bnh, _, ebnh, pbnh = aggregate_arm(ev_b_nh, stretch_1, pair_metric_same_sign)
    s_cnh, _, ecnh, pcnh = aggregate_arm(ev_c_nh, stretch_1, pair_metric_same_sign)
    c_nohum = paired_contrast("no_hum", s_bnh, s_cnh, ebnh, pbnh, ecnh, pcnh, SEEDS["no_hum"])

    # 5. zero-delta excluded
    ev_b_nz = build_event_pairs(buzz_rows, sep20, exclude_zero_delta=True)
    ev_c_nz = build_event_pairs(calm_rows, sep20, exclude_zero_delta=True)
    s_bnz, _, ebnz, pbnz = aggregate_arm(ev_b_nz, stretch_1, pair_metric_same_sign)
    s_cnz, _, ecnz, pcnz = aggregate_arm(ev_c_nz, stretch_1, pair_metric_same_sign)
    c_nz = paired_contrast("nonzero_delta", s_bnz, s_cnz, ebnz, pbnz, ecnz, pcnz, SEEDS["nonzero_delta"])

    # 6. Unpaired all-stretches mean difference (16 buzz stretches vs 14 calm stretches)
    unpaired_b_vals = [s_buzz_ss[s] for s in sorted(s_buzz_ss)]
    unpaired_c_vals = [s_calm_ss[s] for s in sorted(s_calm_ss)]
    unpaired_b = frac_mean(unpaired_b_vals)
    unpaired_c = frac_mean(unpaired_c_vals)
    unpaired_diff = unpaired_b - unpaired_c
    unpaired_ci_lo, unpaired_ci_hi = unpaired_bootstrap_ci(
        unpaired_b_vals, unpaired_c_vals, SEEDS["unpaired_boot"]
    )
    unpaired_loso_lo, unpaired_loso_hi = unpaired_loso_range(s_buzz_ss, s_calm_ss)

    # Evaluate frozen verdict gates from plan.md
    support_ok = (
        c_primary.n_stretches >= 10
        and el["n_stretches"] >= 10
        and c_firm.n_stretches >= 10
    )
    g1 = (
        c_primary.diff >= Fraction(1, 20)
        and c_primary.ci_lo > 0.0
        and c_primary.p_flip_1s <= Fraction(1, 20)
    )
    g2 = (
        el["excess_mean"] >= Fraction(1, 20)
        and el["ci_lo"] > 0.0
        and el["p_shuf"] <= Fraction(1, 20)
    )
    g3 = c_firm.diff > 0
    g4 = c_primary.loso_lo > 0 and el["loso_lo"] > 0
    g5 = c_primary.diff > c_silent_calm.diff

    if not support_ok:
        verdict = "UNRESOLVED"
        verdict_reason = "Insufficient stretch support (< 10 stretches in a primary gate)."
    elif g1 and g2 and g3 and g4 and g5:
        verdict = "PASS"
        verdict_reason = "All five frozen gates (G1-G5) passed on reused Blake Escarpment tracks (exploratory)."
    elif c_primary.ci_hi < 0.20 or el["ci_hi"] < 0.20:
        verdict = "FAIL"
        verdict_reason = (
            "PASS gates failed and at least one primary 95% CI upper bound lies below +20.0 pp "
            "(rules out a large >= +20 pp buzz-locked pairwise shift on these tracks)."
        )
    else:
        verdict = "UNRESOLVED"
        verdict_reason = "PASS gates failed, but both primary 95% CI upper bounds reach >= +20.0 pp."

    # Format deterministic summary output
    lines: list[str] = []
    lines.append("T-4258 Pairwise Neighbour Coordination on Blake Escarpment (SADEON)")
    lines.append("===================================================================")
    lines.append("Input SHA-256 verification: OK")
    for rel, dig in EXPECTED_SHA256.items():
        lines.append(f"  {rel}: {dig}")
    lines.append("")
    lines.append("Row filtering & stretch construction:")
    lines.append(f"  Total minutes.csv rows: {len(minutes_raw)}")
    lines.append(f"  Excluded other_site: {excluded['other_site']}, day_screen: {excluded['day_screen']}")
    lines.append(
        f"  Retained BLE rows: {len(retained)} "
        f"(buzz={len(buzz_rows)}, calm={len(calm_rows)}, silent={len(silent_rows)})"
    )
    lines.append(
        f"  All BLE UTC dates (before day screen): {len(sorted_dates)} "
        f"-> stretches(gap<=1)={len(set(stretch_1.values()))}, stretches(gap<=7)={len(set(stretch_7.values()))}"
    )
    lines.append("")
    lines.append("Qualifying pair support (sep >= 20 deg):")
    lines.append(
        f"  buzz:   {n_ev_b:3d} events, {n_p_b:4d} pairs, {len(d_buzz_ss):2d} dates, {len(s_buzz_ss):2d} stretches "
        f"(zero-delta pairs: {zd_buzz[0]}/{zd_buzz[1]})"
    )
    lines.append(
        f"  firm:   {n_ev_f:3d} events, {n_p_f:4d} pairs, {len(s_firm_ss):2d} stretches (both_say_buzz == yes)"
    )
    lines.append(
        f"  calm:   {n_ev_c:3d} events, {n_p_c:4d} pairs, {len(s_calm_ss):2d} stretches "
        f"(zero-delta pairs: {zd_calm[0]}/{zd_calm[1]})"
    )
    lines.append(
        f"  silent: {n_ev_s:3d} events, {n_p_s:4d} pairs, {len(s_silent_ss):2d} stretches "
        f"(zero-delta pairs: {zd_silent[0]}/{zd_silent[1]})"
    )
    lines.append(
        f"  event-locked buzz: {el['n_events']:3d} events, {el['n_pairs']:4d} pairs, "
        f"{el['n_dates']:2d} dates, {el['n_stretches']:2d} stretches"
    )
    lines.append("")
    lines.append("PRIMARY CONTRAST A: buzz vs calm (same_sign_delta, sep >= 20 deg, paired stretches)")
    lines.append(
        f"  Shared stretches: {c_primary.n_stretches}"
    )
    lines.append(
        f"  buzz={fmt_pct(c_primary.mean_1)}, calm={fmt_pct(c_primary.mean_2)}, "
        f"diff={fmt_pp(c_primary.diff)} pp "
        f"(95% boot CI: {fmt_pp(c_primary.ci_lo)} to {fmt_pp(c_primary.ci_hi)} pp)"
    )
    lines.append(
        f"  Exact paired sign-flip p (1-sided upper): {float(c_primary.p_flip_1s):.6f}, "
        f"(2-sided): {float(c_primary.p_flip_2s):.6f}"
    )
    lines.append(
        f"  LOSO diff range: {fmt_pp(c_primary.loso_lo)} to {fmt_pp(c_primary.loso_hi)} pp"
    )
    lines.append(
        f"  Raw pooled pairs on shared 13 stretches: "
        f"buzz={sh_buzz_hits}/{len(sh_buzz_pairs)} ({fmt_pct(sh_buzz_pooled)}), "
        f"calm={sh_calm_hits}/{len(sh_calm_pairs)} ({fmt_pct(sh_calm_pooled)}), "
        f"diff={fmt_pp(sh_pooled_diff)} pp"
    )
    lines.append("")
    lines.append("PRIMARY CONTRAST B: event-locked buzz vs cross-event control (same_sign_delta, sep >= 20 deg)")
    lines.append(
        f"  Eligible stretches: {el['n_stretches']} ({el['n_events']} events, {el['n_pairs']} pairs)"
    )
    lines.append(
        f"  obs_buzz={fmt_pct(el['obs_mean'])}, exact_cross_event={fmt_pct(el['null_mean'])}, "
        f"excess={fmt_pp(el['excess_mean'])} pp "
        f"(95% boot CI: {fmt_pp(el['ci_lo'])} to {fmt_pp(el['ci_hi'])} pp)"
    )
    lines.append(
        f"  Exact paired sign-flip p (1-sided upper): {float(el['p_flip_1s']):.6f}, "
        f"(2-sided): {float(el['p_flip_2s']):.6f}"
    )
    lines.append(
        f"  LOSO excess range: {fmt_pp(el['loso_lo'])} to {fmt_pp(el['loso_hi'])} pp"
    )
    lines.append(
        f"  MC event-shuffle (M={SHUF_REPS}, seed={SEEDS['event_shuffle']}): "
        f"null_mean={fmt_pct(el['shuf_mean'])} "
        f"(95% null: {fmt_pct(el['shuf_lo'])} to {fmt_pct(el['shuf_hi'])}), "
        f"ge={el['shuf_ge']}/{SHUF_REPS}, p_shuf={float(el['p_shuf']):.6f}"
    )
    lines.append("")
    lines.append("SECONDARY & SENSITIVITY CONTRASTS (paired stretches, equal stretch weight):")
    lines.append("contrast             n_st   arm1%   arm2%   diff_pp       95%_boot_CI_pp    p_1s     p_2s          LOSO_pp")
    for c in (
        c_primary,
        c_toward,
        c_away,
        c_rev,
        c_firm,
        c_silent_calm,
        c_buzz_silent,
        c_sep30,
        c_sep0,
        c_week7,
        c_nohum,
        c_nz,
    ):
        lines.append(
            f"{c.name:20s} {c.n_stretches:4d} {fmt_pct(c.mean_1)} {fmt_pct(c.mean_2)} "
            f"{fmt_pp(c.diff)}  [{fmt_pp(c.ci_lo)}, {fmt_pp(c.ci_hi)}]  "
            f"{float(c.p_flip_1s):.5f}  {float(c.p_flip_2s):.5f}  [{fmt_pp(c.loso_lo)}, {fmt_pp(c.loso_hi)}]"
        )
    lines.append(
        f"unpaired_all_stretch  16/14 {fmt_pct(unpaired_b)} {fmt_pct(unpaired_c)} {fmt_pp(unpaired_diff)}  "
        f"[{fmt_pp(unpaired_ci_lo)}, {fmt_pp(unpaired_ci_hi)}]  (unpaired, seed={SEEDS['unpaired_boot']})  "
        f"[{fmt_pp(unpaired_loso_lo)}, {fmt_pp(unpaired_loso_hi)}]"
    )
    lines.append("")
    lines.append("SYMMETRIC PAIRWISE CORRELATION r_sym(delta_B, delta_C):")
    lines.append(
        f"  Shared 13 stretches (raw):        buzz={r_raw[0]:+.4f}, calm={r_raw[1]:+.4f}, "
        f"diff={r_raw[2]:+.4f} (95% boot CI: {r_raw[3]:+.4f} to {r_raw[4]:+.4f}, valid={r_raw[5]}/{BOOT_REPS})"
    )
    lines.append(
        f"    arm-swap sign-flip p (1s/2s):   {float(r_raw_p1):.6f} / {float(r_raw_p2):.6f}, "
        f"LOSO diff: {r_raw_loso_lo:+.4f} to {r_raw_loso_hi:+.4f}"
    )
    lines.append(
        f"  Shared 13 stretches (clip +-5):   buzz={r_clip[0]:+.4f}, calm={r_clip[1]:+.4f}, "
        f"diff={r_clip[2]:+.4f} (95% boot CI: {r_clip[3]:+.4f} to {r_clip[4]:+.4f}, valid={r_clip[5]}/{BOOT_REPS})"
    )
    lines.append(
        f"    arm-swap sign-flip p (1s/2s):   {float(r_clip_p1):.6f} / {float(r_clip_p2):.6f}, "
        f"LOSO diff: {r_clip_loso_lo:+.4f} to {r_clip_loso_hi:+.4f}"
    )
    lines.append(
        f"  All stretches (raw):              buzz={r_raw_all_b:+.4f}, calm={r_raw_all_c:+.4f}, diff={r_raw_all_b - r_raw_all_c:+.4f}"
    )
    lines.append(
        f"  All stretches (clip +-5):         buzz={r_clip_all_b:+.4f}, calm={r_clip_all_c:+.4f}, diff={r_clip_all_b - r_clip_all_c:+.4f}"
    )
    lines.append("")
    lines.append("PER-STRETCH BREAKDOWN (same_sign_delta, sep >= 20 deg, gap <= 1):")
    lines.append("stretch    buzz%    calm%   b-c_pp  silent%   el_obs%  el_null%   el_pp")
    all_shown_stretches = sorted(set(s_buzz_ss) | set(s_calm_ss) | set(s_silent_ss))
    for st in all_shown_stretches:
        b_str = fmt_pct(s_buzz_ss[st]) if st in s_buzz_ss else "    -- "
        c_str = fmt_pct(s_calm_ss[st]) if st in s_calm_ss else "    -- "
        bc_str = fmt_pp(s_buzz_ss[st] - s_calm_ss[st]) if (st in s_buzz_ss and st in s_calm_ss) else "    --"
        si_str = fmt_pct(s_silent_ss[st]) if st in s_silent_ss else "    -- "
        eo_str = fmt_pct(el["s_obs"][st]) if st in el["s_obs"] else "    -- "
        en_str = fmt_pct(el["s_null"][st]) if st in el["s_null"] else "    -- "
        ep_str = fmt_pp(el["s_obs"][st] - el["s_null"][st]) if st in el["s_obs"] else "    --"
        lines.append(f"{st:8s}  {b_str}  {c_str}  {bc_str}  {si_str}   {eo_str}   {en_str}  {ep_str}")
    lines.append("")
    lines.append("FROZEN VERDICT EVALUATION:")
    lines.append(f"  Support gate (n_shared>=10, n_el>=10, n_firm>=10): {'PASS' if support_ok else 'FAIL'} ({c_primary.n_stretches}, {el['n_stretches']}, {c_firm.n_stretches})")
    lines.append(f"  G1 (buzz-calm >= +5pp, CI_lo>0, p_1s<=0.05):       {'PASS' if g1 else 'FAIL'}")
    lines.append(f"  G2 (event-locked >= +5pp, CI_lo>0, p_shuf<=0.05):  {'PASS' if g2 else 'FAIL'}")
    lines.append(f"  G3 (both_say_buzz - calm > 0):                     {'PASS' if g3 else 'FAIL'}")
    lines.append(f"  G4 (LOSO min > 0 for both primary contrasts):      {'PASS' if g4 else 'FAIL'}")
    lines.append(f"  G5 (buzz-calm > silent-calm):                      {'PASS' if g5 else 'FAIL'}")
    lines.append(f"  VERDICT: {verdict}")
    lines.append(f"  REASON:  {verdict_reason}")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--no-write", action="store_true", help="Print summary without rewriting summary.txt")
    args = parser.parse_args()
    text = run_analysis()
    if not args.no_write:
        OUT_SUMMARY.write_text(text, encoding="utf-8")
    print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
