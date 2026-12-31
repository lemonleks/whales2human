#!/usr/bin/env python3
"""Independent stdlib-only verifier for experiments/clan-repertoire-evenness.

Zero imports from score.py. Independently reads the raw external CSVs and
tools/coda-pairs.csv, verifies all SHA-256 digests, re-computes every hygiene
count, metric, rarefaction, date-cluster bootstrap CI, heterogeneity statistic,
correlation, permutation p-value, sensitivity, and verdict against results.json.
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

PINNED_DIGESTS = {
    "S02": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "S782M": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    "S01": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "CODA_PAIRS": "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b",
}

COHORTS = [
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

S02_CLANS = frozenset({"FP", "PALI", "PO", "REG", "RI", "SH", "SI"})
S782M_LOCS = frozenset({"BAL", "HEL"})
S01_CLANS = frozenset({"EC1", "EC2"})
BAD_TYPE_SET = frozenset({"", "#N/A", "NA", "NAN", "?"})
T3340_SECOND_IDS = frozenset(
    list(range(135, 149))
    + [278, 279, 1029, 1030]
    + list(range(1032, 1039))
    + [2976, 3090, 3091, 3092, 3095, 3096, 5917, 6101]
)


def compute_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            blk = fh.read(65536)
            if not blk:
                break
            h.update(blk)
    return h.hexdigest()


def rng_seed(tag: str) -> int:
    return int.from_bytes(hashlib.sha256(tag.encode("utf-8")).digest()[:8], "big")


def to_finite_float(text: str | None) -> float | None:
    if text is None:
        return None
    s = text.strip()
    if not s or s.upper() in {"NA", "#N/A", "NAN", "INF", "-INF"}:
        return None
    try:
        val = float(s)
    except ValueError:
        return None
    return val if math.isfinite(val) else None


def to_exact_int(text: str | None) -> int | None:
    val = to_finite_float(text)
    if val is None:
        return None
    iv = int(val)
    return iv if iv == val else None


def clean_type_label(raw: str | None) -> str | None:
    if raw is None:
        return None
    s = raw.strip()
    su = s.upper()
    if su in BAD_TYPE_SET or "NOISE" in su or "UNCLASS" in su:
        return None
    return s


def read_ici_vector(row: list[str], col_idx: dict[str, int], k_clicks: int, dur: float) -> list[float] | None:
    if k_clicks < 3 or k_clicks > 10 or dur <= 0.0:
        return None
    vec: list[float] = []
    for j in range(1, k_clicks):
        idx = col_idx.get(f"ICI{j}")
        if idx is None or idx >= len(row):
            return None
        g = to_finite_float(row[idx])
        if g is None or g < 0.015:
            return None
        vec.append(g)
    if abs(sum(vec) - dur) > 0.010:
        return None
    return vec


def read_coda_pairs_drops(path: Path) -> set[int]:
    if compute_sha256(path) != PINNED_DIGESTS["CODA_PAIRS"]:
        raise AssertionError("CODA_PAIRS SHA-256 mismatch")
    drops: set[int] = set()
    with path.open("r", encoding="utf-8", newline="") as fh:
        rdr = csv.reader(fh)
        hdr = next(rdr)
        cidx = {name: i for i, name in enumerate(hdr)}
        for row in rdr:
            if row[cidx["table"]] != "DominicaCodas":
                continue
            ct = row[cidx["click_twice"]].strip()
            if ct:
                drops.add(int(ct))
            else:
                l1 = int(row[cidx["line"]])
                l2 = int(row[cidx["other_line"]])
                drops.add(l1 if l1 >= l2 else l2)
    return drops


def read_s02_independent(path: Path) -> tuple[list[dict[str, Any]], dict[str, int]]:
    if compute_sha256(path) != PINNED_DIGESTS["S02"]:
        raise AssertionError("S02 SHA-256 mismatch")
    kept: list[dict[str, Any]] = []
    seen_keys: set[tuple[Any, ...]] = set()
    counts: dict[str, int] = {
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
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        rdr = csv.reader(fh)
        hdr = next(rdr)
        cidx = {name: i for i, name in enumerate(hdr)}
        for row in rdr:
            counts["raw_rows"] += 1
            clan = row[cidx["clan_name"]].strip()
            if clan not in S02_CLANS:
                counts["dropped_bad_clan"] += 1
                continue
            ctype = clean_type_label(row[cidx["coda_type"]])
            if ctype is None:
                counts["dropped_bad_type"] += 1
                continue
            d_raw = row[cidx["date"]].strip()
            y_col = to_exact_int(row[cidx["year"]])
            parts = d_raw.split("-")
            if len(parts) != 3 or len(parts[0]) != 4 or y_col is None:
                counts["dropped_bad_date_or_year"] += 1
                continue
            try:
                dt = datetime.date(int(parts[0]), int(parts[1]), int(parts[2]))
            except ValueError:
                counts["dropped_bad_date_or_year"] += 1
                continue
            if dt.year != y_col:
                counts["dropped_bad_date_or_year"] += 1
                continue
            iso = dt.isoformat()
            nc = to_exact_int(row[cidx["nclicks"]])
            dur = to_finite_float(row[cidx["duration"]])
            if nc is None or dur is None:
                counts["dropped_bad_nclicks_or_ici"] += 1
                continue
            icis = read_ici_vector(row, cidx, nc, dur)
            if icis is None:
                counts["dropped_bad_nclicks_or_ici"] += 1
                continue
            dedup_key = (iso, clan, ctype, nc, tuple(round(x, 6) for x in icis))
            if dedup_key in seen_keys:
                counts["exact_dups_dropped"] += 1
                continue
            seen_keys.add(dedup_key)
            is_num = row[cidx["coda_number"]].strip().isdigit()
            is_coarse = "1992-06-01" <= iso <= "1993-04-30"
            counts["kept_rows"] += 1
            counts["kept_numeric_id" if is_num else "kept_prefixed_id"] += 1
            if is_coarse:
                counts["kept_coarse_1992_93"] += 1
            kept.append(
                {
                    "cat": "S02",
                    "coh": clan,
                    "type": ctype,
                    "date": iso,
                    "num_id": is_num,
                    "coarse": is_coarse,
                }
            )
    return kept, counts


def read_s782m_independent(path: Path, drop_second: bool = False) -> tuple[list[dict[str, Any]], dict[str, int]]:
    if compute_sha256(path) != PINNED_DIGESTS["S782M"]:
        raise AssertionError("S782M SHA-256 mismatch")
    kept: list[dict[str, Any]] = []
    seen_keys: set[tuple[Any, ...]] = set()
    counts: dict[str, int] = {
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
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        rdr = csv.reader(fh)
        hdr = next(rdr)
        cidx = {name: i for i, name in enumerate(hdr)}
        for row in rdr:
            counts["raw_rows"] += 1
            loc = row[cidx["loc"]].strip()
            if loc not in S782M_LOCS:
                counts["dropped_bad_loc"] += 1
                continue
            if row[cidx["codacontam"]].strip() != "clean":
                counts["contam_dropped"] += 1
                continue
            ctype = clean_type_label(row[cidx["codatype"]])
            if ctype is None:
                counts["dropped_bad_type"] += 1
                continue
            y = to_exact_int(row[cidx["year"]])
            m = to_exact_int(row[cidx["month"]])
            d = to_exact_int(row[cidx["day"]])
            if y is None or m is None or d is None:
                counts["dropped_bad_date"] += 1
                continue
            try:
                iso = datetime.date(y, m, d).isoformat()
            except ValueError:
                counts["dropped_bad_date"] += 1
                continue
            nc = to_exact_int(row[cidx["nclicks"]])
            dur = to_finite_float(row[cidx["duration"]])
            if nc is None or dur is None:
                counts["dropped_bad_nclicks_or_ici"] += 1
                continue
            icis = read_ici_vector(row, cidx, nc, dur)
            if icis is None:
                counts["dropped_bad_nclicks_or_ici"] += 1
                continue
            if drop_second and to_exact_int(row[cidx["codanum"]]) in T3340_SECOND_IDS:
                counts["dropped_t3340_second"] = counts.get("dropped_t3340_second", 0) + 1
                continue
            dedup_key = (iso, loc, nc, tuple(round(x, 6) for x in icis))
            if dedup_key in seen_keys:
                counts["exact_dups_dropped"] += 1
                counts["exact_dups_bal" if loc == "BAL" else "exact_dups_hel"] += 1
                continue
            seen_keys.add(dedup_key)
            cmax = to_finite_float(row[cidx["codamax"]])
            cnum = to_exact_int(row[cidx["codanum"]])
            conf80 = cmax is not None and cmax >= 0.80
            t3340 = cnum in T3340_SECOND_IDS
            counts["kept_rows"] += 1
            if conf80:
                counts["kept_conf80"] += 1
            if t3340:
                counts["kept_t3340_second_rows"] += 1
            kept.append(
                {
                    "cat": "S782M",
                    "coh": loc,
                    "type": ctype,
                    "date": iso,
                    "conf80": conf80,
                    "t3340": t3340,
                }
            )
    return kept, counts


def read_s01_independent(path: Path, pair_drops: set[int]) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, int]]:
    if compute_sha256(path) != PINNED_DIGESTS["S01"]:
        raise AssertionError("S01 SHA-256 mismatch")
    kept_dedup: list[dict[str, Any]] = []
    kept_nopairs: list[dict[str, Any]] = []
    seen_dedup: set[tuple[Any, ...]] = set()
    seen_nopairs: set[tuple[Any, ...]] = set()
    counts: dict[str, int] = {
        "raw_rows": 0,
        "pairs_list_lines": len(pair_drops),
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
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        rdr = csv.reader(fh)
        hdr = next(rdr)
        cidx = {name: i for i, name in enumerate(hdr)}
        for line_no, row in enumerate(rdr, start=2):
            counts["raw_rows"] += 1
            clan = row[cidx["Clan"]].strip()
            if clan not in S01_CLANS:
                counts["dropped_bad_clan"] += 1
                continue
            ctype = clean_type_label(row[cidx["CodaType"]])
            if ctype is None:
                counts["dropped_bad_type"] += 1
                continue
            d_raw = row[cidx["Date"]].strip().replace("-", "/")
            parts = d_raw.split("/")
            if len(parts) != 3:
                counts["dropped_bad_date"] += 1
                continue
            try:
                iso = datetime.date(int(parts[2]), int(parts[1]), int(parts[0])).isoformat()
            except ValueError:
                counts["dropped_bad_date"] += 1
                continue
            nc = to_exact_int(row[cidx["nClicks"]])
            dur = to_finite_float(row[cidx["Duration"]])
            if nc is None or dur is None:
                counts["dropped_bad_nclicks_or_ici"] += 1
                continue
            icis = read_ici_vector(row, cidx, nc, dur)
            if icis is None:
                counts["dropped_bad_nclicks_or_ici"] += 1
                continue
            dedup_key = (iso, clan, nc, tuple(round(x, 6) for x in icis))
            rec = {"cat": "S01", "coh": clan, "type": ctype, "date": iso}
            if dedup_key in seen_nopairs:
                counts["exact_dups_dropped_nopairs"] += 1
            else:
                seen_nopairs.add(dedup_key)
                kept_nopairs.append(rec)
                counts["kept_rows_nopairs"] += 1
            if line_no in pair_drops:
                counts["dropped_coda_pairs_after_hygiene"] += 1
                continue
            if dedup_key in seen_dedup:
                counts["exact_dups_dropped_after_pairs"] += 1
                continue
            seen_dedup.add(dedup_key)
            kept_dedup.append(rec)
            counts["kept_rows"] += 1
    return kept_dedup, kept_nopairs, counts


def calc_metrics(types: list[str]) -> dict[str, float | None]:
    n = len(types)
    freqs = sorted(Counter(types).values(), reverse=True)
    k = len(freqs)
    h = 0.0
    for c in freqs:
        p = c / n
        h -= p * math.log(p)
    top1 = freqs[0] / n
    top3 = sum(freqs[:3]) / n
    if k < 2:
        return {"K": float(k), "H": h, "J": None, "top1_share": top1, "top3_share": top3, "zipf_s": None, "zipf_r2": None}
    j = h / math.log(k)
    lx = [math.log(r) for r in range(1, k + 1)]
    ly = [math.log(c) for c in freqs]
    mx = sum(lx) / k
    my = sum(ly) / k
    vx = sum((x - mx) ** 2 for x in lx)
    vy = sum((y - my) ** 2 for y in ly)
    cxy = sum((x - mx) * (y - my) for x, y in zip(lx, ly))
    slope = -cxy / vx
    r2 = (cxy * cxy) / (vx * vy) if vy > 0.0 else 1.0
    return {"K": float(k), "H": h, "J": j, "top1_share": top1, "top3_share": top3, "zipf_s": slope, "zipf_r2": r2}


def lin_quant(sorted_xs: list[float], q: float) -> float:
    if len(sorted_xs) == 1:
        return sorted_xs[0]
    pos = q * (len(sorted_xs) - 1)
    lo = int(pos)
    hi = min(lo + 1, len(sorted_xs) - 1)
    return sorted_xs[lo] + (pos - lo) * (sorted_xs[hi] - sorted_xs[lo])


def summarize(draws: list[dict[str, float | None]]) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    for m in ("K", "H", "J", "top1_share", "top3_share", "zipf_s", "zipf_r2"):
        vals = sorted(float(d[m]) for d in draws if d[m] is not None)
        if not vals:
            out[m] = {"mean": None, "sd": None, "ci_lo": None, "ci_hi": None, "n_valid": 0}
        else:
            mu = sum(vals) / len(vals)
            sd = math.sqrt(sum((v - mu) ** 2 for v in vals) / (len(vals) - 1)) if len(vals) > 1 else 0.0
            out[m] = {"mean": mu, "sd": sd, "ci_lo": lin_quant(vals, 0.025), "ci_hi": lin_quant(vals, 0.975), "n_valid": len(vals)}
    return out


def chi2_upper(x: float, df: int) -> float:
    if x <= 0.0:
        return 1.0
    # Regularized upper incomplete gamma via numerical series / CF
    a = 0.5 * df
    z = 0.5 * x
    gln = math.lgamma(a)
    if z < a + 1.0:
        ap = a
        term = 1.0 / a
        total = term
        for _ in range(500):
            ap += 1.0
            term *= z / ap
            total += term
            if abs(term) < abs(total) * 1e-14:
                break
        return max(0.0, min(1.0, 1.0 - total * math.exp(-z + a * math.log(z) - gln)))
    tiny = 1e-300
    b = z + 1.0 - a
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
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < 1e-14:
            break
    return max(0.0, min(1.0, math.exp(-z + a * math.log(z) - gln) * h))


def ranks_avg(vals: list[float]) -> list[float]:
    order = sorted(range(len(vals)), key=lambda i: vals[i])
    out = [0.0] * len(vals)
    i = 0
    while i < len(vals):
        j = i
        while j + 1 < len(vals) and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        r = 0.5 * (i + j) + 1.0
        for idx in range(i, j + 1):
            out[order[idx]] = r
        i = j + 1
    return out


def corr_pearson(xs: list[float], ys: list[float]) -> float:
    mx = sum(xs) / len(xs)
    my = sum(ys) / len(ys)
    vx = sum((x - mx) ** 2 for x in xs)
    vy = sum((y - my) ** 2 for y in ys)
    if vx <= 0.0 or vy <= 0.0:
        return 0.0
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / math.sqrt(vx * vy)


def _inc_beta_cf(a: float, b: float, x: float) -> float:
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
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < 1e-14:
            break
    return h


def t_pvalue_2sided(r: float, n: int) -> float:
    if n <= 2:
        return 1.0
    if abs(r) >= 1.0 - 1e-15:
        return 0.0
    df = n - 2
    x = df / (df + df * (r * r) / (1.0 - r * r))
    a, b = 0.5 * df, 0.5
    bt = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1.0 - x))
    if x < (a + 1.0) / (a + b + 2.0):
        ib = bt * _inc_beta_cf(a, b, x) / a
    else:
        ib = 1.0 - bt * _inc_beta_cf(b, a, 1.0 - x) / b
    return max(0.0, min(1.0, ib))


def verify_close(label: str, exp: Any, got: Any, tol: float = 1e-12) -> None:
    if isinstance(exp, bool) or exp is None or isinstance(exp, (str, int)):
        if exp != got:
            raise AssertionError(f"Mismatch at {label}: expected {exp!r}, got {got!r}")
    elif isinstance(exp, float):
        if got is None or not isinstance(got, (int, float)) or abs(exp - got) > tol:
            raise AssertionError(f"Float mismatch at {label}: expected {exp!r}, got {got!r} (diff={abs(exp - (got or 0.0))})")
    elif isinstance(exp, list):
        if not isinstance(got, list) or len(exp) != len(got):
            raise AssertionError(f"List mismatch at {label}: len {len(exp)} vs {len(got) if isinstance(got, list) else type(got)}")
        for idx, (a, b) in enumerate(zip(exp, got)):
            verify_close(f"{label}[{idx}]", a, b, tol)
    elif isinstance(exp, dict):
        if not isinstance(got, dict):
            raise AssertionError(f"Dict mismatch at {label}: got {type(got)}")
        for k, v in exp.items():
            if k not in got:
                raise AssertionError(f"Missing key {label}.{k}")
            verify_close(f"{label}.{k}", v, got[k], tol)
        extra = set(got) - set(exp)
        if extra:
            raise AssertionError(f"Extra keys at {label}: {sorted(extra)}")


def build_groups(rows: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    for cat, coh in COHORTS:
        key = f"{cat}:{coh}"
        sub = [r for r in rows if r["cat"] == cat and r["coh"] == coh]
        if not sub:
            continue
        by_d: dict[str, list[str]] = defaultdict(list)
        all_t: list[str] = []
        for r in sub:
            by_d[r["date"]].append(r["type"])
            all_t.append(r["type"])
        dom_d = max(sorted(by_d), key=lambda d: (len(by_d[d]), d))
        out[key] = {
            "cat": cat,
            "coh": coh,
            "n_calls": len(all_t),
            "n_dates": len(by_d),
            "n_types_full": len(set(all_t)),
            "dom_date": dom_d,
            "dom_calls": len(by_d[dom_d]),
            "all_t": all_t,
            "by_d": dict(by_d),
        }
    return out


def eval_regime(groups: dict[str, dict[str, Any]], n_target: int, do_boot: bool = True) -> dict[str, Any]:
    cohorts_out: dict[str, Any] = {}
    ent_all: list[dict[str, Any]] = []
    ent_s02: list[dict[str, Any]] = []
    for cat, coh in COHORTS:
        key = f"{cat}:{coh}"
        if key not in groups:
            continue
        g = groups[key]
        if g["n_calls"] < n_target:
            raref = {"eligible": False, "n_avail": g["n_calls"], "n_target": n_target, "observed": calc_metrics(g["all_t"])}
            boot = None
        else:
            rng_r = random.Random(rng_seed(f"rarefy:{n_target}:{key}"))
            draws_r = [calc_metrics(rng_r.sample(g["all_t"], n_target)) for _ in range(200)]
            raref = {"eligible": True, "n_avail": g["n_calls"], "n_target": n_target, "n_draws": 200, "summary": summarize(draws_r)}
            boot = None
            if do_boot:
                dates = sorted(g["by_d"].keys())
                rng_b = random.Random(rng_seed(f"dateboot:20261229:{key}"))
                draws_b = []
                fb = 0
                for _ in range(1000):
                    bd = rng_b.choices(dates, k=len(dates))
                    pool = [t for d in bd for t in g["by_d"][d]]
                    if len(pool) >= n_target:
                        draws_b.append(calc_metrics(rng_b.sample(pool, n_target)))
                    else:
                        fb += 1
                        draws_b.append(calc_metrics(rng_b.choices(pool, k=n_target)))
                boot = {"n_dates": len(dates), "n_target": n_target, "n_boot": 1000, "fallback_with_replacement": fb, "summary": summarize(draws_b)}
        cohorts_out[key] = {
            "catalogue": cat,
            "cohort": coh,
            "n_calls": g["n_calls"],
            "n_dates": g["n_dates"],
            "n_types_full": g["n_types_full"],
            "dominant_date": g["dom_date"],
            "dominant_date_calls": g["dom_calls"],
            "dominant_date_share": g["dom_calls"] / g["n_calls"],
            "full_observed": calc_metrics(g["all_t"]),
            "rarefaction": raref,
            "date_bootstrap": boot,
        }
        if raref["eligible"]:
            e = {"raref": raref["summary"], "boot": boot["summary"] if boot else None}
            ent_all.append(e)
            if cat == "S02":
                ent_s02.append(e)
    return {
        "n_target": n_target,
        "n_eligible_cohorts": len(ent_all),
        "cohorts": cohorts_out,
        "heterogeneity_all": eval_het(ent_all, do_boot) if len(ent_all) >= 2 else {},
        "heterogeneity_s02": eval_het(ent_s02, do_boot) if len(ent_s02) >= 2 else {},
        "correlations": {
            "K_vs_J": eval_corr(ent_all, "K", "J", 20261229),
            "K_vs_zipf_s": eval_corr(ent_all, "K", "zipf_s", 20261230),
            "K_vs_top1_share": eval_corr(ent_all, "K", "top1_share", 20261231),
        },
    }


def eval_het(entries: list[dict[str, Any]], has_boot: bool) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for m in ("K", "J", "top1_share", "top3_share", "zipf_s"):
        val = [e for e in entries if e["raref"][m]["mean"] is not None and (not has_boot or e["boot"][m]["mean"] is not None)]
        c = len(val)
        if c < 2:
            out[m] = {"n_cohorts": c}
            continue
        mus = [float(e["raref"][m]["mean"]) for e in val]
        sds_r = [float(e["raref"][m]["sd"]) for e in val]
        mu = sum(mus) / c
        sd_b = math.sqrt(sum((x - mu) ** 2 for x in mus) / (c - 1))
        smus = sorted(mus)
        iqr = lin_quant(smus, 0.75) - lin_quant(smus, 0.25)
        rms_r = math.sqrt(sum(s * s for s in sds_r) / c)
        rec: dict[str, Any] = {
            "n_cohorts": c,
            "mean": mu,
            "sd_between": sd_b,
            "min": smus[0],
            "max": smus[-1],
            "range": smus[-1] - smus[0],
            "iqr": iqr,
            "rms_sd_raref": rms_r,
            "ratio_vs_raref": sd_b / rms_r if rms_r > 0.0 else 0.0,
        }
        if has_boot:
            sds_b = [float(e["boot"][m]["sd"]) for e in val]
            rms_b = math.sqrt(sum(s * s for s in sds_b) / c)
            ws = [1.0 / (s * s) if s > 1e-15 else 1e30 for s in sds_b]
            wm = sum(w * x for w, x in zip(ws, mus)) / sum(ws)
            qb = sum(w * ((x - wm) ** 2) for w, x in zip(ws, mus))
            df = c - 1
            i2 = max(0.0, (qb - df) / qb) if qb > 0.0 else 0.0
            pq = chi2_upper(qb, df)
            disj = 0
            tot_p = c * (c - 1) // 2
            for i in range(c):
                for j in range(i + 1, c):
                    if val[i]["boot"][m]["ci_hi"] < val[j]["boot"][m]["ci_lo"] or val[j]["boot"][m]["ci_hi"] < val[i]["boot"][m]["ci_lo"]:
                        disj += 1
            rec.update({
                "rms_sd_boot": rms_b,
                "ratio_vs_boot": sd_b / rms_b if rms_b > 0.0 else 0.0,
                "weighted_mean": wm,
                "cochran_q_boot": qb,
                "df": df,
                "i2_boot": i2,
                "p_q_boot": pq,
                "disjoint_ci_pairs": disj,
                "total_pairs": tot_p,
                "disjoint_ci_frac": disj / tot_p if tot_p else 0.0,
            })
        out[m] = rec
    return out


def eval_corr(entries: list[dict[str, Any]], mx: str, my: str, seed: int) -> dict[str, Any]:
    pairs = [(float(e["raref"][mx]["mean"]), float(e["raref"][my]["mean"])) for e in entries if e["raref"][mx]["mean"] is not None and e["raref"][my]["mean"] is not None]
    if len(pairs) < 3:
        return {}
    xs = [p[0] for p in pairs]
    ys = [p[1] for p in pairs]
    rx = ranks_avg(xs)
    ry = ranks_avg(ys)
    rho = corr_pearson(rx, ry)
    r = corr_pearson(xs, ys)
    rng = random.Random(seed)
    ex_rho = 0
    ex_r = 0
    ryp = list(ry)
    yp = list(ys)
    for _ in range(20000):
        rng.shuffle(ryp)
        if abs(corr_pearson(rx, ryp)) >= abs(rho) - 1e-12:
            ex_rho += 1
        rng.shuffle(yp)
        if abs(corr_pearson(xs, yp)) >= abs(r) - 1e-12:
            ex_r += 1
    n_p = len(pairs)
    return {
        "n": n_p,
        "spearman_rho": rho,
        "spearman_p_perm": (1 + ex_rho) / 20001,
        "spearman_p_t": t_pvalue_2sided(rho, n_p),
        "pearson_r": r,
        "pearson_p_perm": (1 + ex_r) / 20001,
        "pearson_p_t": t_pvalue_2sided(r, n_p),
        "n_perm": 20000,
    }


def resolve_root() -> Path:
    env = os.environ.get("WHALES_INPUTS_DIR")
    if env:
        return Path(env)
    for c in (Path("../whales2human-inputs"), Path("../../whales2human-inputs"), Path.home() / "whales2human-inputs"):
        if c.exists():
            return c
    return Path.home() / "whales2human-inputs"


def main() -> None:
    root = resolve_root()
    ap = argparse.ArgumentParser(description="Independent verifier for clan-repertoire-evenness.")
    ap.add_argument("--s02", type=Path, default=root / "S02/pacific_coda_data.csv")
    ap.add_argument("--s782m", type=Path, default=root / "S782M/data_MedSpermWhales_AnalysedCodas.csv")
    ap.add_argument("--s01", type=Path, default=root / "S01/DominicaCodas.csv")
    ap.add_argument("--coda-pairs", type=Path, default=Path("tools/coda-pairs.csv"))
    ap.add_argument("--results", type=Path, default=Path("experiments/clan-repertoire-evenness/results.json"))
    args = ap.parse_args()

    res = json.loads(args.results.read_text(encoding="utf-8"))
    verify(args, res, "frozen")
    verify(args, {**res, **res["corrected_t3340"]}, "corrected")


def verify(args: argparse.Namespace, res: dict[str, Any], label: str) -> None:
    verify_close("inputs_sha256", res["inputs_sha256"], PINNED_DIGESTS)

    pair_drops = read_coda_pairs_drops(args.coda_pairs)
    s02_rows, s02_st = read_s02_independent(args.s02)
    s782m_rows, s782m_st = read_s782m_independent(args.s782m, label == "corrected")
    s01_rows, s01_nopairs_rows, s01_st = read_s01_independent(args.s01, pair_drops)

    verify_close("hygiene_stats.S02", res["hygiene_stats"]["S02"], s02_st)
    verify_close("hygiene_stats.S782M", res["hygiene_stats"]["S782M"], s782m_st)
    verify_close("hygiene_stats.S01", res["hygiene_stats"]["S01"], s01_st)

    all_rows = s02_rows + s782m_rows + s01_rows
    groups = build_groups(all_rows)

    p500 = eval_regime(groups, 500, True)
    verify_close("primary_500", res["primary_500"], p500)

    s300 = eval_regime(groups, 300, True)
    verify_close("sensitivities.raref_300", res["sensitivities"]["raref_300"], s300)

    # Date-balanced
    ent_db: list[dict[str, Any]] = []
    ent_db_s02: list[dict[str, Any]] = []
    for cat, coh in COHORTS:
        key = f"{cat}:{coh}"
        g = groups[key]
        dates = sorted(g["by_d"].keys())
        rng = random.Random(rng_seed(f"datebal:1perdate:{key}"))
        draws = [calc_metrics([rng.choice(g["by_d"][d]) for d in dates]) for _ in range(200)]
        summ = summarize(draws)
        verify_close(f"sensitivities.date_balanced.full_dates_per_cohort.cohorts.{key}.summary", res["sensitivities"]["date_balanced"]["full_dates_per_cohort"]["cohorts"][key]["summary"], summ)
        e = {"raref": summ, "boot": None}
        ent_db.append(e)
        if cat == "S02":
            ent_db_s02.append(e)
    verify_close("sensitivities.date_balanced.full_dates_per_cohort.heterogeneity_all", res["sensitivities"]["date_balanced"]["full_dates_per_cohort"]["heterogeneity_all"], eval_het(ent_db, False))
    verify_close("sensitivities.date_balanced.full_dates_per_cohort.heterogeneity_s02", res["sensitivities"]["date_balanced"]["full_dates_per_cohort"]["heterogeneity_s02"], eval_het(ent_db_s02, False))
    verify_close("sensitivities.date_balanced.full_dates_per_cohort.corr_K_vs_J", res["sensitivities"]["date_balanced"]["full_dates_per_cohort"]["corr_K_vs_J"], eval_corr(ent_db, "K", "J", 20261232))

    # LLDO & REG 2000-04-09
    reg_no_dom = [r for r in all_rows if not (r["cat"] == "S02" and r["coh"] == "REG" and r["date"] == "2000-04-09")]
    reg_res = eval_regime({"S02:REG": build_groups(reg_no_dom)["S02:REG"]}, 500, True)["cohorts"]["S02:REG"]
    verify_close("sensitivities.lldo.reg_without_2000_04_09", res["sensitivities"]["lldo"]["reg_without_2000_04_09"], reg_res)

    dom_map = {k: g["dom_date"] for k, g in groups.items()}
    lldo_rows = [r for r in all_rows if r["date"] != dom_map[f"{r['cat']}:{r['coh']}"]]
    lldo_groups = build_groups(lldo_rows)
    lldo_ent_all = []
    lldo_ent_s02 = []
    for cat, coh in COHORTS:
        key = f"{cat}:{coh}"
        g = lldo_groups[key]
        nt = min(500, g["n_calls"])
        r_res = eval_regime({key: g}, nt, True)["cohorts"][key]
        verify_close(f"sensitivities.lldo.cohorts.{key}.rarefaction", res["sensitivities"]["lldo"]["cohorts"][key]["rarefaction"], r_res["rarefaction"])
        verify_close(f"sensitivities.lldo.cohorts.{key}.date_bootstrap", res["sensitivities"]["lldo"]["cohorts"][key]["date_bootstrap"], r_res["date_bootstrap"])
        e = {"raref": r_res["rarefaction"]["summary"], "boot": r_res["date_bootstrap"]["summary"]}
        lldo_ent_all.append(e)
        if cat == "S02":
            lldo_ent_s02.append(e)
    lldo_het_all = eval_het(lldo_ent_all, True)
    verify_close("sensitivities.lldo.heterogeneity_all", res["sensitivities"]["lldo"]["heterogeneity_all"], lldo_het_all)
    verify_close("sensitivities.lldo.heterogeneity_s02", res["sensitivities"]["lldo"]["heterogeneity_s02"], eval_het(lldo_ent_s02, True))

    # Other sensitivities
    s02_num = eval_regime(build_groups([r for r in s02_rows if r["num_id"]] + s782m_rows + s01_rows), 500, True)
    verify_close("sensitivities.s02_numeric_id", res["sensitivities"]["s02_numeric_id"], s02_num)

    s02_nc = eval_regime(build_groups([r for r in s02_rows if not r["coarse"]] + s782m_rows + s01_rows), 500, True)
    verify_close("sensitivities.s02_no_coarse_1992_93", res["sensitivities"]["s02_no_coarse_1992_93"], s02_nc)

    s782m_t3340 = eval_regime(build_groups([r for r in s782m_rows if not r["t3340"]]), 500, True)
    verify_close("sensitivities.s782m_t3340_dedup", res["sensitivities"]["s782m_t3340_dedup"], s782m_t3340)

    s782m_c80 = eval_regime(build_groups([r for r in s782m_rows if r["conf80"]]), 500, True)
    verify_close("sensitivities.s782m_conf80", res["sensitivities"]["s782m_conf80"], s782m_c80)

    s01_np = eval_regime(build_groups(s01_nopairs_rows), 500, True)
    verify_close("sensitivities.s01_no_pairs_dedup", res["sensitivities"]["s01_no_pairs_dedup"], s01_np)

    # Independently check verdict logic
    j_all = p500["heterogeneity_all"]["J"]
    s_all = p500["heterogeneity_all"]["zipf_s"]
    db_j = eval_het(ent_db, False)["J"]
    is_univ = (
        ((j_all["ratio_vs_boot"] <= 1.5 and s_all["ratio_vs_boot"] <= 1.5)
         or (j_all["sd_between"] < 0.05 and s_all["sd_between"] < 0.15))
        and j_all["i2_boot"] < 0.50
        and s_all["i2_boot"] < 0.50
        and (db_j["sd_between"] < 0.05 or db_j["ratio_vs_raref"] <= 1.5)
        and (lldo_het_all["J"]["sd_between"] < 0.05 or lldo_het_all["J"]["ratio_vs_boot"] <= 1.5)
        and (s02_num["heterogeneity_all"]["J"]["sd_between"] < 0.05 or s02_num["heterogeneity_all"]["J"]["ratio_vs_boot"] <= 1.5)
    )
    conc_ok = any(
        p500["heterogeneity_all"][m]["ratio_vs_boot"] >= 2.0
        and p500["heterogeneity_all"][m]["i2_boot"] >= 0.75
        and p500["heterogeneity_all"][m]["p_q_boot"] < 0.001
        for m in ("zipf_s", "top1_share", "top3_share")
    )
    is_div = (
        j_all["ratio_vs_boot"] >= 2.0
        and j_all["i2_boot"] >= 0.75
        and j_all["p_q_boot"] < 0.001
        and conc_ok
        and s300["heterogeneity_all"]["J"]["ratio_vs_boot"] >= 2.0
        and db_j["ratio_vs_raref"] >= 2.0
        and db_j["sd_between"] >= 0.04
        and lldo_het_all["J"]["ratio_vs_boot"] >= 2.0
        and s02_num["heterogeneity_all"]["J"]["ratio_vs_boot"] >= 2.0
        and p500["heterogeneity_s02"]["J"]["ratio_vs_boot"] >= 2.0
        and p500["heterogeneity_s02"]["J"]["p_q_boot"] < 0.001
    )
    exp_verdict = "UNIVERSAL_CONCENTRATION" if is_univ else ("COHORT_DIVERGENT" if is_div else "MIXED_OR_DATE_DEPENDENT")
    exp_dest = "theories/current/clan-repertoire-evenness.md" if is_univ else "theories/failed/clan-repertoire-evenness.md"
    verify_close("verdict", res["verdict"], exp_verdict)
    verify_close("destination", res["destination"], exp_dest)

    print(
        f"CHECK PASS ({label} run): 11 cohorts verified at tol=1e-12 | verdict={exp_verdict} -> {exp_dest} | "
        f"J_sd={j_all['sd_between']:.4f} ratio_boot={j_all['ratio_vs_boot']:.3f} rho_KJ={p500['correlations']['K_vs_J']['spearman_rho']:.4f}"
    )


if __name__ == "__main__":
    main()
