#!/usr/bin/env python3
"""Score log terminal-gap ratio (R_term) scaling across click counts n = 4..10.

Stdlib-only (Python 3.11+) implementation of experiments/terminal-gap-ratio-scaling/plan.md.
Usage:
    python3 -I experiments/terminal-gap-ratio-scaling/score.py --self-test
    python3 -I experiments/terminal-gap-ratio-scaling/score.py --inputs-dir D
"""
from __future__ import annotations

import argparse
import collections
import csv
import datetime
import hashlib
import json
import math
import pathlib
import random
import statistics
import sys
from typing import Any, Dict, List, Optional, Sequence, Tuple

FROZEN_PLAN_COMMIT = "4bdceaae9da86d67936bad3948d347efc7a8c1eb"
BASE_SEED = 20261229
BOOT_DRAWS = 1000
PERM_DRAWS = 2000
MIN_ICI = 0.015
MIN_N = 4
MAX_N = 10
MIN_DATE_CODAS = 5
MIN_DATE_DISTINCT_N = 2
Z_95 = 1.959963984540054
SW106A_CUTOFF_S = 30625.0
COARSE_FROM = "1992-06-01"
COARSE_TO = "1993-04-30"
COARSE_GRID_S = 0.005
COARSE_SLACK_S = 0.000051
NON_REG_RATIO = 1.3

EXPECTED_SHA256 = {
    "S02": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "S782M": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    "S01": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "S03": "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d",
    "S19A": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
}

REL_PATHS = {
    "S02": ("S02", "pacific_coda_data.csv"),
    "S782M": ("S782M", "data_MedSpermWhales_AnalysedCodas.csv"),
    "S01": ("S01", "DominicaCodas.csv"),
    "S03": ("S03", "codasp.galapagos.20260423.csv"),
    "S19A": ("S19A", "dswp-2014-2016-retagged-maor-2025.csv"),
}

CANONICAL_COHORTS = [
    "S02_REG",
    "S02_SH",
    "S02_FP",
    "S02_PALI",
    "S02_PO",
    "S02_RI",
    "S02_SI",
    "S782M_BAL",
    "S782M_HEL",
    "S01_EC1",
    "S01_EC2",
    "S03_GAL",
    "S19A_FOCAL",
]

PRIMARY_12_COHORTS = CANONICAL_COHORTS[:12]

COHORT_META = {
    "S02_REG": ("S02", "Pacific (REG)"),
    "S02_SH": ("S02", "Pacific (SH)"),
    "S02_FP": ("S02", "Pacific (FP)"),
    "S02_PALI": ("S02", "Pacific (PALI)"),
    "S02_PO": ("S02", "Pacific (PO)"),
    "S02_RI": ("S02", "Pacific (RI)"),
    "S02_SI": ("S02", "Pacific (SI)"),
    "S782M_BAL": ("S782M", "Mediterranean (BAL)"),
    "S782M_HEL": ("S782M", "Mediterranean (HEL)"),
    "S01_EC1": ("S01", "Caribbean (EC1)"),
    "S01_EC2": ("S01", "Caribbean (EC2)"),
    "S03_GAL": ("S03", "Galapagos 2023"),
    "S19A_FOCAL": ("S19A", "Dominica focal (overlaps S01)"),
}

S02_CLANS = {"REG", "SH", "FP", "PALI", "PO", "RI", "SI"}
S782M_LOCS = {"BAL", "HEL"}
S01_CLANS = {"EC1", "EC2"}
BAD_LABELS = {"", "na", "#n/a", "unk", "noise", "-noise", "i"}
HEBREW_MONTHS = {
    "ינואר": 1,
    "פברואר": 2,
    "מרץ": 3,
    "אפריל": 4,
    "מאי": 5,
    "יוני": 6,
    "יולי": 7,
    "אוגוסט": 8,
    "ספטמבר": 9,
    "אוקטובר": 10,
    "נובמבר": 11,
    "דצמבר": 12,
}


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_exact_int(raw: str) -> Optional[int]:
    s = raw.strip()
    if not s:
        return None
    try:
        return int(s)
    except ValueError:
        return None


def parse_finite_float(raw: str) -> Optional[float]:
    s = raw.strip()
    if not s:
        return None
    try:
        v = float(s)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def is_bad_coda_type(raw: str) -> bool:
    low = raw.strip().lower()
    return low in BAD_LABELS or low.endswith("-noise")


def extract_icis(row: Dict[str, str], m: int, max_col: int) -> Tuple[Optional[Tuple[float, ...]], Optional[str]]:
    icis: List[float] = []
    for k in range(1, m + 1):
        val = parse_finite_float(row.get(f"ICI{k}", ""))
        if val is None or val < MIN_ICI:
            return None, "ici"
        icis.append(val)
    for k in range(m + 1, max_col + 1):
        raw = row.get(f"ICI{k}", "").strip()
        if raw:
            val = parse_finite_float(raw)
            if val is None or abs(val) > 0.0:
                return None, "trailing_ici"
    return tuple(icis), None


def parse_s02_date(raw: str) -> Optional[str]:
    s = raw.strip()
    if len(s) != 10:
        return None
    try:
        return datetime.date.fromisoformat(s).isoformat()
    except ValueError:
        return None


def parse_dmy_date(raw: str, allow_hebrew: bool = False) -> Optional[str]:
    s = raw.strip().replace("/", "-")
    parts = s.split("-")
    if len(parts) != 3:
        return None
    # Support YYYY-MM-DD if present alongside DD-MM-YYYY
    if len(parts[0]) == 4 and parts[0].isdigit():
        y = parse_exact_int(parts[0])
        m = parse_exact_int(parts[1])
        d = parse_exact_int(parts[2])
        if y is not None and m is not None and d is not None:
            try:
                return datetime.date(y, m, d).isoformat()
            except ValueError:
                return None
        return None
    day = parse_exact_int(parts[0])
    year = parse_exact_int(parts[2])
    m_raw = parts[1].strip()
    month = parse_exact_int(m_raw)
    if month is None and allow_hebrew and m_raw in HEBREW_MONTHS:
        month = HEBREW_MONTHS[m_raw]
    if day is None or month is None or year is None:
        return None
    try:
        return datetime.date(year, month, day).isoformat()
    except ValueError:
        return None


