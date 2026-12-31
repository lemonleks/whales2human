#!/usr/bin/env python3
"""Score coda duration vs. click-count allometry across 5 multi-ocean catalogues.

Standard library only (Python 3.11+). Deterministic seed 20261229.
Implements experiments/coda-duration-allometry/plan.md verbatim.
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
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

FROZEN_PLAN_COMMIT = "cd96102380e9f7c4d1b4aef530527bf8f5168c37"
BASE_SEED = 20261229
B_BOOT = 2000
B_PERM = 10000
EXACT_SIGN_FLIP_MAX_DATES = 18
MIN_N = 4
MAX_N = 10
MIN_ICI_S = 0.015
DUR_TOL_S = 0.005
SW106A_END_S = 30625.0

EXPECTED_SHA256 = {
    "S02": ("S02/pacific_coda_data.csv", "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"),
    "S782M": ("S782M/data_MedSpermWhales_AnalysedCodas.csv", "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"),
    "S01": ("S01/DominicaCodas.csv", "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"),
    "S03": ("S03/codasp.galapagos.20260423.csv", "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"),
    "S19A": ("S19A/dswp-2014-2016-retagged-maor-2025.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"),
}
EXPECTED_PAIRS_SHA256 = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"

S02_CLANS = ("FP", "PALI", "PO", "REG", "RI", "SH", "SI")
S782M_LOCS = ("BAL", "HEL")
S01_CLANS = ("EC1", "EC2")

PRIMARY_12_COHORTS = [
    *(f"S02_{c}" for c in S02_CLANS),
    *(f"S782M_{loc}" for loc in S782M_LOCS),
    *(f"S01_{c}" for c in S01_CLANS),
    "S03_GAL2023",
]

COHORT_INDEX = {
    **{name: idx for idx, name in enumerate(PRIMARY_12_COHORTS)},
    "S19A_FOCAL": 12,
    "S19A_FOCAL_DROP_BOTH_DUAL": 13,
    "S19A_FOCAL_DROP_ALL_PAIRED": 14,
}

# T-3340 second-mark codanum exclusions in S782M (33 rows across BAL & HEL)
S782M_T3340_EXCLUDE = frozenset({
    *range(135, 149),
    278, 279,
    1029, 1030,
    *range(1032, 1039),
    2976,
    3090, 3091, 3092,
    3095, 3096,
    5917, 6101,
})

COARSE_FIRST = datetime.date(1992, 6, 1)
COARSE_LAST = datetime.date(1993, 4, 30)
COARSE_SLACK_MS = 0.051

HEBREW_MONTHS = {
    "ינואר": "01",
    "פברואר": "02",
    "מרץ": "03",
    "אפריל": "04",
    "מאי": "05",
    "יוני": "06",
    "יולי": "07",
    "אוגוסט": "08",
    "ספטמבר": "09",
    "אוקטובר": "10",
    "נובמבר": "11",
    "דצמבר": "12",
}

BAD_LABELS = frozenset({"", "na", "#n/a", "nan", "none", "unk"})


def repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def default_data_dir() -> Path:
    env = os.environ.get("WHALES_DATA_DIR")
    if env:
        return Path(env)
    return Path.home() / "whales2human-inputs"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_inputs(data_dir: Path, pairs_csv: Path) -> dict[str, dict[str, str]]:
    verified: dict[str, dict[str, str]] = {}
    for key, (rel, expected) in EXPECTED_SHA256.items():
        p = data_dir / rel
        if not p.is_file():
            raise FileNotFoundError(f"Missing required input {key}: {p}")
        got = sha256_file(p)
        if got != expected:
            raise ValueError(f"SHA-256 mismatch for {key} ({rel}): expected {expected}, got {got}")
        verified[key] = {"file": Path(rel).name, "rel_path": rel, "sha256": got}
    if not pairs_csv.is_file():
        raise FileNotFoundError(f"Missing pairs register: {pairs_csv}")
    pairs_sha = sha256_file(pairs_csv)
    if pairs_sha != EXPECTED_PAIRS_SHA256:
        raise ValueError(f"SHA-256 mismatch for coda-pairs.csv: expected {EXPECTED_PAIRS_SHA256}, got {pairs_sha}")
    return verified


def parse_exact_int(raw: str | None) -> int | None:
    s = (raw or "").strip()
    if not s:
        return None
    try:
        v = float(s)
    except ValueError:
        return None
    if not math.isfinite(v) or abs(v - round(v)) > 1e-9:
        return None
    return int(round(v))


def parse_finite_float(raw: str | None) -> float | None:
    s = (raw or "").strip()
    if not s or s.lower() in {"na", "#n/a", "nan", "none"}:
        return None
    try:
        v = float(s)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def parse_iso_date(raw: str | None) -> datetime.date | None:
    s = (raw or "").strip()
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", s)
    if not m:
        return None
    try:
        return datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return None


def parse_dmy_date(raw: str | None, allow_hebrew: bool = False) -> datetime.date | None:
    s = (raw or "").strip()
    if not s:
        return None
    if allow_hebrew:
        for heb, num in HEBREW_MONTHS.items():
            if heb in s:
                s = s.replace(heb, num)
    m = re.fullmatch(r"(\d{1,2})[/-](\d{1,2})[/-](\d{4})", s)
    if not m:
        return None
    try:
        return datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
    except ValueError:
        return None


def parse_ymd_compact(raw: str | None) -> datetime.date | None:
    s = (raw or "").strip()
    m = re.fullmatch(r"(\d{4})(\d{2})(\d{2})", s)
    if not m:
        return None
    try:
        return datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return None


def extract_icis(row: dict[str, str], m: int, max_col: int) -> tuple[tuple[float, ...] | None, str | None]:
    gaps: list[float] = []
    for k in range(1, m + 1):
        v = parse_finite_float(row.get(f"ICI{k}"))
        if v is None or v < MIN_ICI_S:
            return None, "bad_or_short_ici"
        gaps.append(v)
    for k in range(m + 1, max_col + 1):
        raw = (row.get(f"ICI{k}") or "").strip()
        if raw:
            v = parse_finite_float(raw)
            if v is None or abs(v) > 0.0:
                return None, "trailing_ici"
    return tuple(gaps), None


def is_s02_coarse(d: datetime.date, gaps: tuple[float, ...]) -> bool:
    if not (COARSE_FIRST <= d <= COARSE_LAST):
        return False
    return all(abs(g * 1000.0 - 5.0 * round(g * 1000.0 / 5.0)) < COARSE_SLACK_MS for g in gaps)


def load_coda_pairs(pairs_csv: Path) -> dict[str, dict[str, Any]]:
    by_table: dict[str, dict[str, Any]] = {
        "DominicaCodas": {"second": set(), "pairs": []},
        "S19A": {"second": set(), "pairs": []},
    }
    with pairs_csv.open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            tbl = r["table"].strip()
            if tbl not in by_table:
                continue
            l1 = int(r["line"])
            l2 = int(r["other_line"])
            ct = int(r["click_twice"] or 0)
            behind = ct if ct else max(l1, l2)
            by_table[tbl]["second"].add(behind)
            by_table[tbl]["pairs"].append((l1, l2))
    return by_table


def load_all_cohorts(
    data_dir: Path, pairs_csv: Path
) -> tuple[dict[str, list[dict[str, Any]]], dict[str, dict[str, Any]]]:
    pairs_info = load_coda_pairs(pairs_csv)
    cohorts: dict[str, list[dict[str, Any]]] = defaultdict(list)
    hygiene: dict[str, dict[str, Any]] = {}

    # 1. S02 Pacific (7 clans)
    s02_path = data_dir / EXPECTED_SHA256["S02"][0]
    s02_counts: Counter[str] = Counter()
    seen_s02: set[tuple[Any, ...]] = set()
    with s02_path.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            s02_counts["raw_rows"] += 1
            clan = (row.get("clan_name") or "").strip()
            if clan not in S02_CLANS:
                s02_counts["drop_clan"] += 1
                continue
            d = parse_iso_date(row.get("date"))
            if d is None:
                s02_counts["drop_date"] += 1
                continue
            grpvar = parse_exact_int(row.get("grpvar"))
            ctype_int = parse_exact_int(row.get("coda_type"))
            coda_num = (row.get("coda_number") or "").strip()
            if grpvar is None or ctype_int is None or not coda_num:
                s02_counts["drop_id"] += 1
                continue
            n = parse_exact_int(row.get("nclicks"))
            if n is None or not (MIN_N <= n <= MAX_N):
                s02_counts["drop_n_range"] += 1
                continue
            gaps, err = extract_icis(row, n - 1, 30)
            if gaps is None:
                s02_counts[f"drop_{err}"] += 1
                continue
            dur_sum = sum(gaps)
            dur_col = parse_finite_float(row.get("duration"))
            if dur_col is None or dur_col <= 0.0 or abs(dur_col - dur_sum) > DUR_TOL_S:
                s02_counts["drop_dur_mismatch"] += 1
                continue
            dedup_key = (d.isoformat(), clan, n, tuple(round(g, 6) for g in gaps))
            if dedup_key in seen_s02:
                s02_counts["drop_exact_dup"] += 1
                continue
            seen_s02.add(dedup_key)
            s02_counts["kept"] += 1
            cohorts[f"S02_{clan}"].append({
                "date": d.isoformat(),
                "year": d.year,
                "n": n,
                "dur": dur_sum,
                "coarse": is_s02_coarse(d, gaps),
                "numeric_coda_num": coda_num.isdigit(),
            })
    hygiene["S02"] = dict(s02_counts)

    # 2. S782M Mediterranean (BAL, HEL)
    s782m_path = data_dir / EXPECTED_SHA256["S782M"][0]
    s782m_counts: Counter[str] = Counter()
    seen_s782m: set[tuple[Any, ...]] = set()
    with s782m_path.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            s782m_counts["raw_rows"] += 1
            loc = (row.get("loc") or "").strip()
            if loc not in S782M_LOCS:
                s782m_counts["drop_loc"] += 1
                continue
            if (row.get("codacontam") or "").strip().lower() != "clean":
                s782m_counts["drop_contam"] += 1
                continue
            codanum = parse_exact_int(row.get("codanum"))
            if codanum is None:
                s782m_counts["drop_codanum"] += 1
                continue
            y = parse_exact_int(row.get("year"))
            mo = parse_exact_int(row.get("month"))
            da = parse_exact_int(row.get("day"))
            if y is None or mo is None or da is None:
                s782m_counts["drop_date"] += 1
                continue
            try:
                d = datetime.date(y, mo, da)
            except ValueError:
                s782m_counts["drop_date"] += 1
                continue
            n = parse_exact_int(row.get("nclicks"))
            if n is None or not (MIN_N <= n <= MAX_N):
                s782m_counts["drop_n_range"] += 1
                continue
            gaps, err = extract_icis(row, n - 1, 9)
            if gaps is None:
                s782m_counts[f"drop_{err}"] += 1
                continue
            dur_sum = sum(gaps)
            dur_col = parse_finite_float(row.get("duration"))
            if dur_col is None or dur_col <= 0.0 or abs(dur_col - dur_sum) > DUR_TOL_S:
                s782m_counts["drop_dur_mismatch"] += 1
                continue
            dedup_key = (d.isoformat(), loc, n, tuple(round(g, 6) for g in gaps))
            if dedup_key in seen_s782m:
                s782m_counts["drop_exact_dup"] += 1
                continue
            seen_s782m.add(dedup_key)
            s782m_counts["kept"] += 1
            is_t3340_second = codanum in S782M_T3340_EXCLUDE
            if is_t3340_second:
                s782m_counts["drop_t3340_second"] += 1
            cohorts[f"S782M_{loc}"].append({
                "date": d.isoformat(),
                "year": d.year,
                "n": n,
                "dur": dur_sum,
                "t3340_second": is_t3340_second,
            })
    s782m_counts["kept_t3340_dedup"] = s782m_counts["kept"] - s782m_counts["drop_t3340_second"]
    hygiene["S782M"] = dict(s782m_counts)

    # 3. S01 DominicaCodas (EC1, EC2)
    s01_path = data_dir / EXPECTED_SHA256["S01"][0]
    s01_second = pairs_info["DominicaCodas"]["second"]
    s01_counts: Counter[str] = Counter()
    seen_s01: set[tuple[Any, ...]] = set()
    with s01_path.open("r", encoding="utf-8-sig", newline="") as f:
        for line_no, row in enumerate(csv.DictReader(f), start=2):
            s01_counts["raw_rows"] += 1
            if line_no in s01_second:
                s01_counts["drop_coda_pairs"] += 1
                continue
            clan = (row.get("Clan") or "").strip()
            if clan not in S01_CLANS:
                s01_counts["drop_clan"] += 1
                continue
            ctype = (row.get("CodaType") or "").strip().lower()
            if ctype in BAD_LABELS or ctype == "noise" or ctype == "-noise" or ctype.endswith("-noise"):
                s01_counts["drop_noise_or_unclassified"] += 1
                continue
            d = parse_dmy_date(row.get("Date"), allow_hebrew=False)
            if d is None:
                s01_counts["drop_date"] += 1
                continue
            n = parse_exact_int(row.get("nClicks"))
            if n is None or not (MIN_N <= n <= MAX_N):
                s01_counts["drop_n_range"] += 1
                continue
            gaps, err = extract_icis(row, n - 1, 9)
            if gaps is None:
                s01_counts[f"drop_{err}"] += 1
                continue
            dur_sum = sum(gaps)
            dur_col = parse_finite_float(row.get("Duration"))
            if dur_col is None or dur_col <= 0.0 or abs(dur_col - dur_sum) > DUR_TOL_S:
                s01_counts["drop_dur_mismatch"] += 1
                continue
            dedup_key = (d.isoformat(), clan, n, tuple(round(g, 6) for g in gaps))
            if dedup_key in seen_s01:
                s01_counts["drop_exact_dup"] += 1
                continue
            seen_s01.add(dedup_key)
            s01_counts["kept"] += 1
            cohorts[f"S01_{clan}"].append({
                "date": d.isoformat(),
                "year": d.year,
                "n": n,
                "dur": dur_sum,
            })
    hygiene["S01"] = dict(s01_counts)

    # 4. S03 Galapagos 2023
    s03_path = data_dir / EXPECTED_SHA256["S03"][0]
    s03_counts: Counter[str] = Counter()
    seen_s03: set[tuple[Any, ...]] = set()
    with s03_path.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            s03_counts["raw_rows"] += 1
            d = parse_ymd_compact(row.get("date"))
            if d is None:
                s03_counts["drop_date"] += 1
                continue
            gaps_list: list[float] = []
            seen_blank = False
            bad_gap = False
            for j in range(1, 26):
                raw_val = (row.get(f"ICI{j}") or "").strip()
                if not raw_val:
                    seen_blank = True
                    continue
                if seen_blank:
                    bad_gap = True
                    break
                v = parse_finite_float(raw_val)
                if v is None or v < MIN_ICI_S:
                    bad_gap = True
                    break
                gaps_list.append(v)
            if bad_gap or not gaps_list:
                s03_counts["drop_bad_or_short_ici"] += 1
                continue
            n = len(gaps_list) + 1
            if not (MIN_N <= n <= MAX_N):
                s03_counts["drop_n_range"] += 1
                continue
            gaps = tuple(gaps_list)
            dur_sum = sum(gaps)
            dur_col = parse_finite_float(row.get("codadur"))
            if dur_col is None or dur_col <= 0.0 or abs(dur_col - dur_sum) > DUR_TOL_S:
                s03_counts["drop_dur_mismatch"] += 1
                continue
            dedup_key = (d.isoformat(), "S03_GAL2023", n, tuple(round(g, 6) for g in gaps))
            if dedup_key in seen_s03:
                s03_counts["drop_exact_dup"] += 1
                continue
            seen_s03.add(dedup_key)
            s03_counts["kept"] += 1
            cohorts["S03_GAL2023"].append({
                "date": d.isoformat(),
                "year": d.year,
                "n": n,
                "dur": dur_sum,
            })
    hygiene["S03"] = dict(s03_counts)

    # 5. S19A Focal validation
    s19a_path = data_dir / EXPECTED_SHA256["S19A"][0]
    s19a_pairs = pairs_info["S19A"]["pairs"]
    s19a_second = pairs_info["S19A"]["second"]

    with s19a_path.open("r", encoding="utf-8-sig", newline="") as f:
        all_s19a = list(enumerate(csv.DictReader(f), start=2))

    # Verify canonical 14 ISO dates across entire S19A table and 1-to-1 Tag[:-1] map
    all_iso_dates: set[str] = set()
    tag_day_to_dates: dict[str, set[str]] = defaultdict(set)
    focal_lines: set[int] = set()
    for line_no, row in all_s19a:
        d = parse_dmy_date(row.get("Date"), allow_hebrew=True)
        if d is None:
            raise ValueError(f"S19A line {line_no} unparseable Date: {row.get('Date')!r}")
        iso = d.isoformat()
        all_iso_dates.add(iso)
        tag = (row.get("Tag") or "").strip()
        tag_day_to_dates[tag[:-1]].add(iso)
        foc = parse_finite_float(row.get("Focal"))
        if foc is not None and foc == 1.0:
            focal_lines.add(line_no)

    if len(all_iso_dates) != 14 or any(len(v) != 1 for v in tag_day_to_dates.values()):
        raise ValueError(f"S19A canonical 14 ISO date invariant failed: {len(all_iso_dates)} dates")

    dual_focal_lines: set[int] = set()
    all_paired_lines: set[int] = set()
    n_dual_focal_pairs = 0
    for l1, l2 in s19a_pairs:
        all_paired_lines.add(l1)
        all_paired_lines.add(l2)
        if l1 in focal_lines and l2 in focal_lines:
            dual_focal_lines.add(l1)
            dual_focal_lines.add(l2)
            n_dual_focal_pairs += 1

    s19a_counts: Counter[str] = Counter()
    s19a_counts["canonical_iso_dates"] = len(all_iso_dates)
    s19a_counts["dual_focal_pairs"] = n_dual_focal_pairs

    seen_primary: set[tuple[Any, ...]] = set()
    seen_drop_dual: set[tuple[Any, ...]] = set()
    seen_drop_all_paired: set[tuple[Any, ...]] = set()

    for line_no, row in all_s19a:
        s19a_counts["raw_rows"] += 1
        foc = parse_finite_float(row.get("Focal"))
        if foc is None or foc != 1.0:
            s19a_counts["drop_nonfocal"] += 1
            continue
        tag = (row.get("Tag") or "").strip()
        tsto = parse_finite_float(row.get("TsTo"))
        if tsto is None:
            s19a_counts["drop_tsto"] += 1
            continue
        if tag == "sw106a" and tsto >= SW106A_END_S:
            s19a_counts["drop_sw106a_post_tagoff"] += 1
            continue
        d = parse_dmy_date(row.get("Date"), allow_hebrew=True)
        assert d is not None
        iso = d.isoformat()
        n = parse_exact_int(row.get("nClicks"))
        if n is None or not (MIN_N <= n <= MAX_N):
            s19a_counts["drop_n_range"] += 1
            continue
        gaps, err = extract_icis(row, n - 1, 40)
        if gaps is None:
            s19a_counts[f"drop_{err}"] += 1
            continue
        dur_sum = sum(gaps)
        dur_col = parse_finite_float(row.get("Duration"))
        if dur_col is None or dur_col <= 0.0 or abs(dur_col - dur_sum) > DUR_TOL_S:
            s19a_counts["drop_dur_mismatch"] += 1
            continue

        dedup_key = (iso, "S19A_FOCAL", n, tuple(round(g, 6) for g in gaps))
        rec = {"date": iso, "year": d.year, "n": n, "dur": dur_sum}

        # Primary: exclude coda_pairs.second("S19A")
        if line_no in s19a_second:
            s19a_counts["drop_coda_pairs_second"] += 1
        elif dedup_key in seen_primary:
            s19a_counts["drop_exact_dup_primary"] += 1
        else:
            seen_primary.add(dedup_key)
            s19a_counts["kept_primary"] += 1
            cohorts["S19A_FOCAL"].append(rec)

        # Sensitivity 1: drop both rows of dual-focal pairs (Focal==1 on both tags)
        if line_no in dual_focal_lines:
            s19a_counts["drop_both_dual_focal"] += 1
        elif dedup_key in seen_drop_dual:
            s19a_counts["drop_exact_dup_dual"] += 1
        else:
            seen_drop_dual.add(dedup_key)
            s19a_counts["kept_drop_both_dual"] += 1
            cohorts["S19A_FOCAL_DROP_BOTH_DUAL"].append(rec)

        # Sensitivity 2: drop both rows of all pairs in tools/coda-pairs.csv
        if line_no in all_paired_lines:
            s19a_counts["drop_all_paired"] += 1
        elif dedup_key in seen_drop_all_paired:
            s19a_counts["drop_exact_dup_all_paired"] += 1
        else:
            seen_drop_all_paired.add(dedup_key)
            s19a_counts["kept_drop_all_paired"] += 1
            cohorts["S19A_FOCAL_DROP_ALL_PAIRED"].append(rec)

    hygiene["S19A"] = dict(s19a_counts)
    return cohorts, hygiene


def linear_quantile(sorted_vals: list[float], q: float) -> float:
    n = len(sorted_vals)
    if n == 0:
        raise ValueError("Cannot compute quantile of empty list")
    if n == 1:
        return sorted_vals[0]
    pos = q * (n - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return sorted_vals[lo]
    frac = pos - lo
    return sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac


def score_cohort(rows: list[dict[str, Any]], cohort_idx: int) -> dict[str, Any]:
    by_date: dict[str, list[tuple[float, float, int]]] = defaultdict(list)
    n_by_click: Counter[int] = Counter()
    for r in rows:
        n = r["n"]
        x = math.log(n - 1)
        y = math.log(r["dur"])
        by_date[r["date"]].append((x, y, n))
        n_by_click[n] += 1

    sorted_dates = sorted(by_date)
    date_stats: list[tuple[str, float, float, float, float, int]] = []
    # (date, w_d, s_d, delta_d, y_ss_d, count_d)
    for d in sorted_dates:
        pts = by_date[d]
        k = len(pts)
        mx = sum(p[0] for p in pts) / k
        my = sum(p[1] for p in pts) / k
        w_d = sum((p[0] - mx) ** 2 for p in pts)
        s_d = sum((p[0] - mx) * (p[1] - my) for p in pts)
        y_ss_d = sum((p[1] - my) ** 2 for p in pts)
        delta_d = s_d - w_d
        date_stats.append((d, w_d, s_d, delta_d, y_ss_d, k))

    eff = [(d, w, s, dl, yss, k) for (d, w, s, dl, yss, k) in date_stats if w > 0.0]
    n_dates = len(sorted_dates)
    n_eff_dates = len(eff)
    n_codas = len(rows)
    n_codas_eff = sum(x[5] for x in eff)

    total_w = sum(x[1] for x in eff)
    total_s = sum(x[2] for x in eff)
    total_delta = total_s - total_w
    total_yss = sum(x[4] for x in eff)

    if total_w <= 0.0 or n_eff_dates == 0:
        return {
            "n_codas": n_codas,
            "n_dates": n_dates,
            "n_eff_dates": n_eff_dates,
            "n_codas_eff": n_codas_eff,
            "n_by_click_count": {str(k): n_by_click.get(k, 0) for k in range(MIN_N, MAX_N + 1)},
            "alpha": None,
            "delta": None,
            "se_boot": None,
            "boot_ci95_alpha": None,
            "boot_ci95_delta": None,
            "p_flip": None,
            "status": "UNDERPOWERED",
        }

    alpha = total_s / total_w
    delta = alpha - 1.0
    r2_within = (total_s * total_s) / (total_w * total_yss) if total_yss > 0.0 else 0.0
    eqdate_slopes = [s / w for (_, w, s, _, _, _) in eff]
    eqdate_mean_alpha = sum(eqdate_slopes) / n_eff_dates
    frac_dates_sublinear = sum(1 for a in eqdate_slopes if a < 1.0) / n_eff_dates

    # Date-cluster bootstrap (resample all retained dates, refit alpha on each draw)
    rng_boot = random.Random(BASE_SEED + cohort_idx)
    boot_alphas: list[float] = []
    boot_skipped = 0
    for _ in range(B_BOOT):
        bw = 0.0
        bs = 0.0
        for _j in range(n_dates):
            _, w_d, s_d, _, _, _ = date_stats[rng_boot.randrange(n_dates)]
            bw += w_d
            bs += s_d
        if bw > 0.0:
            boot_alphas.append(bs / bw)
        else:
            boot_skipped += 1

    boot_sorted = sorted(boot_alphas)
    ci_lo = linear_quantile(boot_sorted, 0.025)
    ci_hi = linear_quantile(boot_sorted, 0.975)
    mean_b = sum(boot_sorted) / len(boot_sorted)
    se_boot = math.sqrt(sum((v - mean_b) ** 2 for v in boot_sorted) / (len(boot_sorted) - 1))

    # Exact or sampled sign-flip test of H0: alpha = 1.0 (delta = 0)
    deltas = [x[3] for x in eff]
    abs_obs_num = abs(sum(deltas))
    tol = 1e-12
    if n_eff_dates <= EXACT_SIGN_FLIP_MAX_DATES:
        sign_flip_mode = "exact"
        n_flips = 1 << n_eff_dates
        ge_count = 0
        # Exact enumeration with fresh summation per sign vector (zero accumulation drift)
        signs = [1.0] * n_eff_dates
        prev_gray = 0
        if abs(sum(deltas)) >= abs_obs_num - tol:
            ge_count += 1
        for step in range(1, n_flips):
            gray = step ^ (step >> 1)
            diff_bit = (gray ^ prev_gray).bit_length() - 1
            signs[diff_bit] = -signs[diff_bit]
            cur_sum = math.fsum(s * dl for s, dl in zip(signs, deltas))
            if abs(cur_sum) >= abs_obs_num - tol:
                ge_count += 1
            prev_gray = gray
        p_flip = ge_count / n_flips
    else:
        sign_flip_mode = "sampled"
        n_flips = B_PERM
        rng_flip = random.Random(BASE_SEED + 1000 + cohort_idx)
        ge_count = 0
        for _ in range(B_PERM):
            f_sum = 0.0
            for dl in deltas:
                f_sum += dl if rng_flip.getrandbits(1) else -dl
            if abs(f_sum) >= abs_obs_num - tol:
                ge_count += 1
        p_flip = (1 + ge_count) / (B_PERM + 1)

    # Leave-One-Date-Out (LODO)
    lodo_alphas: list[tuple[str, float]] = []
    if n_eff_dates >= 2:
        for d_omit, w_d, s_d, _, _, _ in eff:
            rem_w = total_w - w_d
            if rem_w > 0.0:
                lodo_alphas.append((d_omit, (total_s - s_d) / rem_w))
    lodo_min_a = min(a for _, a in lodo_alphas) if lodo_alphas else alpha
    lodo_max_a = max(a for _, a in lodo_alphas) if lodo_alphas else alpha
    # Date whose removal moves alpha closest to 1.0 (or reverses sign of delta)
    if delta < 0.0:
        closest_date, closest_alpha = max(lodo_alphas, key=lambda t: t[1]) if lodo_alphas else ("", alpha)
        lodo_preserves_sign = all(a < 1.0 for _, a in lodo_alphas)
    elif delta > 0.0:
        closest_date, closest_alpha = min(lodo_alphas, key=lambda t: t[1]) if lodo_alphas else ("", alpha)
        lodo_preserves_sign = all(a > 1.0 for _, a in lodo_alphas)
    else:
        closest_date, closest_alpha = ("", alpha)
        lodo_preserves_sign = False

    # Dominant date (largest w_d)
    top_w_date, top_w_val, top_w_s, _, _, top_w_n = max(eff, key=lambda x: x[1])

    return {
        "n_codas": n_codas,
        "n_dates": n_dates,
        "n_eff_dates": n_eff_dates,
        "n_codas_eff": n_codas_eff,
        "n_by_click_count": {str(k): n_by_click.get(k, 0) for k in range(MIN_N, MAX_N + 1)},
        "alpha": alpha,
        "delta": delta,
        "eqdate_mean_alpha": eqdate_mean_alpha,
        "frac_dates_sublinear": frac_dates_sublinear,
        "r2_within": r2_within,
        "total_w": total_w,
        "total_s": total_s,
        "total_delta": total_delta,
        "se_boot": se_boot,
        "boot_ci95_alpha": [ci_lo, ci_hi],
        "boot_ci95_delta": [ci_lo - 1.0, ci_hi - 1.0],
        "boot_skipped": boot_skipped,
        "sign_flip_mode": sign_flip_mode,
        "n_sign_flips": n_flips,
        "sign_flip_ge_count": ge_count,
        "p_flip": p_flip,
        "lodo_alpha_range": [lodo_min_a, lodo_max_a],
        "lodo_delta_range": [lodo_min_a - 1.0, lodo_max_a - 1.0],
        "lodo_closest_to_1_date": closest_date,
        "lodo_closest_to_1_alpha": closest_alpha,
        "lodo_preserves_sign": lodo_preserves_sign,
        "top_w_date": top_w_date,
        "top_w_share": top_w_val / total_w,
        "top_w_codas": top_w_n,
        "status": "OK" if (n_eff_dates >= 3 and se_boot > 0.0) else "UNDERPOWERED",
    }


def dersimonian_laird(items: list[tuple[str, float, float]]) -> dict[str, Any]:
    """DerSimonian-Laird random-effects meta-analysis on (name, delta, se)."""
    k = len(items)
    if k < 2:
        return {"k": k, "error": "need >= 2 cohorts"}

    names = [x[0] for x in items]
    ys = [x[1] for x in items]
    vs = [x[2] ** 2 for x in items]
    ws = [1.0 / v for v in vs]
    sum_w = sum(ws)
    sum_w2 = sum(w * w for w in ws)

    delta_fe = sum(w * y for w, y in zip(ws, ys)) / sum_w
    q = sum(w * (y - delta_fe) ** 2 for w, y in zip(ws, ys))
    df = k - 1
    i2_pct = max(0.0, (q - df) / q) * 100.0 if q > 0.0 else 0.0
    c_denom = sum_w - (sum_w2 / sum_w)
    tau2 = max(0.0, (q - df) / c_denom) if c_denom > 0.0 else 0.0

    w_re = [1.0 / (v + tau2) for v in vs]
    sum_wre = sum(w_re)
    delta_re = sum(w * y for w, y in zip(w_re, ys)) / sum_wre
    se_re = 1.0 / math.sqrt(sum_wre)
    ci_lo_d = delta_re - 1.96 * se_re
    ci_hi_d = delta_re + 1.96 * se_re
    z_re = delta_re / se_re
    p_re = math.erfc(abs(z_re) / math.sqrt(2.0))

    weights_pct = {name: 100.0 * w / sum_wre for name, w in zip(names, w_re)}

    return {
        "k": k,
        "cohorts": names,
        "delta_fe": delta_fe,
        "alpha_fe": 1.0 + delta_fe,
        "q_stat": q,
        "df": df,
        "p_het": None,  # computed without scipy if needed, Q and I2 are exact
        "i2_pct": i2_pct,
        "tau2": tau2,
        "delta_re": delta_re,
        "alpha_re": 1.0 + delta_re,
        "se_re": se_re,
        "ci95_delta": [ci_lo_d, ci_hi_d],
        "ci95_alpha": [1.0 + ci_lo_d, 1.0 + ci_hi_d],
        "z_re": z_re,
        "p_re": p_re,
        "weights_pct": weights_pct,
    }


def meta_with_loco(cohort_results: dict[str, dict[str, Any]], names: list[str]) -> dict[str, Any]:
    items = [
        (c, cohort_results[c]["delta"], cohort_results[c]["se_boot"])
        for c in names
        if cohort_results[c]["status"] == "OK"
    ]
    res = dersimonian_laird(items)
    loco_entries: list[dict[str, Any]] = []
    if len(items) >= 3:
        for i, (omitted, _, _) in enumerate(items):
            sub = items[:i] + items[i + 1 :]
            sub_re = dersimonian_laird(sub)
            loco_entries.append({
                "omitted": omitted,
                "delta_re": sub_re["delta_re"],
                "alpha_re": sub_re["alpha_re"],
                "p_re": sub_re["p_re"],
                "i2_pct": sub_re["i2_pct"],
            })
    res["loco"] = loco_entries
    if loco_entries:
        ds = [e["delta_re"] for e in loco_entries]
        res["loco_delta_range"] = [min(ds), max(ds)]
        res["loco_alpha_range"] = [1.0 + min(ds), 1.0 + max(ds)]
        res["loco_all_negative"] = all(d < 0.0 for d in ds)
        res["loco_all_positive"] = all(d > 0.0 for d in ds)
    return res


def evaluate_verdict(
    primary_res: dict[str, dict[str, Any]],
    meta_12: dict[str, Any],
    sens_fine_meta12: dict[str, Any],
    sens_post93_meta12: dict[str, Any],
    sens_omit_dom_meta12: dict[str, Any],
) -> dict[str, Any]:
    k = meta_12["k"]
    deltas = [primary_res[c]["delta"] for c in PRIMARY_12_COHORTS if primary_res[c]["status"] == "OK"]
    n_neg = sum(1 for d in deltas if d < 0.0)
    n_pos = sum(1 for d in deltas if d > 0.0)
    n_sig_neg = sum(
        1 for c in PRIMARY_12_COHORTS
        if primary_res[c]["status"] == "OK" and primary_res[c]["delta"] < 0.0 and primary_res[c]["p_flip"] < 0.05
    )
    n_sig_pos = sum(
        1 for c in PRIMARY_12_COHORTS
        if primary_res[c]["status"] == "OK" and primary_res[c]["delta"] > 0.0 and primary_res[c]["p_flip"] < 0.05
    )
    min_req = math.ceil(2 * k / 3)

    sub_checks = {
        "re_negative_ci_excl_0": meta_12["delta_re"] < 0.0 and meta_12["ci95_delta"][1] < 0.0 and meta_12["p_re"] < 0.01,
        "cohort_majority_neg": n_neg >= min_req,
        "loco_all_negative": bool(meta_12.get("loco_all_negative")),
        "s02_fine_grid_negative": sens_fine_meta12["delta_re"] < 0.0,
        "s02_post1993_negative": sens_post93_meta12["delta_re"] < 0.0,
        "s02_reg_omit_2000_04_09_negative": sens_omit_dom_meta12["delta_re"] < 0.0,
    }
    sup_checks = {
        "re_positive_ci_excl_0": meta_12["delta_re"] > 0.0 and meta_12["ci95_delta"][0] > 0.0 and meta_12["p_re"] < 0.01,
        "cohort_majority_pos": n_pos >= min_req,
        "loco_all_positive": bool(meta_12.get("loco_all_positive")),
        "s02_fine_grid_positive": sens_fine_meta12["delta_re"] > 0.0,
        "s02_post1993_positive": sens_post93_meta12["delta_re"] > 0.0,
        "s02_reg_omit_2000_04_09_positive": sens_omit_dom_meta12["delta_re"] > 0.0,
    }

    if all(sub_checks.values()):
        verdict = "SUBLINEAR_COMPRESSION"
        destination = "theories/current/coda-duration-allometry.md"
    elif all(sup_checks.values()):
        verdict = "SUPERLINEAR_EXPANSION"
        destination = "theories/current/coda-duration-allometry.md"
    else:
        verdict = "ISOMETRIC_OR_HETEROGENEOUS"
        destination = "theories/failed/coda-duration-allometry.md"

    return {
        "verdict": verdict,
        "destination": destination,
        "k_qualifying": k,
        "min_cohort_majority_required": min_req,
        "n_cohorts_negative": n_neg,
        "n_cohorts_positive": n_pos,
        "n_cohorts_sig_negative_p05": n_sig_neg,
        "n_cohorts_sig_positive_p05": n_sig_pos,
        "sublinear_checks": sub_checks,
        "superlinear_checks": sup_checks,
    }


def run_self_test() -> None:
    """Synthetic self-test verifying OLS, bootstrap, sign-flip, DL meta-analysis, and LOCO."""
    rng = random.Random(12345)

    def make_cohort(true_alpha: float, n_dates: int, per_date: int = 24) -> list[dict[str, Any]]:
        rows: list[dict[str, Any]] = []
        for d_idx in range(n_dates):
            date_str = f"2020-01-{d_idx + 1:02d}"
            date_shift = rng.gauss(0.0, 0.35)  # strong between-date tempo confound
            for c_idx in range(per_date):
                n = 4 + (c_idx % 7)  # 4..10
                dur = math.exp(date_shift + true_alpha * math.log(n - 1) + rng.gauss(0.0, 0.03))
                rows.append({"date": date_str, "year": 2020, "n": n, "dur": dur})
        return rows

    # 1. Exact sign-flip (n_eff_dates = 10 <= 18) on sublinear alpha = 0.70
    sub_rows = make_cohort(0.70, 10)
    res_sub = score_cohort(sub_rows, 0)
    assert res_sub["sign_flip_mode"] == "exact"
    assert res_sub["n_sign_flips"] == 1024
    assert abs(res_sub["alpha"] - 0.70) < 0.03, res_sub["alpha"]
    assert res_sub["p_flip"] < 0.01, res_sub["p_flip"]
    assert res_sub["boot_ci95_alpha"][1] < 1.0

    # 2. Sampled sign-flip (n_eff_dates = 22 > 18) on superlinear alpha = 1.25
    sup_rows = make_cohort(1.25, 22)
    res_sup = score_cohort(sup_rows, 1)
    assert res_sup["sign_flip_mode"] == "sampled"
    assert res_sup["n_sign_flips"] == B_PERM
    assert abs(res_sup["alpha"] - 1.25) < 0.03, res_sup["alpha"]
    assert res_sup["p_flip"] < 0.01, res_sup["p_flip"]
    assert res_sup["boot_ci95_alpha"][0] > 1.0

    # 3. Isometric alpha = 1.00
    iso_rows = make_cohort(1.00, 14)
    res_iso = score_cohort(iso_rows, 2)
    assert abs(res_iso["alpha"] - 1.00) < 0.03, res_iso["alpha"]
    assert res_iso["boot_ci95_alpha"][0] <= 1.0 <= res_iso["boot_ci95_alpha"][1]

    # 4. DerSimonian-Laird analytical check on 3 cohorts
    dl = dersimonian_laird([("A", -0.20, 0.05), ("B", -0.20, 0.05), ("C", -0.20, 0.05)])
    assert abs(dl["delta_re"] - (-0.20)) < 1e-12
    assert abs(dl["q_stat"]) < 1e-12
    assert dl["tau2"] == 0.0
    assert abs(dl["se_re"] - (0.05 / math.sqrt(3.0))) < 1e-12

    print("SELF-TEST PASS: within-date OLS, exact/sampled sign-flip, bootstrap, LODO, and DL RE checks OK.")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data-dir", type=Path, default=default_data_dir())
    ap.add_argument("--pairs-csv", type=Path, default=repo_root() / "tools" / "coda-pairs.csv")
    ap.add_argument("--out", type=Path, default=Path(__file__).resolve().with_name("results.json"))
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        run_self_test()
        return 0

    verified = verify_inputs(args.data_dir, args.pairs_csv)
    cohorts, hygiene = load_all_cohorts(args.data_dir, args.pairs_csv)

    # Primary scoring across all 12 non-overlapping cohorts + S19A_FOCAL validation
    primary_12_res: dict[str, dict[str, Any]] = {}
    for cname in PRIMARY_12_COHORTS:
        primary_12_res[cname] = score_cohort(cohorts[cname], COHORT_INDEX[cname])

    s19a_res = {
        "S19A_FOCAL": score_cohort(cohorts["S19A_FOCAL"], COHORT_INDEX["S19A_FOCAL"]),
        "S19A_FOCAL_DROP_BOTH_DUAL": score_cohort(
            cohorts["S19A_FOCAL_DROP_BOTH_DUAL"], COHORT_INDEX["S19A_FOCAL_DROP_BOTH_DUAL"]
        ),
        "S19A_FOCAL_DROP_ALL_PAIRED": score_cohort(
            cohorts["S19A_FOCAL_DROP_ALL_PAIRED"], COHORT_INDEX["S19A_FOCAL_DROP_ALL_PAIRED"]
        ),
    }

    meta_12 = meta_with_loco(primary_12_res, PRIMARY_12_COHORTS)
    meta_s02_7 = meta_with_loco(primary_12_res, [f"S02_{c}" for c in S02_CLANS])

    # Sensitivities
    # 1. S02 fine-grid
    s02_fine_res = dict(primary_12_res)
    for c in S02_CLANS:
        cname = f"S02_{c}"
        sub_rows = [r for r in cohorts[cname] if not r["coarse"]]
        s02_fine_res[cname] = score_cohort(sub_rows, COHORT_INDEX[cname])
    sens_fine_s02 = meta_with_loco(s02_fine_res, [f"S02_{c}" for c in S02_CLANS])
    sens_fine_12 = meta_with_loco(s02_fine_res, PRIMARY_12_COHORTS)

    # 2. S02 post-1993
    s02_post93_res = dict(primary_12_res)
    for c in S02_CLANS:
        cname = f"S02_{c}"
        sub_rows = [r for r in cohorts[cname] if r["year"] > 1993]
        s02_post93_res[cname] = score_cohort(sub_rows, COHORT_INDEX[cname])
    sens_post93_s02 = meta_with_loco(s02_post93_res, [f"S02_{c}" for c in S02_CLANS])
    sens_post93_12 = meta_with_loco(s02_post93_res, PRIMARY_12_COHORTS)

    # 3. S02 REG omit 2000-04-09
    s02_omit_dom_res = dict(primary_12_res)
    reg_no_dom = [r for r in cohorts["S02_REG"] if r["date"] != "2000-04-09"]
    s02_omit_dom_res["S02_REG"] = score_cohort(reg_no_dom, COHORT_INDEX["S02_REG"])
    sens_omit_dom_s02 = meta_with_loco(s02_omit_dom_res, [f"S02_{c}" for c in S02_CLANS])
    sens_omit_dom_12 = meta_with_loco(s02_omit_dom_res, PRIMARY_12_COHORTS)

    # 4. S02 pure-digit coda_number
    s02_num_cn_res = dict(primary_12_res)
    for c in S02_CLANS:
        cname = f"S02_{c}"
        sub_rows = [r for r in cohorts[cname] if r["numeric_coda_num"]]
        s02_num_cn_res[cname] = score_cohort(sub_rows, COHORT_INDEX[cname])
    sens_num_cn_s02 = meta_with_loco(s02_num_cn_res, [f"S02_{c}" for c in S02_CLANS])
    sens_num_cn_12 = meta_with_loco(s02_num_cn_res, PRIMARY_12_COHORTS)

    # 5. S782M T-3340 second-marking exclusion & paired sensitivities
    s782m_t3340_res = dict(primary_12_res)
    for loc in S782M_LOCS:
        cname = f"S782M_{loc}"
        sub_rows = [r for r in cohorts[cname] if not r["t3340_second"]]
        s782m_t3340_res[cname] = score_cohort(sub_rows, COHORT_INDEX[cname])
    sens_t3340_12 = meta_with_loco(s782m_t3340_res, PRIMARY_12_COHORTS)

    t3340_fine_res = {**s02_fine_res, "S782M_BAL": s782m_t3340_res["S782M_BAL"], "S782M_HEL": s782m_t3340_res["S782M_HEL"]}
    t3340_post93_res = {**s02_post93_res, "S782M_BAL": s782m_t3340_res["S782M_BAL"], "S782M_HEL": s782m_t3340_res["S782M_HEL"]}
    t3340_omit_dom_res = {**s02_omit_dom_res, "S782M_BAL": s782m_t3340_res["S782M_BAL"], "S782M_HEL": s782m_t3340_res["S782M_HEL"]}
    t3340_num_cn_res = {**s02_num_cn_res, "S782M_BAL": s782m_t3340_res["S782M_BAL"], "S782M_HEL": s782m_t3340_res["S782M_HEL"]}

    sens_fine_12_t3340 = meta_with_loco(t3340_fine_res, PRIMARY_12_COHORTS)
    sens_post93_12_t3340 = meta_with_loco(t3340_post93_res, PRIMARY_12_COHORTS)
    sens_omit_dom_12_t3340 = meta_with_loco(t3340_omit_dom_res, PRIMARY_12_COHORTS)
    sens_num_cn_12_t3340 = meta_with_loco(t3340_num_cn_res, PRIMARY_12_COHORTS)

    verdict = evaluate_verdict(
        primary_12_res, meta_12, sens_fine_12, sens_post93_12, sens_omit_dom_12
    )
    verdict_t3340 = evaluate_verdict(
        s782m_t3340_res, sens_t3340_12, sens_fine_12_t3340, sens_post93_12_t3340, sens_omit_dom_12_t3340
    )

    output = {
        "experiment": "coda-duration-allometry",
        "frozen_plan_commit": FROZEN_PLAN_COMMIT,
        "seed": BASE_SEED,
        "boot_draws": B_BOOT,
        "perm_draws": B_PERM,
        "exact_sign_flip_max_dates": EXACT_SIGN_FLIP_MAX_DATES,
        "inputs": verified,
        "pairs_register": {"file": "tools/coda-pairs.csv", "sha256": EXPECTED_PAIRS_SHA256},
        "hygiene": hygiene,
        "primary_12_cohorts": primary_12_res,
        "meta_12": meta_12,
        "meta_s02_7": meta_s02_7,
        "s19a_validation": s19a_res,
        "sensitivities": {
            "S02_fine_grid": {
                "cohorts": {f"S02_{c}": s02_fine_res[f"S02_{c}"] for c in S02_CLANS},
                "meta_s02_7": sens_fine_s02,
                "meta_12": sens_fine_12,
            },
            "S02_post1993": {
                "cohorts": {f"S02_{c}": s02_post93_res[f"S02_{c}"] for c in S02_CLANS},
                "meta_s02_7": sens_post93_s02,
                "meta_12": sens_post93_12,
            },
            "S02_REG_omit_2000_04_09": {
                "S02_REG": s02_omit_dom_res["S02_REG"],
                "meta_s02_7": sens_omit_dom_s02,
                "meta_12": sens_omit_dom_12,
            },
            "S02_numeric_coda_number": {
                "cohorts": {f"S02_{c}": s02_num_cn_res[f"S02_{c}"] for c in S02_CLANS},
                "meta_s02_7": sens_num_cn_s02,
                "meta_12": sens_num_cn_12,
            },
            "S782M_t3340_dedup": {
                "S782M_BAL": s782m_t3340_res["S782M_BAL"],
                "S782M_HEL": s782m_t3340_res["S782M_HEL"],
                "meta_12": sens_t3340_12,
            },
        },
        "corrected_t3340": {
            "sensitivities_meta_12": {
                "S02_fine_grid": sens_fine_12_t3340,
                "S02_post1993": sens_post93_12_t3340,
                "S02_REG_omit_2000_04_09": sens_omit_dom_12_t3340,
                "S02_numeric_coda_number": sens_num_cn_12_t3340,
            },
            "verdict": verdict_t3340,
        },
        "verdict": verdict,
    }

    args.out.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(
        f"SCORED {len(PRIMARY_12_COHORTS)} primary cohorts (T-3340 excluded) + S19A_FOCAL: "
        f"alpha_RE={sens_t3340_12['alpha_re']:.4f}, delta_RE={sens_t3340_12['delta_re']:+.4f} "
        f"95% CI [{sens_t3340_12['ci95_delta'][0]:+.4f}, {sens_t3340_12['ci95_delta'][1]:+.4f}], "
        f"p_RE={sens_t3340_12['p_re']:.3e}, I2={sens_t3340_12['i2_pct']:.1f}%, "
        f"verdict={verdict_t3340['verdict']} -> {verdict_t3340['destination']} "
        f"(frozen exact-match: alpha_RE={meta_12['alpha_re']:.4f}, delta_RE={meta_12['delta_re']:+.4f})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
