#!/usr/bin/env python3
"""Pre-registered scorer: Repertoire Concentration, Pielou Evenness & Zipf Slope
Across 3 Oceans (S02 Pacific, S782M Mediterranean, S01 Caribbean/Dominica).

Stdlib-only, deterministic. Follows frozen experiments/clan-repertoire-evenness/plan.md.
"""

from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import json
import math
import os
import random
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

EXPECTED_SHA256 = {
    "S02": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "S782M": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    "S01": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "CODA_PAIRS": "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b",
}

S02_VALID_CLANS = ("FP", "PALI", "PO", "REG", "RI", "SH", "SI")
S782M_VALID_LOCS = ("BAL", "HEL")
S01_VALID_CLANS = ("EC1", "EC2")
INVALID_TYPE_TOKENS = frozenset({"", "#N/A", "NA", "NAN", "?"})

COHORT_ORDER: list[tuple[str, str]] = [
    ("S02", "FP"),
    ("S02", "PALI"),
    ("S02", "PO"),
    ("S02", "REG"),
    ("S02", "RI"),
    ("S02", "SH"),
    ("S02", "SI"),
    ("S782M", "BAL"),
    ("S782M", "HEL"),
    ("S01", "EC1"),
    ("S01", "EC2"),
]

T3340_SECOND_CODANUMS = frozenset(
    list(range(135, 149))
    + [278, 279, 1029, 1030]
    + list(range(1032, 1039))
    + [2976, 3090, 3091, 3092, 3095, 3096, 5917, 6101]
)

RAREF_DRAWS = 200
DATEBOOT_DRAWS = 1000
PERM_DRAWS = 20000
COARSE_FROM = "1992-06-01"
COARSE_TO = "1993-04-30"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def seed_from_tag(tag: str) -> int:
    return int.from_bytes(hashlib.sha256(tag.encode("utf-8")).digest()[:8], "big")


def parse_float(val: str | None) -> float | None:
    s = (val or "").strip()
    if not s or s.upper() in {"NA", "#N/A", "NAN", "INF", "-INF"}:
        return None
    try:
        x = float(s)
    except ValueError:
        return None
    return x if math.isfinite(x) else None


def parse_int_exact(val: str | None) -> int | None:
    f = parse_float(val)
    if f is None or int(f) != f:
        return None
    return int(f)


def is_valid_coda_type(raw: str | None) -> str | None:
    t = (raw or "").strip()
    tu = t.upper()
    if tu in INVALID_TYPE_TOKENS or "NOISE" in tu or "UNCLASS" in tu:
        return None
    return t


def parse_icis(row: dict[str, str], nclicks: int, duration: float) -> list[float] | None:
    if nclicks < 3 or nclicks > 10 or duration <= 0.0:
        return None
    m = nclicks - 1
    icis: list[float] = []
    for k in range(1, m + 1):
        v = parse_float(row.get(f"ICI{k}"))
        if v is None or v < 0.015:
            return None
        icis.append(v)
    if abs(sum(icis) - duration) > 0.010:
        return None
    return icis


def load_coda_pairs_drop_lines(path: Path) -> set[int]:
    digest = sha256_file(path)
    if digest != EXPECTED_SHA256["CODA_PAIRS"]:
        raise ValueError(f"coda-pairs.csv SHA-256 mismatch: {digest}")
    drop_lines: set[int] = set()
    with path.open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r.get("table") != "DominicaCodas":
                continue
            ct = (r.get("click_twice") or "").strip()
            if ct:
                drop_lines.add(int(ct))
            else:
                drop_lines.add(max(int(r["line"]), int(r["other_line"])))
    return drop_lines


def load_s02(path: Path) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    digest = sha256_file(path)
    if digest != EXPECTED_SHA256["S02"]:
        raise ValueError(f"S02 SHA-256 mismatch: {digest}")
    rows: list[dict[str, Any]] = []
    seen: set[tuple[Any, ...]] = set()
    stats: dict[str, Any] = {
        "raw_rows": 0,
        "dropped_bad_clan": 0,
        "dropped_bad_type": 0,
        "dropped_bad_date_or_year": 0,
        "dropped_bad_nclicks_or_ici": 0,
        "exact_dups_dropped": 0,
        "kept_rows": 0,
        "kept_numeric_id": 0,
        "kept_prefixed_id": 0,
        "kept_coarse_1992_93": 0,
    }
    valid_clans = set(S02_VALID_CLANS)
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            stats["raw_rows"] += 1
            clan = (row.get("clan_name") or "").strip()
            if clan not in valid_clans:
                stats["dropped_bad_clan"] += 1
                continue
            ctype = is_valid_coda_type(row.get("coda_type"))
            if ctype is None:
                stats["dropped_bad_type"] += 1
                continue
            dstr = (row.get("date") or "").strip()
            parts = dstr.split("-")
            yr_col = parse_int_exact(row.get("year"))
            if len(parts) != 3 or len(parts[0]) != 4 or yr_col is None:
                stats["dropped_bad_date_or_year"] += 1
                continue
            try:
                dt = datetime.date(int(parts[0]), int(parts[1]), int(parts[2]))
            except ValueError:
                stats["dropped_bad_date_or_year"] += 1
                continue
            if dt.year != yr_col:
                stats["dropped_bad_date_or_year"] += 1
                continue
            iso_date = dt.isoformat()
            nclicks = parse_int_exact(row.get("nclicks"))
            dur = parse_float(row.get("duration"))
            if nclicks is None or dur is None:
                stats["dropped_bad_nclicks_or_ici"] += 1
                continue
            icis = parse_icis(row, nclicks, dur)
            if icis is None:
                stats["dropped_bad_nclicks_or_ici"] += 1
                continue
            key = (iso_date, clan, ctype, nclicks, tuple(round(x, 6) for x in icis))
            if key in seen:
                stats["exact_dups_dropped"] += 1
                continue
            seen.add(key)
            coda_num = (row.get("coda_number") or "").strip()
            is_num_id = coda_num.isdigit()
            if is_num_id:
                stats["kept_numeric_id"] += 1
            else:
                stats["kept_prefixed_id"] += 1
            is_coarse_win = COARSE_FROM <= iso_date <= COARSE_TO
            if is_coarse_win:
                stats["kept_coarse_1992_93"] += 1
            rows.append(
                {
                    "catalogue": "S02",
                    "cohort": clan,
                    "coda_type": ctype,
                    "iso_date": iso_date,
                    "is_numeric_id": is_num_id,
                    "is_coarse_1992_93": is_coarse_win,
                }
            )
            stats["kept_rows"] += 1
    return rows, stats


