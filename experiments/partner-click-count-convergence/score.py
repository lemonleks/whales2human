#!/usr/bin/env python3
"""Pre-registered scorer for partner click-count convergence in Dominica DTAG exchanges (S19A).

Standard library only (Python 3.11+). Implements the frozen protocol in plan.md:
- SHA-256 verification of pinned S19A and tools/coda-pairs.csv inputs
- Canonical ISO calendar-date normalization (Hebrew month tokens -> numeric months)
  with strict 1-tag-to-1-day and 14-day assertions
- tools/s06.py:31 attachment cutoff (sw106a TsTo < 30,625 s, plus full END map)
- tools/coda-pairs.csv two-tag deduplication (primary keep-one dual-focal, plus
  drop-both 51 dual-focal, drop-all-second-tag, one-tag-per-date, and no-sw133b sensitivities)
- Single-tag duplicate check (within-(Date, Tag) <= 2 ms, same nClicks & Focal)
- Prospective eligibility: consecutive focal (prev, next) in same (Date, Tag, Bout)
  with 0 < onset_next - offset_prev <= 20 s and non-focal partner strictly between
  (onset_partner > offset_prev and offset_partner < onset_next)
- Mean-reversion-controlled (Date, Tag) FE-OLS:
  Delta_n_focal ~ beta_conv * (n_partner - n_prev) + beta_rev * (n_prev - mean_session) + FE(Date, Tag)
- Date-cluster refit bootstrap 95% CIs (B = 1000), within-session partner permutation
  p-values (R = 1000), and LODO evaluation (M0 reversion-only vs M1 reversion + convergence)
- 40-world tools/no_answer.py null calibration (20 turned + 20 family, statistics.median)
"""
from __future__ import annotations

import argparse
import ast
import csv
import datetime
import hashlib
import json
import math
import random
import re
import statistics
import sys
from collections import defaultdict
from pathlib import Path

EXPECTED_S19A_SHA256 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
EXPECTED_PAIRS_SHA256 = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"

HEBREW_MONTHS = (
    ("ינואר", "01"),
    ("פברואר", "02"),
    ("מרץ", "03"),
    ("אפריל", "04"),
    ("אפר", "04"),
    ("מאי", "05"),
    ("יוני", "06"),
    ("יולי", "07"),
    ("אוגוסט", "08"),
    ("ספטמבר", "09"),
    ("אוקטובר", "10"),
    ("נובמבר", "11"),
    ("דצמבר", "12"),
)

# tools/s06.py:31-35 END dictionary (tag keys mapped swYY_XXXv -> swXXXv)
S06_END_RAW = {
    "sw14_106a": 30625,
    "sw14_106b": 32120,
    "sw14_114b": 23360,
    "sw14_119a": 33440,
    "sw14_119b": 31580,
    "sw15_061b": 26800,
    "sw15_061c": 21860,
    "sw15_078a": 35570,
    "sw15_085a": 34230,
    "sw15_090b": 32480,
    "sw15_090c": 30140,
    "sw15_091a": 31520,
    "sw15_091b": 29540,
    "sw15_097a": 23060,
    "sw15_100b": 33920,
    "sw16_133a": 22280,
    "sw14_114a": 27988,
    "sw15_078c": 36143,
    "sw15_090a": 36851,
    "sw15_100a": 20510,
    "sw16_103a": 22118,
    "sw16_115a": 16776,
    "sw16_115b": 3220,
    "sw16_133b": 16260,
    "sw16_134a": 13510,
}

MAX_GAP_S = 20.0
SINGLE_DUP_TOL_S = 0.002
MIN_SESSION_TRANSITIONS = 2
N_BOOT = 1000
N_PERM = 1000
BOOT_SEED = 20261229
PERM_SEED = 20261230
EXPECTED_DAYS = 14
MAX_FA_PER_20 = 2


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def load_s06_end(repo_root: Path) -> dict[str, float]:
    s06_path = repo_root / "tools" / "s06.py"
    end_map = {re.sub(r"^sw\d{2}_", "sw", k): float(v) for k, v in S06_END_RAW.items()}
    if s06_path.exists():
        tree = ast.parse(s06_path.read_text(encoding="utf-8"))
        for node in tree.body:
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name) and target.id == "END":
                        parsed = ast.literal_eval(node.value)
                        if parsed != S06_END_RAW:
                            raise ValueError("tools/s06.py END dictionary does not match pinned table")
    return end_map


def normalize_iso_date(raw: str) -> str:
    s = (raw or "").strip()
    if not s:
        raise ValueError("Empty Date field")
    for heb, num in HEBREW_MONTHS:
        if heb in s:
            s = s.replace(heb, num)
    s = s.replace("/", "-")
    parts = s.split("-")
    if len(parts) != 3:
        raise ValueError(f"Unparseable date string: {raw!r}")
    if len(parts[0]) == 4:
        y, m, d = parts
    elif len(parts[2]) == 4:
        d, m, y = parts
    else:
        raise ValueError(f"Ambiguous date format: {raw!r}")
    iso = f"{int(y):04d}-{int(m):02d}-{int(d):02d}"
    datetime.date.fromisoformat(iso)
    return iso


def parse_finite_float(val: str | None) -> float | None:
    s = (val or "").strip()
    if not s:
        return None
    try:
        v = float(s)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def parse_int_exact(val: str | None) -> int | None:
    v = parse_finite_float(val)
    if v is None or abs(v - round(v)) >= 1e-9:
        return None
    return int(round(v))


def parse_focal(val: str | None) -> int | None:
    v = parse_finite_float(val)
    if v is None:
        return None
    if abs(v - 1.0) < 1e-9:
        return 1
    if abs(v - 0.0) < 1e-9:
        return 0
    return None