def parse_yyyymmdd(raw: str) -> Optional[str]:
    s = raw.strip()
    if len(s) != 8 or not s.isdigit():
        return None
    try:
        return datetime.date(int(s[0:4]), int(s[4:6]), int(s[6:8])).isoformat()
    except ValueError:
        return None


def on_coarse_steps(iso_date: str, icis: Sequence[float]) -> bool:
    if not (COARSE_FROM <= iso_date <= COARSE_TO):
        return False
    return all(abs(g - COARSE_GRID_S * round(g / COARSE_GRID_S)) < COARSE_SLACK_S for g in icis)


def is_non_regular(icis: Sequence[float]) -> bool:
    return (max(icis) / min(icis)) >= NON_REG_RATIO


def compute_log_terminal_ratio(icis: Sequence[float]) -> float:
    interior = icis[:-1]
    med_int = statistics.median(interior)
    return math.log(icis[-1] / med_int)


def linear_quantile(sorted_vals: Sequence[float], q: float) -> float:
    n = len(sorted_vals)
    pos = q * (n - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return sorted_vals[lo]
    frac = pos - lo
    return sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac


def ols_slope(xs: Sequence[float], ys: Sequence[float]) -> float:
    n = len(xs)
    x_bar = sum(xs) / n
    y_bar = sum(ys) / n
    sxx = 0.0
    sxy = 0.0
    for x, y in zip(xs, ys):
        dx = x - x_bar
        sxx += dx * dx
        sxy += dx * (y - y_bar)
    return sxy / sxx


def load_coda_pairs(pairs_path: pathlib.Path) -> Tuple[str, Dict[str, List[Dict[str, int]]]]:
    if not pairs_path.is_file():
        raise FileNotFoundError(f"Missing coda-pairs file: {pairs_path.name}")
    digest = sha256_file(pairs_path)
    by_table: Dict[str, List[Dict[str, int]]] = collections.defaultdict(list)
    with pairs_path.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            tbl = row["table"].strip()
            line = int(row["line"])
            other = int(row["other_line"])
            ct_raw = row.get("click_twice", "").strip()
            click_twice = int(ct_raw) if ct_raw else 0
            behind = click_twice if click_twice else max(line, other)
            by_table[tbl].append({
                "line": line,
                "other_line": other,
                "click_twice": click_twice,
                "behind": behind,
            })
    return digest, dict(by_table)


# Second copies listed by T-3340 (experiments/mediterranean-repeats/README.md), by codanum.
T3340_SECOND_CODANUMS = frozenset(
    list(range(135, 149)) + [278, 279, 1029, 1030] + list(range(1032, 1039))
    + [2976, 3090, 3091, 3092, 3095, 3096, 5917, 6101]
)


def load_all_cohorts(inputs_dir: pathlib.Path, pairs_path: pathlib.Path, drop_second: bool = False) -> Dict[str, Any]:
    checksums: Dict[str, str] = {}
    for src_id, rel in REL_PATHS.items():
        fpath = inputs_dir.joinpath(*rel)
        if not fpath.is_file():
            raise FileNotFoundError(f"Missing input file for {src_id}: {fpath.name}")
        digest = sha256_file(fpath)
        if digest != EXPECTED_SHA256[src_id]:
            raise ValueError(f"SHA-256 mismatch for {src_id}: got {digest}, expected {EXPECTED_SHA256[src_id]}")
        checksums[src_id] = digest

    pairs_sha, pairs_by_table = load_coda_pairs(pairs_path)
    checksums["coda_pairs_csv"] = pairs_sha

    cohort_rows: Dict[str, List[Dict[str, Any]]] = {c: [] for c in CANONICAL_COHORTS}
    dataset_stats: Dict[str, Dict[str, Any]] = {}

    # 1. S02
    s02_excl: Dict[str, int] = collections.Counter()
    s02_total = 0
    s02_seen = set()
    s02_dups: Dict[str, int] = collections.Counter()
    s02_coarse = 0
    with inputs_dir.joinpath(*REL_PATHS["S02"]).open("r", encoding="utf-8-sig", newline="") as f:
        for row_line, row in enumerate(csv.DictReader(f), 2):
            s02_total += 1
            iso_date = parse_s02_date(row.get("date", ""))
            if iso_date is None:
                s02_excl["date"] += 1
                continue
            clan = row.get("clan_name", "").strip()
            if clan not in S02_CLANS:
                s02_excl["clan"] += 1
                continue
            n = parse_exact_int(row.get("nclicks", ""))
            if n is None or n < MIN_N or n > MAX_N:
                s02_excl["nclicks"] += 1
                continue
            # Numeric coda_type check (per SOURCES.md all n=4..10 valid rows have integer coda_type)
            ct_int = parse_exact_int(row.get("coda_type", ""))
            if ct_int is None:
                s02_excl["coda_type_non_numeric"] += 1
                continue
            icis, err = extract_icis(row, n - 1, 30)
            if err is not None:
                s02_excl[err] += 1
                continue
            cohort = f"S02_{clan}"
            rounded = tuple(round(x, 6) for x in icis)
            key = (cohort, iso_date, n, rounded)
            if key in s02_seen:
                s02_dups[cohort] += 1
                continue
            s02_seen.add(key)
            coarse = on_coarse_steps(iso_date, icis)
            if coarse:
                s02_coarse += 1
            cohort_rows[cohort].append({
                "line": row_line,
                "date": iso_date,
                "n": n,
                "icis": icis,
                "r_term": compute_log_terminal_ratio(icis),
                "coarse": coarse,
                "non_regular": is_non_regular(icis),
            })
    dataset_stats["S02"] = {
        "total_rows": s02_total,
        "excluded": dict(sorted(s02_excl.items())),
        "duplicates_collapsed": sum(s02_dups.values()),
        "duplicates_by_cohort": dict(sorted(s02_dups.items())),
        "coarse_step_rows_retained": s02_coarse,
        "retained_unique": sum(len(cohort_rows[f"S02_{c}"]) for c in sorted(S02_CLANS)),
    }

    # 2. S782M
    s7_excl: Dict[str, int] = collections.Counter()
    s7_total = 0
    s7_seen = set()
    s7_dups: Dict[str, int] = collections.Counter()
    with inputs_dir.joinpath(*REL_PATHS["S782M"]).open("r", encoding="utf-8-sig", newline="") as f:
        for row_line, row in enumerate(csv.DictReader(f), 2):
            s7_total += 1
            if row.get("codacontam", "").strip().lower() != "clean":
                s7_excl["contam"] += 1
                continue
            y = parse_exact_int(row.get("year", ""))
            mo = parse_exact_int(row.get("month", ""))
            da = parse_exact_int(row.get("day", ""))
            if y is None or mo is None or da is None:
                s7_excl["date"] += 1
                continue
            try:
                iso_date = datetime.date(y, mo, da).isoformat()
            except ValueError:
                s7_excl["date"] += 1
                continue
            loc = row.get("loc", "").strip()
            if loc not in S782M_LOCS:
                s7_excl["loc"] += 1
                continue
            n = parse_exact_int(row.get("nclicks", ""))
            if n is None or n < MIN_N or n > MAX_N:
                s7_excl["nclicks"] += 1
                continue
            icis, err = extract_icis(row, n - 1, 9)
            if err is not None:
                s7_excl[err] += 1
                continue
            if drop_second and parse_exact_int(row.get("codanum", "")) in T3340_SECOND_CODANUMS:
                s7_excl["t3340_second"] += 1
                continue
            cohort = f"S782M_{loc}"
            rounded = tuple(round(x, 6) for x in icis)
            key = (cohort, iso_date, n, rounded)
            if key in s7_seen:
                s7_dups[cohort] += 1
                continue
            s7_seen.add(key)
            cohort_rows[cohort].append({
                "line": row_line,
                "date": iso_date,
                "n": n,
                "icis": icis,
                "r_term": compute_log_terminal_ratio(icis),
                "coarse": False,
                "non_regular": is_non_regular(icis),
            })
    dataset_stats["S782M"] = {
        "total_rows": s7_total,
        "excluded": dict(sorted(s7_excl.items())),
        "duplicates_collapsed": sum(s7_dups.values()),
        "duplicates_by_cohort": dict(sorted(s7_dups.items())),
        "retained_unique": sum(len(cohort_rows[f"S782M_{loc}"]) for loc in sorted(S782M_LOCS)),
    }

    # 3. S01 (DominicaCodas.csv, deduped via tools/coda-pairs.csv once + exact dedup)
    s01_excl: Dict[str, int] = collections.Counter()
    s01_total = 0
    s01_eligible: List[Tuple[str, int, str, int, Tuple[float, ...]]] = []
    with inputs_dir.joinpath(*REL_PATHS["S01"]).open("r", encoding="utf-8-sig", newline="") as f:
        for row_line, row in enumerate(csv.DictReader(f), 2):
            s01_total += 1
            iso_date = parse_dmy_date(row.get("Date", ""), allow_hebrew=False)
            if iso_date is None:
                s01_excl["date"] += 1
                continue
            clan = row.get("Clan", "").strip()
            if clan not in S01_CLANS:
                s01_excl["clan"] += 1
                continue
            if is_bad_coda_type(row.get("CodaType", "")):
                s01_excl["codatype"] += 1
                continue
            n = parse_exact_int(row.get("nClicks", ""))
            if n is None or n < MIN_N or n > MAX_N:
                s01_excl["nclicks"] += 1
                continue
            icis, err = extract_icis(row, n - 1, 9)
            if err is not None:
                s01_excl[err] += 1
                continue
            s01_eligible.append((f"S01_{clan}", row_line, iso_date, n, icis))

    s01_eligible_lines = {item[1] for item in s01_eligible}
    s01_pairs_here = [
        p for p in pairs_by_table.get("DominicaCodas", [])
        if p["line"] in s01_eligible_lines and p["other_line"] in s01_eligible_lines
    ]
    s01_drop_pairs = {p["behind"] for p in s01_pairs_here}
    s01_seen = set()
    s01_exact_dups: Dict[str, int] = collections.Counter()
    s01_pair_dups: Dict[str, int] = collections.Counter()
    for cohort, row_line, iso_date, n, icis in s01_eligible:
        if row_line in s01_drop_pairs:
            s01_pair_dups[cohort] += 1
            continue
        rounded = tuple(round(x, 6) for x in icis)
        key = (cohort, iso_date, n, rounded)
        if key in s01_seen:
            s01_exact_dups[cohort] += 1
            continue
        s01_seen.add(key)
        cohort_rows[cohort].append({
            "line": row_line,
            "date": iso_date,
            "n": n,
            "icis": icis,
            "r_term": compute_log_terminal_ratio(icis),
            "coarse": False,
            "non_regular": is_non_regular(icis),
        })
    dataset_stats["S01"] = {
        "total_rows": s01_total,
        "excluded": dict(sorted(s01_excl.items())),
        "coda_pairs_matched": len(s01_pairs_here),
        "coda_pairs_dropped": sum(s01_pair_dups.values()),
        "coda_pairs_dropped_by_cohort": dict(sorted(s01_pair_dups.items())),
        "exact_duplicates_collapsed": sum(s01_exact_dups.values()),
        "exact_duplicates_by_cohort": dict(sorted(s01_exact_dups.items())),
        "retained_unique": sum(len(cohort_rows[f"S01_{c}"]) for c in sorted(S01_CLANS)),
    }

    # 4. S03
    s03_excl: Dict[str, int] = collections.Counter()
    s03_total = 0
    s03_seen = set()
    s03_dups = 0
    with inputs_dir.joinpath(*REL_PATHS["S03"]).open("r", encoding="utf-8-sig", newline="") as f:
        for row_line, row in enumerate(csv.DictReader(f), 2):
            s03_total += 1
            iso_date = parse_yyyymmdd(row.get("date", ""))
            if iso_date is None:
                s03_excl["date"] += 1
                continue
            raw_vals = [row.get(f"ICI{k}", "").strip() for k in range(1, 26)]
            m = 0
            seen_empty = False
            bad_contig = False
            for rv in raw_vals:
                if rv == "":
                    seen_empty = True
                else:
                    if seen_empty:
                        bad_contig = True
                        break
                    m += 1
            if bad_contig:
                s03_excl["non_contiguous_ici"] += 1
                continue
            n = m + 1
            if n < MIN_N or n > MAX_N:
                s03_excl["nclicks"] += 1
                continue
            icis_list: List[float] = []
            bad_ici = False
            for k in range(m):
                val = parse_finite_float(raw_vals[k])
                if val is None or val < MIN_ICI:
                    bad_ici = True
                    break
                icis_list.append(val)
            if bad_ici:
                s03_excl["ici"] += 1
                continue
            icis = tuple(icis_list)
            rounded = tuple(round(x, 6) for x in icis)
            key = ("S03_GAL", iso_date, n, rounded)
            if key in s03_seen:
                s03_dups += 1
                continue
            s03_seen.add(key)
            cohort_rows["S03_GAL"].append({
                "line": row_line,
                "date": iso_date,
                "n": n,
                "icis": icis,
                "r_term": compute_log_terminal_ratio(icis),
                "coarse": False,
                "non_regular": is_non_regular(icis),
            })
    dataset_stats["S03"] = {
        "total_rows": s03_total,
        "excluded": dict(sorted(s03_excl.items())),
        "duplicates_collapsed": s03_dups,
        "retained_unique": len(cohort_rows["S03_GAL"]),
    }

    # 5. S19A_FOCAL (canonical 14 ISO dates, sw106a < 30625 s, tools/coda-pairs.csv once + drop-both)
    s19_excl: Dict[str, int] = collections.Counter()
    s19_total = 0
    s19_eligible: List[Tuple[int, str, int, Tuple[float, ...]]] = []
    s19_dates_seen = set()
    with inputs_dir.joinpath(*REL_PATHS["S19A"]).open("r", encoding="utf-8-sig", newline="") as f:
        for row_line, row in enumerate(csv.DictReader(f), 2):
            s19_total += 1
            foc = parse_finite_float(row.get("Focal", ""))
            if foc is None or foc != 1.0:
                s19_excl["non_focal"] += 1
                continue
            iso_date = parse_dmy_date(row.get("Date", ""), allow_hebrew=True)
            if iso_date is None:
                s19_excl["date"] += 1
                continue
            s19_dates_seen.add(iso_date)
            tag = row.get("Tag", "").strip()
            tsto = parse_finite_float(row.get("TsTo", ""))
            if tsto is None:
                s19_excl["tsto"] += 1
                continue
            if tag == "sw106a" and tsto >= SW106A_CUTOFF_S:
                s19_excl["sw106a_tag_off"] += 1
                continue
            if is_bad_coda_type(row.get("guy_coda_type", "")):
                s19_excl["codatype"] += 1
                continue
            n = parse_exact_int(row.get("nClicks", ""))
            if n is None or n < MIN_N or n > MAX_N:
                s19_excl["nclicks"] += 1
                continue
            icis, err = extract_icis(row, n - 1, 40)
            if err is not None:
                s19_excl[err] += 1
                continue
            s19_eligible.append((row_line, iso_date, n, icis))

    s19_eligible_lines = {item[0] for item in s19_eligible}
    s19_pairs_here = [
        p for p in pairs_by_table.get("S19A", [])
        if p["line"] in s19_eligible_lines and p["other_line"] in s19_eligible_lines
    ]
    s19_drop_once = {p["behind"] for p in s19_pairs_here}
    s19_drop_both = {n for p in s19_pairs_here for n in (p["line"], p["other_line"])}

    s19_seen_once = set()
    s19_exact_once = 0
    s19_pair_once = 0
    for row_line, iso_date, n, icis in s19_eligible:
        if row_line in s19_drop_once:
            s19_pair_once += 1
            continue
        rounded = tuple(round(x, 6) for x in icis)
        key = ("S19A_FOCAL", iso_date, n, rounded)
        if key in s19_seen_once:
            s19_exact_once += 1
            continue
        s19_seen_once.add(key)
        cohort_rows["S19A_FOCAL"].append({
            "line": row_line,
            "date": iso_date,
            "n": n,
            "icis": icis,
            "r_term": compute_log_terminal_ratio(icis),
            "coarse": False,
            "non_regular": is_non_regular(icis),
        })

    s19_drop_both_rows: List[Dict[str, Any]] = []
    s19_seen_both = set()
    s19_exact_both = 0
    s19_pair_both = 0
    for row_line, iso_date, n, icis in s19_eligible:
        if row_line in s19_drop_both:
            s19_pair_both += 1
            continue
        rounded = tuple(round(x, 6) for x in icis)
        key = ("S19A_FOCAL", iso_date, n, rounded)
        if key in s19_seen_both:
            s19_exact_both += 1
            continue
        s19_seen_both.add(key)
        s19_drop_both_rows.append({
            "line": row_line,
            "date": iso_date,
            "n": n,
            "icis": icis,
            "r_term": compute_log_terminal_ratio(icis),
            "coarse": False,
            "non_regular": is_non_regular(icis),
        })

    dataset_stats["S19A"] = {
        "total_rows": s19_total,
        "canonical_focal_iso_dates": len(s19_dates_seen),
        "excluded": dict(sorted(s19_excl.items())),
        "coda_pairs_matched_dual_focal": len(s19_pairs_here),
        "coda_pairs_dropped_once": s19_pair_once,
        "exact_duplicates_collapsed_once": s19_exact_once,
        "retained_unique": len(cohort_rows["S19A_FOCAL"]),
        "coda_pairs_dropped_both": s19_pair_both,
        "exact_duplicates_collapsed_both": s19_exact_both,
        "retained_unique_drop_both": len(s19_drop_both_rows),
    }

    return {
        "checksums": checksums,
        "dataset_stats": dataset_stats,
        "cohort_rows": cohort_rows,
        "s19a_drop_both_rows": s19_drop_both_rows,
    }


def score_cohort(
    rows: Sequence[Dict[str, Any]],
    cohort_idx: int,
    spec_idx: int,
) -> Dict[str, Any]:
    by_date: Dict[str, List[Tuple[int, float, float]]] = collections.defaultdict(list)
    for r in rows:
        n = r["n"]
        x = math.log(n - 1)
        by_date[r["date"]].append((n, x, r["r_term"]))

    qual_dates: List[str] = []
    date_xs: List[List[float]] = []
    date_ys: List[List[float]] = []
    date_ws: List[List[float]] = []
    date_slopes: List[float] = []
    date_n_means: Dict[int, List[float]] = collections.defaultdict(list)

    for d in sorted(by_date.keys()):
        pts = by_date[d]
        if len(pts) < MIN_DATE_CODAS:
            continue
        distinct_n = {p[0] for p in pts}
        if len(distinct_n) < MIN_DATE_DISTINCT_N:
            continue
        xs = [p[1] for p in pts]
        ys = [p[2] for p in pts]
        n_pts = len(xs)
        x_bar = sum(xs) / n_pts
        sxx = sum((x - x_bar) ** 2 for x in xs)
        ws = [(x - x_bar) / sxx for x in xs]
        beta_d = ols_slope(xs, ys)
        qual_dates.append(d)
        date_xs.append(xs)
        date_ys.append(ys)
        date_ws.append(ws)
        date_slopes.append(beta_d)

        by_n_d: Dict[int, List[float]] = collections.defaultdict(list)
        for n_val, _x, y_val in pts:
            by_n_d[n_val].append(y_val)
        for n_val, vals in by_n_d.items():
            date_n_means[n_val].append(sum(vals) / len(vals))

    n_dates = len(qual_dates)
    per_n_summary: Dict[str, Any] = {}
    for n_val in range(MIN_N, MAX_N + 1):
        vals = [r["r_term"] for r in rows if r["n"] == n_val]
        d_vals = date_n_means.get(n_val, [])
        per_n_summary[str(n_val)] = {
            "count": len(vals),
            "coda_mean": (sum(vals) / len(vals)) if vals else None,
            "equal_date_mean": (sum(d_vals) / len(d_vals)) if d_vals else None,
            "qual_dates_present": len(d_vals),
        }

    if n_dates == 0:
        return {
            "n_codas": len(rows),
            "n_all_dates": len(by_date),
            "n_qualifying_dates": 0,
            "n_qualifying_codas": 0,
            "equal_date_slope": None,
            "median_date_slope": None,
            "frac_positive_dates": None,
            "n_positive_dates": 0,
            "pooled_within_date_slope": None,
            "boot_ci_low": None,
            "boot_ci_high": None,
            "boot_se": None,
            "p_perm": None,
            "lodo_min": None,
            "lodo_max": None,
            "lodo_same_sign": None,
            "lodo_top_leverage_date": None,
            "lodo_top_leverage_slope": None,
            "classification": "UNDERPOWERED",
            "per_n": per_n_summary,
        }

    equal_date_slope = sum(date_slopes) / n_dates
    median_date_slope = linear_quantile(sorted(date_slopes), 0.5)
    n_pos_dates = sum(1 for b in date_slopes if b > 0.0)
    frac_pos = n_pos_dates / n_dates

    # Pooled within-date demeaned OLS slope
    sxx_pool = 0.0
    sxy_pool = 0.0
    total_qual_codas = 0
    for xs, ys in zip(date_xs, date_ys):
        m_d = len(xs)
        total_qual_codas += m_d
        xb = sum(xs) / m_d
        yb = sum(ys) / m_d
        for x, y in zip(xs, ys):
            dx = x - xb
            sxx_pool += dx * dx
            sxy_pool += dx * (y - yb)
    pooled_slope = sxy_pool / sxx_pool

    # Date-cluster bootstrap 95% CI (refit OLS on each sampled date in each draw)
    boot_rng = random.Random(BASE_SEED + 1000 * spec_idx + cohort_idx)
    boot_vals: List[float] = []
    for _ in range(BOOT_DRAWS):
        s = 0.0
        for _d_draw in range(n_dates):
            idx = boot_rng.randrange(n_dates)
            s += ols_slope(date_xs[idx], date_ys[idx])
        boot_vals.append(s / n_dates)
    boot_sorted = sorted(boot_vals)
    ci_low = linear_quantile(boot_sorted, 0.025)
    ci_high = linear_quantile(boot_sorted, 0.975)
    boot_mean = sum(boot_vals) / BOOT_DRAWS
    boot_se = math.sqrt(sum((v - boot_mean) ** 2 for v in boot_vals) / (BOOT_DRAWS - 1))

    # Within-date permutation p-value
    perm_rng = random.Random(BASE_SEED + 100000 + 1000 * spec_idx + cohort_idx)
    y_copies = [list(ys) for ys in date_ys]
    abs_obs = abs(equal_date_slope)
    ge_count = 0
    for _ in range(PERM_DRAWS):
        s = 0.0
        for d_i in range(n_dates):
            yc = y_copies[d_i]
            perm_rng.shuffle(yc)
            ws = date_ws[d_i]
            s += sum(w * y for w, y in zip(ws, yc))
        if abs(s / n_dates) >= abs_obs - 1e-15:
            ge_count += 1
    p_perm = (1 + ge_count) / (PERM_DRAWS + 1)

    # LODO sensitivity
    if n_dates >= 2:
        total_slope_sum = sum(date_slopes)
        lodo_pairs = [
            (qual_dates[i], (total_slope_sum - date_slopes[i]) / (n_dates - 1))
            for i in range(n_dates)
        ]
        lodo_slopes = [p[1] for p in lodo_pairs]
        lodo_min = min(lodo_slopes)
        lodo_max = max(lodo_slopes)
        if equal_date_slope > 0.0:
            lodo_same_sign = all(v > 0.0 for v in lodo_slopes)
            top_date, top_slope = min(lodo_pairs, key=lambda p: (p[1], p[0]))
        elif equal_date_slope < 0.0:
            lodo_same_sign = all(v < 0.0 for v in lodo_slopes)
            top_date, top_slope = max(lodo_pairs, key=lambda p: (p[1], p[0]))
        else:
            lodo_same_sign = False
            top_date, top_slope = lodo_pairs[0]
    else:
        lodo_min = None
        lodo_max = None
        lodo_same_sign = None
        top_date = None
        top_slope = None

    if n_dates < 5:
        cls = "UNDERPOWERED"
    elif equal_date_slope > 0.0 and ci_low > 0.0 and p_perm < 0.05:
        cls = "GROWS"
    elif equal_date_slope < 0.0 and ci_high < 0.0 and p_perm < 0.05:
        cls = "SHRINKS"
    else:
        cls = "NULL"

    return {
        "n_codas": len(rows),
        "n_all_dates": len(by_date),
        "n_qualifying_dates": n_dates,
        "n_qualifying_codas": total_qual_codas,
        "equal_date_slope": equal_date_slope,
        "median_date_slope": median_date_slope,
        "frac_positive_dates": frac_pos,
        "n_positive_dates": n_pos_dates,
        "pooled_within_date_slope": pooled_slope,
        "boot_ci_low": ci_low,
        "boot_ci_high": ci_high,
        "boot_se": boot_se,
        "p_perm": p_perm,
        "lodo_min": lodo_min,
        "lodo_max": lodo_max,
        "lodo_same_sign": lodo_same_sign,
        "lodo_top_leverage_date": top_date,
        "lodo_top_leverage_slope": top_slope,
        "classification": cls,
        "per_n": per_n_summary,
    }


def dersimonian_laird(items: Sequence[Tuple[str, float, float]]) -> Dict[str, Any]:
    """Random-effects meta-analysis on [(name, beta, se), ...] with k >= 2 and se > 0."""
    k = len(items)
    if k < 2:
        raise ValueError("Need >= 2 cohorts for DerSimonian-Laird meta-analysis")
    ws = [1.0 / (se * se) for _name, _b, se in items]
    sum_w = sum(ws)
    sum_w2 = sum(w * w for w in ws)
    mu_fe = sum(w * b for (_n, b, _s), w in zip(items, ws)) / sum_w
    se_fe = math.sqrt(1.0 / sum_w)
    q_stat = sum(w * ((b - mu_fe) ** 2) for (_n, b, _s), w in zip(items, ws))
    df = k - 1
    i2_pct = max(0.0, (q_stat - df) / q_stat) * 100.0 if q_stat > 0.0 else 0.0
    c_denom = sum_w - (sum_w2 / sum_w)
    tau2 = max(0.0, (q_stat - df) / c_denom) if c_denom > 0.0 else 0.0

    w_re = [1.0 / (se * se + tau2) for _name, _b, se in items]
    sum_w_re = sum(w_re)
    mu_re = sum(w * b for (_n, b, _s), w in zip(items, w_re)) / sum_w_re
    se_re = math.sqrt(1.0 / sum_w_re)
    ci_low = mu_re - Z_95 * se_re
    ci_high = mu_re + Z_95 * se_re
    z_re = mu_re / se_re
    p_re = math.erfc(abs(z_re) / math.sqrt(2.0))
    weights_pct = {name: (w / sum_w_re) * 100.0 for (name, _b, _s), w in zip(items, w_re)}

    betas = [b for _n, b, _s in items]
    eq_mean = sum(betas) / k
    eq_sd = math.sqrt(sum((b - eq_mean) ** 2 for b in betas) / (k - 1))

    return {
        "k": k,
        "df": df,
        "equal_cohort_mean": eq_mean,
        "equal_cohort_sd": eq_sd,
        "fe_mean": mu_fe,
        "fe_se": se_fe,
        "cochran_q": q_stat,
        "i2_pct": i2_pct,
        "tau2": tau2,
        "re_mean": mu_re,
        "re_se": se_re,
        "re_ci_low": ci_low,
        "re_ci_high": ci_high,
        "re_z": z_re,
        "re_p": p_re,
        "re_weights_pct": weights_pct,
    }


def summarize_primary_set(cohorts: Dict[str, Dict[str, Any]], names: Sequence[str]) -> Dict[str, Any]:
    eligible = [
        (c, cohorts[c]["equal_date_slope"], cohorts[c]["boot_se"])
        for c in names
        if cohorts[c]["n_qualifying_dates"] >= 2 and cohorts[c]["boot_se"] is not None and cohorts[c]["boot_se"] > 0.0
    ]
    meta = dersimonian_laird(eligible)
    loco: Dict[str, Any] = {}
    for j, (omit_name, _b, _s) in enumerate(eligible):
        sub = [item for i, item in enumerate(eligible) if i != j]
        if len(sub) >= 2:
            loco[omit_name] = dersimonian_laird(sub)
    loco_means = [v["re_mean"] for v in loco.values()]
    loco_ci_lows = [v["re_ci_low"] for v in loco.values()]
    loco_ci_highs = [v["re_ci_high"] for v in loco.values()]

    pos_cohorts = sum(1 for c in names if (cohorts[c]["equal_date_slope"] or 0.0) > 0.0 and cohorts[c]["equal_date_slope"] is not None)
    neg_cohorts = sum(1 for c in names if (cohorts[c]["equal_date_slope"] or 0.0) < 0.0 and cohorts[c]["equal_date_slope"] is not None)
    sig_grows = sum(1 for c in names if cohorts[c]["classification"] == "GROWS")
    sig_shrinks = sum(1 for c in names if cohorts[c]["classification"] == "SHRINKS")
    null_cohorts = sum(1 for c in names if cohorts[c]["classification"] == "NULL")
    underpowered = sum(1 for c in names if cohorts[c]["classification"] == "UNDERPOWERED")

    return {
        "cohorts_included": [item[0] for item in eligible],
        "n_pos_sign": pos_cohorts,
        "n_neg_sign": neg_cohorts,
        "n_grows": sig_grows,
        "n_shrinks": sig_shrinks,
        "n_null": null_cohorts,
        "n_underpowered": underpowered,
        "meta": meta,
        "loco": loco,
        "loco_re_mean_min": min(loco_means) if loco_means else None,
        "loco_re_mean_max": max(loco_means) if loco_means else None,
        "loco_all_ci_gt_0": bool(loco_means) and all(lo > 0.0 for lo in loco_ci_lows),
        "loco_all_ci_lt_0": bool(loco_means) and all(hi < 0.0 for hi in loco_ci_highs),
    }


def evaluate_verdict(
    primary_summary: Dict[str, Any],
    fine_summary: Dict[str, Any],
    post93_summary: Dict[str, Any],
    s19a_focal: Dict[str, Any],
) -> Tuple[str, str]:
    p_meta = primary_summary["meta"]
    f_meta = fine_summary["meta"]
    p93_meta = post93_summary["meta"]
    s19_cls = s19a_focal["classification"]

    grows_ok = (
        p_meta["re_mean"] > 0.0
        and p_meta["re_ci_low"] > 0.0
        and p_meta["re_p"] < 0.05
        and primary_summary["loco_all_ci_gt_0"]
        and primary_summary["n_pos_sign"] >= 8
        and primary_summary["n_grows"] >= 5
        and f_meta["re_mean"] > 0.0
        and f_meta["re_ci_low"] > 0.0
        and p93_meta["re_mean"] > 0.0
        and p93_meta["re_ci_low"] > 0.0
        and s19_cls != "SHRINKS"
    )
    shrinks_ok = (
        p_meta["re_mean"] < 0.0
        and p_meta["re_ci_high"] < 0.0
        and p_meta["re_p"] < 0.05
        and primary_summary["loco_all_ci_lt_0"]
        and primary_summary["n_neg_sign"] >= 8
        and primary_summary["n_shrinks"] >= 5
        and f_meta["re_mean"] < 0.0
        and f_meta["re_ci_high"] < 0.0
        and p93_meta["re_mean"] < 0.0
        and p93_meta["re_ci_high"] < 0.0
        and s19_cls != "GROWS"
    )

    if grows_ok:
        return "GROWS_WITH_LENGTH", "theories/current/terminal-gap-ratio-scaling.md"
    if shrinks_ok:
        return "SHRINKS_WITH_LENGTH", "theories/current/terminal-gap-ratio-scaling.md"
    return "HETEROGENEOUS_OR_NULL", "theories/failed/terminal-gap-ratio-scaling.md"


def run_self_test() -> None:
    # 1. R_term math
    assert abs(compute_log_terminal_ratio([0.2, 0.2, 0.2, 0.2])) < 1e-15
    assert abs(compute_log_terminal_ratio([0.1, 0.3, 0.2, 0.4]) - math.log(2.0)) < 1e-15

    # 2. Synthetic scaling recovery across dates
    rows_pos: List[Dict[str, Any]] = []
    for d_i in range(6):
        iso = f"2020-01-{d_i + 1:02d}"
        for n in (4, 5, 6, 7, 8, 9, 10):
            base = 0.2
            target_r = 0.5 * math.log(n - 1) + 0.05 * d_i
            icis = tuple([base] * (n - 2) + [base * math.exp(target_r)])
            rows_pos.append({
                "date": iso,
                "n": n,
                "icis": icis,
                "r_term": compute_log_terminal_ratio(icis),
                "coarse": False,
                "non_regular": is_non_regular(icis),
            })
    res_pos = score_cohort(rows_pos, cohort_idx=0, spec_idx=0)
    assert res_pos["n_qualifying_dates"] == 6
    assert abs(res_pos["equal_date_slope"] - 0.5) < 1e-12
    assert res_pos["classification"] == "GROWS"

    # 3. Verify ws dot product matches ols_slope after permutation
    xs = [math.log(n - 1) for n in (4, 5, 6, 7, 8)]
    ys = [0.1, -0.2, 0.3, 0.05, 0.4]
    xb = sum(xs) / len(xs)
    sxx = sum((x - xb) ** 2 for x in xs)
    ws = [(x - xb) / sxx for x in xs]
    assert abs(sum(w * y for w, y in zip(ws, ys)) - ols_slope(xs, ys)) < 1e-14

    # 4. Hygiene helpers
    assert parse_dmy_date("31-מרץ-2015", allow_hebrew=True) == "2015-03-31"
    assert parse_dmy_date("04/03/2005", allow_hebrew=False) == "2005-03-04"
    assert parse_yyyymmdd("20230215") == "2023-02-15"
    assert on_coarse_steps("1992-06-24", [0.150, 0.165, 0.190])
    assert not on_coarse_steps("1994-06-24", [0.150, 0.165, 0.190])

    # 5. DerSimonian-Laird synthetic check
    items = [("A", 0.10, 0.05), ("B", 0.30, 0.05), ("C", 0.20, 0.10)]
    dl = dersimonian_laird(items)
    # w = [400, 400, 100], sum_w = 900, mu_fe = (40 + 120 + 20)/900 = 0.2
    assert abs(dl["fe_mean"] - 0.2) < 1e-12
    # Q = 400*(0.01) + 400*(0.01) + 100*(0) = 8.0, df = 2 -> I2 = 75%
    assert abs(dl["cochran_q"] - 8.0) < 1e-12
    assert abs(dl["i2_pct"] - 75.0) < 1e-12
    # C = 900 - (160000+160000+10000)/900 = 900 - 330000/900 = 533.333333... -> tau2 = 6 / (1600/3) = 9/800 = 0.01125
    assert abs(dl["tau2"] - 0.01125) < 1e-12

    print("SELF_TEST PASS")


def changed_by_correction(frozen: Dict[str, Any], corrected: Dict[str, Any]) -> Dict[str, Any]:
    """Keep the verdict and every top-level block that differs from the frozen run."""
    return {k: v for k, v in corrected.items() if k in ("verdict", "destination") or v != frozen[k]}


def run_analysis(inputs_dir: pathlib.Path, pairs_path: pathlib.Path, drop_second: bool = False) -> Dict[str, Any]:
    loaded = load_all_cohorts(inputs_dir, pairs_path, drop_second)
    cohort_rows: Dict[str, List[Dict[str, Any]]] = loaded["cohort_rows"]
    s19a_drop_both_rows: List[Dict[str, Any]] = loaded["s19a_drop_both_rows"]

    # 1. Primary across all 13 canonical cohorts (spec_idx = 0)
    primary_cohorts: Dict[str, Any] = {}
    for c_idx, cname in enumerate(CANONICAL_COHORTS):
        res = score_cohort(cohort_rows[cname], c_idx, spec_idx=0)
        src_id, label = COHORT_META[cname]
        res["source"] = src_id
        res["label"] = label
        primary_cohorts[cname] = res
    primary_rollup = summarize_primary_set(primary_cohorts, PRIMARY_12_COHORTS)

    # 2. S02_FINE_GRID (spec_idx = 1 on S02; S782M/S01/S03 unchanged)
    fine_cohorts: Dict[str, Any] = {}
    for c_idx, cname in enumerate(PRIMARY_12_COHORTS):
        if cname.startswith("S02_"):
            sub_rows = [r for r in cohort_rows[cname] if not r["coarse"]]
            res = score_cohort(sub_rows, c_idx, spec_idx=1)
            src_id, label = COHORT_META[cname]
            res["source"] = src_id
            res["label"] = label
            fine_cohorts[cname] = res
        else:
            fine_cohorts[cname] = primary_cohorts[cname]
    fine_rollup = summarize_primary_set(fine_cohorts, PRIMARY_12_COHORTS)

    # 3. S02_POST1993 (spec_idx = 2 on S02; S782M/S01/S03 unchanged)
    post93_cohorts: Dict[str, Any] = {}
    for c_idx, cname in enumerate(PRIMARY_12_COHORTS):
        if cname.startswith("S02_"):
            sub_rows = [r for r in cohort_rows[cname] if r["date"] >= "1994-01-01"]
            res = score_cohort(sub_rows, c_idx, spec_idx=2)
            src_id, label = COHORT_META[cname]
            res["source"] = src_id
            res["label"] = label
            post93_cohorts[cname] = res
        else:
            post93_cohorts[cname] = primary_cohorts[cname]
    post93_rollup = summarize_primary_set(post93_cohorts, PRIMARY_12_COHORTS)

    # 4. NON_REGULAR_ONLY (max/min >= 1.3 across all 13 cohorts, spec_idx = 3)
    nonreg_cohorts: Dict[str, Any] = {}
    for c_idx, cname in enumerate(CANONICAL_COHORTS):
        sub_rows = [r for r in cohort_rows[cname] if r["non_regular"]]
        res = score_cohort(sub_rows, c_idx, spec_idx=3)
        src_id, label = COHORT_META[cname]
        res["source"] = src_id
        res["label"] = label
        nonreg_cohorts[cname] = res
    nonreg_rollup = summarize_primary_set(nonreg_cohorts, PRIMARY_12_COHORTS)

    # 5. S19A_FOCAL_DROP_BOTH (spec_idx = 4)
    s19a_drop_both_res = score_cohort(s19a_drop_both_rows, cohort_idx=12, spec_idx=4)
    s19a_drop_both_res["source"] = "S19A"
    s19a_drop_both_res["label"] = "Dominica focal drop-both (overlaps S01)"

    verdict, destination = evaluate_verdict(
        primary_rollup,
        fine_rollup,
        post93_rollup,
        primary_cohorts["S19A_FOCAL"],
    )

    total_primary_codas = sum(primary_cohorts[c]["n_codas"] for c in PRIMARY_12_COHORTS)
    total_all_13_codas = sum(primary_cohorts[c]["n_codas"] for c in CANONICAL_COHORTS)

    return {
        "schema_version": 1,
        "experiment": "terminal-gap-ratio-scaling",
        "frozen_plan_commit": FROZEN_PLAN_COMMIT,
        "constants": {
            "base_seed": BASE_SEED,
            "boot_draws": BOOT_DRAWS,
            "perm_draws": PERM_DRAWS,
            "min_ici_s": MIN_ICI,
            "min_n": MIN_N,
            "max_n": MAX_N,
            "min_date_codas": MIN_DATE_CODAS,
            "min_date_distinct_n": MIN_DATE_DISTINCT_N,
            "z_95": Z_95,
            "sw106a_cutoff_s": SW106A_CUTOFF_S,
            "non_regular_ratio": NON_REG_RATIO,
        },
        "checksums": loaded["checksums"],
        "dataset_stats": loaded["dataset_stats"],
        "counts": {
            "primary_12_unique_codas": total_primary_codas,
            "all_13_unique_codas": total_all_13_codas,
            "primary_12_qualifying_dates_sum": sum(primary_cohorts[c]["n_qualifying_dates"] for c in PRIMARY_12_COHORTS),
            "primary_12_qualifying_codas_sum": sum(primary_cohorts[c]["n_qualifying_codas"] for c in PRIMARY_12_COHORTS),
        },
        "verdict": verdict,
        "destination": destination,
        "primary": {
            "cohorts": primary_cohorts,
            "rollup_12": primary_rollup,
        },
        "sensitivities": {
            "s02_fine_grid": {
                "cohorts": fine_cohorts,
                "rollup_12": fine_rollup,
            },
            "s02_post1993": {
                "cohorts": post93_cohorts,
                "rollup_12": post93_rollup,
            },
            "non_regular_only": {
                "cohorts": nonreg_cohorts,
                "rollup_12": nonreg_rollup,
            },
            "s19a_focal_drop_both": s19a_drop_both_res,
        },
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Score terminal-gap ratio scaling across click counts n = 4..10.")
    ap.add_argument("--self-test", action="store_true", help="Run synthetic unit tests and exit.")
    ap.add_argument("--inputs-dir", type=pathlib.Path, default=pathlib.Path("D"), help="Root directory containing S01, S02, S03, S19A, S782M.")
    ap.add_argument(
        "--coda-pairs",
        type=pathlib.Path,
        default=pathlib.Path(__file__).resolve().parents[2] / "tools" / "coda-pairs.csv",
        help="Path to tools/coda-pairs.csv.",
    )
    ap.add_argument(
        "--out",
        type=pathlib.Path,
        default=pathlib.Path(__file__).resolve().parent / "results.json",
        help="Output JSON path.",
    )
    args = ap.parse_args()

    if args.self_test:
        run_self_test()
        return 0

    results = run_analysis(args.inputs_dir, args.coda_pairs)
    corrected = run_analysis(args.inputs_dir, args.coda_pairs, drop_second=True)
    results["corrected_t3340"] = changed_by_correction(results, corrected)
    args.out.write_text(json.dumps(results, indent=2, sort_keys=False) + "\n", encoding="utf-8")

    meta = results["primary"]["rollup_12"]["meta"]
    s19 = results["primary"]["cohorts"]["S19A_FOCAL"]
    print(f"VERDICT: {results['verdict']} -> {results['destination']}")
    print(
        f"RE_12: mu={meta['re_mean']:+.5f} [{meta['re_ci_low']:+.5f}, {meta['re_ci_high']:+.5f}], "
        f"p={meta['re_p']:.6g}, Q={meta['cochran_q']:.2f}, I2={meta['i2_pct']:.1f}%"
    )
    cm = corrected["primary"]["rollup_12"]["meta"]
    print(
        f"RE_12 corrected (T-3340 second copies left out): mu={cm['re_mean']:+.5f} "
        f"[{cm['re_ci_low']:+.5f}, {cm['re_ci_high']:+.5f}], verdict={corrected['verdict']}"
    )
    print(
        f"S19A_FOCAL: D={s19['n_qualifying_dates']}, beta={s19['equal_date_slope']:+.5f} "
        f"[{s19['boot_ci_low']:+.5f}, {s19['boot_ci_high']:+.5f}], p_perm={s19['p_perm']:.4f} ({s19['classification']})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