def load_s782m(path: Path, drop_second: bool = False) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    digest = sha256_file(path)
    if digest != EXPECTED_SHA256["S782M"]:
        raise ValueError(f"S782M SHA-256 mismatch: {digest}")
    rows: list[dict[str, Any]] = []
    seen: set[tuple[Any, ...]] = set()
    stats: dict[str, Any] = {
        "raw_rows": 0,
        "dropped_bad_loc": 0,
        "contam_dropped": 0,
        "dropped_bad_type": 0,
        "dropped_bad_date": 0,
        "dropped_bad_nclicks_or_ici": 0,
        "exact_dups_dropped": 0,
        "exact_dups_bal": 0,
        "exact_dups_hel": 0,
        "kept_rows": 0,
        "kept_conf80": 0,
        "kept_t3340_second_rows": 0,
    }
    valid_locs = set(S782M_VALID_LOCS)
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            stats["raw_rows"] += 1
            loc = (row.get("loc") or "").strip()
            if loc not in valid_locs:
                stats["dropped_bad_loc"] += 1
                continue
            if (row.get("codacontam") or "").strip() != "clean":
                stats["contam_dropped"] += 1
                continue
            ctype = is_valid_coda_type(row.get("codatype"))
            if ctype is None:
                stats["dropped_bad_type"] += 1
                continue
            y = parse_int_exact(row.get("year"))
            mo = parse_int_exact(row.get("month"))
            dy = parse_int_exact(row.get("day"))
            if y is None or mo is None or dy is None:
                stats["dropped_bad_date"] += 1
                continue
            try:
                iso_date = datetime.date(y, mo, dy).isoformat()
            except ValueError:
                stats["dropped_bad_date"] += 1
                continue
            nclicks = parse_int_exact(row.get("nclicks"))
            dur = parse_float(row.get("duration"))
            if nclicks is None or dur is None:
                stats["dropped_bad_nclicks_or_ici"] += 1
                continue
            icis = parse_icis(row, nclicks, dur)
            if icis is None:
                stats["dropped_bad_nclicks_or_ici"] += 1
                continue
            if drop_second and parse_int_exact(row.get("codanum")) in T3340_SECOND_CODANUMS:
                stats["dropped_t3340_second"] = stats.get("dropped_t3340_second", 0) + 1
                continue
            key = (iso_date, loc, nclicks, tuple(round(x, 6) for x in icis))
            if key in seen:
                stats["exact_dups_dropped"] += 1
                if loc == "BAL":
                    stats["exact_dups_bal"] += 1
                else:
                    stats["exact_dups_hel"] += 1
                continue
            seen.add(key)
            codamax = parse_float(row.get("codamax"))
            codanum = parse_int_exact(row.get("codanum"))
            conf80 = codamax is not None and codamax >= 0.80
            is_t3340_second = codanum in T3340_SECOND_CODANUMS
            if conf80:
                stats["kept_conf80"] += 1
            if is_t3340_second:
                stats["kept_t3340_second_rows"] += 1
            rows.append(
                {
                    "catalogue": "S782M",
                    "cohort": loc,
                    "coda_type": ctype,
                    "iso_date": iso_date,
                    "conf80": conf80,
                    "is_t3340_second": is_t3340_second,
                }
            )
            stats["kept_rows"] += 1
    return rows, stats


def load_s01(path: Path, pairs_drop_lines: set[int]) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    digest = sha256_file(path)
    if digest != EXPECTED_SHA256["S01"]:
        raise ValueError(f"S01 SHA-256 mismatch: {digest}")
    rows_dedup: list[dict[str, Any]] = []
    rows_nopairs: list[dict[str, Any]] = []
    seen_dedup: set[tuple[Any, ...]] = set()
    seen_nopairs: set[tuple[Any, ...]] = set()
    stats: dict[str, Any] = {
        "raw_rows": 0,
        "pairs_list_lines": len(pairs_drop_lines),
        "dropped_bad_clan": 0,
        "dropped_bad_type": 0,
        "dropped_bad_date": 0,
        "dropped_bad_nclicks_or_ici": 0,
        "dropped_coda_pairs_after_hygiene": 0,
        "exact_dups_dropped_after_pairs": 0,
        "exact_dups_dropped_nopairs": 0,
        "kept_rows": 0,
        "kept_rows_nopairs": 0,
    }
    valid_clans = set(S01_VALID_CLANS)
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        for line_num, row in enumerate(csv.DictReader(f), start=2):
            stats["raw_rows"] += 1
            clan = (row.get("Clan") or "").strip()
            if clan not in valid_clans:
                stats["dropped_bad_clan"] += 1
                continue
            ctype = is_valid_coda_type(row.get("CodaType"))
            if ctype is None:
                stats["dropped_bad_type"] += 1
                continue
            dstr = (row.get("Date") or "").strip().replace("-", "/")
            parts = dstr.split("/")
            if len(parts) != 3:
                stats["dropped_bad_date"] += 1
                continue
            try:
                iso_date = datetime.date(int(parts[2]), int(parts[1]), int(parts[0])).isoformat()
            except ValueError:
                stats["dropped_bad_date"] += 1
                continue
            nclicks = parse_int_exact(row.get("nClicks"))
            dur = parse_float(row.get("Duration"))
            if nclicks is None or dur is None:
                stats["dropped_bad_nclicks_or_ici"] += 1
                continue
            icis = parse_icis(row, nclicks, dur)
            if icis is None:
                stats["dropped_bad_nclicks_or_ici"] += 1
                continue
            key = (iso_date, clan, nclicks, tuple(round(x, 6) for x in icis))
            rec = {
                "catalogue": "S01",
                "cohort": clan,
                "coda_type": ctype,
                "iso_date": iso_date,
            }
            if key in seen_nopairs:
                stats["exact_dups_dropped_nopairs"] += 1
            else:
                seen_nopairs.add(key)
                rows_nopairs.append(rec)
                stats["kept_rows_nopairs"] += 1

            if line_num in pairs_drop_lines:
                stats["dropped_coda_pairs_after_hygiene"] += 1
                continue
            if key in seen_dedup:
                stats["exact_dups_dropped_after_pairs"] += 1
                continue
            seen_dedup.add(key)
            rows_dedup.append(rec)
            stats["kept_rows"] += 1
    return rows_dedup, rows_nopairs, stats