def load_coda_pairs_s19a(pairs_path: Path, verify_sha: bool = True) -> list[dict]:
    if verify_sha:
        actual = sha256_file(pairs_path)
        if actual != EXPECTED_PAIRS_SHA256:
            raise ValueError(f"coda-pairs.csv SHA-256 mismatch: {actual} != {EXPECTED_PAIRS_SHA256}")
    out = []
    with pairs_path.open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r["table"] == "S19A":
                line_a = int(r["line"])
                line_b = int(r["other_line"])
                ct = int(r["click_twice"]) if (r["click_twice"] or "").strip() else 0
                behind = ct if ct else max(line_a, line_b)
                stays = line_a + line_b - behind
                out.append({"stays": stays, "behind": behind, "tag": r["tag"], "other_tag": r["other_tag"]})
    return out


def read_s19a_rows(
    csv_path: Path,
    *,
    expected_sha256: str | None = None,
    expected_days: int | None = EXPECTED_DAYS,
) -> list[dict]:
    if expected_sha256 is not None:
        actual = sha256_file(csv_path)
        if actual != expected_sha256:
            raise ValueError(f"{csv_path} SHA-256 mismatch: {actual} != {expected_sha256}")
    rows: list[dict] = []
    tag_dates: dict[str, set[str]] = defaultdict(set)
    all_dates: set[str] = set()
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for line_num, r in enumerate(reader, start=2):
            tag = (r.get("Tag") or "").strip()
            if not tag:
                raise ValueError(f"Missing Tag at line {line_num}")
            iso_date = normalize_iso_date(r.get("Date") or "")
            tag_dates[tag].add(iso_date)
            all_dates.add(iso_date)
            tsto = parse_finite_float(r.get("TsTo"))
            dur = parse_finite_float(r.get("Duration"))
            nclicks = parse_int_exact(r.get("nClicks"))
            focal = parse_focal(r.get("Focal"))
            bout = (r.get("Bout") or "").strip()
            coda_num = (r.get("codaNUM2018") or "").strip()
            rows.append(
                {
                    "line": line_num,
                    "tag": tag,
                    "date": iso_date,
                    "tsto": tsto,
                    "dur": dur,
                    "nclicks": nclicks,
                    "focal": focal,
                    "bout": bout,
                    "coda_num": coda_num,
                }
            )
    bad_tags = {t: sorted(ds) for t, ds in tag_dates.items() if len(ds) != 1}
    if bad_tags:
        raise AssertionError(f"1-tag-to-1-day assertion failed: {bad_tags}")
    if expected_days is not None and len(all_dates) != expected_days:
        raise AssertionError(f"Expected {expected_days} canonical days, found {len(all_dates)}: {sorted(all_dates)}")
    return rows


def extract_dual_focal_keys(
    raw_s19a_rows: list[dict], pairs_s19a: list[dict]
) -> tuple[set[tuple[str, float, int, str]], set[tuple[str, float, int, str]], set[int], set[int], set[int]]:
    by_line = {r["line"]: r for r in raw_s19a_rows}
    dual_behind_lines: set[int] = set()
    dual_both_lines: set[int] = set()
    all_second_lines: set[int] = set()
    dual_behind_keys: set[tuple[str, float, int, str]] = set()
    dual_both_keys: set[tuple[str, float, int, str]] = set()
    for p in pairs_s19a:
        s_line, b_line = p["stays"], p["behind"]
        all_second_lines.add(b_line)
        ra, rb = by_line[s_line], by_line[b_line]
        if ra["focal"] == 1 and rb["focal"] == 1:
            dual_behind_lines.add(b_line)
            dual_both_lines.add(s_line)
            dual_both_lines.add(b_line)
            for row, target_set in ((rb, dual_behind_keys), (ra, dual_both_keys), (rb, dual_both_keys)):
                if row["tsto"] is not None and row["nclicks"] is not None:
                    target_set.add((row["tag"], round(row["tsto"], 6), row["nclicks"], row["coda_num"]))
    return dual_behind_keys, dual_both_keys, dual_behind_lines, dual_both_lines, all_second_lines


def row_immutable_key(r: dict) -> tuple[str, float, int, str] | None:
    if r["tsto"] is None or r["nclicks"] is None:
        return None
    return (r["tag"], round(r["tsto"], 6), r["nclicks"], r["coda_num"])


