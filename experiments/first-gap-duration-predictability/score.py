#!/usr/bin/env python3
"""Score opening-gap predictability of remaining coda duration across 5 catalogues.

Python 3.11+ standard library only. Implements the frozen pre-registration in
experiments/first-gap-duration-predictability/plan.md.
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
import statistics
import subprocess
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

FROZEN_PLAN_COMMIT = "9461d8299e"

PINNED_SHAS = {
    "S02": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "S782M": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    "S01": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "S03": "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d",
    "S19A": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
}

S02_CLANS = ("FP", "PALI", "PO", "REG", "RI", "SH", "SI")
S782M_LOCS = ("BAL", "HEL")
S01_CLANS = ("EC1", "EC2")
COHORT_ORDER = (
    "S02_FP",
    "S02_PALI",
    "S02_PO",
    "S02_REG",
    "S02_RI",
    "S02_SH",
    "S02_SI",
    "S782M_BAL",
    "S782M_HEL",
    "S01_EC1",
    "S01_EC2",
    "S03_GAL2023",
)

T3340_SECOND_CODANUMS = frozenset({
    "135", "136", "137", "138", "139", "140", "141", "142", "143", "144", "145", "146", "147", "148",
    "278", "279", "1029", "1030", "1032", "1033", "1034", "1035", "1036", "1037", "1038",
    "2976", "3090", "3091", "3092", "3095", "3096", "5917", "6101",
})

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

BAD_TYPE_TOKENS = frozenset({"", "na", "#n/a", "nan", "unk", "unknown", "?", "noise", "-noise", "i"})
ISO_DATE_RE = re.compile(r"^(\d{4})-(\d{2})-(\d{2})$")
DMY_DATE_RE = re.compile(r"^(\d{1,2})[-/](\d{1,2})[-/](\d{4})$")
YMD8_RE = re.compile(r"^(\d{4})(\d{2})(\d{2})$")

MIN_NCLICKS = 4
MAX_NCLICKS = 10
MIN_GAP_S = 0.015
DUR_TOL_S = 0.010
SW106A_TAG_OFF_S = 30625.0

BOOT_B = 2000
PERM_P = 1999
SEED_BOOT = 20261229
SEED_PERM = 20261230
SEED_DECAY = 20261231


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_sha(path: Path, expected: str, label: str) -> None:
    if not path.exists():
        raise FileNotFoundError(f"Missing input file for {label}: {path.name}")
    got = sha256_file(path)
    if got != expected:
        raise ValueError(f"SHA-256 mismatch for {label}: got {got}, expected {expected}")


def parse_float(val: str | None) -> float | None:
    s = (val or "").strip()
    if not s:
        return None
    try:
        v = float(s)
        return v if math.isfinite(v) else None
    except ValueError:
        return None


def parse_int_exact(val: str | None) -> int | None:
    v = parse_float(val)
    if v is None or int(v) != v:
        return None
    return int(v)


def is_valid_type(ctype: str) -> bool:
    low = ctype.strip().lower()
    if low in BAD_TYPE_TOKENS:
        return False
    if "noise" in low:
        return False
    return True


def parse_iso_date(s: str | None) -> str | None:
    m = ISO_DATE_RE.match((s or "").strip())
    if not m:
        return None
    try:
        return datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3))).isoformat()
    except ValueError:
        return None


def parse_dmy_date(s: str | None, normalize_hebrew: bool = False) -> str | None:
    txt = (s or "").strip()
    if normalize_hebrew:
        for heb, num in HEBREW_MONTHS.items():
            if heb in txt:
                txt = txt.replace(heb, num)
    m = DMY_DATE_RE.match(txt)
    if not m:
        return None
    try:
        return datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1))).isoformat()
    except ValueError:
        return None


def parse_ymd8_date(s: str | None) -> str | None:
    m = YMD8_RE.match((s or "").strip())
    if not m:
        return None
    try:
        return datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3))).isoformat()
    except ValueError:
        return None


def load_coda_pairs(pairs_path: Path) -> tuple[dict[str, set[int]], dict[str, list[dict[str, Any]]]]:
    seconds: dict[str, set[int]] = defaultdict(set)
    rows_by_table: dict[str, list[dict[str, Any]]] = defaultdict(list)
    with pairs_path.open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            tbl = r["table"]
            line = int(r["line"])
            other_line = int(r["other_line"])
            click_twice = int(r["click_twice"]) if r["click_twice"] else 0
            behind = click_twice or max(line, other_line)
            seconds[tbl].add(behind)
            rows_by_table[tbl].append({
                "line": line,
                "other_line": other_line,
                "behind": behind,
                "part": int(r["part"]),
                "usual_rule": int(r["usual_rule"]),
            })
    return dict(seconds), dict(rows_by_table)


def make_record(
    catalogue: str,
    cohort: str,
    iso_date: str,
    nclicks: int,
    icis: list[float],
    ctype: str,
    extra: dict[str, Any] | None = None,
) -> dict[str, Any]:
    ici1 = icis[0]
    dur_rem = sum(icis[1:])
    rec: dict[str, Any] = {
        "catalogue": catalogue,
        "cohort": cohort,
        "date": iso_date,
        "year": int(iso_date[:4]),
        "nc": nclicks,
        "icis": icis,
        "ctype": ctype if is_valid_type(ctype) else "",
        "x": math.log(ici1),
        "y": math.log(dur_rem),
    }
    if extra:
        rec.update(extra)
    return rec


def load_s02(path: Path) -> tuple[list[dict[str, Any]], dict[str, int]]:
    verify_sha(path, PINNED_SHAS["S02"], "S02")
    stats: dict[str, int] = defaultdict(int)
    seen: set[tuple[str, str, int, tuple[float, ...]]] = set()
    rows: list[dict[str, Any]] = []
    clan_set = set(S02_CLANS)

    with path.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            stats["raw_rows"] += 1
            clan = (r.get("clan_name") or "").strip()
            if clan not in clan_set:
                stats["drop_clan"] += 1
                continue
            iso = parse_iso_date(r.get("date"))
            if iso is None:
                stats["drop_date"] += 1
                continue
            nc = parse_int_exact(r.get("nclicks"))
            if nc is None or nc < MIN_NCLICKS or nc > MAX_NCLICKS:
                stats["drop_nclicks"] += 1
                continue
            m = nc - 1
            icis: list[float] = []
            ok = True
            for k in range(1, m + 1):
                v = parse_float(r.get(f"ICI{k}"))
                if v is None or v < MIN_GAP_S:
                    ok = False
                    break
                icis.append(v)
            if not ok:
                stats["drop_ici"] += 1
                continue
            dur = parse_float(r.get("duration"))
            if dur is None or dur <= 0.0 or abs(sum(icis) - dur) > DUR_TOL_S:
                stats["drop_duration"] += 1
                continue
            key = (iso, clan, nc, tuple(round(g, 6) for g in icis))
            if key in seen:
                stats["drop_exact_dup"] += 1
                continue
            seen.add(key)
            ctype = (r.get("coda_type") or "").strip()
            rows.append(make_record("S02", f"S02_{clan}", iso, nc, icis, ctype))
            stats["kept_rows"] += 1
    return rows, dict(stats)


def load_s782m(path: Path, drop_second: bool = False) -> tuple[list[dict[str, Any]], dict[str, int]]:
    verify_sha(path, PINNED_SHAS["S782M"], "S782M")
    stats: dict[str, int] = defaultdict(int)
    seen: set[tuple[str, str, int, tuple[float, ...]]] = set()
    rows: list[dict[str, Any]] = []
    loc_set = set(S782M_LOCS)

    with path.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            stats["raw_rows"] += 1
            if (r.get("codacontam") or "").strip().lower() != "clean":
                stats["drop_contam"] += 1
                continue
            loc = (r.get("loc") or "").strip().upper()
            if loc not in loc_set:
                stats["drop_loc"] += 1
                continue
            y = parse_int_exact(r.get("year"))
            mo = parse_int_exact(r.get("month"))
            d = parse_int_exact(r.get("day"))
            try:
                iso = datetime.date(y, mo, d).isoformat() if (y and mo and d) else None
            except ValueError:
                iso = None
            if iso is None:
                stats["drop_date"] += 1
                continue
            nc = parse_int_exact(r.get("nclicks"))
            if nc is None or nc < MIN_NCLICKS or nc > MAX_NCLICKS:
                stats["drop_nclicks"] += 1
                continue
            m = nc - 1
            icis: list[float] = []
            ok = True
            for k in range(1, m + 1):
                v = parse_float(r.get(f"ICI{k}"))
                if v is None or v < MIN_GAP_S:
                    ok = False
                    break
                icis.append(v)
            if not ok:
                stats["drop_ici"] += 1
                continue
            dur = parse_float(r.get("duration"))
            if dur is None or dur <= 0.0 or abs(sum(icis) - dur) > DUR_TOL_S:
                stats["drop_duration"] += 1
                continue
            if drop_second and (r.get("codanum") or "").strip() in T3340_SECOND_CODANUMS:
                stats["drop_t3340_second"] += 1
                continue
            key = (iso, loc, nc, tuple(round(g, 6) for g in icis))
            if key in seen:
                stats["drop_exact_dup"] += 1
                continue
            seen.add(key)
            ctype = (r.get("codatype") or "").strip()
            codanum = (r.get("codanum") or "").strip()
            rows.append(make_record("S782M", f"S782M_{loc}", iso, nc, icis, ctype, {"codanum": codanum}))
            stats["kept_rows"] += 1
    return rows, dict(stats)


def load_s01(path: Path, second_lines: set[int]) -> tuple[list[dict[str, Any]], dict[str, int]]:
    verify_sha(path, PINNED_SHAS["S01"], "S01")
    stats: dict[str, int] = defaultdict(int)
    rows: list[dict[str, Any]] = []
    clan_set = set(S01_CLANS)

    with path.open("r", encoding="utf-8-sig", newline="") as f:
        for line_no, r in enumerate(csv.DictReader(f), 2):
            stats["raw_rows"] += 1
            if line_no in second_lines:
                stats["drop_coda_pairs"] += 1
                continue
            clan = (r.get("Clan") or "").strip()
            if clan not in clan_set:
                stats["drop_clan"] += 1
                continue
            iso = parse_dmy_date(r.get("Date"), normalize_hebrew=False)
            if iso is None:
                stats["drop_date"] += 1
                continue
            nc = parse_int_exact(r.get("nClicks"))
            if nc is None or nc < MIN_NCLICKS or nc > MAX_NCLICKS:
                stats["drop_nclicks"] += 1
                continue
            m = nc - 1
            icis: list[float] = []
            ok = True
            for k in range(1, m + 1):
                v = parse_float(r.get(f"ICI{k}"))
                if v is None or v < MIN_GAP_S:
                    ok = False
                    break
                icis.append(v)
            if not ok:
                stats["drop_ici"] += 1
                continue
            dur = parse_float(r.get("Duration"))
            if dur is None or dur <= 0.0 or abs(sum(icis) - dur) > DUR_TOL_S:
                stats["drop_duration"] += 1
                continue
            ctype = (r.get("CodaType") or "").strip()
            rows.append(make_record("S01", f"S01_{clan}", iso, nc, icis, ctype))
            stats["kept_rows"] += 1
    return rows, dict(stats)


def load_s03(path: Path) -> tuple[list[dict[str, Any]], dict[str, int]]:
    verify_sha(path, PINNED_SHAS["S03"], "S03")
    stats: dict[str, int] = defaultdict(int)
    seen: set[tuple[str, int, tuple[float, ...]]] = set()
    rows: list[dict[str, Any]] = []

    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        fields = list(reader.fieldnames or [])
        ici_cols = sorted((int(c[3:]), c) for c in fields if c.startswith("ICI") and c[3:].isdigit())
        for r in reader:
            stats["raw_rows"] += 1
            iso = parse_ymd8_date(r.get("date"))
            if iso is None:
                stats["drop_date"] += 1
                continue
            ks: list[int] = []
            raw_vals: list[str] = []
            for k, col in ici_cols:
                s = (r.get(col) or "").strip()
                if s != "":
                    ks.append(k)
                    raw_vals.append(s)
            if not ks or ks != list(range(1, len(ks) + 1)):
                stats["drop_ici"] += 1
                continue
            nc = len(ks) + 1
            if nc < MIN_NCLICKS or nc > MAX_NCLICKS:
                stats["drop_nclicks"] += 1
                continue
            icis: list[float] = []
            ok = True
            for s in raw_vals:
                v = parse_float(s)
                if v is None or v < MIN_GAP_S:
                    ok = False
                    break
                icis.append(v)
            if not ok:
                stats["drop_ici"] += 1
                continue
            dur = parse_float(r.get("codadur"))
            if dur is None or dur <= 0.0 or abs(sum(icis) - dur) > DUR_TOL_S:
                stats["drop_duration"] += 1
                continue
            key = (iso, nc, tuple(round(g, 6) for g in icis))
            if key in seen:
                stats["drop_exact_dup"] += 1
                continue
            seen.add(key)
            rows.append(make_record("S03", "S03_GAL2023", iso, nc, icis, ""))
            stats["kept_rows"] += 1
    return rows, dict(stats)


def load_s19a_focal(
    path: Path,
    s19a_second: set[int],
    s19a_pairs: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    verify_sha(path, PINNED_SHAS["S19A"], "S19A")
    stats: dict[str, int] = defaultdict(int)
    focal_lines: set[int] = set()
    all_parsed: list[dict[str, Any]] = []

    with path.open("r", encoding="utf-8-sig", newline="") as f:
        for line_no, r in enumerate(csv.DictReader(f), 2):
            stats["raw_rows"] += 1
            foc = parse_float(r.get("Focal"))
            is_focal = foc is not None and abs(foc - 1.0) < 1e-9
            if is_focal:
                focal_lines.add(line_no)
            else:
                stats["drop_nonfocal"] += 1
                continue
            tag = (r.get("Tag") or "").strip()
            tsto = parse_float(r.get("TsTo"))
            if tag.lower() == "sw106a":
                if tsto is None or tsto >= SW106A_TAG_OFF_S:
                    stats["drop_sw106a_tag_off"] += 1
                    continue
            iso = parse_dmy_date(r.get("Date"), normalize_hebrew=True)
            if iso is None:
                stats["drop_date"] += 1
                continue
            nc = parse_int_exact(r.get("nClicks"))
            if nc is None or nc < MIN_NCLICKS or nc > MAX_NCLICKS:
                stats["drop_nclicks"] += 1
                continue
            m = nc - 1
            icis: list[float] = []
            ok = True
            for k in range(1, m + 1):
                v = parse_float(r.get(f"ICI{k}"))
                if v is None or v < MIN_GAP_S:
                    ok = False
                    break
                icis.append(v)
            if not ok:
                stats["drop_ici"] += 1
                continue
            dur = parse_float(r.get("Duration"))
            if dur is None or dur <= 0.0 or abs(sum(icis) - dur) > DUR_TOL_S:
                stats["drop_duration"] += 1
                continue
            ctype = (r.get("guy_coda_type") or "").strip()
            rec = make_record("S19A", "S19A_FOCAL", iso, nc, icis, ctype, {"line_no": line_no, "tag": tag})
            all_parsed.append(rec)

    dual_focal_drop_lines: set[int] = set()
    all_paired_lines: set[int] = set()
    for p in s19a_pairs:
        l1, l2 = p["line"], p["other_line"]
        all_paired_lines.add(l1)
        all_paired_lines.add(l2)
        if l1 in focal_lines and l2 in focal_lines:
            dual_focal_drop_lines.add(l1)
            dual_focal_drop_lines.add(l2)

    kept_primary: list[dict[str, Any]] = []
    for rec in all_parsed:
        ln = rec["line_no"]
        if ln in s19a_second:
            stats["drop_coda_pairs_second"] += 1
            continue
        rec["in_dual_focal_pair"] = ln in dual_focal_drop_lines
        rec["in_any_pair"] = ln in all_paired_lines
        kept_primary.append(rec)
    stats["kept_rows"] = len(kept_primary)
    stats["canonical_dates"] = len({r["date"] for r in kept_primary})
    stats["dual_focal_excluded_additional"] = sum(1 for r in kept_primary if r["in_dual_focal_pair"])
    stats["all_paired_excluded_additional"] = sum(1 for r in kept_primary if r["in_any_pair"])
    return kept_primary, dict(stats)


def filter_s02_fine_grid(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    post = [r for r in rows if r["year"] >= 1994]
    by_dc: dict[tuple[str, str], list[float]] = defaultdict(list)
    for r in post:
        by_dc[(r["date"], r["cohort"])].extend(r["icis"])
    bad_dc = set()
    for dc, gaps in by_dc.items():
        n_grid = sum(1 for g in gaps if abs(g * 100.0 - round(g * 100.0)) < 1e-4)
        if gaps and (n_grid / len(gaps)) >= 0.50:
            bad_dc.add(dc)
    return [r for r in post if (r["date"], r["cohort"]) not in bad_dc]


def quantile_linear(sorted_vals: list[float], p: float) -> float:
    n = len(sorted_vals)
    if n == 0:
        return 0.0
    if n == 1:
        return sorted_vals[0]
    pos = p * (n - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return sorted_vals[lo]
    frac = pos - lo
    return sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac


def safe_atanh(r: float) -> float:
    clipped = max(-0.999999, min(0.999999, r))
    return math.atanh(clipped)


def within_stratum_stats(
    rows: list[dict[str, Any]],
    stratum_fn,
    boot_seed: int = SEED_BOOT,
    perm_seed: int = SEED_PERM,
    run_perm: bool = True,
) -> dict[str, Any] | None:
    strata: dict[Any, list[dict[str, Any]]] = defaultdict(list)
    for r in rows:
        strata[stratum_fn(r)].append(r)

    by_date: dict[str, list[float]] = defaultdict(lambda: [0.0, 0.0, 0.0, 0])
    perm_strata: list[tuple[list[float], list[float]]] = []
    n_kept_rows = 0
    n_kept_strata = 0

    for skey in sorted(strata, key=str):
        items = strata[skey]
        if len(items) < 2:
            continue
        n_s = len(items)
        n_kept_strata += 1
        n_kept_rows += n_s
        xbar = sum(it["x"] for it in items) / n_s
        ybar = sum(it["y"] for it in items) / n_s
        dxs = [it["x"] - xbar for it in items]
        dys = [it["y"] - ybar for it in items]
        sxx_s = sum(dx * dx for dx in dxs)
        syy_s = sum(dy * dy for dy in dys)
        sxy_s = sum(dx * dy for dx, dy in zip(dxs, dys))
        d = items[0]["date"]
        st = by_date[d]
        st[0] += sxx_s
        st[1] += syy_s
        st[2] += sxy_s
        st[3] += n_s
        perm_strata.append((dxs, dys))

    dates = sorted(by_date)
    if not dates:
        return None
    tot_sxx = sum(by_date[d][0] for d in dates)
    tot_syy = sum(by_date[d][1] for d in dates)
    tot_sxy = sum(by_date[d][2] for d in dates)
    if tot_sxx <= 1e-12 or tot_syy <= 1e-12:
        return None

    r_obs = tot_sxy / math.sqrt(tot_sxx * tot_syy)
    z_obs = safe_atanh(r_obs)
    beta_obs = tot_sxy / tot_sxx

    # Date-cluster bootstrap
    rng_b = random.Random(boot_seed)
    d_list = [by_date[d] for d in dates]
    n_dates = len(d_list)
    boot_r: list[float] = []
    boot_z: list[float] = []
    boot_beta: list[float] = []
    for _ in range(BOOT_B):
        bxx = byy = bxy = 0.0
        for _ in range(n_dates):
            sxx_d, syy_d, sxy_d, _ = d_list[rng_b.randrange(n_dates)]
            bxx += sxx_d
            byy += syy_d
            bxy += sxy_d
        if bxx > 1e-12 and byy > 1e-12:
            rb = bxy / math.sqrt(bxx * byy)
            boot_r.append(rb)
            boot_z.append(safe_atanh(rb))
            boot_beta.append(bxy / bxx)

    boot_r.sort()
    boot_beta.sort()
    r_ci = [quantile_linear(boot_r, 0.025), quantile_linear(boot_r, 0.975)]
    beta_ci = [quantile_linear(boot_beta, 0.025), quantile_linear(boot_beta, 0.975)]
    se_z_boot = statistics.stdev(boot_z) if len(boot_z) >= 2 else 1.0 / math.sqrt(max(n_kept_rows - 3, 1))
    se_z_boot = max(se_z_boot, 1.0 / math.sqrt(max(n_kept_rows - 3, 1)))

    # Within-stratum permutation p-value
    p_perm = None
    if run_perm:
        rng_p = random.Random(perm_seed)
        denom = math.sqrt(tot_sxx * tot_syy)
        abs_obs = abs(r_obs)
        exceed = 0
        work_dys = [list(dys) for _, dys in perm_strata]
        for _ in range(PERM_P):
            pxy = 0.0
            for (dxs, _), dys_w in zip(perm_strata, work_dys):
                rng_p.shuffle(dys_w)
                pxy += sum(dx * dy for dx, dy in zip(dxs, dys_w))
            if abs(pxy / denom) >= abs_obs - 1e-15:
                exceed += 1
        p_perm = (1 + exceed) / (PERM_P + 1)

    return {
        "n_raw": len(rows),
        "n_kept": n_kept_rows,
        "n_strata": n_kept_strata,
        "n_dates": n_dates,
        "r": r_obs,
        "r_ci95": r_ci,
        "z": z_obs,
        "se_z_boot": se_z_boot,
        "var_z_boot": se_z_boot * se_z_boot,
        "beta": beta_obs,
        "beta_ci95": beta_ci,
        "p_perm": p_perm,
    }


def lodo_eval(rows: list[dict[str, Any]], conditioned: bool) -> dict[str, Any] | None:
    by_date: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in rows:
        by_date[r["date"]].append(r)
    dates = sorted(by_date)
    if len(dates) < 2:
        return None

    if conditioned:
        tot_nc_n: dict[int, int] = defaultdict(int)
        tot_nc_x: dict[int, float] = defaultdict(float)
        tot_nc_y: dict[int, float] = defaultdict(float)
        date_nc_stats: dict[str, dict[int, tuple[int, float, float]]] = {}
        date_within: dict[str, tuple[float, float]] = {}
        tot_sxx = tot_sxy = 0.0

        for d in dates:
            items = by_date[d]
            by_nc: dict[int, list[dict[str, Any]]] = defaultdict(list)
            d_nc: dict[int, tuple[int, float, float]] = {}
            d_sxx = d_sxy = 0.0
            for it in items:
                by_nc[it["nc"]].append(it)
            for nc, citems in by_nc.items():
                cn = len(citems)
                sx = sum(it["x"] for it in citems)
                sy = sum(it["y"] for it in citems)
                tot_nc_n[nc] += cn
                tot_nc_x[nc] += sx
                tot_nc_y[nc] += sy
                d_nc[nc] = (cn, sx, sy)
                if cn >= 2:
                    xb, yb = sx / cn, sy / cn
                    d_sxx += sum((it["x"] - xb) ** 2 for it in citems)
                    d_sxy += sum((it["x"] - xb) * (it["y"] - yb) for it in citems)
            date_nc_stats[d] = d_nc
            date_within[d] = (d_sxx, d_sxy)
            tot_sxx += d_sxx
            tot_sxy += d_sxy

        sse0 = sse1 = sae0 = sae1 = 0.0
        w_sse0 = w_sse1 = 0.0
        n_scored = n_abstained = n_w_scored = 0
        betas: list[float] = []
        date_r2_pos = 0
        dates_scored = 0

        for d_hold in dates:
            h_nc = date_nc_stats[d_hold]
            h_sxx, h_sxy = date_within[d_hold]
            tr_sxx = tot_sxx - h_sxx
            tr_sxy = tot_sxy - h_sxy
            beta_tr = tr_sxy / tr_sxx if tr_sxx > 1e-12 else 0.0
            betas.append(beta_tr)

            mean_x: dict[int, float] = {}
            mean_y: dict[int, float] = {}
            for nc, tn in tot_nc_n.items():
                hn, hx, hy = h_nc.get(nc, (0, 0.0, 0.0))
                cn = tn - hn
                if cn >= 2:
                    mean_x[nc] = (tot_nc_x[nc] - hx) / cn
                    mean_y[nc] = (tot_nc_y[nc] - hy) / cn

            d_e0 = d_e1 = 0.0
            d_sc = 0
            held_by_nc: dict[int, list[dict[str, Any]]] = defaultdict(list)
            for it in by_date[d_hold]:
                held_by_nc[it["nc"]].append(it)
                nc = it["nc"]
                if nc not in mean_y:
                    n_abstained += 1
                    continue
                e0 = it["y"] - mean_y[nc]
                p1 = mean_y[nc] + beta_tr * (it["x"] - mean_x[nc])
                e1 = it["y"] - p1
                sse0 += e0 * e0
                sse1 += e1 * e1
                sae0 += abs(e0)
                sae1 += abs(e1)
                d_e0 += e0 * e0
                d_e1 += e1 * e1
                d_sc += 1
                n_scored += 1

            if d_sc > 0:
                dates_scored += 1
                if d_e0 > 1e-12 and (1.0 - d_e1 / d_e0) > 0.0:
                    date_r2_pos += 1

            for nc, citems in held_by_nc.items():
                if len(citems) < 2:
                    continue
                xb = sum(it["x"] for it in citems) / len(citems)
                yb = sum(it["y"] for it in citems) / len(citems)
                for it in citems:
                    dy = it["y"] - yb
                    dx = it["x"] - xb
                    w_sse0 += dy * dy
                    w_sse1 += (dy - beta_tr * dx) ** 2
                    n_w_scored += 1

        if n_scored == 0 or sse0 <= 1e-12:
            return None
        return {
            "n_scored": n_scored,
            "n_abstained": n_abstained,
            "dates_scored": dates_scored,
            "dates_r2_pos": date_r2_pos,
            "r2_lodo": 1.0 - sse1 / sse0,
            "r2_lodo_within": (1.0 - w_sse1 / w_sse0) if (n_w_scored > 0 and w_sse0 > 1e-12) else None,
            "rmse0": math.sqrt(sse0 / n_scored),
            "rmse1": math.sqrt(sse1 / n_scored),
            "mae0": sae0 / n_scored,
            "mae1": sae1 / n_scored,
            "median_beta_lodo": statistics.median(betas),
        }

    # Unconditioned causal LODO
    tot_n = len(rows)
    tot_x = sum(r["x"] for r in rows)
    tot_y = sum(r["y"] for r in rows)
    date_within: dict[str, tuple[float, float, int, float, float]] = {}
    tot_sxx = tot_sxy = 0.0
    for d in dates:
        items = by_date[d]
        dn = len(items)
        sx = sum(it["x"] for it in items)
        sy = sum(it["y"] for it in items)
        d_sxx = d_sxy = 0.0
        if dn >= 2:
            xb, yb = sx / dn, sy / dn
            d_sxx = sum((it["x"] - xb) ** 2 for it in items)
            d_sxy = sum((it["x"] - xb) * (it["y"] - yb) for it in items)
        date_within[d] = (d_sxx, d_sxy, dn, sx, sy)
        tot_sxx += d_sxx
        tot_sxy += d_sxy

    sse0 = sse1 = sae0 = sae1 = 0.0
    w_sse0 = w_sse1 = 0.0
    n_scored = n_w_scored = 0
    betas = []
    date_r2_pos = 0
    dates_scored = 0

    for d_hold in dates:
        h_sxx, h_sxy, hn, hx, hy = date_within[d_hold]
        tr_n = tot_n - hn
        if tr_n < 2:
            continue
        tr_sxx = tot_sxx - h_sxx
        tr_sxy = tot_sxy - h_sxy
        beta_tr = tr_sxy / tr_sxx if tr_sxx > 1e-12 else 0.0
        betas.append(beta_tr)
        mx = (tot_x - hx) / tr_n
        my = (tot_y - hy) / tr_n

        d_e0 = d_e1 = 0.0
        items = by_date[d_hold]
        for it in items:
            e0 = it["y"] - my
            p1 = my + beta_tr * (it["x"] - mx)
            e1 = it["y"] - p1
            sse0 += e0 * e0
            sse1 += e1 * e1
            sae0 += abs(e0)
            sae1 += abs(e1)
            d_e0 += e0 * e0
            d_e1 += e1 * e1
            n_scored += 1
        dates_scored += 1
        if d_e0 > 1e-12 and (1.0 - d_e1 / d_e0) > 0.0:
            date_r2_pos += 1

        if hn >= 2:
            xb, yb = hx / hn, hy / hn
            for it in items:
                dy = it["y"] - yb
                dx = it["x"] - xb
                w_sse0 += dy * dy
                w_sse1 += (dy - beta_tr * dx) ** 2
                n_w_scored += 1

    if n_scored == 0 or sse0 <= 1e-12:
        return None
    return {
        "n_scored": n_scored,
        "dates_scored": dates_scored,
        "dates_r2_pos": date_r2_pos,
        "r2_lodo": 1.0 - sse1 / sse0,
        "r2_lodo_within": (1.0 - w_sse1 / w_sse0) if (n_w_scored > 0 and w_sse0 > 1e-12) else None,
        "rmse0": math.sqrt(sse0 / n_scored),
        "rmse1": math.sqrt(sse1 / n_scored),
        "mae0": sae0 / n_scored,
        "mae1": sae1 / n_scored,
        "median_beta_lodo": statistics.median(betas),
    }


def uncond_nclicks_link(rows: list[dict[str, Any]]) -> dict[str, Any] | None:
    """Within-Date correlation between x = ln(ICI_1) and ln(nClicks - 1)."""
    aug = [{**r, "y": math.log(r["nc"] - 1)} for r in rows]
    return within_stratum_stats(aug, lambda r: r["date"], run_perm=False)


def wls_slope(xs: list[float], ys: list[float], ws: list[float]) -> float | None:
    sw = sum(ws)
    if sw <= 0.0:
        return None
    mx = sum(w * x for w, x in zip(ws, xs)) / sw
    my = sum(w * y for w, y in zip(ws, ys)) / sw
    sxx = sum(w * (x - mx) ** 2 for w, x in zip(ws, xs))
    if sxx <= 1e-12:
        return None
    sxy = sum(w * (x - mx) * (y - my) for w, x, y in zip(ws, xs, ys))
    return sxy / sxx


def date_stats_for_subset(rows: list[dict[str, Any]], stratum_fn) -> dict[str, tuple[float, float, float, int]]:
    strata: dict[Any, list[dict[str, Any]]] = defaultdict(list)
    for r in rows:
        strata[stratum_fn(r)].append(r)
    by_date: dict[str, list[float]] = defaultdict(lambda: [0.0, 0.0, 0.0, 0])
    for items in strata.values():
        if len(items) < 2:
            continue
        ns = len(items)
        xb = sum(it["x"] for it in items) / ns
        yb = sum(it["y"] for it in items) / ns
        st = by_date[items[0]["date"]]
        st[0] += sum((it["x"] - xb) ** 2 for it in items)
        st[1] += sum((it["y"] - yb) ** 2 for it in items)
        st[2] += sum((it["x"] - xb) * (it["y"] - yb) for it in items)
        st[3] += ns
    return {d: (v[0], v[1], v[2], v[3]) for d, v in by_date.items()}


def decay_analysis(rows: list[dict[str, Any]]) -> dict[str, Any]:
    by_n: dict[str, Any] = {}
    n_date_maps: dict[int, dict[str, tuple[float, float, float, int]]] = {}
    supported_ns: list[int] = []

    for nc in range(MIN_NCLICKS, MAX_NCLICKS + 1):
        sub = [r for r in rows if r["nc"] == nc]
        res = within_stratum_stats(sub, lambda r: r["date"], run_perm=True)
        if res is None or res["n_kept"] < 20 or res["n_dates"] < 3:
            continue
        by_n[str(nc)] = res
        n_date_maps[nc] = date_stats_for_subset(sub, lambda r: r["date"])
        supported_ns.append(nc)

    # Contrast: n == 4 vs n >= 6
    contrast_4_vs_6p = None
    sub4 = [r for r in rows if r["nc"] == 4]
    sub6p = [r for r in rows if r["nc"] >= 6]
    res4 = within_stratum_stats(sub4, lambda r: r["date"], run_perm=False)
    res6p = within_stratum_stats(sub6p, lambda r: (r["date"], r["nc"]), run_perm=False)
    if (
        res4 is not None
        and res6p is not None
        and res4["n_kept"] >= 20
        and res4["n_dates"] >= 3
        and res6p["n_kept"] >= 20
        and res6p["n_dates"] >= 3
    ):
        dm4 = date_stats_for_subset(sub4, lambda r: r["date"])
        dm6 = date_stats_for_subset(sub6p, lambda r: (r["date"], r["nc"]))
        all_dates = sorted(set(dm4) | set(dm6))
        rng = random.Random(SEED_DECAY)
        boot_dr: list[float] = []
        boot_dz: list[float] = []
        nd = len(all_dates)
        for _ in range(BOOT_B):
            xx4 = yy4 = xy4 = xx6 = yy6 = xy6 = 0.0
            for _ in range(nd):
                d = all_dates[rng.randrange(nd)]
                if d in dm4:
                    a, b, c, _ = dm4[d]
                    xx4 += a
                    yy4 += b
                    xy4 += c
                if d in dm6:
                    a, b, c, _ = dm6[d]
                    xx6 += a
                    yy6 += b
                    xy6 += c
            if xx4 > 1e-12 and yy4 > 1e-12 and xx6 > 1e-12 and yy6 > 1e-12:
                r4b = xy4 / math.sqrt(xx4 * yy4)
                r6b = xy6 / math.sqrt(xx6 * yy6)
                boot_dr.append(r6b - r4b)
                boot_dz.append(safe_atanh(r6b) - safe_atanh(r4b))
        boot_dr.sort()
        boot_dz.sort()
        dr_obs = res6p["r"] - res4["r"]
        dz_obs = res6p["z"] - res4["z"]
        se_dz = statistics.stdev(boot_dz) if len(boot_dz) >= 2 else math.sqrt(res4["var_z_boot"] + res6p["var_z_boot"])
        contrast_4_vs_6p = {
            "n4": res4,
            "n6_plus": res6p,
            "delta_r": dr_obs,
            "delta_r_ci95": [quantile_linear(boot_dr, 0.025), quantile_linear(boot_dr, 0.975)],
            "delta_z": dz_obs,
            "delta_z_ci95": [quantile_linear(boot_dz, 0.025), quantile_linear(boot_dz, 0.975)],
            "se_delta_z_boot": se_dz,
            "var_delta_z_boot": se_dz * se_dz,
            "n_dates_union": nd,
        }

    # Slope of r(n) on ln(n - 1)
    slope_fit = None
    if len(supported_ns) >= 3:
        xs = [math.log(nc - 1) for nc in supported_ns]
        ys = [by_n[str(nc)]["r"] for nc in supported_ns]
        ws = [float(by_n[str(nc)]["n_kept"]) for nc in supported_ns]
        gamma_wls = wls_slope(xs, ys, ws)
        gamma_ols = wls_slope(xs, ys, [1.0] * len(xs))
        all_dates = sorted({d for nc in supported_ns for d in n_date_maps[nc]})
        nd = len(all_dates)
        rng = random.Random(SEED_DECAY + 1)
        boot_g: list[float] = []
        for _ in range(BOOT_B):
            sampled = [all_dates[rng.randrange(nd)] for _ in range(nd)]
            bxs: list[float] = []
            bys: list[float] = []
            bws: list[float] = []
            for nc in supported_ns:
                dm = n_date_maps[nc]
                xx = yy = xy = 0.0
                cnt = 0
                for d in sampled:
                    if d in dm:
                        a, b, c, n_d = dm[d]
                        xx += a
                        yy += b
                        xy += c
                        cnt += n_d
                if xx > 1e-12 and yy > 1e-12 and cnt >= 2:
                    bxs.append(math.log(nc - 1))
                    bys.append(xy / math.sqrt(xx * yy))
                    bws.append(float(cnt))
            if len(bxs) >= 3:
                gb = wls_slope(bxs, bys, bws)
                if gb is not None:
                    boot_g.append(gb)
        boot_g.sort()
        se_g = statistics.stdev(boot_g) if len(boot_g) >= 2 else 1.0
        slope_fit = {
            "supported_ns": supported_ns,
            "gamma_wls": gamma_wls,
            "gamma_ols": gamma_ols,
            "gamma_ci95": [quantile_linear(boot_g, 0.025), quantile_linear(boot_g, 0.975)],
            "se_gamma_boot": se_g,
            "var_gamma_boot": se_g * se_g,
        }

    return {
        "by_n": by_n,
        "contrast_4_vs_6p": contrast_4_vs_6p,
        "slope_ln_n_minus_1": slope_fit,
    }


def dersimonian_laird(effects: list[float], variances: list[float], transform_tanh: bool = True) -> dict[str, Any] | None:
    k = len(effects)
    if k == 0 or k != len(variances):
        return None
    ws = [1.0 / max(v, 1e-12) for v in variances]
    sum_w = sum(ws)
    mu_fe = sum(w * e for w, e in zip(ws, effects)) / sum_w
    q = sum(w * (e - mu_fe) ** 2 for w, e in zip(ws, effects))
    df = k - 1
    if k == 1:
        tau2 = 0.0
        i2 = 0.0
        mu_re = effects[0]
        se_re = math.sqrt(variances[0])
    else:
        c = sum_w - sum(w * w for w in ws) / sum_w
        tau2 = max(0.0, (q - df) / c) if c > 1e-15 else 0.0
        i2 = max(0.0, (q - df) / q) * 100.0 if q > 1e-15 else 0.0
        ws_re = [1.0 / max(v + tau2, 1e-12) for v in variances]
        sum_w_re = sum(ws_re)
        mu_re = sum(w * e for w, e in zip(ws_re, effects)) / sum_w_re
        se_re = math.sqrt(1.0 / sum_w_re)

    lo = mu_re - 1.96 * se_re
    hi = mu_re + 1.96 * se_re
    z_stat = mu_re / se_re if se_re > 0.0 else 0.0
    p_re = math.erfc(abs(z_stat) / math.sqrt(2.0))
    out: dict[str, Any] = {
        "k": k,
        "theta_fe": mu_fe,
        "theta_re": mu_re,
        "se_re": se_re,
        "theta_ci95": [lo, hi],
        "z_stat": z_stat,
        "p_re": p_re,
        "Q": q,
        "df": df,
        "I2_pct": i2,
        "tau2": tau2,
    }
    if transform_tanh:
        out["r_fe"] = math.tanh(mu_fe)
        out["r_re"] = math.tanh(mu_re)
        out["r_ci95"] = [math.tanh(lo), math.tanh(hi)]
    return out


def analyze_cohort(rows: list[dict[str, Any]]) -> dict[str, Any]:
    primary = within_stratum_stats(rows, lambda r: (r["date"], r["nc"]), run_perm=True)
    lodo_cond = lodo_eval(rows, conditioned=True)
    uncond = within_stratum_stats(rows, lambda r: r["date"], run_perm=True)
    lodo_uncond = lodo_eval(rows, conditioned=False)
    n_link = uncond_nclicks_link(rows)

    typed_rows = [r for r in rows if r["ctype"] != ""]
    by_type = (
        within_stratum_stats(typed_rows, lambda r: (r["date"], r["ctype"]), run_perm=True)
        if typed_rows
        else None
    )
    lodo_by_type = None
    if typed_rows:
        # Also evaluate within-type LODO? Keep primary & uncond LODO as specified, plus decay
        pass

    decay = decay_analysis(rows)
    return {
        "n_rows": len(rows),
        "n_dates": len({r["date"] for r in rows}),
        "primary": primary,
        "lodo_cond": lodo_cond,
        "uncond": uncond,
        "lodo_uncond": lodo_uncond,
        "uncond_x_vs_ln_m": n_link,
        "by_type": by_type,
        "decay": decay,
    }


def meta_rollup(cohort_results: dict[str, dict[str, Any]], cohorts: list[str]) -> dict[str, Any]:
    # Primary (Date, nClicks)
    p_z, p_v, p_r2 = [], [], []
    u_z, u_v, u_r2 = [], [], []
    t_z, t_v = [], []
    d_dz, d_dv, g_vals, g_vars = [], [], [], []
    p_pos = p_neg = 0
    r2_pos = 0
    r2_uncond_pos = 0
    cat_pos: dict[str, int] = defaultdict(int)

    for c in cohorts:
        res = cohort_results[c]
        cat = c.split("_", 1)[0]
        pr = res["primary"]
        lc = res["lodo_cond"]
        if pr is not None:
            p_z.append(pr["z"])
            p_v.append(pr["var_z_boot"])
            if pr["r"] > 0:
                p_pos += 1
            elif pr["r"] < 0:
                p_neg += 1
        if lc is not None:
            p_r2.append(lc["r2_lodo"])
            if lc["r2_lodo"] > 0:
                r2_pos += 1
                if pr is not None and pr["r"] > 0:
                    cat_pos[cat] += 1

        un = res["uncond"]
        lu = res["lodo_uncond"]
        if un is not None:
            u_z.append(un["z"])
            u_v.append(un["var_z_boot"])
        if lu is not None:
            u_r2.append(lu["r2_lodo"])
            if lu["r2_lodo"] > 0:
                r2_uncond_pos += 1

        bt = res["by_type"]
        if bt is not None:
            t_z.append(bt["z"])
            t_v.append(bt["var_z_boot"])

        c46 = res["decay"]["contrast_4_vs_6p"]
        if c46 is not None:
            d_dz.append(c46["delta_z"])
            d_dv.append(c46["var_delta_z_boot"])

        sl = res["decay"]["slope_ln_n_minus_1"]
        if sl is not None and sl["gamma_wls"] is not None:
            g_vals.append(sl["gamma_wls"])
            g_vars.append(sl["var_gamma_boot"])

    return {
        "primary_re": dersimonian_laird(p_z, p_v, transform_tanh=True),
        "primary_sign_counts": {"pos": p_pos, "neg": p_neg, "total": len(p_z)},
        "lodo_cond_summary": {
            "k": len(p_r2),
            "r2_pos_count": r2_pos,
            "mean": statistics.mean(p_r2) if p_r2 else None,
            "median": statistics.median(p_r2) if p_r2 else None,
            "min": min(p_r2) if p_r2 else None,
            "max": max(p_r2) if p_r2 else None,
            "catalogues_with_pos_r_and_r2": sorted(cat_pos),
        },
        "uncond_re": dersimonian_laird(u_z, u_v, transform_tanh=True),
        "lodo_uncond_summary": {
            "k": len(u_r2),
            "r2_pos_count": r2_uncond_pos,
            "mean": statistics.mean(u_r2) if u_r2 else None,
            "median": statistics.median(u_r2) if u_r2 else None,
            "min": min(u_r2) if u_r2 else None,
            "max": max(u_r2) if u_r2 else None,
        },
        "by_type_re": dersimonian_laird(t_z, t_v, transform_tanh=True),
        "decay_4_vs_6p_re": dersimonian_laird(d_dz, d_dv, transform_tanh=False),
        "decay_slope_re": dersimonian_laird(g_vals, g_vars, transform_tanh=False),
    }


def evaluate_verdict(
    meta_12: dict[str, Any],
    s02_post_re: dict[str, Any] | None,
    s02_fine_re: dict[str, Any] | None,
    s19a_primary: dict[str, Any],
    s19a_drop_both: dict[str, Any],
) -> tuple[str, str, dict[str, bool]]:
    re_p = meta_12["primary_re"]
    lodo_sum = meta_12["lodo_cond_summary"]
    re_type = meta_12["by_type_re"]

    if re_p is None:
        return "HETEROGENEOUS_OR_WEAK", "theories/failed/first-gap-duration-predictability.md", {}

    sign = 1 if re_p["r_re"] >= 0 else -1
    ci_excludes_0 = (re_p["r_ci95"][0] * sign > 0) and (re_p["r_ci95"][1] * sign > 0)
    gate_1_re = abs(re_p["r_re"]) >= 0.15 and ci_excludes_0 and re_p["p_re"] < 0.001

    same_sign_cnt = meta_12["primary_sign_counts"]["pos"] if sign > 0 else meta_12["primary_sign_counts"]["neg"]
    gate_2_breadth = (
        same_sign_cnt >= 10
        and lodo_sum["r2_pos_count"] >= 9
        and (lodo_sum["median"] is not None and lodo_sum["median"] >= 0.02)
        and set(lodo_sum["catalogues_with_pos_r_and_r2"]) == {"S01", "S02", "S03", "S782M"}
        if sign > 0
        else False
    )
    # Handle negative direction cleanly too if sign < 0
    if sign < 0:
        gate_2_breadth = False  # catalogues_with_pos_r_and_r2 checks positive r; negative direction wouldn't match positive prediction

    def re_same_sign_sig(m: dict[str, Any] | None) -> bool:
        if m is None:
            return False
        return (m["r_re"] * sign > 0) and (m["r_ci95"][0] * sign > 0) and (m["r_ci95"][1] * sign > 0)

    gate_3_guards = (
        re_same_sign_sig(s02_post_re)
        and re_same_sign_sig(s02_fine_re)
        and re_same_sign_sig(re_type)
    )

    def val_ok(v: dict[str, Any]) -> bool:
        pr = v.get("primary")
        lc = v.get("lodo_cond")
        if pr is None or lc is None:
            return False
        return (
            pr["r"] * sign > 0
            and pr["r_ci95"][0] * sign > 0
            and pr["r_ci95"][1] * sign > 0
            and lc["r2_lodo"] > 0
        )

    gate_4_s19a = val_ok(s19a_primary) and val_ok(s19a_drop_both)

    gates = {
        "gate_1_re_strength": gate_1_re,
        "gate_2_cross_ocean_lodo_breadth": gate_2_breadth,
        "gate_3_s02_grid_and_within_type": gate_3_guards,
        "gate_4_s19a_focal_validation": gate_4_s19a,
    }
    if all(gates.values()):
        return "STRONG_CROSS_OCEAN", "theories/current/first-gap-duration-predictability.md", gates
    return "HETEROGENEOUS_OR_WEAK", "theories/failed/first-gap-duration-predictability.md", gates


def run_self_test() -> int:
    rng = random.Random(42)
    synth_pos: list[dict[str, Any]] = []
    for d_idx in range(10):
        iso = f"2020-01-{d_idx + 1:02d}"
        date_shift = rng.gauss(0.0, 0.25)
        for nc in (4, 5, 6, 7):
            for _ in range(30):
                z_shared = rng.gauss(0.0, 0.22)
                ici1 = math.exp(math.log(0.20) + date_shift + z_shared + rng.gauss(0.0, 0.05))
                rem_gap = math.exp(math.log(0.20) + date_shift + 0.8 * z_shared + rng.gauss(0.0, 0.08))
                icis = [max(0.02, ici1)] + [max(0.02, rem_gap) for _ in range(nc - 2)]
                synth_pos.append(make_record("SYN", "SYN_A", iso, nc, icis, f"{nc}R"))
    res_pos = analyze_cohort(synth_pos)
    assert res_pos["primary"]["r"] > 0.70, f"Expected strong positive r, got {res_pos['primary']['r']}"
    assert res_pos["lodo_cond"]["r2_lodo"] > 0.40, f"Expected positive R2_LODO, got {res_pos['lodo_cond']['r2_lodo']}"
    assert res_pos["primary"]["p_perm"] <= 0.01

    synth_null: list[dict[str, Any]] = []
    for d_idx in range(10):
        iso = f"2020-02-{d_idx + 1:02d}"
        for nc in (4, 5, 6):
            for _ in range(30):
                icis = [max(0.02, math.exp(math.log(0.20) + rng.gauss(0.0, 0.15))) for _ in range(nc - 1)]
                synth_null.append(make_record("SYN", "SYN_B", iso, nc, icis, f"{nc}R"))
    res_null = analyze_cohort(synth_null)
    assert abs(res_null["primary"]["r"]) < 0.15, f"Expected null r, got {res_null['primary']['r']}"
    assert res_null["lodo_cond"]["r2_lodo"] < 0.05

    re_test = dersimonian_laird([0.5, 0.6, 0.55], [0.01, 0.02, 0.015], transform_tanh=True)
    assert re_test is not None and 0.45 < re_test["r_re"] < 0.60
    print("SELF-TEST PASS")
    return 0


def git_plan_commit(root: Path) -> str:
    try:
        out = subprocess.check_output(
            ["git", "-C", str(root), "log", "-1", "--format=%h", "--", "experiments/first-gap-duration-predictability/plan.md"],
            text=True,
        ).strip()
        return out or FROZEN_PLAN_COMMIT
    except Exception:
        return FROZEN_PLAN_COMMIT


def changed_by_correction(frozen: dict[str, Any], corrected: dict[str, Any]) -> dict[str, Any]:
    """Keep the verdict and every top-level block that differs from the frozen run."""
    return {k: v for k, v in corrected.items() if k in ("verdict", "destination") or v != frozen[k]}


def analyse(data_dir: Path, drop_second: bool = False) -> dict[str, Any]:
    root = Path(__file__).resolve().parents[2]
    coda_pairs_path = root / "tools" / "coda-pairs.csv"
    seconds_map, pairs_map = load_coda_pairs(coda_pairs_path)

    s02_rows, s02_hyg = load_s02(data_dir / "S02" / "pacific_coda_data.csv")
    s782m_rows, s782m_hyg = load_s782m(data_dir / "S782M" / "data_MedSpermWhales_AnalysedCodas.csv", drop_second)
    s01_rows, s01_hyg = load_s01(data_dir / "S01" / "DominicaCodas.csv", seconds_map.get("DominicaCodas", set()))
    s03_rows, s03_hyg = load_s03(data_dir / "S03" / "codasp.galapagos.20260423.csv")
    s19a_rows, s19a_hyg = load_s19a_focal(
        data_dir / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv",
        seconds_map.get("S19A", set()),
        pairs_map.get("S19A", []),
    )

    by_cohort: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in s02_rows + s782m_rows + s01_rows + s03_rows:
        by_cohort[r["cohort"]].append(r)

    cohort_results = {c: analyze_cohort(by_cohort[c]) for c in COHORT_ORDER}
    meta_12 = meta_rollup(cohort_results, list(COHORT_ORDER))

    # S02 post-1993 and fine-grid sensitivities
    s02_post_rows = [r for r in s02_rows if r["year"] >= 1994]
    s02_fine_rows = filter_s02_fine_grid(s02_rows)

    def clan_sens(rows_sub: list[dict[str, Any]]) -> dict[str, Any]:
        c_by: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for r in rows_sub:
            c_by[r["cohort"]].append(r)
        c_res = {}
        zs, vs = [], []
        for c in COHORT_ORDER[:7]:
            if c_by[c]:
                ar = analyze_cohort(c_by[c])
                c_res[c] = ar
                if ar["primary"] is not None:
                    zs.append(ar["primary"]["z"])
                    vs.append(ar["primary"]["var_z_boot"])
        return {
            "n_rows": len(rows_sub),
            "cohorts": c_res,
            "re": dersimonian_laird(zs, vs, transform_tanh=True),
        }

    s02_post_sens = clan_sens(s02_post_rows)
    s02_fine_sens = clan_sens(s02_fine_rows)

    # S782M T-3340 full-33 repeat exclusion sensitivity
    s782m_t3340_rows = [r for r in s782m_rows if r["codanum"] not in T3340_SECOND_CODANUMS]
    s782m_t3340_sens = {
        "S782M_BAL": analyze_cohort([r for r in s782m_t3340_rows if r["cohort"] == "S782M_BAL"]),
        "S782M_HEL": analyze_cohort([r for r in s782m_t3340_rows if r["cohort"] == "S782M_HEL"]),
    }

    # S19A_FOCAL validation & sensitivities
    s19a_primary_res = analyze_cohort(s19a_rows)
    s19a_drop_both_rows = [r for r in s19a_rows if not r["in_dual_focal_pair"]]
    s19a_drop_both_res = analyze_cohort(s19a_drop_both_rows)
    s19a_drop_all_paired_rows = [r for r in s19a_rows if not r["in_any_pair"]]
    s19a_drop_all_paired_res = analyze_cohort(s19a_drop_all_paired_rows)

    verdict, destination, gates = evaluate_verdict(
        meta_12,
        s02_post_sens["re"],
        s02_fine_sens["re"],
        s19a_primary_res,
        s19a_drop_both_res,
    )

    return {
        "experiment": "first-gap-duration-predictability",
        "frozen_plan_commit": git_plan_commit(root),
        "pinned_shas": PINNED_SHAS,
        "params": {
            "min_nclicks": MIN_NCLICKS,
            "max_nclicks": MAX_NCLICKS,
            "min_gap_s": MIN_GAP_S,
            "dur_tol_s": DUR_TOL_S,
            "sw106a_tag_off_s": SW106A_TAG_OFF_S,
            "boot_b": BOOT_B,
            "perm_p": PERM_P,
            "seed_boot": SEED_BOOT,
            "seed_perm": SEED_PERM,
            "seed_decay": SEED_DECAY,
        },
        "hygiene": {
            "S02": s02_hyg,
            "S782M": s782m_hyg,
            "S01": s01_hyg,
            "S03": s03_hyg,
            "S19A_FOCAL": s19a_hyg,
        },
        "cohorts_12": cohort_results,
        "meta_12": meta_12,
        "sensitivities": {
            "S02_POST1993": s02_post_sens,
            "S02_FINE_GRID": s02_fine_sens,
            "S782M_T3340": s782m_t3340_sens,
        },
        "s19a_validation": {
            "S19A_FOCAL": s19a_primary_res,
            "S19A_FOCAL_DROP_BOTH_DUAL": s19a_drop_both_res,
            "S19A_FOCAL_DROP_ALL_PAIRED": s19a_drop_all_paired_res,
        },
        "verdict": verdict,
        "destination": destination,
        "decision_gates": gates,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, help="External inputs directory containing S01/ S02/ S03/ S19A/ S782M/")
    parser.add_argument("--out", type=Path, default=Path("experiments/first-gap-duration-predictability/results.json"))
    parser.add_argument("--self-test", action="store_true", help="Run synthetic unit tests without external CSVs")
    args = parser.parse_args()

    if args.self_test:
        return run_self_test()

    data_dir = args.data_dir or (Path(os.environ["WHALES_DATA_DIR"]) if "WHALES_DATA_DIR" in os.environ else None)
    if data_dir is None:
        raise SystemExit("Provide --data-dir or set WHALES_DATA_DIR")

    payload = analyse(data_dir)
    corrected = analyse(data_dir, drop_second=True)
    payload["corrected_t3340"] = changed_by_correction(payload, corrected)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    meta_12 = payload["meta_12"]
    corrected_re = corrected["meta_12"]["primary_re"]
    print(
        f"DONE verdict={payload['verdict']} r_RE={meta_12['primary_re']['r_re']:+.4f} "
        f"p_RE={meta_12['primary_re']['p_re']:.3e} "
        f"median_R2_LODO={meta_12['lodo_cond_summary']['median']:+.4f} "
        f"corrected: verdict={corrected['verdict']} r_RE={corrected_re['r_re']:+.5f}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