def sample_metrics(types: list[str]) -> dict[str, float | None]:
    n = len(types)
    if n < 1:
        raise ValueError("Sample must contain at least 1 coda")
    counts = sorted(Counter(types).values(), reverse=True)
    k = len(counts)
    h = -sum((c / n) * math.log(c / n) for c in counts)
    top1 = counts[0] / n
    top3 = sum(counts[:3]) / n
    if k < 2:
        return {
            "K": float(k),
            "H": h,
            "J": None,
            "top1_share": top1,
            "top3_share": top3,
            "zipf_s": None,
            "zipf_r2": None,
        }
    j = h / math.log(k)
    xs = [math.log(r) for r in range(1, k + 1)]
    ys = [math.log(c) for c in counts]
    xb = sum(xs) / k
    yb = sum(ys) / k
    sxx = sum((x - xb) ** 2 for x in xs)
    sxy = sum((x - xb) * (y - yb) for x, y in zip(xs, ys))
    syy = sum((y - yb) ** 2 for y in ys)
    zipf_s = -sxy / sxx
    zipf_r2 = (sxy * sxy) / (sxx * syy) if syy > 0.0 else 1.0
    return {
        "K": float(k),
        "H": h,
        "J": j,
        "top1_share": top1,
        "top3_share": top3,
        "zipf_s": zipf_s,
        "zipf_r2": zipf_r2,
    }


def quantile_sorted(vals: list[float], q: float) -> float:
    if not vals:
        return 0.0
    if len(vals) == 1:
        return vals[0]
    pos = q * (len(vals) - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    frac = pos - lo
    return vals[lo] + frac * (vals[hi] - vals[lo])


def mean(vals: list[float]) -> float:
    return sum(vals) / len(vals)


def sample_sd(vals: list[float]) -> float:
    if len(vals) < 2:
        return 0.0
    mu = mean(vals)
    return math.sqrt(sum((x - mu) ** 2 for x in vals) / (len(vals) - 1))


def summarize_draws(draws: list[dict[str, float | None]]) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    for metric in ("K", "H", "J", "top1_share", "top3_share", "zipf_s", "zipf_r2"):
        xs = sorted(float(d[metric]) for d in draws if d[metric] is not None)
        if not xs:
            out[metric] = {"mean": None, "sd": None, "ci_lo": None, "ci_hi": None, "n_valid": 0}
        else:
            out[metric] = {
                "mean": mean(xs),
                "sd": sample_sd(xs),
                "ci_lo": quantile_sorted(xs, 0.025),
                "ci_hi": quantile_sorted(xs, 0.975),
                "n_valid": len(xs),
            }
    return out


def rarefy_cohort(
    types: list[str],
    n_target: int,
    n_draws: int,
    seed_tag: str,
) -> dict[str, Any]:
    n_avail = len(types)
    if n_avail < n_target:
        obs = sample_metrics(types)
        return {
            "eligible": False,
            "n_avail": n_avail,
            "n_target": n_target,
            "observed": obs,
        }
    rng = random.Random(seed_from_tag(seed_tag))
    draws = [sample_metrics(rng.sample(types, n_target)) for _ in range(n_draws)]
    return {
        "eligible": True,
        "n_avail": n_avail,
        "n_target": n_target,
        "n_draws": n_draws,
        "summary": summarize_draws(draws),
    }


def date_balanced_1per_date(
    by_date: dict[str, list[str]],
    n_draws: int,
    seed_tag: str,
    n_dates_sample: int | None = None,
) -> dict[str, Any]:
    dates = sorted(by_date.keys())
    rng = random.Random(seed_from_tag(seed_tag))
    draws: list[dict[str, float]] = []
    for _ in range(n_draws):
        chosen_dates = dates if n_dates_sample is None else rng.sample(dates, n_dates_sample)
        picked = [rng.choice(by_date[d]) for d in chosen_dates]
        draws.append(sample_metrics(picked))
    return {
        "n_dates_total": len(dates),
        "n_dates_sampled": len(dates) if n_dates_sample is None else n_dates_sample,
        "n_draws": n_draws,
        "summary": summarize_draws(draws),
    }


def date_cluster_bootstrap(
    by_date: dict[str, list[str]],
    n_target: int,
    n_boot: int,
    seed_tag: str,
) -> dict[str, Any]:
    dates = sorted(by_date.keys())
    d_cnt = len(dates)
    rng = random.Random(seed_from_tag(seed_tag))
    draws: list[dict[str, float]] = []
    fallback_with_replacement = 0
    for _ in range(n_boot):
        boot_dates = rng.choices(dates, k=d_cnt)
        pool: list[str] = []
        for d in boot_dates:
            pool.extend(by_date[d])
        if len(pool) >= n_target:
            sub = rng.sample(pool, n_target)
        else:
            fallback_with_replacement += 1
            sub = rng.choices(pool, k=n_target)
        draws.append(sample_metrics(sub))
    return {
        "n_dates": d_cnt,
        "n_target": n_target,
        "n_boot": n_boot,
        "fallback_with_replacement": fallback_with_replacement,
        "summary": summarize_draws(draws),
    }


def _gamma_inc_p_series(a: float, x: float) -> float:
    gln = math.lgamma(a)
    ap = a
    summ = 1.0 / a
    delt = summ
    for _ in range(500):
        ap += 1.0
        delt *= x / ap
        summ += delt
        if abs(delt) < abs(summ) * 1e-14:
            break
    return summ * math.exp(-x + a * math.log(x) - gln)


def _gamma_inc_q_cf(a: float, x: float) -> float:
    gln = math.lgamma(a)
    tiny = 1e-300
    b = x + 1.0 - a
    c = 1.0 / tiny
    d = 1.0 / b if abs(b) > tiny else 1.0 / tiny
    h = d
    for i in range(1, 500):
        an = -i * (i - a)
        b += 2.0
        d = an * d + b
        if abs(d) < tiny:
            d = tiny
        c = b + an / c
        if abs(c) < tiny:
            c = tiny
        d = 1.0 / d
        delt = d * c
        h *= delt
        if abs(delt - 1.0) < 1e-14:
            break
    return math.exp(-x + a * math.log(x) - gln) * h


def chi2_sf(x: float, df: int) -> float:
    if x <= 0.0:
        return 1.0
    a = 0.5 * df
    z = 0.5 * x
    if z < a + 1.0:
        return max(0.0, min(1.0, 1.0 - _gamma_inc_p_series(a, z)))
    return max(0.0, min(1.0, _gamma_inc_q_cf(a, z)))


def _betacf(a: float, b: float, x: float) -> float:
    tiny = 1e-300
    qab = a + b
    qap = a + 1.0
    qam = a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < tiny:
        d = tiny
    d = 1.0 / d
    h = d
    for m in range(1, 500):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < tiny:
            d = tiny
        c = 1.0 + aa / c
        if abs(c) < tiny:
            c = tiny
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < tiny:
            d = tiny
        c = 1.0 + aa / c
        if abs(c) < tiny:
            c = tiny
        d = 1.0 / d
        delt = d * c
        h *= delt
        if abs(delt - 1.0) < 1e-14:
            break
    return h


def reg_inc_beta(a: float, b: float, x: float) -> float:
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    bt = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1.0 - x))
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def two_sided_t_pvalue(r: float, n: int) -> float:
    if n <= 2:
        return 1.0
    if abs(r) >= 1.0 - 1e-15:
        return 0.0
    df = n - 2
    t2 = df * (r * r) / (1.0 - r * r)
    x = df / (df + t2)
    return max(0.0, min(1.0, reg_inc_beta(0.5 * df, 0.5, x)))


