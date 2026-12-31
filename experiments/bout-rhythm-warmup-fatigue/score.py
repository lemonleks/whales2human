#!/usr/bin/env python3
"""Score pre-registered within-run coda rhythm precision warm-up vs. fatigue across oceans.

Standard-library only. Verifies pinned SHA-256 digests before analysis and
writes deterministic results to experiments/bout-rhythm-warmup-fatigue/results.json.
"""

from __future__ import annotations

import argparse
import collections
import csv
import datetime
import hashlib
import json
import math
import os
import random
import sys
from pathlib import Path
from typing import Any

PINNED_SHA256 = {
    "S19A": (
        "S19A/dswp-2014-2016-retagged-maor-2025.csv",
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    ),
    "S782M": (
        "S782M/data_MedSpermWhales_AnalysedCodas.csv",
        "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    ),
}
CODA_PAIRS_REL = Path("tools/coda-pairs.csv")
CODA_PAIRS_SHA256 = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
FROZEN_PLAN_COMMIT = "26b91b028c"

HEBREW_MONTHS = {
    "מרץ": "03",
    "מאי": "05",
}
UNCLASSIFIED_TYPES = frozenset({"", "na", "#n/a", "noise", "-noise", "i"})
MED_T3340_DUPS = (
    set(range(135, 149))
    | {278, 279, 1029, 1030}
    | set(range(1032, 1039))
    | {2976, 3090, 3091, 3092, 3095, 3096, 5917, 6101}
)

ICI_MIN_SEC = 0.015
DUR_TOL_SEC = 0.005
SW106A_CUTOFF_SEC = 30625.0
MIN_RUN_LEN = 4
BOOT_DRAWS = 4000
BOOT_SEED = 202612291
PERM_DRAWS = 4000
PERM_SEED = 202612292


def repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def resolve_data_dir(cli_dir: str | None) -> Path:
    candidates: list[Path] = []
    if cli_dir:
        candidates.append(Path(cli_dir))
    env_dir = os.environ.get("WHALES_DATA_DIR")
    if env_dir:
        candidates.append(Path(env_dir))
    candidates.extend(
        [
            Path("whales2human-inputs"),
            Path("../whales2human-inputs"),
            Path("../../whales2human-inputs"),
            Path("../../../whales2human-inputs"),
        ]
    )
    for cand in candidates:
        if (cand / PINNED_SHA256["S19A"][0]).is_file():
            return cand
    raise FileNotFoundError(
        "Could not locate external input datasets. Pass --data-dir or set WHALES_DATA_DIR."
    )


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_inputs(data_dir: Path) -> dict[str, str]:
    verified: dict[str, str] = {}
    for key, (rel_path, expected) in PINNED_SHA256.items():
        full = data_dir / rel_path
        if not full.is_file():
            raise FileNotFoundError(f"Missing input file for {key}: {rel_path}")
        actual = sha256_file(full)
        if actual != expected:
            raise ValueError(
                f"SHA-256 mismatch for {key} ({rel_path}): expected {expected}, got {actual}"
            )
        verified[key] = actual
    cp_path = repo_root() / CODA_PAIRS_REL
    if not cp_path.is_file():
        raise FileNotFoundError(f"Missing committed pair list: {CODA_PAIRS_REL}")
    cp_sha = sha256_file(cp_path)
    if cp_sha != CODA_PAIRS_SHA256:
        raise ValueError(
            f"SHA-256 mismatch for {CODA_PAIRS_REL}: expected {CODA_PAIRS_SHA256}, got {cp_sha}"
        )
    verified["coda_pairs"] = cp_sha
    return verified


def parse_float(val: str | None) -> float | None:
    if val is None:
        return None
    s = val.strip()
    if not s or s.upper() in {"NA", "#N/A", "NAN"}:
        return None
    try:
        x = float(s)
    except ValueError:
        return None
    return x if math.isfinite(x) else None


def is_valid_coda_type(val: str | None) -> bool:
    ct = (val or "").strip().lower()
    return ct not in UNCLASSIFIED_TYPES and not ct.endswith("-noise")


def normalize_s19a_date(raw: str) -> str:
    parts = raw.strip().split("-")
    if len(parts) != 3:
        raise ValueError(f"Unexpected S19A date format: {raw!r}")
    day_s, mon_s, year_s = parts
    mon_s = HEBREW_MONTHS.get(mon_s, mon_s)
    iso = f"{int(year_s):04d}-{int(mon_s):02d}-{int(day_s):02d}"
    datetime.date.fromisoformat(iso)
    return iso


def normalize_mdy_date(raw: str) -> str:
    parts = raw.strip().split("/")
    if len(parts) != 3:
        raise ValueError(f"Unexpected M/D/YYYY date format: {raw!r}")
    mon_s, day_s, year_s = parts
    iso = f"{int(year_s):04d}-{int(mon_s):02d}-{int(day_s):02d}"
    datetime.date.fromisoformat(iso)
    return iso


def extract_active_icis(row: dict[str, str], n_clicks: int, max_ici_col: int) -> list[float] | None:
    if n_clicks < 3 or (n_clicks - 1) > max_ici_col:
        return None
    icis: list[float] = []
    for k in range(1, n_clicks):
        v = parse_float(row.get(f"ICI{k}"))
        if v is None or v < ICI_MIN_SEC:
            return None
        icis.append(v)
    return icis


def load_coda_pairs_s19a(path: Path) -> list[dict[str, Any]]:
    pairs: list[dict[str, Any]] = []
    with path.open(newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["table"] != "S19A":
                continue
            line = int(r["line"])
            other_line = int(r["other_line"])
            click_twice = int(r["click_twice"]) if r["click_twice"].strip() else 0
            behind = click_twice if click_twice else max(line, other_line)
            pairs.append(
                {
                    "line": line,
                    "other_line": other_line,
                    "behind": behind,
                }
            )
    return pairs


def load_s19a(
    path: Path, pairs: list[dict[str, Any]]
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    tag_dates: dict[str, set[str]] = collections.defaultdict(set)
    all_dates: set[str] = set()
    counts: collections.Counter[str] = collections.Counter()
    valid_all: list[dict[str, Any]] = []
    raw_focal_lines: set[int] = set()

    with path.open(newline="", encoding="utf-8-sig") as f:
        for orig_idx, raw in enumerate(csv.DictReader(f)):
            counts["raw_rows"] += 1
            line_num = orig_idx + 2
            tag = (raw.get("Tag") or "").strip()
            if not tag:
                raise ValueError(f"S19A line {line_num} missing Tag")
            iso_date = normalize_s19a_date(raw["Date"])
            tag_dates[tag].add(iso_date)
            all_dates.add(iso_date)

            focal_str = (raw.get("Focal") or "").strip()
            is_focal = focal_str in {"1", "1.0"}
            if is_focal:
                counts["raw_focal_rows"] += 1
                raw_focal_lines.add(line_num)

            tsto = parse_float(raw.get("TsTo"))
            dur = parse_float(raw.get("Duration"))
            nc_f = parse_float(raw.get("nClicks"))
            if tsto is None or dur is None or dur <= 0 or nc_f is None or int(nc_f) != nc_f:
                counts["dropped_invalid_core"] += 1
                continue
            n_clicks = int(nc_f)

            if tag in {"sw106a", "sw14_106a"} and tsto >= SW106A_CUTOFF_SEC:
                counts["dropped_sw106a_cutoff"] += 1
                if is_focal:
                    counts["dropped_sw106a_cutoff_focal"] += 1
                continue

            if n_clicks < 3 or n_clicks > 41:
                counts["dropped_nclicks_lt3_or_gt41"] += 1
                if is_focal:
                    counts["dropped_nclicks_lt3_or_gt41_focal"] += 1
                continue

            icis = extract_active_icis(raw, n_clicks, 40)
            if icis is None:
                counts["dropped_ici_hygiene"] += 1
                if is_focal:
                    counts["dropped_ici_hygiene_focal"] += 1
                continue

            if abs(sum(icis) - dur) > DUR_TOL_SEC:
                counts["dropped_dur_mismatch"] += 1
                if is_focal:
                    counts["dropped_dur_mismatch_focal"] += 1
                continue

            guy_type = (raw.get("guy_coda_type") or "").strip()
            dt_type = (raw.get("decision_tree_coda_type") or "").strip()
            if not is_valid_coda_type(guy_type):
                counts["dropped_unclassified_guy_type"] += 1
                if is_focal:
                    counts["dropped_unclassified_guy_type_focal"] += 1
                continue

            s_ici = sum(icis)
            r_vec = [v / s_ici for v in icis]
            valid_all.append(
                {
                    "orig_idx": orig_idx,
                    "line_num": line_num,
                    "date": iso_date,
                    "tag": tag,
                    "unit_key": tag,
                    "tsto": tsto,
                    "duration": dur,
                    "n_clicks": n_clicks,
                    "r_vec": r_vec,
                    "is_focal": is_focal,
                    "guy_type": guy_type,
                    "dt_type": dt_type if is_valid_coda_type(dt_type) else "",
                    "unit": (raw.get("Unit") or "").strip(),
                }
            )
            counts["valid_all_rows"] += 1
            if is_focal:
                counts["valid_focal_before_dedup"] += 1

    # 1-tag-to-1-day assertion and canonical 14 ISO dates check
    bad_tags = {t: sorted(ds) for t, ds in tag_dates.items() if len(ds) != 1}
    if bad_tags:
        raise AssertionError(f"1-tag-to-1-day assertion failed: {bad_tags}")
    if len(all_dates) != 14:
        raise AssertionError(f"Expected 14 canonical ISO dates in S19A, got {len(all_dates)}: {sorted(all_dates)}")

    # Analyze dual-focal pairs in coda-pairs.csv
    raw_dual_focal_pairs = [
        p for p in pairs if p["line"] in raw_focal_lines and p["other_line"] in raw_focal_lines
    ]
    valid_focal_lines = {r["line_num"] for r in valid_all if r["is_focal"]}
    valid_dual_focal_pairs = [
        p for p in pairs if p["line"] in valid_focal_lines and p["other_line"] in valid_focal_lines
    ]
    drop_second_dual = {p["behind"] for p in valid_dual_focal_pairs}
    drop_both_dual = {x for p in valid_dual_focal_pairs for x in (p["line"], p["other_line"])}
    drop_global_second = {p["behind"] for p in pairs}

    meta = dict(counts)
    meta["canonical_dates"] = sorted(all_dates)
    meta["n_canonical_dates"] = len(all_dates)
    meta["n_raw_tags"] = len(tag_dates)
    meta["raw_dual_focal_pairs_count"] = len(raw_dual_focal_pairs)
    meta["valid_dual_focal_pairs_count"] = len(valid_dual_focal_pairs)
    meta["drop_second_dual_lines"] = sorted(drop_second_dual)
    meta["drop_both_dual_lines_count"] = len(drop_both_dual)
    meta["drop_global_second_in_valid_focal"] = len(valid_focal_lines & drop_global_second)
    return valid_all, meta


def load_s782m(path: Path, drop_second: bool = False) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    counts: collections.Counter[str] = collections.Counter()
    seen_raw_exact: set[tuple[Any, ...]] = set()
    seen_clean_exact: set[tuple[Any, ...]] = set()

    clean_all: list[dict[str, Any]] = []
    clean_dedup: list[dict[str, Any]] = []
    clean_t3340_dedup: list[dict[str, Any]] = []

    with path.open(newline="", encoding="utf-8-sig") as f:
        for orig_idx, raw in enumerate(csv.DictReader(f)):
            counts["raw_rows"] += 1
            iso_date = normalize_mdy_date(raw["date"])
            loc = (raw.get("loc") or "").strip()
            file_id = (raw.get("file") or "").strip()
            codanum_f = parse_float(raw.get("codanum"))
            nc_f = parse_float(raw.get("nclicks"))
            dur = parse_float(raw.get("duration"))
            if nc_f is not None and int(nc_f) == nc_f and int(nc_f) >= 2:
                nc_raw = int(nc_f)
                raw_icis = [parse_float(raw.get(f"ICI{k}")) for k in range(1, min(nc_raw, 10))]
                if len(raw_icis) == nc_raw - 1 and all(v is not None for v in raw_icis):
                    raw_key = (
                        iso_date,
                        loc,
                        nc_raw,
                        tuple(round(v, 6) for v in raw_icis if v is not None),
                    )
                    if raw_key in seen_raw_exact:
                        counts["raw_exact_dups"] += 1
                        if loc == "BAL":
                            counts["raw_exact_dups_BAL"] += 1
                    else:
                        seen_raw_exact.add(raw_key)

            contam = (raw.get("codacontam") or "").strip().lower()
            if contam != "clean":
                counts["dropped_contam"] += 1
                continue

            if not loc or not file_id or codanum_f is None or dur is None or dur <= 0 or nc_f is None or int(nc_f) != nc_f:
                counts["dropped_invalid_core"] += 1
                continue
            n_clicks = int(nc_f)
            if n_clicks < 3 or n_clicks > 10:
                counts["dropped_nclicks_lt3_or_gt10"] += 1
                continue

            icis = extract_active_icis(raw, n_clicks, 9)
            if icis is None:
                counts["dropped_ici_hygiene"] += 1
                continue
            if abs(sum(icis) - dur) > DUR_TOL_SEC:
                counts["dropped_dur_mismatch"] += 1
                continue

            codatype = (raw.get("codatype") or "").strip()
            if not is_valid_coda_type(codatype):
                counts["dropped_unclassified_type"] += 1
                continue

            codamax = parse_float(raw.get("codamax"))
            s_ici = sum(icis)
            r_vec = [v / s_ici for v in icis]
            rec = {
                "orig_idx": orig_idx,
                "date": iso_date,
                "loc": loc,
                "file": file_id,
                "unit_key": f"{loc}::{file_id}",
                "codanum": codanum_f,
                "codatype": codatype,
                "codamax": codamax if codamax is not None else -1.0,
                "duration": dur,
                "n_clicks": n_clicks,
                "r_vec": r_vec,
            }
            if drop_second and int(round(codanum_f)) in MED_T3340_DUPS:
                counts["dropped_t3340_second"] += 1
                continue
            clean_all.append(rec)
            counts["clean_valid_rows"] += 1

            clean_key = (iso_date, loc, n_clicks, tuple(round(v, 6) for v in icis))
            if clean_key in seen_clean_exact:
                counts["clean_exact_dups_removed"] += 1
            else:
                seen_clean_exact.add(clean_key)
                clean_dedup.append(rec)
                counts["clean_dedup_rows"] += 1

            if int(round(codanum_f)) not in MED_T3340_DUPS:
                clean_t3340_dedup.append(rec)
                counts["clean_t3340_dedup_rows"] += 1

    counts.setdefault("clean_exact_dups_removed", 0)
    return clean_dedup, clean_all, clean_t3340_dedup, dict(counts)


def attach_full_stratum_deviations(
    rows: list[dict[str, Any]], type_field: str
) -> list[dict[str, Any]]:
    """Compute r_bar over ALL eligible tokens in (date, unit_key, type, n_clicks) and d_i = ||r_i - r_bar||_2."""
    by_stratum: dict[tuple[str, str, str, int], list[dict[str, Any]]] = collections.defaultdict(list)
    out: list[dict[str, Any]] = []
    for r in rows:
        tval = r[type_field]
        if not tval:
            continue
        key = (r["date"], r["unit_key"], tval, r["n_clicks"])
        by_stratum[key].append(r)

    for key, srows in by_stratum.items():
        m = key[3] - 1
        n = len(srows)
        centroid = [sum(r["r_vec"][j] for r in srows) / n for j in range(m)]
        for r in srows:
            d_i = math.sqrt(sum((r["r_vec"][j] - centroid[j]) ** 2 for j in range(m)))
            copy_r = dict(r)
            copy_r["stratum_size"] = n
            copy_r["d_i"] = d_i
            copy_r["active_type"] = r[type_field]
            out.append(copy_r)
    return out


def segment_s19a_runs(
    rows: list[dict[str, Any]],
    t_bout: float = 10.0,
    gap_mode: str = "offset",
    min_run_len: int = MIN_RUN_LEN,
) -> list[list[dict[str, Any]]]:
    by_tag: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
    for r in rows:
        by_tag[r["tag"]].append(r)

    runs: list[list[dict[str, Any]]] = []
    for tag in sorted(by_tag):
        seq = sorted(by_tag[tag], key=lambda r: (r["tsto"], r["orig_idx"]))
        cur: list[dict[str, Any]] = []
        for r in seq:
            if not cur:
                cur = [r]
                continue
            prev = cur[-1]
            gap = (r["tsto"] - prev["tsto"]) if gap_mode == "onset" else (r["tsto"] - (prev["tsto"] + prev["duration"]))
            same_type = r["active_type"] == prev["active_type"] and r["n_clicks"] == prev["n_clicks"]
            if gap <= t_bout and same_type:
                cur.append(r)
            else:
                if len(cur) >= min_run_len:
                    runs.append(cur)
                cur = [r]
        if len(cur) >= min_run_len:
            runs.append(cur)
    return runs


def segment_s782m_runs(
    rows: list[dict[str, Any]], min_run_len: int = MIN_RUN_LEN
) -> list[list[dict[str, Any]]]:
    by_file: dict[tuple[str, str, str], list[dict[str, Any]]] = collections.defaultdict(list)
    for r in rows:
        by_file[(r["date"], r["loc"], r["file"])].append(r)

    runs: list[list[dict[str, Any]]] = []
    for fkey in sorted(by_file):
        seq = sorted(by_file[fkey], key=lambda r: (r["codanum"], r["orig_idx"]))
        cur: list[dict[str, Any]] = []
        for r in seq:
            if not cur:
                cur = [r]
                continue
            prev = cur[-1]
            if r["active_type"] == prev["active_type"] and r["n_clicks"] == prev["n_clicks"]:
                cur.append(r)
            else:
                if len(cur) >= min_run_len:
                    runs.append(cur)
                cur = [r]
        if len(cur) >= min_run_len:
            runs.append(cur)
    return runs


def percentile(sorted_vals: list[float], q: float) -> float:
    n = len(sorted_vals)
    pos = q * (n - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return sorted_vals[lo]
    w = pos - lo
    return sorted_vals[lo] * (1.0 - w) + sorted_vals[hi] * w


def fit_runs_fe_ols(
    runs: list[list[dict[str, Any]]],
    unnormalized_k: bool = False,
    exclude_pos0: bool = False,
    run_inference: bool = True,
) -> dict[str, Any]:
    """Fit within-RunID fixed-effects OLS of d_i on run position with date-cluster bootstrap,
    within-run order permutation, and LODO sensitivity."""
    if not runs:
        return {
            "n_codas": 0,
            "n_obs": 0,
            "n_runs": 0,
            "n_dates": 0,
            "beta_pooled": None,
            "beta_eq_date": None,
        }

    # Deterministic order of runs by (date, unit_key, orig_idx of first item)
    sorted_runs = sorted(runs, key=lambda r: (r[0]["date"], r[0]["unit_key"], r[0]["orig_idx"]))

    sxx_by_date: dict[str, float] = collections.defaultdict(float)
    sxd_by_date: dict[str, float] = collections.defaultdict(float)
    run_vecs_by_date: dict[str, list[tuple[list[float], list[float]]]] = collections.defaultdict(list)
    run_lengths: list[int] = []
    n_obs = 0

    for run in sorted_runs:
        L = len(run)
        run_lengths.append(L)
        start_k = 1 if exclude_pos0 else 0
        xs: list[float] = []
        ds: list[float] = []
        for k in range(start_k, L):
            x_val = float(k) if unnormalized_k else (float(k) / float(L - 1))
            xs.append(x_val)
            ds.append(run[k]["d_i"])
        m = len(xs)
        mx = sum(xs) / m
        md = sum(ds) / m
        dx = [v - mx for v in xs]
        dd = [v - md for v in ds]
        sxx_r = sum(a * a for a in dx)
        if sxx_r <= 1e-12:
            continue
        sxd_r = sum(a * b for a, b in zip(dx, dd))
        dt = run[0]["date"]
        sxx_by_date[dt] += sxx_r
        sxd_by_date[dt] += sxd_r
        run_vecs_by_date[dt].append((dx, dd))
        n_obs += m

    eligible_dates = sorted(d for d, v in sxx_by_date.items() if v > 1e-12)
    D = len(eligible_dates)
    if D == 0:
        return {
            "n_codas": sum(run_lengths),
            "n_obs": n_obs,
            "n_runs": len(sorted_runs),
            "n_dates": 0,
            "beta_pooled": None,
            "beta_eq_date": None,
        }

    tot_sxx = sum(sxx_by_date[d] for d in eligible_dates)
    tot_sxd = sum(sxd_by_date[d] for d in eligible_dates)
    beta_pooled = tot_sxd / tot_sxx
    date_betas = {d: sxd_by_date[d] / sxx_by_date[d] for d in eligible_dates}
    beta_eq_date = sum(date_betas.values()) / D

    out: dict[str, Any] = {
        "n_codas": sum(run_lengths),
        "n_obs": n_obs,
        "n_runs": len(sorted_runs),
        "n_dates": D,
        "median_run_len": percentile(sorted(float(v) for v in run_lengths), 0.5),
        "max_run_len": max(run_lengths),
        "beta_pooled": round(beta_pooled, 6),
        "beta_eq_date": round(beta_eq_date, 6),
        "n_dates_neg": sum(1 for v in date_betas.values() if v < 0.0),
        "n_dates_pos": sum(1 for v in date_betas.values() if v > 0.0),
    }

    if not run_inference or D < 2:
        return out

    # 1. Date-cluster bootstrap (refit OLS from scratch on each draw)
    sxx_list = [sxx_by_date[d] for d in eligible_dates]
    sxd_list = [sxd_by_date[d] for d in eligible_dates]
    db_list = [date_betas[d] for d in eligible_dates]
    rng_boot = random.Random(BOOT_SEED)
    boot_p: list[float] = []
    boot_e: list[float] = []
    for _ in range(BOOT_DRAWS):
        num = 0.0
        den = 0.0
        esum = 0.0
        for _ in range(D):
            idx = rng_boot.randrange(D)
            num += sxd_list[idx]
            den += sxx_list[idx]
            esum += db_list[idx]
        boot_p.append(num / den)
        boot_e.append(esum / D)
    boot_p.sort()
    boot_e.sort()
    out["boot_ci95_pooled"] = [
        round(percentile(boot_p, 0.025), 6),
        round(percentile(boot_p, 0.975), 6),
    ]
    out["boot_ci95_eq_date"] = [
        round(percentile(boot_e, 0.025), 6),
        round(percentile(boot_e, 0.975), 6),
    ]

    # 2. Within-run order-permutation test
    rng_perm = random.Random(PERM_SEED)
    ge_p = 0
    ge_e = 0
    abs_bp = abs(beta_pooled)
    abs_be = abs(beta_eq_date)
    date_run_lists = [run_vecs_by_date[d] for d in eligible_dates]
    for _ in range(PERM_DRAWS):
        tot_sxd_perm = 0.0
        eq_sum_perm = 0.0
        for d_idx, rlist in enumerate(date_run_lists):
            d_sxd_perm = 0.0
            for dx, dd in rlist:
                perm_dd = list(dd)
                rng_perm.shuffle(perm_dd)
                d_sxd_perm += sum(a * b for a, b in zip(dx, perm_dd))
            tot_sxd_perm += d_sxd_perm
            eq_sum_perm += d_sxd_perm / sxx_list[d_idx]
        bp_perm = tot_sxd_perm / tot_sxx
        be_perm = eq_sum_perm / D
        if abs(bp_perm) >= abs_bp - 1e-15:
            ge_p += 1
        if abs(be_perm) >= abs_be - 1e-15:
            ge_e += 1

    out["perm_p_pooled"] = round((1 + ge_p) / (PERM_DRAWS + 1), 6)
    out["perm_p_eq_date"] = round((1 + ge_e) / (PERM_DRAWS + 1), 6)

    # 3. LODO sensitivity
    lodo_p = [(d, (tot_sxd - sxd_by_date[d]) / (tot_sxx - sxx_by_date[d])) for d in eligible_dates]
    lodo_e = [(d, (sum(date_betas.values()) - date_betas[d]) / (D - 1)) for d in eligible_dates]
    min_p = min(lodo_p, key=lambda kv: kv[1])
    max_p = max(lodo_p, key=lambda kv: kv[1])
    min_e = min(lodo_e, key=lambda kv: kv[1])
    max_e = max(lodo_e, key=lambda kv: kv[1])
    out["lodo_pooled"] = {
        "min": round(min_p[1], 6),
        "min_drop_date": min_p[0],
        "max": round(max_p[1], 6),
        "max_drop_date": max_p[0],
        "all_same_sign": (min_p[1] < 0.0 and max_p[1] < 0.0) or (min_p[1] > 0.0 and max_p[1] > 0.0),
    }
    out["lodo_eq_date"] = {
        "min": round(min_e[1], 6),
        "min_drop_date": min_e[0],
        "max": round(max_e[1], 6),
        "max_drop_date": max_e[0],
        "all_same_sign": (min_e[1] < 0.0 and max_e[1] < 0.0) or (min_e[1] > 0.0 and max_e[1] > 0.0),
    }
    return out


def single_tag_per_day_filter(rows: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], dict[str, str]]:
    by_date_tag: dict[str, collections.Counter[str]] = collections.defaultdict(collections.Counter)
    for r in rows:
        by_date_tag[r["date"]][r["tag"]] += 1
    chosen: dict[str, str] = {}
    for dt in sorted(by_date_tag):
        counts = by_date_tag[dt]
        best_tag = sorted(counts.keys(), key=lambda t: (-counts[t], t))[0]
        chosen[dt] = best_tag
    kept = [r for r in rows if chosen.get(r["date"]) == r["tag"]]
    return kept, chosen


def per_group_heterogeneity(
    runs: list[list[dict[str, Any]]], group_field: str
) -> dict[str, Any]:
    by_grp: dict[str, list[list[dict[str, Any]]]] = collections.defaultdict(list)
    for run in runs:
        gval = run[0][group_field]
        if gval:
            by_grp[gval].append(run)
    out: dict[str, Any] = {}
    for gval in sorted(by_grp):
        sub_runs = by_grp[gval]
        dates_cnt = len({r[0]["date"] for r in sub_runs})
        out[gval] = fit_runs_fe_ols(sub_runs, run_inference=(dates_cnt >= 2))
    return out


def run_self_test() -> None:
    # 1. Synthetic warm-up (beta = -0.05) across varying run lengths, types, and dates
    synth_warm: list[list[dict[str, Any]]] = []
    for d_idx in range(6):
        dt = f"2015-03-{d_idx + 1:02d}"
        for r_idx, L in enumerate([4, 5, 7, 10]):
            base_offset = 0.08 + 0.02 * r_idx + 0.01 * d_idx
            run: list[dict[str, Any]] = []
            for k in range(L):
                pos_norm = k / (L - 1)
                run.append(
                    {
                        "date": dt,
                        "unit_key": f"tag_{d_idx}",
                        "orig_idx": d_idx * 100 + r_idx * 20 + k,
                        "d_i": base_offset - 0.05 * pos_norm,
                    }
                )
            synth_warm.append(run)
    res_w = fit_runs_fe_ols(synth_warm, unnormalized_k=False, exclude_pos0=False, run_inference=True)
    assert abs(res_w["beta_pooled"] - (-0.05)) < 1e-12, res_w
    assert abs(res_w["beta_eq_date"] - (-0.05)) < 1e-12, res_w
    assert res_w["perm_p_pooled"] < 0.01, res_w

    # 2. pos >= 1 guard eliminates a pos == 0 outlier while recovering exact trend on k >= 1
    synth_outlier = []
    for run in synth_warm:
        new_run = [dict(item) for item in run]
        new_run[0]["d_i"] += 0.50  # massive opening outlier only at pos == 0
        # keep k >= 1 strictly flat for null check
        for k in range(1, len(new_run)):
            new_run[k]["d_i"] = 0.10
        synth_outlier.append(new_run)
    res_full_out = fit_runs_fe_ols(synth_outlier, exclude_pos0=False, run_inference=False)
    res_guard = fit_runs_fe_ols(synth_outlier, exclude_pos0=True, run_inference=False)
    assert res_full_out["beta_pooled"] < -0.10, res_full_out
    assert abs(res_guard["beta_pooled"]) < 1e-12, res_guard

    # 3. Synthetic fatigue (+0.04) with unnormalized k vs pos_norm
    synth_fat: list[list[dict[str, Any]]] = []
    for d_idx in range(4):
        dt = f"2016-05-{d_idx + 1:02d}"
        for r_idx, L in enumerate([4, 6]):
            run = []
            for k in range(L):
                run.append(
                    {
                        "date": dt,
                        "unit_key": f"file_{d_idx}",
                        "orig_idx": d_idx * 50 + r_idx * 10 + k,
                        "d_i": 0.02 + 0.04 * k,
                    }
                )
            synth_fat.append(run)
    res_k = fit_runs_fe_ols(synth_fat, unnormalized_k=True, exclude_pos0=False, run_inference=False)
    assert abs(res_k["beta_pooled"] - 0.04) < 1e-12, res_k

    # 4. Full-stratum centroid check
    tokens = [
        {"date": "2015-01-01", "unit_key": "t1", "guy_type": "1+1+3", "n_clicks": 5, "r_vec": [0.2, 0.2, 0.3, 0.3]},
        {"date": "2015-01-01", "unit_key": "t1", "guy_type": "1+1+3", "n_clicks": 5, "r_vec": [0.2, 0.2, 0.3, 0.3]},
        {"date": "2015-01-01", "unit_key": "t1", "guy_type": "1+1+3", "n_clicks": 5, "r_vec": [0.4, 0.2, 0.2, 0.2]},
        {"date": "2015-01-01", "unit_key": "t1", "guy_type": "1+1+3", "n_clicks": 5, "r_vec": [0.0, 0.2, 0.4, 0.4]},
    ]
    out_toks = attach_full_stratum_deviations(tokens, "guy_type")
    # Mean vector is [0.2, 0.2, 0.3, 0.3], so first two tokens have d_i = 0
    assert abs(out_toks[0]["d_i"]) < 1e-12
    assert abs(out_toks[2]["d_i"] - math.sqrt(0.2**2 + 0.1**2 + 0.1**2)) < 1e-12
    print("SELF_TEST_PASS")


def changed_by_correction(frozen: dict[str, Any], corrected: dict[str, Any]) -> dict[str, Any]:
    """Keep the verdict and every top-level block that differs from the frozen run."""
    return {k: v for k, v in corrected.items() if k in ("verdict", "destination") or v != frozen[k]}


def analyse(data_dir: Path, drop_second: bool = False) -> dict[str, Any]:
    verified_sha = verify_inputs(data_dir)
    pairs_s19a = load_coda_pairs_s19a(repo_root() / CODA_PAIRS_REL)

    # Load S19A
    s19a_valid_all, s19a_meta = load_s19a(data_dir / PINNED_SHA256["S19A"][0], pairs_s19a)
    s19a_focal_all = [r for r in s19a_valid_all if r["is_focal"]]

    # Dedup modes on S19A Focal == 1
    drop_second_dual = set(s19a_meta["drop_second_dual_lines"])
    focal_lines = {r["line_num"] for r in s19a_focal_all}
    valid_dual_pairs = [p for p in pairs_s19a if p["line"] in focal_lines and p["other_line"] in focal_lines]
    drop_both_dual = {x for p in valid_dual_pairs for x in (p["line"], p["other_line"])}
    drop_global_second = {p["behind"] for p in pairs_s19a}

    s19a_focal_dedup = [r for r in s19a_focal_all if r["line_num"] not in drop_second_dual]
    s19a_focal_drop_both = [r for r in s19a_focal_all if r["line_num"] not in drop_both_dual]
    s19a_focal_single_tag, single_tag_chosen = single_tag_per_day_filter(s19a_focal_all)
    s19a_focal_global_second = [r for r in s19a_focal_all if r["line_num"] not in drop_global_second]
    s19a_all_whales_dedup = [r for r in s19a_valid_all if r["line_num"] not in drop_global_second]

    # Attach full-stratum centroids & segment S19A runs
    s19a_primary_tok = attach_full_stratum_deviations(s19a_focal_dedup, "guy_type")
    s19a_primary_runs = segment_s19a_runs(s19a_primary_tok, t_bout=10.0, gap_mode="offset")

    s19a_drop_both_tok = attach_full_stratum_deviations(s19a_focal_drop_both, "guy_type")
    s19a_drop_both_runs = segment_s19a_runs(s19a_drop_both_tok, t_bout=10.0, gap_mode="offset")

    s19a_single_tag_tok = attach_full_stratum_deviations(s19a_focal_single_tag, "guy_type")
    s19a_single_tag_runs = segment_s19a_runs(s19a_single_tag_tok, t_bout=10.0, gap_mode="offset")

    s19a_global_sec_tok = attach_full_stratum_deviations(s19a_focal_global_second, "guy_type")
    s19a_global_sec_runs = segment_s19a_runs(s19a_global_sec_tok, t_bout=10.0, gap_mode="offset")

    s19a_dt_tok = attach_full_stratum_deviations(s19a_focal_dedup, "dt_type")
    s19a_dt_runs = segment_s19a_runs(s19a_dt_tok, t_bout=10.0, gap_mode="offset")

    s19a_all_whales_tok = attach_full_stratum_deviations(s19a_all_whales_dedup, "guy_type")
    s19a_all_whales_runs = segment_s19a_runs(s19a_all_whales_tok, t_bout=10.0, gap_mode="offset")

    s19a_runs_5s = segment_s19a_runs(s19a_primary_tok, t_bout=5.0, gap_mode="offset")
    s19a_runs_20s = segment_s19a_runs(s19a_primary_tok, t_bout=20.0, gap_mode="offset")
    s19a_runs_onset = segment_s19a_runs(s19a_primary_tok, t_bout=10.0, gap_mode="onset")

    s19a_primary_res = fit_runs_fe_ols(s19a_primary_runs, unnormalized_k=False, exclude_pos0=False)
    s19a_sens = {
        "unnormalized_k": fit_runs_fe_ols(s19a_primary_runs, unnormalized_k=True, exclude_pos0=False),
        "pos_ge_1_guard": fit_runs_fe_ols(s19a_primary_runs, unnormalized_k=False, exclude_pos0=True),
        "drop_both_dual_focal": fit_runs_fe_ols(s19a_drop_both_runs),
        "single_tag_per_day": fit_runs_fe_ols(s19a_single_tag_runs),
        "global_coda_pairs_second": fit_runs_fe_ols(s19a_global_sec_runs),
        "T_bout_5s": fit_runs_fe_ols(s19a_runs_5s),
        "T_bout_20s": fit_runs_fe_ols(s19a_runs_20s),
        "onset_gap_10s": fit_runs_fe_ols(s19a_runs_onset),
        "decision_tree_type": fit_runs_fe_ols(s19a_dt_runs),
        "all_whales_no_focal": fit_runs_fe_ols(s19a_all_whales_runs),
    }

    s19a_per_type = per_group_heterogeneity(s19a_primary_runs, "active_type")
    s19a_per_unit = per_group_heterogeneity(s19a_primary_runs, "unit")

    # Load S782M
    s782m_dedup, s782m_all_clean, s782m_t3340, s782m_meta = load_s782m(
        data_dir / PINNED_SHA256["S782M"][0], drop_second
    )
    s782m_primary_tok = attach_full_stratum_deviations(s782m_dedup, "codatype")
    s782m_primary_runs = segment_s782m_runs(s782m_primary_tok)

    s782m_bal_runs = [r for r in s782m_primary_runs if r[0]["loc"] == "BAL"]
    s782m_hel_runs = [r for r in s782m_primary_runs if r[0]["loc"] == "HEL"]

    s782m_conf_tok = attach_full_stratum_deviations(
        [r for r in s782m_dedup if r["codamax"] >= 0.80], "codatype"
    )
    s782m_conf_runs = segment_s782m_runs(s782m_conf_tok)

    s782m_t3340_tok = attach_full_stratum_deviations(s782m_t3340, "codatype")
    s782m_t3340_runs = segment_s782m_runs(s782m_t3340_tok)

    s782m_with_dups_tok = attach_full_stratum_deviations(s782m_all_clean, "codatype")
    s782m_with_dups_runs = segment_s782m_runs(s782m_with_dups_tok)

    s782m_primary_res = fit_runs_fe_ols(s782m_primary_runs, unnormalized_k=False, exclude_pos0=False)
    s782m_sens = {
        "BAL": fit_runs_fe_ols(s782m_bal_runs),
        "HEL": fit_runs_fe_ols(s782m_hel_runs),
        "codamax_ge_080": fit_runs_fe_ols(s782m_conf_runs),
        "unnormalized_k": fit_runs_fe_ols(s782m_primary_runs, unnormalized_k=True, exclude_pos0=False),
        "pos_ge_1_guard": fit_runs_fe_ols(s782m_primary_runs, unnormalized_k=False, exclude_pos0=True),
        "T3340_dedup": fit_runs_fe_ols(s782m_t3340_runs),
        "with_exact_dups": fit_runs_fe_ols(s782m_with_dups_runs),
    }
    s782m_per_type = per_group_heterogeneity(s782m_primary_runs, "active_type")

    # Pre-registered verdict logic
    def passes_direction(sign: int) -> dict[str, bool]:
        def ok_val(v: float | None) -> bool:
            return v is not None and (v < 0.0 if sign < 0 else v > 0.0)

        def ok_ci(ci: list[float] | None) -> bool:
            if not ci:
                return False
            return ci[1] < 0.0 if sign < 0 else ci[0] > 0.0

        def rev_sig(fit: dict[str, Any]) -> bool:
            ci = fit.get("boot_ci95_pooled")
            p = fit.get("perm_p_pooled")
            if not ci or p is None:
                return False
            opp_ci = (ci[0] > 0.0) if sign < 0 else (ci[1] < 0.0)
            return opp_ci and p < 0.05

        s19_core = (
            ok_val(s19a_primary_res["beta_pooled"])
            and ok_ci(s19a_primary_res.get("boot_ci95_pooled"))
            and s19a_primary_res.get("perm_p_pooled", 1.0) < 0.05
            and s19a_primary_res.get("lodo_pooled", {}).get("all_same_sign", False)
            and ok_val(s19a_primary_res["beta_eq_date"])
            and ok_val(s19a_sens["pos_ge_1_guard"]["beta_pooled"])
            and ok_val(s19a_sens["drop_both_dual_focal"]["beta_pooled"])
            and ok_val(s19a_sens["single_tag_per_day"]["beta_pooled"])
        )
        s78_core = (
            ok_val(s782m_primary_res["beta_pooled"])
            and ok_ci(s782m_primary_res.get("boot_ci95_pooled"))
            and s782m_primary_res.get("perm_p_pooled", 1.0) < 0.05
            and s782m_primary_res.get("lodo_pooled", {}).get("all_same_sign", False)
            and ok_val(s782m_primary_res["beta_eq_date"])
            and ok_val(s782m_sens["pos_ge_1_guard"]["beta_pooled"])
            and ok_val(s782m_sens["codamax_ge_080"]["beta_pooled"])
            and not rev_sig(s782m_sens["BAL"])
            and not rev_sig(s782m_sens["HEL"])
        )
        return {"s19a_clear": s19_core, "s782m_clear": s78_core, "cross_ocean_clear": s19_core and s78_core}

    warmup_checks = passes_direction(-1)
    fatigue_checks = passes_direction(+1)
    if warmup_checks["cross_ocean_clear"]:
        verdict = "WARMUP_CROSS_OCEAN"
        destination = "theories/current/bout-rhythm-warmup-fatigue.md"
    elif fatigue_checks["cross_ocean_clear"]:
        verdict = "FATIGUE_CROSS_OCEAN"
        destination = "theories/current/bout-rhythm-warmup-fatigue.md"
    else:
        verdict = "HETEROGENEOUS_OR_NULL"
        destination = "theories/failed/bout-rhythm-warmup-fatigue.md"

    return {
        "experiment": "bout-rhythm-warmup-fatigue",
        "frozen_plan_commit": FROZEN_PLAN_COMMIT,
        "seeds": {"bootstrap": BOOT_SEED, "permutation": PERM_SEED},
        "draws": {"bootstrap": BOOT_DRAWS, "permutation": PERM_DRAWS},
        "verified_sha256": verified_sha,
        "hygiene_counts": {
            "S19A": {
                **s19a_meta,
                "retained_focal_coda_pairs_dedup": len(s19a_focal_dedup),
                "retained_focal_drop_both_dual": len(s19a_focal_drop_both),
                "retained_focal_single_tag": len(s19a_focal_single_tag),
                "single_tag_chosen": single_tag_chosen,
            },
            "S782M": s782m_meta,
        },
        "verdict": verdict,
        "destination": destination,
        "decision_checks": {
            "warmup": warmup_checks,
            "fatigue": fatigue_checks,
        },
        "S19A_primary": s19a_primary_res,
        "S19A_sensitivities": s19a_sens,
        "S19A_per_type": s19a_per_type,
        "S19A_per_unit": s19a_per_unit,
        "S782M_primary": s782m_primary_res,
        "S782M_sensitivities": s782m_sens,
        "S782M_per_type": s782m_per_type,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true", help="Run synthetic unit tests and exit.")
    parser.add_argument("--data-dir", default=None, help="Directory containing S19A/ and S782M/")
    parser.add_argument(
        "--out",
        default="experiments/bout-rhythm-warmup-fatigue/results.json",
        help="Output JSON path",
    )
    args = parser.parse_args()

    if args.self_test:
        run_self_test()
        return

    data_dir = resolve_data_dir(args.data_dir)
    output = analyse(data_dir)
    corrected = analyse(data_dir, drop_second=True)
    output["corrected_t3340"] = changed_by_correction(output, corrected)

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(output, indent=2, sort_keys=False) + "\n", encoding="utf-8")
    print(f"Wrote {out_path} | verdict={output['verdict']} | corrected verdict={corrected['verdict']}")


if __name__ == "__main__":
    main()
