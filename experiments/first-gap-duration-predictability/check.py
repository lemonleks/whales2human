#!/usr/bin/env python3
"""Independent stdlib-only verifier for experiments/first-gap-duration-predictability/results.json.

Imports NOTHING from score.py. Independently verifies SHA-256 digests against
inputs.sha256, re-parses all five external CSVs and tools/coda-pairs.csv,
recomputes every hygiene count, cohort statistic, LODO R^2, bootstrap CI,
permutation p-value, decay slope, DerSimonian-Laird RE meta-analysis,
sensitivity check, S19A_FOCAL validation, decision gate, and verdict, and
asserts exact agreement with results.json.

Also verifies S19A's 14 raw canonical ISO dates (13 retained after 4<=n<=10).
"""
from __future__ import annotations

import argparse
import copy
import csv
import datetime as dt
import hashlib
import json
import math
import os
import random
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

EXPECTED_SHAS = {
    "S02": ("S02/pacific_coda_data.csv", "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"),
    "S782M": ("S782M/data_MedSpermWhales_AnalysedCodas.csv", "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"),
    "S01": ("S01/DominicaCodas.csv", "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"),
    "S03": ("S03/codasp.galapagos.20260423.csv", "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"),
    "S19A": ("S19A/dswp-2014-2016-retagged-maor-2025.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"),
}

COHORTS_12 = (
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

T3340_EXCLUDED = frozenset({
    "135", "136", "137", "138", "139", "140", "141", "142", "143", "144", "145", "146", "147", "148",
    "278", "279", "1029", "1030", "1032", "1033", "1034", "1035", "1036", "1037", "1038",
    "2976", "3090", "3091", "3092", "3095", "3096", "5917", "6101",
})

HEB_MONTH = (
    ("ינואר", "01"),
    ("פברואר", "02"),
    ("מרץ", "03"),
    ("אפריל", "04"),
    ("מאי", "05"),
    ("יוני", "06"),
    ("יולי", "07"),
    ("אוגוסט", "08"),
    ("ספטמבר", "09"),
    ("אוקטובר", "10"),
    ("נובמבר", "11"),
    ("דצמבר", "12"),
)

INVALID_TYPES = frozenset({"", "na", "#n/a", "nan", "unk", "unknown", "?", "noise", "-noise", "i"})

FLOAT_TOL = 1e-10
SW106A_CUTOFF = 30625.0
BOOT_DRAWS = 2000
PERM_DRAWS = 1999
BOOT_SEED = 20261229
PERM_SEED = 20261230
DECAY_SEED = 20261231


def digest_sha256(fpath: Path) -> str:
    hasher = hashlib.sha256()
    with fpath.open("rb") as handle:
        while chunk := handle.read(65536):
            hasher.update(chunk)
    return hasher.hexdigest()


def check_manifest(manifest_path: Path, data_dir: Path) -> None:
    manifest_map: dict[str, str] = {}
    for raw in manifest_path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) < 2:
            raise AssertionError(f"Malformed manifest line: {raw!r}")
        manifest_map[parts[1]] = parts[0].lower()

    for key, (rel, expected) in EXPECTED_SHAS.items():
        if manifest_map.get(rel) != expected:
            raise AssertionError(f"Manifest mismatch for {key} ({rel}): got {manifest_map.get(rel)}, expected {expected}")
        fpath = data_dir / rel
        if not fpath.is_file():
            raise FileNotFoundError(f"Missing external file for {key}: {rel}")
        actual = digest_sha256(fpath)
        if actual != expected:
            raise AssertionError(f"SHA-256 mismatch on disk for {key} ({rel}): got {actual}, expected {expected}")


def num_float(text: str | None) -> float | None:
    if text is None:
        return None
    s = text.strip()
    if not s:
        return None
    try:
        val = float(s)
    except ValueError:
        return None
    return val if math.isfinite(val) else None


def num_int(text: str | None) -> int | None:
    val = num_float(text)
    if val is None:
        return None
    iv = int(val)
    return iv if float(iv) == val else None


def clean_type(raw: str | None) -> str:
    s = (raw or "").strip()
    low = s.lower()
    if low in INVALID_TYPES or "noise" in low:
        return ""
    return s


def iso_from_ymd_dash(text: str | None) -> str | None:
    s = (text or "").strip()
    try:
        return dt.datetime.strptime(s, "%Y-%m-%d").date().isoformat()
    except ValueError:
        return None


def iso_from_dmy(text: str | None, hebrew: bool = False) -> str | None:
    s = (text or "").strip()
    if hebrew:
        for word, mon in HEB_MONTH:
            if word in s:
                s = s.replace(word, mon)
    s = s.replace("/", "-")
    try:
        return dt.datetime.strptime(s, "%d-%m-%Y").date().isoformat()
    except ValueError:
        return None


def iso_from_ymd8(text: str | None) -> str | None:
    s = (text or "").strip()
    if len(s) != 8 or not s.isdigit():
        return None
    try:
        return dt.datetime.strptime(s, "%Y%m%d").date().isoformat()
    except ValueError:
        return None


def build_obs(cat: str, cohort: str, iso_date: str, nc: int, gaps: list[float], ctype: str, **meta: Any) -> dict[str, Any]:
    obs = {
        "catalogue": cat,
        "cohort": cohort,
        "date": iso_date,
        "year": int(iso_date.split("-")[0]),
        "nc": nc,
        "gaps": gaps,
        "ctype": clean_type(ctype),
        "x": math.log(gaps[0]),
        "y": math.log(sum(gaps[1:])),
    }
    obs.update(meta)
    return obs