def pearson_r(xs: list[float], ys: list[float]) -> float:
    xb = mean(xs)
    yb = mean(ys)
    sxx = sum((x - xb) ** 2 for x in xs)
    syy = sum((y - yb) ** 2 for y in ys)
    if sxx <= 0.0 or syy <= 0.0:
        return 0.0
    return sum((x - xb) * (y - yb) for x, y in zip(xs, ys)) / math.sqrt(sxx * syy)


def average_ranks(vals: list[float]) -> list[float]:
    n = len(vals)
    indexed = sorted(enumerate(vals), key=lambda p: p[1])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and indexed[j + 1][1] == indexed[i][1]:
            j += 1
        avg = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            ranks[indexed[k][0]] = avg
        i = j + 1
    return ranks


def spearman_rho(xs: list[float], ys: list[float]) -> float:
    return pearson_r(average_ranks(xs), average_ranks(ys))


def correlation_test(xs: list[float], ys: list[float], n_perm: int = PERM_DRAWS, seed: int = 20261229) -> dict[str, Any]:
    n = len(xs)
    rho_obs = spearman_rho(xs, ys)
    r_obs = pearson_r(xs, ys)
    rng = random.Random(seed)
    rx = average_ranks(xs)
    ry = average_ranks(ys)
    exceed_rho = 0
    exceed_r = 0
    ry_perm = list(ry)
    y_perm = list(ys)
    for _ in range(n_perm):
        rng.shuffle(ry_perm)
        if abs(pearson_r(rx, ry_perm)) >= abs(rho_obs) - 1e-12:
            exceed_rho += 1
        rng.shuffle(y_perm)
        if abs(pearson_r(xs, y_perm)) >= abs(r_obs) - 1e-12:
            exceed_r += 1
    return {
        "n": n,
        "spearman_rho": rho_obs,
        "spearman_p_perm": (1 + exceed_rho) / (n_perm + 1),
        "spearman_p_t": two_sided_t_pvalue(rho_obs, n),
        "pearson_r": r_obs,
        "pearson_p_perm": (1 + exceed_r) / (n_perm + 1),
        "pearson_p_t": two_sided_t_pvalue(r_obs, n),
        "n_perm": n_perm,
    }