def filter_and_dedup(
    rows: list[dict],
    s06_end: dict[str, float],
    *,
    dedup_mode: str,
    dual_behind_keys: set[tuple[str, float, int, str]],
    dual_both_keys: set[tuple[str, float, int, str]],
    all_second_lines: set[int] | None = None,
    drop_sw133b: bool = False,
) -> tuple[list[dict], dict]:
    """Apply s06 attachment cutoff, field validity, two-tag dedup, and single-tag duplicate check."""
    stats = {
        "raw_rows": len(rows),
        "excluded_s06_cutoff": 0,
        "excluded_sw133b": 0,
        "excluded_invalid_fields": 0,
        "excluded_two_tag_dedup": 0,
        "excluded_one_tag_per_date": 0,
        "excluded_single_tag_dups": 0,
        "cross_role_coincident_2ms": 0,
        "surviving_rows": 0,
        "surviving_focal_rows": 0,
        "surviving_partner_rows": 0,
    }
    stage1: list[dict] = []
    for r in rows:
        if drop_sw133b and r["tag"].lower() == "sw133b":
            stats["excluded_sw133b"] += 1
            continue
        if r["tsto"] is None or r["dur"] is None or r["nclicks"] is None or r["focal"] is None:
            stats["excluded_invalid_fields"] += 1
            continue
        if r["tsto"] < 0 or r["dur"] <= 0 or r["nclicks"] < 2 or not r["bout"]:
            stats["excluded_invalid_fields"] += 1
            continue
        end_limit = s06_end.get(r["tag"])
        if end_limit is not None and r["tsto"] >= end_limit:
            stats["excluded_s06_cutoff"] += 1
            continue
        if dedup_mode == "keep_one_dual_focal":
            if r["focal"] == 1 and row_immutable_key(r) in dual_behind_keys:
                stats["excluded_two_tag_dedup"] += 1
                continue
        elif dedup_mode == "drop_both_dual_focal":
            if r["focal"] == 1 and row_immutable_key(r) in dual_both_keys:
                stats["excluded_two_tag_dedup"] += 1
                continue
        elif dedup_mode == "drop_all_second_tag":
            if all_second_lines is not None and r["line"] in all_second_lines:
                stats["excluded_two_tag_dedup"] += 1
                continue
        elif dedup_mode == "one_tag_per_date":
            pass
        else:
            raise ValueError(f"Unknown dedup_mode: {dedup_mode}")
        stage1.append(r)

    if dedup_mode == "one_tag_per_date":
        counts_by_date_tag: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
        for r in stage1:
            counts_by_date_tag[r["date"]][r["tag"]] += 1
        keep_tag_for_date = {
            d: sorted(tmap.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
            for d, tmap in counts_by_date_tag.items()
        }
        filtered = []
        for r in stage1:
            if r["tag"] != keep_tag_for_date[r["date"]]:
                stats["excluded_one_tag_per_date"] += 1
            else:
                filtered.append(r)
        stage1 = filtered

    # Single-tag duplicate check within (Date, Tag)
    by_session: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for r in stage1:
        by_session[(r["date"], r["tag"])].append(r)

    clean: list[dict] = []
    for key in sorted(by_session):
        srows = sorted(by_session[key], key=lambda x: (x["tsto"], x["line"]))
        kept_s: list[dict] = []
        for r in srows:
            is_dup = False
            for prev in kept_s:
                if abs(r["tsto"] - prev["tsto"]) <= SINGLE_DUP_TOL_S:
                    if r["nclicks"] == prev["nclicks"] and r["focal"] == prev["focal"]:
                        is_dup = True
                        break
                    elif r["focal"] != prev["focal"]:
                        stats["cross_role_coincident_2ms"] += 1
            if is_dup:
                stats["excluded_single_tag_dups"] += 1
            else:
                kept_s.append(r)
        clean.extend(kept_s)

    stats["surviving_rows"] = len(clean)
    stats["surviving_focal_rows"] = sum(1 for r in clean if r["focal"] == 1)
    stats["surviving_partner_rows"] = sum(1 for r in clean if r["focal"] == 0)
    return clean, stats


def build_transitions(
    clean_rows: list[dict],
    *,
    partner_rule: str = "latest",
) -> tuple[list[dict], dict]:
    """Build prospective (prev, partner, next) transitions within (Date, Tag, Bout)."""
    by_session_focal_clicks: dict[tuple[str, str], list[int]] = defaultdict(list)
    by_bout: dict[tuple[str, str, str], list[dict]] = defaultdict(list)
    for r in clean_rows:
        if r["focal"] == 1:
            by_session_focal_clicks[(r["date"], r["tag"])].append(r["nclicks"])
        by_bout[(r["date"], r["tag"], r["bout"])].append(r)

    session_means = {k: sum(v) / len(v) for k, v in by_session_focal_clicks.items()}

    counts = {
        "consecutive_focal_pairs_within_bout": 0,
        "excluded_overlap_or_nonpositive_gap": 0,
        "excluded_gap_gt_20s": 0,
        "eligible_gap_pairs_0_to_20s": 0,
        "abstained_no_prospective_partner": 0,
        "pairs_with_1_eligible_partner": 0,
        "pairs_with_multi_eligible_partners": 0,
        "excluded_multi_partner_single_rule": 0,
        "candidate_transitions": 0,
        "excluded_singleton_sessions": 0,
        "scored_transitions": 0,
    }

    raw_transitions: list[dict] = []
    for bkey in sorted(by_bout):
        brows = sorted(by_bout[bkey], key=lambda x: (x["tsto"], x["line"]))
        focals = [r for r in brows if r["focal"] == 1]
        partners = [r for r in brows if r["focal"] == 0]
        date_val, tag_val, bout_val = bkey
        mean_sess = session_means[(date_val, tag_val)]

        for k in range(len(focals) - 1):
            prev_c, next_c = focals[k], focals[k + 1]
            counts["consecutive_focal_pairs_within_bout"] += 1
            prev_end = prev_c["tsto"] + prev_c["dur"]
            gap = next_c["tsto"] - prev_end
            if gap <= 0.0:
                counts["excluded_overlap_or_nonpositive_gap"] += 1
                continue
            if gap > MAX_GAP_S:
                counts["excluded_gap_gt_20s"] += 1
                continue
            counts["eligible_gap_pairs_0_to_20s"] += 1

            # Strict prospective eligibility: partner starts after prev ends AND ends before next starts
            elig = [
                p
                for p in partners
                if p["tsto"] > prev_end and (p["tsto"] + p["dur"]) < next_c["tsto"]
            ]
            if not elig:
                counts["abstained_no_prospective_partner"] += 1
                continue
            if len(elig) == 1:
                counts["pairs_with_1_eligible_partner"] += 1
            else:
                counts["pairs_with_multi_eligible_partners"] += 1

            if partner_rule == "latest":
                chosen = max(elig, key=lambda p: (p["tsto"] + p["dur"], p["tsto"], p["line"]))
            elif partner_rule == "first":
                chosen = min(elig, key=lambda p: (p["tsto"], p["tsto"] + p["dur"], p["line"]))
            elif partner_rule == "single_only":
                if len(elig) != 1:
                    counts["excluded_multi_partner_single_rule"] += 1
                    continue
                chosen = elig[0]
            else:
                raise ValueError(f"Unknown partner_rule: {partner_rule}")

            counts["candidate_transitions"] += 1
            raw_transitions.append(
                {
                    "date": date_val,
                    "tag": tag_val,
                    "bout": bout_val,
                    "session": (date_val, tag_val),
                    "n_prev": prev_c["nclicks"],
                    "n_partner": chosen["nclicks"],
                    "n_next": next_c["nclicks"],
                    "mean_session": mean_sess,
                    "y": float(next_c["nclicks"] - prev_c["nclicks"]),
                    "x1": float(chosen["nclicks"] - prev_c["nclicks"]),
                    "x2": float(prev_c["nclicks"]) - mean_sess,
                    "prev_line": prev_c["line"],
                    "partner_line": chosen["line"],
                    "next_line": next_c["line"],
                    "gap_s": gap,
                }
            )

    by_sess_count: dict[tuple[str, str], int] = defaultdict(int)
    for t in raw_transitions:
        by_sess_count[t["session"]] += 1

    scored = []
    for t in raw_transitions:
        if by_sess_count[t["session"]] < MIN_SESSION_TRANSITIONS:
            counts["excluded_singleton_sessions"] += 1
        else:
            scored.append(t)
    counts["scored_transitions"] = len(scored)
    return scored, counts


def fit_fe_ols(transitions: list[dict], session_key: str = "session") -> dict:
    """Frisch-Waugh-Lovell within-session demeaned 2-predictor OLS and M0 reversion-only OLS."""
    groups: dict[object, list[dict]] = defaultdict(list)
    for t in transitions:
        groups[t[session_key]].append(t)

    s11 = s22 = s12 = s1y = s2y = syy = 0.0
    n_used = 0
    n_sessions = 0
    for grp in groups.values():
        m = len(grp)
        if m < MIN_SESSION_TRANSITIONS:
            continue
        n_sessions += 1
        n_used += m
        my = sum(t["y"] for t in grp) / m
        mx1 = sum(t["x1"] for t in grp) / m
        mx2 = sum(t["x2"] for t in grp) / m
        for t in grp:
            dy = t["y"] - my
            dx1 = t["x1"] - mx1
            dx2 = t["x2"] - mx2
            s11 += dx1 * dx1
            s22 += dx2 * dx2
            s12 += dx1 * dx2
            s1y += dx1 * dy
            s2y += dx2 * dy
            syy += dy * dy

    det = s11 * s22 - s12 * s12
    beta_rev_only = (s2y / s22) if s22 > 1e-12 else 0.0
    if det <= 1e-12 or n_used < 3:
        return {
            "n_obs": n_used,
            "n_sessions": n_sessions,
            "degenerate": True,
            "beta_conv": 0.0,
            "beta_rev": 0.0,
            "beta_rev_only": beta_rev_only,
            "syy": syy,
        }
    beta_conv = (s22 * s1y - s12 * s2y) / det
    beta_rev = (s11 * s2y - s12 * s1y) / det
    return {
        "n_obs": n_used,
        "n_sessions": n_sessions,
        "degenerate": False,
        "beta_conv": beta_conv,
        "beta_rev": beta_rev,
        "beta_rev_only": beta_rev_only,
        "syy": syy,
    }


def percentile_linear(vals: list[float], p: float) -> float:
    s = sorted(vals)
    idx = p * (len(s) - 1)
    lo = int(math.floor(idx))
    hi = int(math.ceil(idx))
    if lo == hi:
        return s[lo]
    frac = idx - lo
    return s[lo] * (1.0 - frac) + s[hi] * frac


def date_cluster_bootstrap(transitions: list[dict], b_draws: int = N_BOOT, seed: int = BOOT_SEED) -> dict:
    by_date: dict[str, list[dict]] = defaultdict(list)
    for t in transitions:
        by_date[t["date"]].append(t)
    dates = sorted(by_date)
    n_dates = len(dates)
    rng = random.Random(seed)
    b_conv: list[float] = []
    b_rev: list[float] = []
    degenerate_draws = 0
    for _ in range(b_draws):
        drawn = [rng.choice(dates) for _ in range(n_dates)]
        sample: list[dict] = []
        for pos, d in enumerate(drawn):
            for t in by_date[d]:
                sample.append(
                    {
                        "boot_session": (pos, t["date"], t["tag"]),
                        "y": t["y"],
                        "x1": t["x1"],
                        "x2": t["x2"],
                    }
                )
        fit = fit_fe_ols(sample, session_key="boot_session")
        if fit["degenerate"]:
            degenerate_draws += 1
        b_conv.append(fit["beta_conv"])
        b_rev.append(fit["beta_rev"])

    return {
        "draws": b_draws,
        "n_dates": n_dates,
        "degenerate_draws": degenerate_draws,
        "beta_conv_ci95": [percentile_linear(b_conv, 0.025), percentile_linear(b_conv, 0.975)],
        "beta_rev_ci95": [percentile_linear(b_rev, 0.025), percentile_linear(b_rev, 0.975)],
        "beta_conv_boot_median": statistics.median(b_conv),
    }


def within_session_permutation(
    transitions: list[dict], obs_beta_conv: float, r_draws: int = N_PERM, seed: int = PERM_SEED
) -> dict:
    by_session: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for t in transitions:
        by_session[t["session"]].append(t)
    sessions = [by_session[k] for k in sorted(by_session)]
    rng = random.Random(seed)
    null_betas: list[float] = []
    ge_one = 0
    ge_two = 0
    abs_obs = abs(obs_beta_conv)

    # Precompute invariant dy, dx2 per session
    pre = []
    for grp in sessions:
        m = len(grp)
        my = sum(t["y"] for t in grp) / m
        mx2 = sum(t["x2"] for t in grp) / m
        dy = [t["y"] - my for t in grp]
        dx2 = [t["x2"] - mx2 for t in grp]
        n_prevs = [float(t["n_prev"]) for t in grp]
        n_parts = [float(t["n_partner"]) for t in grp]
        pre.append((m, dy, dx2, n_prevs, n_parts))

    s22 = sum(v * v for _, _, dx2, _, _ in pre for v in dx2)
    s2y = sum(a * b for _, dy, dx2, _, _ in pre for a, b in zip(dx2, dy))

    for _ in range(r_draws):
        s11 = s12 = s1y = 0.0
        for m, dy, dx2, n_prevs, n_parts in pre:
            perm_parts = list(n_parts)
            rng.shuffle(perm_parts)
            x1_perm = [p - pr for p, pr in zip(perm_parts, n_prevs)]
            mx1 = sum(x1_perm) / m
            for idx in range(m):
                dx1 = x1_perm[idx] - mx1
                s11 += dx1 * dx1
                s12 += dx1 * dx2[idx]
                s1y += dx1 * dy[idx]
        det = s11 * s22 - s12 * s12
        b_perm = (s22 * s1y - s12 * s2y) / det if det > 1e-12 else 0.0
        null_betas.append(b_perm)
        if b_perm >= obs_beta_conv - 1e-15:
            ge_one += 1
        if abs(b_perm) >= abs_obs - 1e-15:
            ge_two += 1

    return {
        "draws": r_draws,
        "p_perm_one": (1 + ge_one) / (r_draws + 1),
        "p_perm_two": (1 + ge_two) / (r_draws + 1),
        "null_mean": sum(null_betas) / len(null_betas),
        "null_median": statistics.median(null_betas),
        "null_p95": percentile_linear(null_betas, 0.95),
    }


def evaluate_lodo(transitions: list[dict]) -> dict:
    by_date: dict[str, list[dict]] = defaultdict(list)
    for t in transitions:
        by_date[t["date"]].append(t)
    dates = sorted(by_date)
    per_date = []
    for d in dates:
        train = [t for t in transitions if t["date"] != d]
        test = by_date[d]
        fit = fit_fe_ols(train)
        b_rev_only = fit["beta_rev_only"]
        b_conv = fit["beta_conv"]
        b_rev = fit["beta_rev"]

        by_sess: dict[tuple[str, str], list[dict]] = defaultdict(list)
        for t in test:
            by_sess[t["session"]].append(t)
        se0, se1, ae0, ae1 = [], [], [], []
        for grp in by_sess.values():
            m = len(grp)
            if m < MIN_SESSION_TRANSITIONS:
                continue
            my = sum(t["y"] for t in grp) / m
            mx1 = sum(t["x1"] for t in grp) / m
            mx2 = sum(t["x2"] for t in grp) / m
            for t in grp:
                dy = t["y"] - my
                dx1 = t["x1"] - mx1
                dx2 = t["x2"] - mx2
                e0 = dy - b_rev_only * dx2
                e1 = dy - (b_conv * dx1 + b_rev * dx2)
                se0.append(e0 * e0)
                se1.append(e1 * e1)
                ae0.append(abs(e0))
                ae1.append(abs(e1))
        if not se0:
            continue
        mse0 = sum(se0) / len(se0)
        mse1 = sum(se1) / len(se1)
        mae0 = sum(ae0) / len(ae0)
        mae1 = sum(ae1) / len(ae1)
        per_date.append(
            {
                "date": d,
                "n_transitions": len(se0),
                "train_beta_conv": b_conv,
                "train_beta_rev": b_rev,
                "mse0": mse0,
                "mse1": mse1,
                "delta_mse": mse0 - mse1,
                "mae0": mae0,
                "mae1": mae1,
                "delta_mae": mae0 - mae1,
            }
        )
    n_scored = len(per_date)
    return {
        "dates_scored": n_scored,
        "dates_won_mse": sum(1 for r in per_date if r["delta_mse"] > 0),
        "dates_won_mae": sum(1 for r in per_date if r["delta_mae"] > 0),
        "mse0": sum(r["mse0"] for r in per_date) / n_scored if n_scored else 0.0,
        "mse1": sum(r["mse1"] for r in per_date) / n_scored if n_scored else 0.0,
        "delta_mse": sum(r["delta_mse"] for r in per_date) / n_scored if n_scored else 0.0,
        "mae0": sum(r["mae0"] for r in per_date) / n_scored if n_scored else 0.0,
        "mae1": sum(r["mae1"] for r in per_date) / n_scored if n_scored else 0.0,
        "delta_mae": sum(r["delta_mae"] for r in per_date) / n_scored if n_scored else 0.0,
        "per_date": per_date,
    }


def session_breakdown(transitions: list[dict]) -> list[dict]:
    by_sess: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for t in transitions:
        by_sess[t["session"]].append(t)
    rows = []
    for key in sorted(by_sess):
        grp = by_sess[key]
        fit = fit_fe_ols(grp)
        rows.append(
            {
                "date": key[0],
                "tag": key[1],
                "n_transitions": len(grp),
                "mean_session_n_focal": grp[0]["mean_session"],
                "beta_conv": fit["beta_conv"],
                "beta_rev": fit["beta_rev"],
                "degenerate": fit["degenerate"],
            }
        )
    return rows


def run_pipeline_on_rows(
    rows: list[dict],
    s06_end: dict[str, float],
    dual_behind_keys: set[tuple[str, float, int, str]],
    dual_both_keys: set[tuple[str, float, int, str]],
    *,
    dedup_mode: str = "keep_one_dual_focal",
    all_second_lines: set[int] | None = None,
    drop_sw133b: bool = False,
    partner_rule: str = "latest",
    include_lodo: bool = True,
    include_sessions: bool = True,
) -> dict:
    clean, fstats = filter_and_dedup(
        rows,
        s06_end,
        dedup_mode=dedup_mode,
        dual_behind_keys=dual_behind_keys,
        dual_both_keys=dual_both_keys,
        all_second_lines=all_second_lines,
        drop_sw133b=drop_sw133b,
    )
    transitions, tcounts = build_transitions(clean, partner_rule=partner_rule)
    fit = fit_fe_ols(transitions)
    boot = date_cluster_bootstrap(transitions)
    perm = within_session_permutation(transitions, fit["beta_conv"])
    lodo = evaluate_lodo(transitions) if include_lodo else None

    passes_gate = (
        not fit["degenerate"]
        and fit["beta_conv"] > 0.0
        and boot["beta_conv_ci95"][0] > 0.0
        and perm["p_perm_one"] < 0.025
        and (lodo is not None and lodo["delta_mse"] > 0.0)
    )
    out = {
        "filter_stats": fstats,
        "transition_counts": tcounts,
        "fit": fit,
        "bootstrap": boot,
        "permutation": perm,
        "passes_primary_gate": passes_gate,
    }
    if lodo is not None:
        out["lodo"] = lodo
    if include_sessions:
        out["sessions"] = session_breakdown(transitions)
    return out


def run_null_calibration(
    null_dir: Path,
    s06_end: dict[str, float],
    dual_behind_keys: set[tuple[str, float, int, str]],
    dual_both_keys: set[tuple[str, float, int, str]],
) -> dict:
    worlds_out: dict[str, dict] = {}
    for world in ("turned", "family"):
        runs = []
        for idx in range(1, 21):
            wname = f"{world}{idx:02d}"
            retag_path = null_dir / wname / "retag.csv"
            if not retag_path.exists():
                raise FileNotFoundError(f"Missing null-world file: {retag_path}")
            wrows = read_s19a_rows(retag_path, expected_sha256=None, expected_days=EXPECTED_DAYS)
            res = run_pipeline_on_rows(
                wrows,
                s06_end,
                dual_behind_keys,
                dual_both_keys,
                dedup_mode="keep_one_dual_focal",
                partner_rule="latest",
                include_lodo=True,
                include_sessions=False,
            )
            runs.append(
                {
                    "world_id": wname,
                    "scored_transitions": res["transition_counts"]["scored_transitions"],
                    "beta_conv": res["fit"]["beta_conv"],
                    "beta_rev": res["fit"]["beta_rev"],
                    "beta_conv_ci95": res["bootstrap"]["beta_conv_ci95"],
                    "p_perm_one": res["permutation"]["p_perm_one"],
                    "p_perm_two": res["permutation"]["p_perm_two"],
                    "lodo_delta_mse": res["lodo"]["delta_mse"],
                    "passes_primary_gate": res["passes_primary_gate"],
                    "nominal_one_sided_05": res["fit"]["beta_conv"] > 0 and res["permutation"]["p_perm_one"] < 0.05,
                    "nominal_two_sided_05": res["permutation"]["p_perm_two"] < 0.05,
                }
            )
        fa_primary = sum(1 for r in runs if r["passes_primary_gate"])
        fa_nom_one = sum(1 for r in runs if r["nominal_one_sided_05"])
        fa_nom_two = sum(1 for r in runs if r["nominal_two_sided_05"])
        worlds_out[world] = {
            "n_worlds": len(runs),
            "fa_primary_gate": fa_primary,
            "fa_nominal_one_05": fa_nom_one,
            "fa_nominal_two_05": fa_nom_two,
            "calibration_pass": fa_primary <= MAX_FA_PER_20,
            "median_scored_transitions": statistics.median([r["scored_transitions"] for r in runs]),
            "median_beta_conv": statistics.median([r["beta_conv"] for r in runs]),
            "median_beta_rev": statistics.median([r["beta_rev"] for r in runs]),
            "median_p_perm_one": statistics.median([r["p_perm_one"] for r in runs]),
            "median_lodo_delta_mse": statistics.median([r["lodo_delta_mse"] for r in runs]),
            "worlds": runs,
        }
    return {
        "gate_max_fa_per_20": MAX_FA_PER_20,
        "all_calibration_pass": all(v["calibration_pass"] for v in worlds_out.values()),
        "families": worlds_out,
    }


def self_test() -> None:
    # 1. Date normalization & 1-tag-to-1-day checks
    assert normalize_iso_date("02-03-2015") == "2015-03-02"
    assert normalize_iso_date("02-מרץ-2015") == "2015-03-02"
    assert normalize_iso_date("12-מאי-2016") == "2016-05-12"
    assert normalize_iso_date("19/03/2015") == "2015-03-19"
    assert statistics.median([1.0, 2.0, 3.0, 4.0]) == 2.5

    # 2. Pure mean-reversion null vs planted convergence synthetic test
    rng = random.Random(42)
    synth_null = []
    synth_conv = []
    for s_idx in range(10):
        date_s = f"2015-04-{s_idx + 1:02d}"
        tag_s = f"sw{90 + s_idx:03d}a"
        mean_f = 5.0 + 0.3 * (s_idx % 3)
        for k in range(30):
            n_prev = round(mean_f + rng.choice([-2, -1, 0, 1, 2]))
            n_part = round(5.5 + rng.choice([-2, -1, 0, 1, 2]))
            eps = rng.gauss(0, 0.2)
            # Pure mean reversion toward mean_f (zero partner effect)
            y_null = -0.8 * (n_prev - mean_f) + eps
            synth_null.append(
                {
                    "date": date_s,
                    "tag": tag_s,
                    "session": (date_s, tag_s),
                    "n_prev": n_prev,
                    "n_partner": n_part,
                    "n_next": n_prev + y_null,
                    "mean_session": mean_f,
                    "y": y_null,
                    "x1": float(n_part - n_prev),
                    "x2": float(n_prev - mean_f),
                }
            )
            # Planted convergence beta_conv=0.4, beta_rev=-0.5
            y_conv = 0.4 * (n_part - n_prev) - 0.5 * (n_prev - mean_f) + eps
            synth_conv.append(
                {
                    "date": date_s,
                    "tag": tag_s,
                    "session": (date_s, tag_s),
                    "n_prev": n_prev,
                    "n_partner": n_part,
                    "n_next": n_prev + y_conv,
                    "mean_session": mean_f,
                    "y": y_conv,
                    "x1": float(n_part - n_prev),
                    "x2": float(n_prev - mean_f),
                }
            )

    fit_null = fit_fe_ols(synth_null)
    assert abs(fit_null["beta_conv"]) < 0.08, f"Expected ~0 conv under pure reversion, got {fit_null}"
    assert abs(fit_null["beta_rev"] - (-0.8)) < 0.12, f"Expected ~-0.8 rev, got {fit_null}"

    fit_conv = fit_fe_ols(synth_conv)
    assert abs(fit_conv["beta_conv"] - 0.4) < 0.08, f"Expected ~0.4 conv, got {fit_conv}"
    assert abs(fit_conv["beta_rev"] - (-0.5)) < 0.12, f"Expected ~-0.5 rev, got {fit_conv}"

    # 3. Prospective eligibility & s06 cutoff & single-tag dup unit test
    toy_rows = [
        {"line": 2, "tag": "sw106a", "date": "2014-04-16", "tsto": 10.0, "dur": 1.0, "nclicks": 5, "focal": 1, "bout": "1", "coda_num": "1"},
        # single-tag duplicate of line 2 (1 ms later, same nclicks, same focal) -> should be dropped
        {"line": 3, "tag": "sw106a", "date": "2014-04-16", "tsto": 10.001, "dur": 1.0, "nclicks": 5, "focal": 1, "bout": "1", "coda_num": "2"},
        # non-prospective partner: overlaps next onset (offset 14.5 >= 14.0) -> ineligible
        {"line": 4, "tag": "sw106a", "date": "2014-04-16", "tsto": 12.0, "dur": 2.5, "nclicks": 9, "focal": 0, "bout": "1", "coda_num": "3"},
        # valid prospective partner (11.5 > 11.0, 12.5 < 14.0)
        {"line": 5, "tag": "sw106a", "date": "2014-04-16", "tsto": 11.5, "dur": 1.0, "nclicks": 8, "focal": 0, "bout": "1", "coda_num": "4"},
        {"line": 6, "tag": "sw106a", "date": "2014-04-16", "tsto": 14.0, "dur": 1.0, "nclicks": 7, "focal": 1, "bout": "1", "coda_num": "5"},
        {"line": 7, "tag": "sw106a", "date": "2014-04-16", "tsto": 16.0, "dur": 1.0, "nclicks": 6, "focal": 0, "bout": "1", "coda_num": "6"},
        {"line": 8, "tag": "sw106a", "date": "2014-04-16", "tsto": 18.0, "dur": 1.0, "nclicks": 6, "focal": 1, "bout": "1", "coda_num": "7"},
        # past s06 cutoff (>= 30625) -> should be excluded
        {"line": 9, "tag": "sw106a", "date": "2014-04-16", "tsto": 30625.0, "dur": 1.0, "nclicks": 5, "focal": 1, "bout": "2", "coda_num": "8"},
    ]
    clean, st = filter_and_dedup(toy_rows, {"sw106a": 30625.0}, dedup_mode="keep_one_dual_focal", dual_behind_keys=set(), dual_both_keys=set())
    assert st["excluded_s06_cutoff"] == 1
    assert st["excluded_single_tag_dups"] == 1
    trans, tc = build_transitions(clean, partner_rule="latest")
    assert tc["scored_transitions"] == 2
    assert trans[0]["n_partner"] == 8 and trans[0]["n_next"] == 7
    print("SELF_TEST_PASS")


def main() -> int:
    ap = argparse.ArgumentParser(description="Score partner click-count convergence in S19A.")
    ap.add_argument("--self-test", action="store_true", help="Run synthetic and unit self-tests.")
    ap.add_argument("--s19a", type=Path, help="Path to S19A CSV outside the repository.")
    ap.add_argument("--null-dir", type=Path, help="Directory holding turned01..20 and family01..20 from tools/no_answer.py.")
    ap.add_argument(
        "--coda-pairs",
        type=Path,
        default=Path(__file__).resolve().parents[2] / "tools" / "coda-pairs.csv",
        help="Path to tools/coda-pairs.csv.",
    )
    ap.add_argument(
        "--out",
        type=Path,
        default=Path(__file__).resolve().parent / "results.json",
        help="Output JSON path.",
    )
    ap.add_argument("--calibrate-only", action="store_true", help="Run 40-world null calibration without scoring real S19A outcomes.")
    args = ap.parse_args()

    if args.self_test:
        self_test()
        return 0

    if args.s19a is None or args.null_dir is None:
        ap.error("--s19a and --null-dir are required unless --self-test is passed.")

    repo_root = Path(__file__).resolve().parents[2]
    s06_end = load_s06_end(repo_root)
    pairs_s19a = load_coda_pairs_s19a(args.coda_pairs, verify_sha=True)
    raw_s19a = read_s19a_rows(args.s19a, expected_sha256=EXPECTED_S19A_SHA256, expected_days=EXPECTED_DAYS)
    dual_behind_keys, dual_both_keys, dual_behind_lines, dual_both_lines, all_second_lines = extract_dual_focal_keys(
        raw_s19a, pairs_s19a
    )

    calibration = run_null_calibration(args.null_dir, s06_end, dual_behind_keys, dual_both_keys)
    if args.calibrate_only:
        print(json.dumps({"calibration": calibration}, indent=2))
        return 0

    primary = run_pipeline_on_rows(
        raw_s19a,
        s06_end,
        dual_behind_keys,
        dual_both_keys,
        dedup_mode="keep_one_dual_focal",
        partner_rule="latest",
        include_lodo=True,
        include_sessions=True,
    )

    sensitivities = {
        "S_DROP_BOTH_DUAL_FOCAL": run_pipeline_on_rows(
            raw_s19a,
            s06_end,
            dual_behind_keys,
            dual_both_keys,
            dedup_mode="drop_both_dual_focal",
            partner_rule="latest",
            include_lodo=True,
            include_sessions=False,
        ),
        "S_DROP_ALL_SECOND_TAG": run_pipeline_on_rows(
            raw_s19a,
            s06_end,
            dual_behind_keys,
            dual_both_keys,
            dedup_mode="drop_all_second_tag",
            all_second_lines=all_second_lines,
            partner_rule="latest",
            include_lodo=True,
            include_sessions=False,
        ),
        "S_ONE_TAG_PER_DATE": run_pipeline_on_rows(
            raw_s19a,
            s06_end,
            dual_behind_keys,
            dual_both_keys,
            dedup_mode="one_tag_per_date",
            partner_rule="latest",
            include_lodo=True,
            include_sessions=False,
        ),
        "S_NO_SW133B": run_pipeline_on_rows(
            raw_s19a,
            s06_end,
            dual_behind_keys,
            dual_both_keys,
            dedup_mode="keep_one_dual_focal",
            drop_sw133b=True,
            partner_rule="latest",
            include_lodo=True,
            include_sessions=False,
        ),
        "S_FIRST_PARTNER": run_pipeline_on_rows(
            raw_s19a,
            s06_end,
            dual_behind_keys,
            dual_both_keys,
            dedup_mode="keep_one_dual_focal",
            partner_rule="first",
            include_lodo=True,
            include_sessions=False,
        ),
        "S_SINGLE_PARTNER": run_pipeline_on_rows(
            raw_s19a,
            s06_end,
            dual_behind_keys,
            dual_both_keys,
            dedup_mode="keep_one_dual_focal",
            partner_rule="single_only",
            include_lodo=True,
            include_sessions=False,
        ),
    }

    drop_both_ok = (
        sensitivities["S_DROP_BOTH_DUAL_FOCAL"]["fit"]["beta_conv"] > 0.0
        and sensitivities["S_DROP_BOTH_DUAL_FOCAL"]["permutation"]["p_perm_one"] < 0.05
    )
    drop_all_sec_ok = (
        sensitivities["S_DROP_ALL_SECOND_TAG"]["fit"]["beta_conv"] > 0.0
        and sensitivities["S_DROP_ALL_SECOND_TAG"]["permutation"]["p_perm_one"] < 0.05
    )

    if calibration["all_calibration_pass"] and primary["passes_primary_gate"] and drop_both_ok and drop_all_sec_ok:
        verdict = "SUPPORTED_CONVERGENCE"
    else:
        verdict = "NULL_OR_NO_ANSWER_ARTIFACT"

    out_obj = {
        "schema_version": 1,
        "inputs": {
            "s19a_sha256": EXPECTED_S19A_SHA256,
            "coda_pairs_sha256": EXPECTED_PAIRS_SHA256,
            "canonical_days": EXPECTED_DAYS,
            "dual_focal_pairs_count": len(dual_behind_lines),
            "dual_focal_both_rows_count": len(dual_both_lines),
            "coda_pairs_second_rows_count": len(all_second_lines),
            "sw106a_cutoff_s": s06_end["sw106a"],
        },
        "calibration": calibration,
        "primary": primary,
        "sensitivities": sensitivities,
        "verdict_checks": {
            "calibration_pass": calibration["all_calibration_pass"],
            "primary_passes_gate": primary["passes_primary_gate"],
            "drop_both_dual_focal_retains_signal": drop_both_ok,
            "drop_all_second_tag_retains_signal": drop_all_sec_ok,
        },
        "verdict": verdict,
    }

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out_obj, indent=2) + "\n", encoding="utf-8")
    print(
        f"VERDICT={verdict} "
        f"N={primary['transition_counts']['scored_transitions']} "
        f"beta_conv={primary['fit']['beta_conv']:+.6f} "
        f"CI=[{primary['bootstrap']['beta_conv_ci95'][0]:+.6f}, {primary['bootstrap']['beta_conv_ci95'][1]:+.6f}] "
        f"p_perm_one={primary['permutation']['p_perm_one']:.6f} "
        f"FA_turned={calibration['families']['turned']['fa_primary_gate']}/20 "
        f"FA_family={calibration['families']['family']['fa_primary_gate']}/20"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