def read_pairs_table(pairs_csv: Path) -> tuple[dict[str, set[int]], dict[str, list[tuple[int, int]]]]:
    drop_second: dict[str, set[int]] = defaultdict(set)
    pair_lines: dict[str, list[tuple[int, int]]] = defaultdict(list)
    with pairs_csv.open("r", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            tbl = row["table"]
            l1 = int(row["line"])
            l2 = int(row["other_line"])
            ct = int(row["click_twice"]) if row["click_twice"] else 0
            second = ct if ct != 0 else max(l1, l2)
            drop_second[tbl].add(second)
            pair_lines[tbl].append((l1, l2))
    return dict(drop_second), dict(pair_lines)


def parse_s02(fpath: Path) -> tuple[list[dict[str, Any]], dict[str, int]]:
    clans = frozenset({"FP", "PALI", "PO", "REG", "RI", "SH", "SI"})
    counts: dict[str, int] = defaultdict(int)
    seen: set[tuple[str, str, int, tuple[float, ...]]] = set()
    out: list[dict[str, Any]] = []
    with fpath.open("r", encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            counts["raw_rows"] += 1
            clan = (row.get("clan_name") or "").strip()
            if clan not in clans:
                counts["drop_clan"] += 1
                continue
            iso = iso_from_ymd_dash(row.get("date"))
            if iso is None:
                counts["drop_date"] += 1
                continue
            nc = num_int(row.get("nclicks"))
            if nc is None or not (4 <= nc <= 10):
                counts["drop_nclicks"] += 1
                continue
            gaps = []
            bad_gap = False
            for j in range(1, nc):
                g = num_float(row.get(f"ICI{j}"))
                if g is None or g < 0.015:
                    bad_gap = True
                    break
                gaps.append(g)
            if bad_gap:
                counts["drop_ici"] += 1
                continue
            dur = num_float(row.get("duration"))
            if dur is None or dur <= 0.0 or abs(sum(gaps) - dur) > 0.010:
                counts["drop_duration"] += 1
                continue
            sig = (iso, clan, nc, tuple(round(g, 6) for g in gaps))
            if sig in seen:
                counts["drop_exact_dup"] += 1
                continue
            seen.add(sig)
            out.append(build_obs("S02", f"S02_{clan}", iso, nc, gaps, row.get("coda_type") or ""))
            counts["kept_rows"] += 1
    return out, dict(counts)


def parse_s782m(fpath: Path, drop_second: bool = False) -> tuple[list[dict[str, Any]], dict[str, int]]:
    locs = frozenset({"BAL", "HEL"})
    counts: dict[str, int] = defaultdict(int)
    seen: set[tuple[str, str, int, tuple[float, ...]]] = set()
    out: list[dict[str, Any]] = []
    with fpath.open("r", encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            counts["raw_rows"] += 1
            if (row.get("codacontam") or "").strip().lower() != "clean":
                counts["drop_contam"] += 1
                continue
            loc = (row.get("loc") or "").strip().upper()
            if loc not in locs:
                counts["drop_loc"] += 1
                continue
            yy = num_int(row.get("year"))
            mm = num_int(row.get("month"))
            dd = num_int(row.get("day"))
            iso = None
            if yy is not None and mm is not None and dd is not None:
                try:
                    iso = dt.date(yy, mm, dd).isoformat()
                except ValueError:
                    iso = None
            if iso is None:
                counts["drop_date"] += 1
                continue
            nc = num_int(row.get("nclicks"))
            if nc is None or not (4 <= nc <= 10):
                counts["drop_nclicks"] += 1
                continue
            gaps = []
            bad_gap = False
            for j in range(1, nc):
                g = num_float(row.get(f"ICI{j}"))
                if g is None or g < 0.015:
                    bad_gap = True
                    break
                gaps.append(g)
            if bad_gap:
                counts["drop_ici"] += 1
                continue
            dur = num_float(row.get("duration"))
            if dur is None or dur <= 0.0 or abs(sum(gaps) - dur) > 0.010:
                counts["drop_duration"] += 1
                continue
            if drop_second and (row.get("codanum") or "").strip() in T3340_EXCLUDED:
                counts["drop_t3340_second"] += 1
                continue
            sig = (iso, loc, nc, tuple(round(g, 6) for g in gaps))
            if sig in seen:
                counts["drop_exact_dup"] += 1
                continue
            seen.add(sig)
            out.append(
                build_obs(
                    "S782M",
                    f"S782M_{loc}",
                    iso,
                    nc,
                    gaps,
                    row.get("codatype") or "",
                    codanum=(row.get("codanum") or "").strip(),
                )
            )
            counts["kept_rows"] += 1
    return out, dict(counts)


def parse_s01(fpath: Path, second_lines: set[int]) -> tuple[list[dict[str, Any]], dict[str, int]]:
    clans = frozenset({"EC1", "EC2"})
    counts: dict[str, int] = defaultdict(int)
    out: list[dict[str, Any]] = []
    with fpath.open("r", encoding="utf-8-sig", newline="") as fh:
        for lineno, row in enumerate(csv.DictReader(fh), start=2):
            counts["raw_rows"] += 1
            if lineno in second_lines:
                counts["drop_coda_pairs"] += 1
                continue
            clan = (row.get("Clan") or "").strip()
            if clan not in clans:
                counts["drop_clan"] += 1
                continue
            iso = iso_from_dmy(row.get("Date"), hebrew=False)
            if iso is None:
                counts["drop_date"] += 1
                continue
            nc = num_int(row.get("nClicks"))
            if nc is None or not (4 <= nc <= 10):
                counts["drop_nclicks"] += 1
                continue
            gaps = []
            bad_gap = False
            for j in range(1, nc):
                g = num_float(row.get(f"ICI{j}"))
                if g is None or g < 0.015:
                    bad_gap = True
                    break
                gaps.append(g)
            if bad_gap:
                counts["drop_ici"] += 1
                continue
            dur = num_float(row.get("Duration"))
            if dur is None or dur <= 0.0 or abs(sum(gaps) - dur) > 0.010:
                counts["drop_duration"] += 1
                continue
            out.append(build_obs("S01", f"S01_{clan}", iso, nc, gaps, row.get("CodaType") or ""))
            counts["kept_rows"] += 1
    return out, dict(counts)


def parse_s03(fpath: Path) -> tuple[list[dict[str, Any]], dict[str, int]]:
    counts: dict[str, int] = defaultdict(int)
    seen: set[tuple[str, int, tuple[float, ...]]] = set()
    out: list[dict[str, Any]] = []
    with fpath.open("r", encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        ici_cols = sorted(
            ((int(col[3:]), col) for col in (reader.fieldnames or []) if col.startswith("ICI") and col[3:].isdigit()),
            key=lambda t: t[0],
        )
        for row in reader:
            counts["raw_rows"] += 1
            iso = iso_from_ymd8(row.get("date"))
            if iso is None:
                counts["drop_date"] += 1
                continue
            indices: list[int] = []
            tokens: list[str] = []
            for idx, cname in ici_cols:
                val = (row.get(cname) or "").strip()
                if val:
                    indices.append(idx)
                    tokens.append(val)
            if not indices or indices != list(range(1, len(indices) + 1)):
                counts["drop_ici"] += 1
                continue
            nc = len(indices) + 1
            if not (4 <= nc <= 10):
                counts["drop_nclicks"] += 1
                continue
            gaps = []
            bad_gap = False
            for tok in tokens:
                g = num_float(tok)
                if g is None or g < 0.015:
                    bad_gap = True
                    break
                gaps.append(g)
            if bad_gap:
                counts["drop_ici"] += 1
                continue
            dur = num_float(row.get("codadur"))
            if dur is None or dur <= 0.0 or abs(sum(gaps) - dur) > 0.010:
                counts["drop_duration"] += 1
                continue
            sig = (iso, nc, tuple(round(g, 6) for g in gaps))
            if sig in seen:
                counts["drop_exact_dup"] += 1
                continue
            seen.add(sig)
            out.append(build_obs("S03", "S03_GAL2023", iso, nc, gaps, ""))
            counts["kept_rows"] += 1
    return out, dict(counts)


def parse_s19a(
    fpath: Path,
    s19a_second: set[int],
    s19a_pairs: list[tuple[int, int]],
) -> tuple[list[dict[str, Any]], dict[str, Any], int]:
    counts: dict[str, int] = defaultdict(int)
    focal_lines: set[int] = set()
    all_raw_dates: set[str] = set()
    parsed: list[dict[str, Any]] = []

    with fpath.open("r", encoding="utf-8-sig", newline="") as fh:
        for lineno, row in enumerate(csv.DictReader(fh), start=2):
            counts["raw_rows"] += 1
            raw_iso = iso_from_dmy(row.get("Date"), hebrew=True)
            if raw_iso is not None:
                all_raw_dates.add(raw_iso)
            foc = num_float(row.get("Focal"))
            if foc is not None and abs(foc - 1.0) < 1e-9:
                focal_lines.add(lineno)
            else:
                counts["drop_nonfocal"] += 1
                continue
            tag = (row.get("Tag") or "").strip()
            tsto = num_float(row.get("TsTo"))
            if tag.lower() == "sw106a" and (tsto is None or tsto >= SW106A_CUTOFF):
                counts["drop_sw106a_tag_off"] += 1
                continue
            if raw_iso is None:
                counts["drop_date"] += 1
                continue
            nc = num_int(row.get("nClicks"))
            if nc is None or not (4 <= nc <= 10):
                counts["drop_nclicks"] += 1
                continue
            gaps = []
            bad_gap = False
            for j in range(1, nc):
                g = num_float(row.get(f"ICI{j}"))
                if g is None or g < 0.015:
                    bad_gap = True
                    break
                gaps.append(g)
            if bad_gap:
                counts["drop_ici"] += 1
                continue
            dur = num_float(row.get("Duration"))
            if dur is None or dur <= 0.0 or abs(sum(gaps) - dur) > 0.010:
                counts["drop_duration"] += 1
                continue
            parsed.append(
                build_obs(
                    "S19A",
                    "S19A_FOCAL",
                    raw_iso,
                    nc,
                    gaps,
                    row.get("guy_coda_type") or "",
                    line_no=lineno,
                )
            )

    dual_focal_lines: set[int] = set()
    all_paired_lines: set[int] = set()
    for l1, l2 in s19a_pairs:
        all_paired_lines.add(l1)
        all_paired_lines.add(l2)
        if l1 in focal_lines and l2 in focal_lines:
            dual_focal_lines.add(l1)
            dual_focal_lines.add(l2)

    kept: list[dict[str, Any]] = []
    for obs in parsed:
        ln = obs["line_no"]
        if ln in s19a_second:
            counts["drop_coda_pairs_second"] += 1
            continue
        obs["dual_focal"] = ln in dual_focal_lines
        obs["any_pair"] = ln in all_paired_lines
        kept.append(obs)

    counts["kept_rows"] = len(kept)
    counts["canonical_dates"] = len({obs["date"] for obs in kept})
    counts["dual_focal_excluded_additional"] = sum(1 for obs in kept if obs["dual_focal"])
    counts["all_paired_excluded_additional"] = sum(1 for obs in kept if obs["any_pair"])
    return kept, dict(counts), len(all_raw_dates)


def linear_quantile(vals: list[float], prob: float) -> float:
    n = len(vals)
    if n == 0:
        return 0.0
    if n == 1:
        return vals[0]
    idx = prob * (n - 1)
    lo = int(math.floor(idx))
    hi = int(math.ceil(idx))
    if lo == hi:
        return vals[lo]
    w = idx - lo
    return (1.0 - w) * vals[lo] + w * vals[hi]


def sample_stdev(vals: list[float]) -> float:
    n = len(vals)
    mean = sum(vals) / n
    ss = sum((v - mean) ** 2 for v in vals)
    return math.sqrt(ss / (n - 1))


def median_val(vals: list[float]) -> float:
    s = sorted(vals)
    n = len(s)
    mid = n // 2
    if n % 2 == 1:
        return s[mid]
    return 0.5 * (s[mid - 1] + s[mid])


def fisher_z(r: float) -> float:
    return math.atanh(max(-0.999999, min(0.999999, r)))


def compute_within_stratum(
    rows: list[dict[str, Any]],
    key_fn,
    do_perm: bool = True,
) -> dict[str, Any] | None:
    grouped: dict[Any, list[dict[str, Any]]] = defaultdict(list)
    for obs in rows:
        grouped[key_fn(obs)].append(obs)

    date_acc: dict[str, list[float]] = defaultdict(lambda: [0.0, 0.0, 0.0, 0])
    strata_resids: list[tuple[list[float], list[float]]] = []
    n_kept = 0
    n_strata = 0

    for skey in sorted(grouped.keys(), key=str):
        cell = grouped[skey]
        m = len(cell)
        if m < 2:
            continue
        n_strata += 1
        n_kept += m
        mx = sum(it["x"] for it in cell) / m
        my = sum(it["y"] for it in cell) / m
        rx = [it["x"] - mx for it in cell]
        ry = [it["y"] - my for it in cell]
        xx = sum(a * a for a in rx)
        yy = sum(b * b for b in ry)
        xy = sum(a * b for a, b in zip(rx, ry))
        d = cell[0]["date"]
        acc = date_acc[d]
        acc[0] += xx
        acc[1] += yy
        acc[2] += xy
        acc[3] += m
        strata_resids.append((rx, ry))

    if not date_acc:
        return None
    dates = sorted(date_acc.keys())
    tot_xx = sum(date_acc[d][0] for d in dates)
    tot_yy = sum(date_acc[d][1] for d in dates)
    tot_xy = sum(date_acc[d][2] for d in dates)
    if tot_xx <= 1e-12 or tot_yy <= 1e-12:
        return None

    r_obs = tot_xy / math.sqrt(tot_xx * tot_yy)
    z_obs = fisher_z(r_obs)
    beta_obs = tot_xy / tot_xx

    rng_b = random.Random(BOOT_SEED)
    tuples = [date_acc[d] for d in dates]
    nd = len(tuples)
    b_r: list[float] = []
    b_z: list[float] = []
    b_beta: list[float] = []
    for _ in range(BOOT_DRAWS):
        sxx = syy = sxy = 0.0
        for _ in range(nd):
            a, b, c, _ = tuples[rng_b.randrange(nd)]
            sxx += a
            syy += b
            sxy += c
        if sxx > 1e-12 and syy > 1e-12:
            rb = sxy / math.sqrt(sxx * syy)
            b_r.append(rb)
            b_z.append(fisher_z(rb))
            b_beta.append(sxy / sxx)

    b_r.sort()
    b_beta.sort()
    se_z = sample_stdev(b_z) if len(b_z) >= 2 else 1.0 / math.sqrt(max(n_kept - 3, 1))
    se_z = max(se_z, 1.0 / math.sqrt(max(n_kept - 3, 1)))

    p_perm = None
    if do_perm:
        rng_p = random.Random(PERM_SEED)
        scale = math.sqrt(tot_xx * tot_yy)
        target = abs(r_obs)
        ge_count = 0
        copies = [list(ry) for _, ry in strata_resids]
        for _ in range(PERM_DRAWS):
            sxy = 0.0
            for (rx, _), ry_perm in zip(strata_resids, copies):
                rng_p.shuffle(ry_perm)
                sxy += sum(a * b for a, b in zip(rx, ry_perm))
            if abs(sxy / scale) >= target - 1e-15:
                ge_count += 1
        p_perm = (1 + ge_count) / (PERM_DRAWS + 1)

    return {
        "n_raw": len(rows),
        "n_kept": n_kept,
        "n_strata": n_strata,
        "n_dates": nd,
        "r": r_obs,
        "r_ci95": [linear_quantile(b_r, 0.025), linear_quantile(b_r, 0.975)],
        "z": z_obs,
        "se_z_boot": se_z,
        "var_z_boot": se_z * se_z,
        "beta": beta_obs,
        "beta_ci95": [linear_quantile(b_beta, 0.025), linear_quantile(b_beta, 0.975)],
        "p_perm": p_perm,
    }


def compute_lodo(rows: list[dict[str, Any]], conditioned: bool) -> dict[str, Any] | None:
    by_date: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for obs in rows:
        by_date[obs["date"]].append(obs)
    dates = sorted(by_date.keys())
    if len(dates) < 2:
        return None

    sse0 = sse1 = sae0 = sae1 = 0.0
    w_sse0 = w_sse1 = 0.0
    n_scored = n_abstained = n_w = 0
    dates_scored = dates_pos = 0
    betas: list[float] = []

    for d_hold in dates:
        train = [obs for d, items in by_date.items() if d != d_hold for obs in items]
        held = by_date[d_hold]

        if conditioned:
            # Fit within-(date, nc) slope and per-nc means on training dates
            tr_cells: dict[tuple[str, int], list[dict[str, Any]]] = defaultdict(list)
            tr_by_nc: dict[int, list[dict[str, Any]]] = defaultdict(list)
            for obs in train:
                tr_cells[(obs["date"], obs["nc"])].append(obs)
                tr_by_nc[obs["nc"]].append(obs)
            tr_sxx = tr_sxy = 0.0
            for cell in tr_cells.values():
                if len(cell) >= 2:
                    xb = sum(it["x"] for it in cell) / len(cell)
                    yb = sum(it["y"] for it in cell) / len(cell)
                    tr_sxx += sum((it["x"] - xb) ** 2 for it in cell)
                    tr_sxy += sum((it["x"] - xb) * (it["y"] - yb) for it in cell)
            beta_tr = tr_sxy / tr_sxx if tr_sxx > 1e-12 else 0.0
            betas.append(beta_tr)

            mx_nc = {nc: sum(it["x"] for it in c) / len(c) for nc, c in tr_by_nc.items() if len(c) >= 2}
            my_nc = {nc: sum(it["y"] for it in c) / len(c) for nc, c in tr_by_nc.items() if len(c) >= 2}

            d_e0 = d_e1 = 0.0
            d_sc = 0
            held_nc: dict[int, list[dict[str, Any]]] = defaultdict(list)
            for it in held:
                held_nc[it["nc"]].append(it)
                nc = it["nc"]
                if nc not in my_nc:
                    n_abstained += 1
                    continue
                e0 = it["y"] - my_nc[nc]
                e1 = it["y"] - (my_nc[nc] + beta_tr * (it["x"] - mx_nc[nc]))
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
                    dates_pos += 1
            for citems in held_nc.values():
                if len(citems) >= 2:
                    xb = sum(it["x"] for it in citems) / len(citems)
                    yb = sum(it["y"] for it in citems) / len(citems)
                    for it in citems:
                        dy = it["y"] - yb
                        dx = it["x"] - xb
                        w_sse0 += dy * dy
                        w_sse1 += (dy - beta_tr * dx) ** 2
                        n_w += 1
        else:
            if len(train) < 2:
                continue
            tr_dates: dict[str, list[dict[str, Any]]] = defaultdict(list)
            for obs in train:
                tr_dates[obs["date"]].append(obs)
            tr_sxx = tr_sxy = 0.0
            for cell in tr_dates.values():
                if len(cell) >= 2:
                    xb = sum(it["x"] for it in cell) / len(cell)
                    yb = sum(it["y"] for it in cell) / len(cell)
                    tr_sxx += sum((it["x"] - xb) ** 2 for it in cell)
                    tr_sxy += sum((it["x"] - xb) * (it["y"] - yb) for it in cell)
            beta_tr = tr_sxy / tr_sxx if tr_sxx > 1e-12 else 0.0
            betas.append(beta_tr)
            mx = sum(it["x"] for it in train) / len(train)
            my = sum(it["y"] for it in train) / len(train)

            d_e0 = d_e1 = 0.0
            for it in held:
                e0 = it["y"] - my
                e1 = it["y"] - (my + beta_tr * (it["x"] - mx))
                sse0 += e0 * e0
                sse1 += e1 * e1
                sae0 += abs(e0)
                sae1 += abs(e1)
                d_e0 += e0 * e0
                d_e1 += e1 * e1
                n_scored += 1
            dates_scored += 1
            if d_e0 > 1e-12 and (1.0 - d_e1 / d_e0) > 0.0:
                dates_pos += 1
            if len(held) >= 2:
                xb = sum(it["x"] for it in held) / len(held)
                yb = sum(it["y"] for it in held) / len(held)
                for it in held:
                    dy = it["y"] - yb
                    dx = it["x"] - xb
                    w_sse0 += dy * dy
                    w_sse1 += (dy - beta_tr * dx) ** 2
                    n_w += 1

    if n_scored == 0 or sse0 <= 1e-12:
        return None
    out = {
        "n_scored": n_scored,
        "dates_scored": dates_scored,
        "dates_r2_pos": dates_pos,
        "r2_lodo": 1.0 - sse1 / sse0,
        "r2_lodo_within": (1.0 - w_sse1 / w_sse0) if (n_w > 0 and w_sse0 > 1e-12) else None,
        "rmse0": math.sqrt(sse0 / n_scored),
        "rmse1": math.sqrt(sse1 / n_scored),
        "mae0": sae0 / n_scored,
        "mae1": sae1 / n_scored,
        "median_beta_lodo": median_val(betas),
    }
    if conditioned:
        out["n_abstained"] = n_abstained
    return out


def date_map(rows: list[dict[str, Any]], key_fn) -> dict[str, tuple[float, float, float, int]]:
    grouped: dict[Any, list[dict[str, Any]]] = defaultdict(list)
    for obs in rows:
        grouped[key_fn(obs)].append(obs)
    out: dict[str, list[float]] = defaultdict(lambda: [0.0, 0.0, 0.0, 0])
    for cell in grouped.values():
        if len(cell) < 2:
            continue
        m = len(cell)
        xb = sum(it["x"] for it in cell) / m
        yb = sum(it["y"] for it in cell) / m
        acc = out[cell[0]["date"]]
        acc[0] += sum((it["x"] - xb) ** 2 for it in cell)
        acc[1] += sum((it["y"] - yb) ** 2 for it in cell)
        acc[2] += sum((it["x"] - xb) * (it["y"] - yb) for it in cell)
        acc[3] += m
    return {d: (v[0], v[1], v[2], int(v[3])) for d, v in out.items()}


def fit_weighted_slope(xs: list[float], ys: list[float], ws: list[float]) -> float | None:
    tw = sum(ws)
    if tw <= 0.0:
        return None
    mx = sum(w * x for w, x in zip(ws, xs)) / tw
    my = sum(w * y for w, y in zip(ws, ys)) / tw
    den = sum(w * (x - mx) ** 2 for w, x in zip(ws, xs))
    if den <= 1e-12:
        return None
    num = sum(w * (x - mx) * (y - my) for w, x, y in zip(ws, xs, ys))
    return num / den


def compute_decay(rows: list[dict[str, Any]]) -> dict[str, Any]:
    by_n: dict[str, Any] = {}
    maps_n: dict[int, dict[str, tuple[float, float, float, int]]] = {}
    ns_ok: list[int] = []

    for nc in range(4, 11):
        sub = [obs for obs in rows if obs["nc"] == nc]
        res = compute_within_stratum(sub, lambda o: o["date"], do_perm=True)
        if res is None or res["n_kept"] < 20 or res["n_dates"] < 3:
            continue
        by_n[str(nc)] = res
        maps_n[nc] = date_map(sub, lambda o: o["date"])
        ns_ok.append(nc)

    contrast = None
    s4 = [obs for obs in rows if obs["nc"] == 4]
    s6p = [obs for obs in rows if obs["nc"] >= 6]
    r4 = compute_within_stratum(s4, lambda o: o["date"], do_perm=False)
    r6p = compute_within_stratum(s6p, lambda o: (o["date"], o["nc"]), do_perm=False)
    if r4 and r6p and r4["n_kept"] >= 20 and r4["n_dates"] >= 3 and r6p["n_kept"] >= 20 and r6p["n_dates"] >= 3:
        dm4 = date_map(s4, lambda o: o["date"])
        dm6 = date_map(s6p, lambda o: (o["date"], o["nc"]))
        union_dates = sorted(dm4.keys() | dm6.keys())
        nd = len(union_dates)
        rng = random.Random(DECAY_SEED)
        b_dr: list[float] = []
        b_dz: list[float] = []
        for _ in range(BOOT_DRAWS):
            x4 = y4 = xy4 = x6 = y6 = xy6 = 0.0
            for _ in range(nd):
                d = union_dates[rng.randrange(nd)]
                if d in dm4:
                    a, b, c, _ = dm4[d]
                    x4 += a
                    y4 += b
                    xy4 += c
                if d in dm6:
                    a, b, c, _ = dm6[d]
                    x6 += a
                    y6 += b
                    xy6 += c
            if x4 > 1e-12 and y4 > 1e-12 and x6 > 1e-12 and y6 > 1e-12:
                rb4 = xy4 / math.sqrt(x4 * y4)
                rb6 = xy6 / math.sqrt(x6 * y6)
                b_dr.append(rb6 - rb4)
                b_dz.append(fisher_z(rb6) - fisher_z(rb4))
        b_dr.sort()
        b_dz.sort()
        se_dz = sample_stdev(b_dz) if len(b_dz) >= 2 else math.sqrt(r4["var_z_boot"] + r6p["var_z_boot"])
        contrast = {
            "n4": r4,
            "n6_plus": r6p,
            "delta_r": r6p["r"] - r4["r"],
            "delta_r_ci95": [linear_quantile(b_dr, 0.025), linear_quantile(b_dr, 0.975)],
            "delta_z": r6p["z"] - r4["z"],
            "delta_z_ci95": [linear_quantile(b_dz, 0.025), linear_quantile(b_dz, 0.975)],
            "se_delta_z_boot": se_dz,
            "var_delta_z_boot": se_dz * se_dz,
            "n_dates_union": nd,
        }

    slope_fit = None
    if len(ns_ok) >= 3:
        xs = [math.log(nc - 1) for nc in ns_ok]
        ys = [by_n[str(nc)]["r"] for nc in ns_ok]
        ws = [float(by_n[str(nc)]["n_kept"]) for nc in ns_ok]
        g_wls = fit_weighted_slope(xs, ys, ws)
        g_ols = fit_weighted_slope(xs, ys, [1.0] * len(xs))
        union_dates = sorted({d for nc in ns_ok for d in maps_n[nc].keys()})
        nd = len(union_dates)
        rng = random.Random(DECAY_SEED + 1)
        b_g: list[float] = []
        for _ in range(BOOT_DRAWS):
            draws = [union_dates[rng.randrange(nd)] for _ in range(nd)]
            bxs: list[float] = []
            bys: list[float] = []
            bws: list[float] = []
            for nc in ns_ok:
                dm = maps_n[nc]
                xx = yy = xy = 0.0
                cnt = 0
                for d in draws:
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
                gb = fit_weighted_slope(bxs, bys, bws)
                if gb is not None:
                    b_g.append(gb)
        b_g.sort()
        se_g = sample_stdev(b_g) if len(b_g) >= 2 else 1.0
        slope_fit = {
            "supported_ns": ns_ok,
            "gamma_wls": g_wls,
            "gamma_ols": g_ols,
            "gamma_ci95": [linear_quantile(b_g, 0.025), linear_quantile(b_g, 0.975)],
            "se_gamma_boot": se_g,
            "var_gamma_boot": se_g * se_g,
        }

    return {"by_n": by_n, "contrast_4_vs_6p": contrast, "slope_ln_n_minus_1": slope_fit}


def dl_pool(thetas: list[float], vars_: list[float], tanh_back: bool = True) -> dict[str, Any] | None:
    k = len(thetas)
    if k == 0 or k != len(vars_):
        return None
    w_fe = [1.0 / max(v, 1e-12) for v in vars_]
    sw = sum(w_fe)
    mu_fe = sum(w * t for w, t in zip(w_fe, thetas)) / sw
    q_stat = sum(w * (t - mu_fe) ** 2 for w, t in zip(w_fe, thetas))
    df = k - 1
    if k == 1:
        tau2 = 0.0
        i2 = 0.0
        mu_re = thetas[0]
        se_re = math.sqrt(vars_[0])
    else:
        c_denom = sw - sum(w * w for w in w_fe) / sw
        tau2 = max(0.0, (q_stat - df) / c_denom) if c_denom > 1e-15 else 0.0
        i2 = max(0.0, (q_stat - df) / q_stat) * 100.0 if q_stat > 1e-15 else 0.0
        w_re = [1.0 / max(v + tau2, 1e-12) for v in vars_]
        sw_re = sum(w_re)
        mu_re = sum(w * t for w, t in zip(w_re, thetas)) / sw_re
        se_re = math.sqrt(1.0 / sw_re)
    lo = mu_re - 1.96 * se_re
    hi = mu_re + 1.96 * se_re
    z_stat = mu_re / se_re if se_re > 0.0 else 0.0
    p_re = math.erfc(abs(z_stat) / math.sqrt(2.0))
    res = {
        "k": k,
        "theta_fe": mu_fe,
        "theta_re": mu_re,
        "se_re": se_re,
        "theta_ci95": [lo, hi],
        "z_stat": z_stat,
        "p_re": p_re,
        "Q": q_stat,
        "df": df,
        "I2_pct": i2,
        "tau2": tau2,
    }
    if tanh_back:
        res["r_fe"] = math.tanh(mu_fe)
        res["r_re"] = math.tanh(mu_re)
        res["r_ci95"] = [math.tanh(lo), math.tanh(hi)]
    return res


def run_cohort(rows: list[dict[str, Any]]) -> dict[str, Any]:
    typed = [obs for obs in rows if obs["ctype"] != ""]
    nc_rows = [{**obs, "y": math.log(obs["nc"] - 1)} for obs in rows]
    return {
        "n_rows": len(rows),
        "n_dates": len({obs["date"] for obs in rows}),
        "primary": compute_within_stratum(rows, lambda o: (o["date"], o["nc"]), do_perm=True),
        "lodo_cond": compute_lodo(rows, conditioned=True),
        "uncond": compute_within_stratum(rows, lambda o: o["date"], do_perm=True),
        "lodo_uncond": compute_lodo(rows, conditioned=False),
        "uncond_x_vs_ln_m": compute_within_stratum(nc_rows, lambda o: o["date"], do_perm=False),
        "by_type": compute_within_stratum(typed, lambda o: (o["date"], o["ctype"]), do_perm=True) if typed else None,
        "decay": compute_decay(rows),
    }


def apply_s02_fine_grid(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    post = [obs for obs in rows if obs["year"] >= 1994]
    by_dc: dict[tuple[str, str], list[float]] = defaultdict(list)
    for obs in post:
        by_dc[(obs["date"], obs["cohort"])].extend(obs["gaps"])
    drop_dc = {
        dc
        for dc, gs in by_dc.items()
        if gs and (sum(1 for g in gs if abs(g * 100.0 - round(g * 100.0)) < 1e-4) / len(gs)) >= 0.50
    }
    return [obs for obs in post if (obs["date"], obs["cohort"]) not in drop_dc]


def compare_trees(expected: Any, actual: Any, path: str = "root") -> list[str]:
    errs: list[str] = []
    if type(expected) is not type(actual):
        if isinstance(expected, (int, float)) and isinstance(actual, (int, float)) and not isinstance(expected, bool) and not isinstance(actual, bool):
            if abs(float(expected) - float(actual)) > FLOAT_TOL:
                errs.append(f"{path}: float mismatch expected={expected!r} actual={actual!r}")
            return errs
        errs.append(f"{path}: type mismatch expected={type(expected).__name__} actual={type(actual).__name__}")
        return errs

    if isinstance(expected, dict):
        ek = set(expected.keys())
        ak = set(actual.keys())
        if ek != ak:
            errs.append(f"{path}: key mismatch missing={sorted(ek - ak)} extra={sorted(ak - ek)}")
            return errs
        for k in sorted(ek):
            errs.extend(compare_trees(expected[k], actual[k], f"{path}.{k}"))
    elif isinstance(expected, list):
        if len(expected) != len(actual):
            errs.append(f"{path}: len mismatch expected={len(expected)} actual={len(actual)}")
            return errs
        for i, (ev, av) in enumerate(zip(expected, actual)):
            errs.extend(compare_trees(ev, av, f"{path}[{i}]"))
    elif isinstance(expected, float):
        if math.isnan(expected) or math.isnan(actual):
            if not (math.isnan(expected) and math.isnan(actual)):
                errs.append(f"{path}: NaN mismatch expected={expected!r} actual={actual!r}")
        elif abs(expected - actual) > FLOAT_TOL:
            errs.append(f"{path}: float mismatch expected={expected!r} actual={actual!r} diff={abs(expected - actual):.3e}")
    else:
        if expected != actual:
            errs.append(f"{path}: value mismatch expected={expected!r} actual={actual!r}")
    return errs


def recompute_all(root: Path, data_dir: Path, drop_second: bool = False) -> dict[str, Any]:
    manifest = root / "experiments" / "first-gap-duration-predictability" / "inputs.sha256"
    check_manifest(manifest, data_dir)

    second_map, pairs_map = read_pairs_table(root / "tools" / "coda-pairs.csv")

    s02_rows, s02_hyg = parse_s02(data_dir / EXPECTED_SHAS["S02"][0])
    s782m_rows, s782m_hyg = parse_s782m(data_dir / EXPECTED_SHAS["S782M"][0], drop_second)
    s01_rows, s01_hyg = parse_s01(data_dir / EXPECTED_SHAS["S01"][0], second_map.get("DominicaCodas", set()))
    s03_rows, s03_hyg = parse_s03(data_dir / EXPECTED_SHAS["S03"][0])
    s19a_rows, s19a_hyg, s19a_raw_dates = parse_s19a(
        data_dir / EXPECTED_SHAS["S19A"][0],
        second_map.get("S19A", set()),
        pairs_map.get("S19A", []),
    )
    if s19a_raw_dates != 14:
        raise AssertionError(f"Expected 14 canonical ISO dates in S19A raw CSV, got {s19a_raw_dates}")

    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for obs in s02_rows + s782m_rows + s01_rows + s03_rows:
        grouped[obs["cohort"]].append(obs)
    cohort_res = {c: run_cohort(grouped[c]) for c in COHORTS_12}

    pz, pv, pr2, uz, uv, ur2, tz, tv, ddz, ddv, gvals, gvars = ([] for _ in range(12))
    pos_cnt = neg_cnt = r2_pos = r2_uncond_pos = 0
    cat_pos: dict[str, int] = defaultdict(int)
    for c in COHORTS_12:
        cr = cohort_res[c]
        cat = c.split("_", 1)[0]
        pr, lc = cr["primary"], cr["lodo_cond"]
        if pr:
            pz.append(pr["z"])
            pv.append(pr["var_z_boot"])
            if pr["r"] > 0:
                pos_cnt += 1
            elif pr["r"] < 0:
                neg_cnt += 1
        if lc:
            pr2.append(lc["r2_lodo"])
            if lc["r2_lodo"] > 0:
                r2_pos += 1
                if pr and pr["r"] > 0:
                    cat_pos[cat] += 1
        un, lu = cr["uncond"], cr["lodo_uncond"]
        if un:
            uz.append(un["z"])
            uv.append(un["var_z_boot"])
        if lu:
            ur2.append(lu["r2_lodo"])
            if lu["r2_lodo"] > 0:
                r2_uncond_pos += 1
        if cr["by_type"]:
            tz.append(cr["by_type"]["z"])
            tv.append(cr["by_type"]["var_z_boot"])
        c46 = cr["decay"]["contrast_4_vs_6p"]
        if c46:
            ddz.append(c46["delta_z"])
            ddv.append(c46["var_delta_z_boot"])
        sl = cr["decay"]["slope_ln_n_minus_1"]
        if sl and sl["gamma_wls"] is not None:
            gvals.append(sl["gamma_wls"])
            gvars.append(sl["var_gamma_boot"])

    meta_12 = {
        "primary_re": dl_pool(pz, pv, tanh_back=True),
        "primary_sign_counts": {"pos": pos_cnt, "neg": neg_cnt, "total": len(pz)},
        "lodo_cond_summary": {
            "k": len(pr2),
            "r2_pos_count": r2_pos,
            "mean": sum(pr2) / len(pr2),
            "median": median_val(pr2),
            "min": min(pr2),
            "max": max(pr2),
            "catalogues_with_pos_r_and_r2": sorted(cat_pos),
        },
        "uncond_re": dl_pool(uz, uv, tanh_back=True),
        "lodo_uncond_summary": {
            "k": len(ur2),
            "r2_pos_count": r2_uncond_pos,
            "mean": sum(ur2) / len(ur2),
            "median": median_val(ur2),
            "min": min(ur2),
            "max": max(ur2),
        },
        "by_type_re": dl_pool(tz, tv, tanh_back=True),
        "decay_4_vs_6p_re": dl_pool(ddz, ddv, tanh_back=False),
        "decay_slope_re": dl_pool(gvals, gvars, tanh_back=False),
    }

    def clan_sens(sub_rows: list[dict[str, Any]]) -> dict[str, Any]:
        c_by: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for obs in sub_rows:
            c_by[obs["cohort"]].append(obs)
        c_res = {}
        zs, vs = [], []
        for c in COHORTS_12[:7]:
            if c_by[c]:
                ar = run_cohort(c_by[c])
                c_res[c] = ar
                if ar["primary"]:
                    zs.append(ar["primary"]["z"])
                    vs.append(ar["primary"]["var_z_boot"])
        return {"n_rows": len(sub_rows), "cohorts": c_res, "re": dl_pool(zs, vs, tanh_back=True)}

    s02_post = clan_sens([obs for obs in s02_rows if obs["year"] >= 1994])
    s02_fine = clan_sens(apply_s02_fine_grid(s02_rows))

    t3340_rows = [obs for obs in s782m_rows if obs["codanum"] not in T3340_EXCLUDED]
    s782m_t3340 = {
        "S782M_BAL": run_cohort([obs for obs in t3340_rows if obs["cohort"] == "S782M_BAL"]),
        "S782M_HEL": run_cohort([obs for obs in t3340_rows if obs["cohort"] == "S782M_HEL"]),
    }

    s19a_prim = run_cohort(s19a_rows)
    s19a_dual = run_cohort([obs for obs in s19a_rows if not obs["dual_focal"]])
    s19a_allp = run_cohort([obs for obs in s19a_rows if not obs["any_pair"]])

    re_p = meta_12["primary_re"]
    sign = 1 if re_p["r_re"] >= 0 else -1
    g1 = abs(re_p["r_re"]) >= 0.15 and re_p["r_ci95"][0] * sign > 0 and re_p["r_ci95"][1] * sign > 0 and re_p["p_re"] < 0.001
    g2 = (
        sign > 0
        and meta_12["primary_sign_counts"]["pos"] >= 10
        and meta_12["lodo_cond_summary"]["r2_pos_count"] >= 9
        and meta_12["lodo_cond_summary"]["median"] >= 0.02
        and set(meta_12["lodo_cond_summary"]["catalogues_with_pos_r_and_r2"]) == {"S01", "S02", "S03", "S782M"}
    )
    def sig_re(m: dict[str, Any] | None) -> bool:
        return m is not None and m["r_re"] * sign > 0 and m["r_ci95"][0] * sign > 0 and m["r_ci95"][1] * sign > 0
    g3 = sig_re(s02_post["re"]) and sig_re(s02_fine["re"]) and sig_re(meta_12["by_type_re"])
    def ok_val(v: dict[str, Any]) -> bool:
        p, l = v["primary"], v["lodo_cond"]
        return p["r"] * sign > 0 and p["r_ci95"][0] * sign > 0 and p["r_ci95"][1] * sign > 0 and l["r2_lodo"] > 0
    g4 = ok_val(s19a_prim) and ok_val(s19a_dual)

    gates = {
        "gate_1_re_strength": g1,
        "gate_2_cross_ocean_lodo_breadth": g2,
        "gate_3_s02_grid_and_within_type": g3,
        "gate_4_s19a_focal_validation": g4,
    }
    verdict = "STRONG_CROSS_OCEAN" if all(gates.values()) else "HETEROGENEOUS_OR_WEAK"
    dest = "theories/current/first-gap-duration-predictability.md" if verdict == "STRONG_CROSS_OCEAN" else "theories/failed/first-gap-duration-predictability.md"

    return {
        "hygiene": {
            "S02": s02_hyg,
            "S782M": s782m_hyg,
            "S01": s01_hyg,
            "S03": s03_hyg,
            "S19A_FOCAL": s19a_hyg,
        },
        "cohorts_12": cohort_res,
        "meta_12": meta_12,
        "sensitivities": {
            "S02_POST1993": s02_post,
            "S02_FINE_GRID": s02_fine,
            "S782M_T3340": s782m_t3340,
        },
        "s19a_validation": {
            "S19A_FOCAL": s19a_prim,
            "S19A_FOCAL_DROP_BOTH_DUAL": s19a_dual,
            "S19A_FOCAL_DROP_ALL_PAIRED": s19a_allp,
        },
        "verdict": verdict,
        "destination": dest,
        "decision_gates": gates,
    }


def run_self_test(results_path: Path) -> int:
    # 1. Synthetic signal check
    rng = random.Random(99)
    synth: list[dict[str, Any]] = []
    for d in range(8):
        iso = f"2022-03-{d + 1:02d}"
        shift = rng.gauss(0.0, 0.2)
        for nc in (4, 5, 6):
            for _ in range(25):
                latent = rng.gauss(0.0, 0.2)
                g1 = max(0.02, math.exp(math.log(0.25) + shift + latent + rng.gauss(0.0, 0.04)))
                gr = max(0.02, math.exp(math.log(0.25) + shift + 0.75 * latent + rng.gauss(0.0, 0.06)))
                synth.append(build_obs("SYN", "SYN_X", iso, nc, [g1] + [gr] * (nc - 2), f"{nc}R"))
    res = run_cohort(synth)
    assert res["primary"]["r"] > 0.65
    assert res["lodo_cond"]["r2_lodo"] > 0.35

    # 2. Mutation sensitivity checks against results.json if present
    if results_path.is_file():
        orig = json.loads(results_path.read_text(encoding="utf-8"))
        assert not compare_trees(orig, copy.deepcopy(orig))
        mut1 = copy.deepcopy(orig)
        mut1["meta_12"]["primary_re"]["r_re"] += 1e-6
        assert compare_trees(orig, mut1)
        mut2 = copy.deepcopy(orig)
        mut2["hygiene"]["S19A_FOCAL"]["kept_rows"] -= 1
        assert compare_trees(orig, mut2)
        mut3 = copy.deepcopy(orig)
        mut3["verdict"] = "HETEROGENEOUS_OR_WEAK"
        assert compare_trees(orig, mut3)
    print("CHECK_SELF_TEST PASS")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, help="External dataset root containing S01/, S02/, S03/, S19A/, S782M/")
    parser.add_argument(
        "--results",
        type=Path,
        default=Path("experiments/first-gap-duration-predictability/results.json"),
    )
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()

    root = Path(__file__).resolve().parents[2]
    results_path = args.results if args.results.is_absolute() else (root / args.results)

    if args.self_test:
        return run_self_test(results_path)

    data_dir = args.data_dir or (Path(os.environ["WHALES_DATA_DIR"]) if "WHALES_DATA_DIR" in os.environ else None)
    if data_dir is None:
        raise SystemExit("Provide --data-dir or set WHALES_DATA_DIR")

    stored = json.loads(results_path.read_text(encoding="utf-8"))

    # Verify top-level metadata too
    if stored.get("experiment") != "first-gap-duration-predictability":
        raise SystemExit(f"Unexpected experiment key: {stored.get('experiment')!r}")
    for cat, (_, sha) in EXPECTED_SHAS.items():
        if stored.get("pinned_shas", {}).get(cat) != sha:
            raise SystemExit(f"pinned_shas mismatch for {cat}")

    for label, saved, drop_second in (
        ("frozen", stored, False),
        ("corrected", {**stored, **stored["corrected_t3340"]}, True),
    ):
        recomputed = recompute_all(root, data_dir, drop_second)
        diffs = compare_trees({k: saved[k] for k in recomputed}, recomputed)
        if diffs:
            for err in diffs[:25]:
                print(f"MISMATCH ({label}): {err}", file=sys.stderr)
            raise SystemExit(f"CHECK FAIL ({label}): {len(diffs)} mismatches")
        re_p = recomputed["meta_12"]["primary_re"]
        print(
            f"CHECK PASS ({label} run): 0 mismatches across all hygiene, 12 cohorts, sensitivities, "
            f"S19A_FOCAL (14 raw canonical dates, 13 retained), meta-analysis (r_RE={re_p['r_re']:+.4f}, "
            f"p_RE={re_p['p_re']:.3e}), and verdict={recomputed['verdict']}."
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