def compute_heterogeneity(
    cohort_entries: list[dict[str, Any]],
    has_boot: bool = True,
) -> dict[str, Any]:
    metrics_out: dict[str, Any] = {}
    for metric in ("K", "J", "top1_share", "top3_share", "zipf_s"):
        valid = [
            e for e in cohort_entries
            if e["raref"][metric]["mean"] is not None
            and (not has_boot or (e["boot"] is not None and e["boot"][metric]["mean"] is not None))
        ]
        c_cnt = len(valid)
        if c_cnt < 2:
            metrics_out[metric] = {"n_cohorts": c_cnt}
            continue
        mus = [float(e["raref"][metric]["mean"]) for e in valid]
        sd_rar = [float(e["raref"][metric]["sd"]) for e in valid]
        sd_b = sample_sd(mus)
        sorted_mus = sorted(mus)
        iqr = quantile_sorted(sorted_mus, 0.75) - quantile_sorted(sorted_mus, 0.25)
        rms_raref = math.sqrt(mean([s * s for s in sd_rar]))
        rec: dict[str, Any] = {
            "n_cohorts": c_cnt,
            "mean": mean(mus),
            "sd_between": sd_b,
            "min": sorted_mus[0],
            "max": sorted_mus[-1],
            "range": sorted_mus[-1] - sorted_mus[0],
            "iqr": iqr,
            "rms_sd_raref": rms_raref,
            "ratio_vs_raref": sd_b / rms_raref if rms_raref > 0.0 else 0.0,
        }
        if has_boot:
            sd_bts = [float(e["boot"][metric]["sd"]) for e in valid]
            rms_boot = math.sqrt(mean([s * s for s in sd_bts]))
            weights = [1.0 / (s * s) if s > 1e-15 else 1e30 for s in sd_bts]
            w_sum = sum(weights)
            w_mean = sum(w * m for w, m in zip(weights, mus)) / w_sum
            q_boot = sum(w * ((m - w_mean) ** 2) for w, m in zip(weights, mus))
            df = c_cnt - 1
            i2 = max(0.0, (q_boot - df) / q_boot) if q_boot > 0.0 else 0.0
            p_q = chi2_sf(q_boot, df)
            disjoint = 0
            total_pairs = c_cnt * (c_cnt - 1) // 2
            for i in range(c_cnt):
                lo_i, hi_i = valid[i]["boot"][metric]["ci_lo"], valid[i]["boot"][metric]["ci_hi"]
                for j in range(i + 1, c_cnt):
                    lo_j, hi_j = valid[j]["boot"][metric]["ci_lo"], valid[j]["boot"][metric]["ci_hi"]
                    if hi_i < lo_j or hi_j < lo_i:
                        disjoint += 1
            rec.update(
                {
                    "rms_sd_boot": rms_boot,
                    "ratio_vs_boot": sd_b / rms_boot if rms_boot > 0.0 else 0.0,
                    "weighted_mean": w_mean,
                    "cochran_q_boot": q_boot,
                    "df": df,
                    "i2_boot": i2,
                    "p_q_boot": p_q,
                    "disjoint_ci_pairs": disjoint,
                    "total_pairs": total_pairs,
                    "disjoint_ci_frac": disjoint / total_pairs if total_pairs else 0.0,
                }
            )
        metrics_out[metric] = rec
    return metrics_out


def build_cohort_groups(rows: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    by_cohort: dict[str, dict[str, Any]] = {}
    for cat, coh in COHORT_ORDER:
        key = f"{cat}:{coh}"
        c_rows = [r for r in rows if r["catalogue"] == cat and r["cohort"] == coh]
        if not c_rows:
            continue
        by_date: dict[str, list[str]] = defaultdict(list)
        all_types: list[str] = []
        for r in c_rows:
            by_date[r["iso_date"]].append(r["coda_type"])
            all_types.append(r["coda_type"])
        date_counts = {d: len(ts) for d, ts in by_date.items()}
        dom_date = max(sorted(date_counts), key=lambda d: (date_counts[d], d))
        by_cohort[key] = {
            "catalogue": cat,
            "cohort": coh,
            "key": key,
            "n_calls": len(all_types),
            "n_dates": len(by_date),
            "n_types_full": len(set(all_types)),
            "dominant_date": dom_date,
            "dominant_date_calls": date_counts[dom_date],
            "dominant_date_share": date_counts[dom_date] / len(all_types),
            "all_types": all_types,
            "by_date": dict(by_date),
        }
    return by_cohort


def evaluate_rarefaction_and_boot(
    groups: dict[str, dict[str, Any]],
    n_target: int,
    run_boot: bool = True,
) -> dict[str, Any]:
    cohorts_out: dict[str, Any] = {}
    entries_all: list[dict[str, Any]] = []
    entries_s02: list[dict[str, Any]] = []
    for cat, coh in COHORT_ORDER:
        key = f"{cat}:{coh}"
        if key not in groups:
            continue
        g = groups[key]
        raref = rarefy_cohort(g["all_types"], n_target, RAREF_DRAWS, f"rarefy:{n_target}:{key}")
        boot = None
        if run_boot and raref["eligible"]:
            boot = date_cluster_bootstrap(g["by_date"], n_target, DATEBOOT_DRAWS, f"dateboot:20261229:{key}")
        full_obs = sample_metrics(g["all_types"])
        cohorts_out[key] = {
            "catalogue": cat,
            "cohort": coh,
            "n_calls": g["n_calls"],
            "n_dates": g["n_dates"],
            "n_types_full": g["n_types_full"],
            "dominant_date": g["dominant_date"],
            "dominant_date_calls": g["dominant_date_calls"],
            "dominant_date_share": g["dominant_date_share"],
            "full_observed": full_obs,
            "rarefaction": raref,
            "date_bootstrap": boot,
        }
        if raref["eligible"]:
            entry = {
                "key": key,
                "raref": raref["summary"],
                "boot": boot["summary"] if boot else None,
            }
            entries_all.append(entry)
            if cat == "S02":
                entries_s02.append(entry)

    def safe_corr(entries: list[dict[str, Any]], mx: str, my: str, seed: int) -> dict[str, Any]:
        pairs = [
            (float(e["raref"][mx]["mean"]), float(e["raref"][my]["mean"]))
            for e in entries
            if e["raref"][mx]["mean"] is not None and e["raref"][my]["mean"] is not None
        ]
        if len(pairs) < 3:
            return {}
        return correlation_test([p[0] for p in pairs], [p[1] for p in pairs], seed=seed)

    het_all = compute_heterogeneity(entries_all, has_boot=run_boot) if len(entries_all) >= 2 else {}
    het_s02 = compute_heterogeneity(entries_s02, has_boot=run_boot) if len(entries_s02) >= 2 else {}
    corr_kj = safe_corr(entries_all, "K", "J", 20261229)
    corr_ks = safe_corr(entries_all, "K", "zipf_s", 20261230)
    corr_kt1 = safe_corr(entries_all, "K", "top1_share", 20261231)
    return {
        "n_target": n_target,
        "n_eligible_cohorts": len(entries_all),
        "cohorts": cohorts_out,
        "heterogeneity_all": het_all,
        "heterogeneity_s02": het_s02,
        "correlations": {
            "K_vs_J": corr_kj,
            "K_vs_zipf_s": corr_ks,
            "K_vs_top1_share": corr_kt1,
        },
    }


def evaluate_date_balanced(groups: dict[str, dict[str, Any]]) -> dict[str, Any]:
    d_min = min(g["n_dates"] for g in groups.values())
    cohorts_full_d: dict[str, Any] = {}
    entries_full_d: list[dict[str, Any]] = []
    entries_s02_full_d: list[dict[str, Any]] = []

    cohorts_min_d: dict[str, Any] = {}
    entries_min_d: list[dict[str, Any]] = []
    entries_s02_min_d: list[dict[str, Any]] = []

    for cat, coh in COHORT_ORDER:
        key = f"{cat}:{coh}"
        g = groups[key]
        res_full = date_balanced_1per_date(g["by_date"], RAREF_DRAWS, f"datebal:1perdate:{key}", n_dates_sample=None)
        cohorts_full_d[key] = res_full
        e_full = {"key": key, "raref": res_full["summary"], "boot": None}
        entries_full_d.append(e_full)
        if cat == "S02":
            entries_s02_full_d.append(e_full)

        if d_min >= 20:
            res_min = date_balanced_1per_date(
                g["by_date"], RAREF_DRAWS, f"datebal:minD:{d_min}:{key}", n_dates_sample=d_min
            )
            cohorts_min_d[key] = res_min
            e_min = {"key": key, "raref": res_min["summary"], "boot": None}
            entries_min_d.append(e_min)
            if cat == "S02":
                entries_s02_min_d.append(e_min)

    def safe_corr_db(entries: list[dict[str, Any]], seed: int) -> dict[str, Any]:
        pairs = [
            (float(e["raref"]["K"]["mean"]), float(e["raref"]["J"]["mean"]))
            for e in entries
            if e["raref"]["K"]["mean"] is not None and e["raref"]["J"]["mean"] is not None
        ]
        if len(pairs) < 3:
            return {}
        return correlation_test([p[0] for p in pairs], [p[1] for p in pairs], seed=seed)

    return {
        "full_dates_per_cohort": {
            "cohorts": cohorts_full_d,
            "heterogeneity_all": compute_heterogeneity(entries_full_d, has_boot=False),
            "heterogeneity_s02": compute_heterogeneity(entries_s02_full_d, has_boot=False),
            "corr_K_vs_J": safe_corr_db(entries_full_d, 20261232),
        },
        "equal_dates_d_min": {
            "d_min": d_min,
            "eligible": d_min >= 20,
            "cohorts": cohorts_min_d,
            "heterogeneity_all": compute_heterogeneity(entries_min_d, has_boot=False) if d_min >= 20 else {},
            "heterogeneity_s02": compute_heterogeneity(entries_s02_min_d, has_boot=False) if d_min >= 20 else {},
            "corr_K_vs_J": safe_corr_db(entries_min_d, 20261233) if d_min >= 20 else {},
        },
    }


def evaluate_lldo(rows: list[dict[str, Any]], groups: dict[str, dict[str, Any]]) -> dict[str, Any]:
    dom_date_of = {k: g["dominant_date"] for k, g in groups.items()}
    lldo_rows = [
        r for r in rows if r["iso_date"] != dom_date_of[f"{r['catalogue']}:{r['cohort']}"]
    ]
    lldo_groups = build_cohort_groups(lldo_rows)

    reg_no_2000_04_09_rows = [
        r for r in rows if not (r["catalogue"] == "S02" and r["cohort"] == "REG" and r["iso_date"] == "2000-04-09")
    ]
    reg_no_2000_04_09_groups = build_cohort_groups(reg_no_2000_04_09_rows)
    reg_specific = evaluate_rarefaction_and_boot(
        {"S02:REG": reg_no_2000_04_09_groups["S02:REG"]}, 500, run_boot=True
    )["cohorts"]["S02:REG"]

    # Check if every cohort still has >= 500 after LLDO; use 500 if all >= 500, else min(500, n_avail)
    cohorts_out: dict[str, Any] = {}
    entries_all: list[dict[str, Any]] = []
    entries_s02: list[dict[str, Any]] = []
    for cat, coh in COHORT_ORDER:
        key = f"{cat}:{coh}"
        g = lldo_groups[key]
        n_t = min(500, g["n_calls"])
        raref = rarefy_cohort(g["all_types"], n_t, RAREF_DRAWS, f"rarefy:{n_t}:{key}")
        boot = date_cluster_bootstrap(g["by_date"], n_t, DATEBOOT_DRAWS, f"dateboot:20261229:{key}")
        cohorts_out[key] = {
            "omitted_date": dom_date_of[key],
            "omitted_calls": groups[key]["dominant_date_calls"],
            "n_calls_remaining": g["n_calls"],
            "n_dates_remaining": g["n_dates"],
            "n_target_used": n_t,
            "rarefaction": raref,
            "date_bootstrap": boot,
        }
        entry = {"key": key, "raref": raref["summary"], "boot": boot["summary"]}
        entries_all.append(entry)
        if cat == "S02":
            entries_s02.append(entry)

    return {
        "reg_without_2000_04_09": reg_specific,
        "cohorts": cohorts_out,
        "heterogeneity_all": compute_heterogeneity(entries_all, has_boot=True),
        "heterogeneity_s02": compute_heterogeneity(entries_s02, has_boot=True),
    }


def determine_verdict(
    primary_500: dict[str, Any],
    sens_300: dict[str, Any],
    date_bal: dict[str, Any],
    lldo: dict[str, Any],
    s02_num_id: dict[str, Any],
) -> tuple[str, str, dict[str, Any]]:
    h_all = primary_500["heterogeneity_all"]
    h_s02 = primary_500["heterogeneity_s02"]
    j_all = h_all["J"]
    s_all = h_all["zipf_s"]
    t1_all = h_all["top1_share"]
    t3_all = h_all["top3_share"]
    db_j = date_bal["full_dates_per_cohort"]["heterogeneity_all"]["J"]

    universal_checks = {
        "ratio_boot_J_le_1p5": j_all["ratio_vs_boot"] <= 1.5,
        "ratio_boot_s_le_1p5": s_all["ratio_vs_boot"] <= 1.5,
        "sd_J_lt_0p05": j_all["sd_between"] < 0.05,
        "sd_s_lt_0p15": s_all["sd_between"] < 0.15,
        "i2_J_lt_0p50": j_all["i2_boot"] < 0.50,
        "i2_s_lt_0p50": s_all["i2_boot"] < 0.50,
        "datebal_narrow": (db_j["sd_between"] < 0.05 or db_j["ratio_vs_raref"] <= 1.5),
        "lldo_narrow": (lldo["heterogeneity_all"]["J"]["sd_between"] < 0.05 or lldo["heterogeneity_all"]["J"]["ratio_vs_boot"] <= 1.5),
        "num_id_narrow": (s02_num_id["heterogeneity_all"]["J"]["sd_between"] < 0.05 or s02_num_id["heterogeneity_all"]["J"]["ratio_vs_boot"] <= 1.5),
    }
    is_universal = (
        ((universal_checks["ratio_boot_J_le_1p5"] and universal_checks["ratio_boot_s_le_1p5"])
         or (universal_checks["sd_J_lt_0p05"] and universal_checks["sd_s_lt_0p15"]))
        and universal_checks["i2_J_lt_0p50"]
        and universal_checks["i2_s_lt_0p50"]
        and universal_checks["datebal_narrow"]
        and universal_checks["lldo_narrow"]
        and universal_checks["num_id_narrow"]
    )
    if is_universal:
        return "UNIVERSAL_CONCENTRATION", "theories/current/clan-repertoire-evenness.md", {"universal_checks": universal_checks}

    conc_hits = [
        m for m, stat in (("zipf_s", s_all), ("top1_share", t1_all), ("top3_share", t3_all))
        if stat["ratio_vs_boot"] >= 2.0 and stat["i2_boot"] >= 0.75 and stat["p_q_boot"] < 0.001
    ]
    divergent_checks = {
        "primary_J_ratio_ge_2": j_all["ratio_vs_boot"] >= 2.0,
        "primary_J_i2_ge_0p75": j_all["i2_boot"] >= 0.75,
        "primary_J_p_lt_0p001": j_all["p_q_boot"] < 0.001,
        "primary_conc_metric_passes": len(conc_hits) >= 1,
        "primary_conc_metrics_passing": conc_hits,
        "raref300_J_ratio_ge_2": sens_300["heterogeneity_all"]["J"]["ratio_vs_boot"] >= 2.0,
        "datebal_J_ratio_raref_ge_2": db_j["ratio_vs_raref"] >= 2.0,
        "datebal_J_sd_ge_0p04": db_j["sd_between"] >= 0.04,
        "lldo_J_ratio_ge_2": lldo["heterogeneity_all"]["J"]["ratio_vs_boot"] >= 2.0,
        "num_id_J_ratio_ge_2": s02_num_id["heterogeneity_all"]["J"]["ratio_vs_boot"] >= 2.0,
        "within_s02_J_ratio_ge_2": h_s02["J"]["ratio_vs_boot"] >= 2.0,
        "within_s02_J_p_lt_0p001": h_s02["J"]["p_q_boot"] < 0.001,
    }
    all_div = all(
        v if isinstance(v, bool) else True for v in divergent_checks.values()
    )
    if all_div:
        return (
            "COHORT_DIVERGENT",
            "theories/failed/clan-repertoire-evenness.md",
            {"universal_checks": universal_checks, "divergent_checks": divergent_checks},
        )
    return (
        "MIXED_OR_DATE_DEPENDENT",
        "theories/failed/clan-repertoire-evenness.md",
        {"universal_checks": universal_checks, "divergent_checks": divergent_checks},
    )


def resolve_default_root() -> Path:
    env = os.environ.get("WHALES_INPUTS_DIR")
    if env:
        return Path(env)
    for cand in (
        Path("../whales2human-inputs"),
        Path("../../whales2human-inputs"),
        Path.home() / "whales2human-inputs",
    ):
        if cand.exists():
            return cand
    return Path.home() / "whales2human-inputs"


def run_self_test() -> None:
    # 1. Uniform repertoire: K = 10 -> J = 1.0, top1 = 0.1, top3 = 0.3, zipf_s = 0.0
    unif = [f"T{i}" for i in range(10) for _ in range(50)]
    mu = sample_metrics(unif)
    assert abs(mu["K"] - 10.0) < 1e-12
    assert abs(mu["J"] - 1.0) < 1e-12
    assert abs(mu["top1_share"] - 0.1) < 1e-12
    assert abs(mu["top3_share"] - 0.3) < 1e-12
    assert abs(mu["zipf_s"] - 0.0) < 1e-12

    # 2. Exact Zipf slope s = 1.0 (c_r = 1000 / r for r = 1..5 -> exact powers)
    zipf_exact = []
    for r in range(1, 6):
        zipf_exact.extend([f"Z{r}"] * round(600 / r))
    mz = sample_metrics(zipf_exact)
    assert abs(mz["zipf_s"] - 1.0) < 1e-3, f"Expected ~1.0, got {mz['zipf_s']}"
    assert mz["zipf_r2"] > 0.999

    # 3. chi2_sf(x, df=2) == exp(-x/2)
    for x in (0.5, 2.0, 7.5, 20.0):
        got = chi2_sf(x, 2)
        exp_val = math.exp(-0.5 * x)
        assert abs(got - exp_val) < 1e-12, f"chi2_sf({x}, 2)={got} vs {exp_val}"

    # 4. Spearman permutation test on exact monotone pair (n=11)
    xs = [float(i) for i in range(1, 12)]
    ys = [float(i * i) for i in range(1, 12)]
    ct = correlation_test(xs, ys, n_perm=500, seed=1)
    assert abs(ct["spearman_rho"] - 1.0) < 1e-12
    assert ct["spearman_p_perm"] < 0.01

    # 5. Deterministic rarefaction repeatability
    r1 = rarefy_cohort(zipf_exact, 300, 20, "rarefy:300:TEST")
    r2 = rarefy_cohort(zipf_exact, 300, 20, "rarefy:300:TEST")
    assert r1 == r2
    print("SELF_TEST PASS")


def changed_by_correction(frozen: dict[str, Any], corrected: dict[str, Any]) -> dict[str, Any]:
    """Keep the verdict and every top-level block that differs from the frozen run."""
    return {k: v for k, v in corrected.items() if k in ("verdict", "destination") or v != frozen[k]}


def analyse(args: argparse.Namespace, drop_second: bool = False) -> dict[str, Any]:
    pairs_drop = load_coda_pairs_drop_lines(args.coda_pairs)
    s02_rows, s02_stats = load_s02(args.s02)
    s782m_rows, s782m_stats = load_s782m(args.s782m, drop_second)
    s01_rows, s01_nopairs_rows, s01_stats = load_s01(args.s01, pairs_drop)

    all_rows = s02_rows + s782m_rows + s01_rows
    groups = build_cohort_groups(all_rows)

    primary_500 = evaluate_rarefaction_and_boot(groups, 500, run_boot=True)
    sens_300 = evaluate_rarefaction_and_boot(groups, 300, run_boot=True)
    date_bal = evaluate_date_balanced(groups)
    lldo = evaluate_lldo(all_rows, groups)

    # Sensitivity: S02 numeric-ID only + S782M + S01
    num_id_rows = [r for r in s02_rows if r["is_numeric_id"]] + s782m_rows + s01_rows
    sens_num_id = evaluate_rarefaction_and_boot(build_cohort_groups(num_id_rows), 500, run_boot=True)

    # Sensitivity: S02 excluding 1992-06-01..1993-04-30 coarse window + S782M + S01
    no_coarse_rows = [r for r in s02_rows if not r["is_coarse_1992_93"]] + s782m_rows + s01_rows
    sens_no_coarse = evaluate_rarefaction_and_boot(build_cohort_groups(no_coarse_rows), 500, run_boot=True)

    # Sensitivity: S782M T-3340 33-row dedup and codamax >= 0.80 (evaluated on S782M cohorts)
    s782m_t3340_rows = [r for r in s782m_rows if not r["is_t3340_second"]]
    sens_s782m_t3340 = evaluate_rarefaction_and_boot(build_cohort_groups(s782m_t3340_rows), 500, run_boot=True)
    s782m_conf80_rows = [r for r in s782m_rows if r["conf80"]]
    sens_s782m_conf80 = evaluate_rarefaction_and_boot(build_cohort_groups(s782m_conf80_rows), 500, run_boot=True)

    # Sensitivity: S01 without coda-pairs.csv removal
    sens_s01_nopairs = evaluate_rarefaction_and_boot(build_cohort_groups(s01_nopairs_rows), 500, run_boot=True)

    verdict, destination, gate_details = determine_verdict(
        primary_500, sens_300, date_bal, lldo, sens_num_id
    )

    return {
        "experiment": "clan-repertoire-evenness",
        "plan_commit": "feee7df2ec",
        "inputs_sha256": EXPECTED_SHA256,
        "parameters": {
            "raref_primary_n": 500,
            "raref_sens_n": 300,
            "raref_draws": RAREF_DRAWS,
            "date_boot_draws": DATEBOOT_DRAWS,
            "perm_draws": PERM_DRAWS,
        },
        "hygiene_stats": {
            "S02": s02_stats,
            "S782M": s782m_stats,
            "S01": s01_stats,
        },
        "verdict": verdict,
        "destination": destination,
        "gate_details": gate_details,
        "primary_500": primary_500,
        "sensitivities": {
            "raref_300": sens_300,
            "date_balanced": date_bal,
            "lldo": lldo,
            "s02_numeric_id": sens_num_id,
            "s02_no_coarse_1992_93": sens_no_coarse,
            "s782m_t3340_dedup": sens_s782m_t3340,
            "s782m_conf80": sens_s782m_conf80,
            "s01_no_pairs_dedup": sens_s01_nopairs,
        },
    }


def main() -> None:
    default_root = resolve_default_root()
    ap = argparse.ArgumentParser(description="Score repertoire concentration, evenness, and Zipf slope across 3 oceans.")
    ap.add_argument("--s02", type=Path, default=default_root / "S02/pacific_coda_data.csv")
    ap.add_argument("--s782m", type=Path, default=default_root / "S782M/data_MedSpermWhales_AnalysedCodas.csv")
    ap.add_argument("--s01", type=Path, default=default_root / "S01/DominicaCodas.csv")
    ap.add_argument("--coda-pairs", type=Path, default=Path("tools/coda-pairs.csv"))
    ap.add_argument("--out", type=Path, default=Path("experiments/clan-repertoire-evenness/results.json"))
    ap.add_argument("--self-test", action="store_true", help="Run synthetic unit self-tests and exit.")
    args = ap.parse_args()

    if args.self_test:
        run_self_test()
        return

    results = analyse(args)
    corrected = analyse(args, drop_second=True)
    results["corrected_t3340"] = changed_by_correction(results, corrected)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(f"VERDICT: {results['verdict']} -> {results['destination']} | corrected {corrected['verdict']}")
    print(
        json.dumps(
            {
                "hygiene_kept": {
                    "S02": results["hygiene_stats"]["S02"]["kept_rows"],
                    "S782M": results["hygiene_stats"]["S782M"]["kept_rows"],
                    "S01": results["hygiene_stats"]["S01"]["kept_rows"],
                },
                "primary_heterogeneity_J": results["primary_500"]["heterogeneity_all"]["J"],
                "primary_heterogeneity_zipf_s": results["primary_500"]["heterogeneity_all"]["zipf_s"],
                "primary_corr_K_J": results["primary_500"]["correlations"]["K_vs_J"],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
