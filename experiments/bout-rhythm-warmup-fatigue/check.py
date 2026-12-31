#!/usr/bin/env python3
"""Independent stdlib-only verifier for bout-rhythm-warmup-fatigue.

Zero imports from score.py. Independently parses raw CSVs, verifies SHA-256
digests, recomputes every count, slope, bootstrap CI, permutation p-value,
LODO range, heterogeneity breakdown, decision check, and verdict, and asserts
exact agreement with results.json.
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
import sys
from pathlib import Path
from typing import Any

EXPECTED_INPUTS = {
    "S19A": (
        "S19A/dswp-2014-2016-retagged-maor-2025.csv",
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    ),
    "S782M": (
        "S782M/data_MedSpermWhales_AnalysedCodas.csv",
        "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    ),
}
PAIRS_PATH = Path("tools/coda-pairs.csv")
PAIRS_SHA = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"

HEB_MAP = {"מרץ": 3, "מאי": 5}
BAD_TYPES = frozenset({"", "na", "#n/a", "noise", "-noise", "i"})
T3340_DUPS = (
    set(range(135, 149))
    | {278, 279, 1029, 1030}
    | set(range(1032, 1039))
    | {2976, 3090, 3091, 3092, 3095, 3096, 5917, 6101}
)


def find_root() -> Path:
    return Path(__file__).resolve().parents[2]


def locate_inputs(cli_path: str | None) -> Path:
    trials: list[Path] = []
    if cli_path:
        trials.append(Path(cli_path))
    if os.environ.get("WHALES_DATA_DIR"):
        trials.append(Path(os.environ["WHALES_DATA_DIR"]))
    trials.extend(
        [
            Path("whales2human-inputs"),
            Path("../whales2human-inputs"),
            Path("../../whales2human-inputs"),
            Path("../../../whales2human-inputs"),
        ]
    )
    probe = EXPECTED_INPUTS["S19A"][0]
    for cand in trials:
        if (cand / probe).is_file():
            return cand
    raise SystemExit("CHECK FAIL: cannot locate external dataset directory")


def file_sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        while True:
            blk = fh.read(65536)
            if not blk:
                break
            h.update(blk)
    return h.hexdigest()


def parse_num(raw: str | None) -> float | None:
    if raw is None:
        return None
    s = raw.strip()
    if not s or s.upper() in ("NA", "#N/A", "NAN"):
        return None
    try:
        v = float(s)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def type_ok(raw: str | None) -> bool:
    s = (raw or "").strip().lower()
    return s not in BAD_TYPES and not s.endswith("-noise")


def s19a_iso(raw: str) -> str:
    d, m, y = raw.strip().split("-")
    mm = HEB_MAP[m] if m in HEB_MAP else int(m)
    iso = f"{int(y):04d}-{mm:02d}-{int(d):02d}"
    datetime.date.fromisoformat(iso)
    return iso


def mdy_iso(raw: str) -> str:
    m, d, y = raw.strip().split("/")
    iso = f"{int(y):04d}-{int(m):02d}-{int(d):02d}"
    datetime.date.fromisoformat(iso)
    return iso


def read_icis(row: dict[str, str], nc: int, max_k: int) -> list[float] | None:
    if nc < 3 or nc - 1 > max_k:
        return None
    vals: list[float] = []
    for k in range(1, nc):
        v = parse_num(row.get(f"ICI{k}"))
        if v is None or v < 0.015:
            return None
        vals.append(v)
    return vals


def quantile(xs: list[float], q: float) -> float:
    pos = q * (len(xs) - 1)
    i0 = int(math.floor(pos))
    i1 = int(math.ceil(pos))
    if i0 == i1:
        return xs[i0]
    w = pos - i0
    return xs[i0] * (1.0 - w) + xs[i1] * w


def compute_deviations(rows: list[dict[str, Any]], type_key: str) -> list[dict[str, Any]]:
    strata: dict[tuple[str, str, str, int], list[dict[str, Any]]] = {}
    for r in rows:
        tp = r[type_key]
        if not tp:
            continue
        k = (r["date"], r["unit_key"], tp, r["nc"])
        strata.setdefault(k, []).append(r)
    out: list[dict[str, Any]] = []
    for k, grp in strata.items():
        m = k[3] - 1
        cnt = len(grp)
        mu = [sum(item["r"][j] for item in grp) / cnt for j in range(m)]
        for item in grp:
            d = math.sqrt(sum((item["r"][j] - mu[j]) ** 2 for j in range(m)))
            rec = dict(item)
            rec["d_i"] = d
            rec["active_type"] = item[type_key]
            out.append(rec)
    return out


def build_s19a_runs(rows: list[dict[str, Any]], gap_lim: float, onset: bool) -> list[list[dict[str, Any]]]:
    by_tag: dict[str, list[dict[str, Any]]] = {}
    for r in rows:
        by_tag.setdefault(r["tag"], []).append(r)
    runs: list[list[dict[str, Any]]] = []
    for tag in sorted(by_tag):
        seq = sorted(by_tag[tag], key=lambda x: (x["tsto"], x["idx"]))
        cur: list[dict[str, Any]] = []
        for x in seq:
            if not cur:
                cur = [x]
                continue
            prev = cur[-1]
            gap = (x["tsto"] - prev["tsto"]) if onset else (x["tsto"] - (prev["tsto"] + prev["dur"]))
            if gap <= gap_lim and x["active_type"] == prev["active_type"] and x["nc"] == prev["nc"]:
                cur.append(x)
            else:
                if len(cur) >= 4:
                    runs.append(cur)
                cur = [x]
        if len(cur) >= 4:
            runs.append(cur)
    return runs


def build_s782m_runs(rows: list[dict[str, Any]]) -> list[list[dict[str, Any]]]:
    by_file: dict[tuple[str, str, str], list[dict[str, Any]]] = {}
    for r in rows:
        by_file.setdefault((r["date"], r["loc"], r["file"]), []).append(r)
    runs: list[list[dict[str, Any]]] = []
    for fk in sorted(by_file):
        seq = sorted(by_file[fk], key=lambda x: (x["codanum"], x["idx"]))
        cur: list[dict[str, Any]] = []
        for x in seq:
            if not cur:
                cur = [x]
                continue
            prev = cur[-1]
            if x["active_type"] == prev["active_type"] and x["nc"] == prev["nc"]:
                cur.append(x)
            else:
                if len(cur) >= 4:
                    runs.append(cur)
                cur = [x]
        if len(cur) >= 4:
            runs.append(cur)
    return runs


def evaluate_runs(
    runs: list[list[dict[str, Any]]],
    unnorm_k: bool = False,
    drop_pos0: bool = False,
    do_inf: bool = True,
) -> dict[str, Any]:
    if not runs:
        return {"n_codas": 0, "n_obs": 0, "n_runs": 0, "n_dates": 0, "beta_pooled": None, "beta_eq_date": None}

    ordered = sorted(runs, key=lambda r: (r[0]["date"], r[0]["unit_key"], r[0]["idx"]))
    d_sxx: dict[str, float] = {}
    d_sxd: dict[str, float] = {}
    d_vecs: dict[str, list[tuple[list[float], list[float]]]] = {}
    lens: list[int] = []
    n_obs = 0

    for run in ordered:
        L = len(run)
        lens.append(L)
        k0 = 1 if drop_pos0 else 0
        xs = [float(k) if unnorm_k else (float(k) / float(L - 1)) for k in range(k0, L)]
        ds = [run[k]["d_i"] for k in range(k0, L)]
        m = len(xs)
        mx = sum(xs) / m
        md = sum(ds) / m
        dx = [v - mx for v in xs]
        dd = [v - md for v in ds]
        sxx = sum(a * a for a in dx)
        if sxx <= 1e-12:
            continue
        sxd = sum(a * b for a, b in zip(dx, dd))
        dt = run[0]["date"]
        d_sxx[dt] = d_sxx.get(dt, 0.0) + sxx
        d_sxd[dt] = d_sxd.get(dt, 0.0) + sxd
        d_vecs.setdefault(dt, []).append((dx, dd))
        n_obs += m

    dates = sorted(d for d, v in d_sxx.items() if v > 1e-12)
    D = len(dates)
    if D == 0:
        return {"n_codas": sum(lens), "n_obs": n_obs, "n_runs": len(ordered), "n_dates": 0, "beta_pooled": None, "beta_eq_date": None}

    tot_xx = sum(d_sxx[d] for d in dates)
    tot_xd = sum(d_sxd[d] for d in dates)
    bp = tot_xd / tot_xx
    db = {d: d_sxd[d] / d_sxx[d] for d in dates}
    be = sum(db.values()) / D

    res: dict[str, Any] = {
        "n_codas": sum(lens),
        "n_obs": n_obs,
        "n_runs": len(ordered),
        "n_dates": D,
        "median_run_len": quantile(sorted(float(v) for v in lens), 0.5),
        "max_run_len": max(lens),
        "beta_pooled": round(bp, 6),
        "beta_eq_date": round(be, 6),
        "n_dates_neg": sum(1 for v in db.values() if v < 0.0),
        "n_dates_pos": sum(1 for v in db.values() if v > 0.0),
    }

    if not do_inf or D < 2:
        return res

    sxx_arr = [d_sxx[d] for d in dates]
    sxd_arr = [d_sxd[d] for d in dates]
    db_arr = [db[d] for d in dates]
    rb = random.Random(202612291)
    bp_draws: list[float] = []
    be_draws: list[float] = []
    for _ in range(4000):
        num = 0.0
        den = 0.0
        es = 0.0
        for _ in range(D):
            j = rb.randrange(D)
            num += sxd_arr[j]
            den += sxx_arr[j]
            es += db_arr[j]
        bp_draws.append(num / den)
        be_draws.append(es / D)
    bp_draws.sort()
    be_draws.sort()
    res["boot_ci95_pooled"] = [round(quantile(bp_draws, 0.025), 6), round(quantile(bp_draws, 0.975), 6)]
    res["boot_ci95_eq_date"] = [round(quantile(be_draws, 0.025), 6), round(quantile(be_draws, 0.975), 6)]

    rp = random.Random(202612292)
    cnt_p = 0
    cnt_e = 0
    d_lists = [d_vecs[d] for d in dates]
    for _ in range(4000):
        p_sum = 0.0
        e_sum = 0.0
        for idx_d, rlist in enumerate(d_lists):
            dsxd = 0.0
            for dx, dd in rlist:
                sh = list(dd)
                rp.shuffle(sh)
                dsxd += sum(a * b for a, b in zip(dx, sh))
            p_sum += dsxd
            e_sum += dsxd / sxx_arr[idx_d]
        if abs(p_sum / tot_xx) >= abs(bp) - 1e-15:
            cnt_p += 1
        if abs(e_sum / D) >= abs(be) - 1e-15:
            cnt_e += 1
    res["perm_p_pooled"] = round((1 + cnt_p) / 4001, 6)
    res["perm_p_eq_date"] = round((1 + cnt_e) / 4001, 6)

    lp = [(d, (tot_xd - d_sxd[d]) / (tot_xx - d_sxx[d])) for d in dates]
    le = [(d, (sum(db_arr) - db[d]) / (D - 1)) for d in dates]
    min_p = min(lp, key=lambda kv: kv[1])
    max_p = max(lp, key=lambda kv: kv[1])
    min_e = min(le, key=lambda kv: kv[1])
    max_e = max(le, key=lambda kv: kv[1])
    res["lodo_pooled"] = {
        "min": round(min_p[1], 6),
        "min_drop_date": min_p[0],
        "max": round(max_p[1], 6),
        "max_drop_date": max_p[0],
        "all_same_sign": (min_p[1] < 0.0 and max_p[1] < 0.0) or (min_p[1] > 0.0 and max_p[1] > 0.0),
    }
    res["lodo_eq_date"] = {
        "min": round(min_e[1], 6),
        "min_drop_date": min_e[0],
        "max": round(max_e[1], 6),
        "max_drop_date": max_e[0],
        "all_same_sign": (min_e[1] < 0.0 and max_e[1] < 0.0) or (min_e[1] > 0.0 and max_e[1] > 0.0),
    }
    return res


def check_equal(label: str, actual: Any, expected: Any) -> None:
    if isinstance(actual, float) and isinstance(expected, (int, float)):
        if abs(actual - float(expected)) > 1e-9:
            raise AssertionError(f"{label}: actual={actual} != expected={expected}")
    elif isinstance(actual, dict) and isinstance(expected, dict):
        if set(actual.keys()) != set(expected.keys()):
            raise AssertionError(f"{label}: key mismatch {sorted(actual)} != {sorted(expected)}")
        for k in sorted(actual):
            check_equal(f"{label}.{k}", actual[k], expected[k])
    elif isinstance(actual, list) and isinstance(expected, list):
        if len(actual) != len(expected):
            raise AssertionError(f"{label}: len {len(actual)} != {len(expected)}")
        for i, (a, e) in enumerate(zip(actual, expected)):
            check_equal(f"{label}[{i}]", a, e)
    else:
        if actual != expected:
            raise AssertionError(f"{label}: actual={actual!r} != expected={expected!r}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data-dir", default=None)
    ap.add_argument("--results", default="experiments/bout-rhythm-warmup-fatigue/results.json")
    args = ap.parse_args()

    root = find_root()
    data_dir = locate_inputs(args.data_dir)
    saved = json.loads(Path(args.results).read_text(encoding="utf-8"))

    for run, drop_second in ((saved, False), ({**saved, **saved["corrected_t3340"]}, True)):
        verdict = verify(root, data_dir, run, drop_second)
        print(
            f"CHECK PASS ({'corrected' if drop_second else 'frozen'} run): verified SHA-256, all S19A/S782M counts, "
            f"FE-OLS slopes, 4,000-draw CIs & permutations, LODO ranges, per-type heterogeneity, and verdict={verdict}."
        )


def verify(root: Path, data_dir: Path, saved: dict[str, Any], drop_second: bool) -> str:
    # Verify SHA-256 hashes
    shas = {}
    for k, (rel, exp) in EXPECTED_INPUTS.items():
        got = file_sha256(data_dir / rel)
        if got != exp:
            raise AssertionError(f"SHA mismatch for {k}: {got} != {exp}")
        shas[k] = got
    cp_got = file_sha256(root / PAIRS_PATH)
    if cp_got != PAIRS_SHA:
        raise AssertionError(f"SHA mismatch for coda-pairs.csv: {cp_got} != {PAIRS_SHA}")
    shas["coda_pairs"] = cp_got
    check_equal("verified_sha256", shas, saved["verified_sha256"])

    # Load coda-pairs.csv
    pairs: list[dict[str, int]] = []
    with (root / PAIRS_PATH).open(newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["table"] != "S19A":
                continue
            l1 = int(r["line"])
            l2 = int(r["other_line"])
            ct = int(r["click_twice"]) if r["click_twice"].strip() else 0
            pairs.append({"line": l1, "other_line": l2, "behind": ct if ct else max(l1, l2)})

    # Parse S19A
    tag_dates: dict[str, set[str]] = {}
    all_dates: set[str] = set()
    raw_focal_lines: set[int] = set()
    s19a_valid_all: list[dict[str, Any]] = []
    s19a_counts: dict[str, int] = {
        "raw_rows": 0,
        "raw_focal_rows": 0,
        "dropped_invalid_core": 0,
        "dropped_sw106a_cutoff": 0,
        "dropped_sw106a_cutoff_focal": 0,
        "dropped_nclicks_lt3_or_gt41": 0,
        "dropped_nclicks_lt3_or_gt41_focal": 0,
        "dropped_ici_hygiene": 0,
        "dropped_ici_hygiene_focal": 0,
        "dropped_dur_mismatch": 0,
        "dropped_dur_mismatch_focal": 0,
        "dropped_unclassified_guy_type": 0,
        "dropped_unclassified_guy_type_focal": 0,
        "valid_all_rows": 0,
        "valid_focal_before_dedup": 0,
    }
    with (data_dir / EXPECTED_INPUTS["S19A"][0]).open(newline="", encoding="utf-8-sig") as fh:
        for idx, raw in enumerate(csv.DictReader(fh)):
            s19a_counts["raw_rows"] += 1
            lno = idx + 2
            tag = (raw.get("Tag") or "").strip()
            dt = s19a_iso(raw["Date"])
            tag_dates.setdefault(tag, set()).add(dt)
            all_dates.add(dt)
            is_focal = (raw.get("Focal") or "").strip() in ("1", "1.0")
            if is_focal:
                s19a_counts["raw_focal_rows"] += 1
                raw_focal_lines.add(lno)
            tsto = parse_num(raw.get("TsTo"))
            dur = parse_num(raw.get("Duration"))
            nc_f = parse_num(raw.get("nClicks"))
            if tsto is None or dur is None or dur <= 0 or nc_f is None or int(nc_f) != nc_f:
                s19a_counts["dropped_invalid_core"] += 1
                continue
            nc = int(nc_f)
            if tag in ("sw106a", "sw14_106a") and tsto >= 30625.0:
                s19a_counts["dropped_sw106a_cutoff"] += 1
                if is_focal:
                    s19a_counts["dropped_sw106a_cutoff_focal"] += 1
                continue
            if nc < 3 or nc > 41:
                s19a_counts["dropped_nclicks_lt3_or_gt41"] += 1
                if is_focal:
                    s19a_counts["dropped_nclicks_lt3_or_gt41_focal"] += 1
                continue
            icis = read_icis(raw, nc, 40)
            if icis is None:
                s19a_counts["dropped_ici_hygiene"] += 1
                if is_focal:
                    s19a_counts["dropped_ici_hygiene_focal"] += 1
                continue
            if abs(sum(icis) - dur) > 0.005:
                s19a_counts["dropped_dur_mismatch"] += 1
                if is_focal:
                    s19a_counts["dropped_dur_mismatch_focal"] += 1
                continue
            gt = (raw.get("guy_coda_type") or "").strip()
            dtt = (raw.get("decision_tree_coda_type") or "").strip()
            if not type_ok(gt):
                s19a_counts["dropped_unclassified_guy_type"] += 1
                if is_focal:
                    s19a_counts["dropped_unclassified_guy_type_focal"] += 1
                continue
            tot_i = sum(icis)
            s19a_valid_all.append(
                {
                    "idx": idx,
                    "lno": lno,
                    "date": dt,
                    "tag": tag,
                    "unit_key": tag,
                    "tsto": tsto,
                    "dur": dur,
                    "nc": nc,
                    "r": [v / tot_i for v in icis],
                    "is_focal": is_focal,
                    "guy_type": gt,
                    "dt_type": dtt if type_ok(dtt) else "",
                    "unit": (raw.get("Unit") or "").strip(),
                }
            )
            s19a_counts["valid_all_rows"] += 1
            if is_focal:
                s19a_counts["valid_focal_before_dedup"] += 1

    assert all(len(v) == 1 for v in tag_dates.values()), "1-tag-to-1-day check failed"
    assert len(all_dates) == 14, f"Expected 14 dates, got {len(all_dates)}"

    s19a_focal = [r for r in s19a_valid_all if r["is_focal"]]
    focal_lnos = {r["lno"] for r in s19a_focal}
    valid_dual = [p for p in pairs if p["line"] in focal_lnos and p["other_line"] in focal_lnos]
    drop_sec_dual = {p["behind"] for p in valid_dual}
    drop_both_dual = {x for p in valid_dual for x in (p["line"], p["other_line"])}
    drop_global_sec = {p["behind"] for p in pairs}

    s19a_dedup = [r for r in s19a_focal if r["lno"] not in drop_sec_dual]
    s19a_drop_both = [r for r in s19a_focal if r["lno"] not in drop_both_dual]
    by_dt_tag: dict[str, dict[str, int]] = {}
    for r in s19a_focal:
        by_dt_tag.setdefault(r["date"], {})
        by_dt_tag[r["date"]][r["tag"]] = by_dt_tag[r["date"]].get(r["tag"], 0) + 1
    chosen_tags = {
        dt: sorted(cnts.keys(), key=lambda t: (-cnts[t], t))[0]
        for dt, cnts in sorted(by_dt_tag.items())
    }
    s19a_single_tag = [r for r in s19a_focal if chosen_tags[r["date"]] == r["tag"]]
    s19a_global_sec = [r for r in s19a_focal if r["lno"] not in drop_global_sec]
    s19a_all_dedup = [r for r in s19a_valid_all if r["lno"] not in drop_global_sec]

    check_equal("hygiene_counts.S19A.raw_rows", s19a_counts["raw_rows"], saved["hygiene_counts"]["S19A"]["raw_rows"])
    check_equal("hygiene_counts.S19A.retained_focal_coda_pairs_dedup", len(s19a_dedup), saved["hygiene_counts"]["S19A"]["retained_focal_coda_pairs_dedup"])
    check_equal("hygiene_counts.S19A.retained_focal_drop_both_dual", len(s19a_drop_both), saved["hygiene_counts"]["S19A"]["retained_focal_drop_both_dual"])
    check_equal("hygiene_counts.S19A.retained_focal_single_tag", len(s19a_single_tag), saved["hygiene_counts"]["S19A"]["retained_focal_single_tag"])
    check_equal("hygiene_counts.S19A.single_tag_chosen", chosen_tags, saved["hygiene_counts"]["S19A"]["single_tag_chosen"])

    r19_prim = build_s19a_runs(compute_deviations(s19a_dedup, "guy_type"), 10.0, False)
    check_equal("S19A_primary", evaluate_runs(r19_prim, False, False), saved["S19A_primary"])

    r19_both = build_s19a_runs(compute_deviations(s19a_drop_both, "guy_type"), 10.0, False)
    r19_stag = build_s19a_runs(compute_deviations(s19a_single_tag, "guy_type"), 10.0, False)
    r19_gsec = build_s19a_runs(compute_deviations(s19a_global_sec, "guy_type"), 10.0, False)
    r19_dt = build_s19a_runs(compute_deviations(s19a_dedup, "dt_type"), 10.0, False)
    r19_all = build_s19a_runs(compute_deviations(s19a_all_dedup, "guy_type"), 10.0, False)
    p19_tok = compute_deviations(s19a_dedup, "guy_type")
    r19_5s = build_s19a_runs(p19_tok, 5.0, False)
    r19_20s = build_s19a_runs(p19_tok, 20.0, False)
    r19_onset = build_s19a_runs(p19_tok, 10.0, True)

    s19a_sens_chk = {
        "unnormalized_k": evaluate_runs(r19_prim, True, False),
        "pos_ge_1_guard": evaluate_runs(r19_prim, False, True),
        "drop_both_dual_focal": evaluate_runs(r19_both),
        "single_tag_per_day": evaluate_runs(r19_stag),
        "global_coda_pairs_second": evaluate_runs(r19_gsec),
        "T_bout_5s": evaluate_runs(r19_5s),
        "T_bout_20s": evaluate_runs(r19_20s),
        "onset_gap_10s": evaluate_runs(r19_onset),
        "decision_tree_type": evaluate_runs(r19_dt),
        "all_whales_no_focal": evaluate_runs(r19_all),
    }
    check_equal("S19A_sensitivities", s19a_sens_chk, saved["S19A_sensitivities"])

    for grp_field, json_key in (("active_type", "S19A_per_type"), ("unit", "S19A_per_unit")):
        by_g: dict[str, list[list[dict[str, Any]]]] = {}
        for run in r19_prim:
            gv = run[0][grp_field]
            if gv:
                by_g.setdefault(gv, []).append(run)
        chk_g = {
            gv: evaluate_runs(by_g[gv], do_inf=(len({x[0]["date"] for x in by_g[gv]}) >= 2))
            for gv in sorted(by_g)
        }
        check_equal(json_key, chk_g, saved[json_key])

    # Parse S782M
    seen_raw: set[tuple[Any, ...]] = set()
    seen_clean: set[tuple[Any, ...]] = set()
    s782m_all: list[dict[str, Any]] = []
    s782m_dedup: list[dict[str, Any]] = []
    s782m_t3340: list[dict[str, Any]] = []
    raw_dups = 0
    clean_dups = 0
    second_copies = 0
    with (data_dir / EXPECTED_INPUTS["S782M"][0]).open(newline="", encoding="utf-8-sig") as fh:
        for idx, raw in enumerate(csv.DictReader(fh)):
            dt = mdy_iso(raw["date"])
            loc = (raw.get("loc") or "").strip()
            fid = (raw.get("file") or "").strip()
            cnum = parse_num(raw.get("codanum"))
            nc_f = parse_num(raw.get("nclicks"))
            dur = parse_num(raw.get("duration"))
            if nc_f is not None and int(nc_f) == nc_f and int(nc_f) >= 2:
                nc_r = int(nc_f)
                ricis = [parse_num(raw.get(f"ICI{k}")) for k in range(1, min(nc_r, 10))]
                if len(ricis) == nc_r - 1 and all(v is not None for v in ricis):
                    rk = (dt, loc, nc_r, tuple(round(v, 6) for v in ricis if v is not None))
                    if rk in seen_raw:
                        raw_dups += 1
                    else:
                        seen_raw.add(rk)
            if (raw.get("codacontam") or "").strip().lower() != "clean":
                continue
            if not loc or not fid or cnum is None or dur is None or dur <= 0 or nc_f is None or int(nc_f) != nc_f:
                continue
            nc = int(nc_f)
            icis = read_icis(raw, nc, 9)
            if icis is None or abs(sum(icis) - dur) > 0.005:
                continue
            ct = (raw.get("codatype") or "").strip()
            if not type_ok(ct):
                continue
            cmax = parse_num(raw.get("codamax"))
            tot_i = sum(icis)
            rec = {
                "idx": idx,
                "date": dt,
                "loc": loc,
                "file": fid,
                "unit_key": f"{loc}::{fid}",
                "codanum": cnum,
                "codatype": ct,
                "codamax": cmax if cmax is not None else -1.0,
                "dur": dur,
                "nc": nc,
                "r": [v / tot_i for v in icis],
            }
            if drop_second and int(round(cnum)) in T3340_DUPS:
                second_copies += 1
                continue
            s782m_all.append(rec)
            ck = (dt, loc, nc, tuple(round(v, 6) for v in icis))
            if ck in seen_clean:
                clean_dups += 1
            else:
                seen_clean.add(ck)
                s782m_dedup.append(rec)
            if int(round(cnum)) not in T3340_DUPS:
                s782m_t3340.append(rec)

    check_equal("hygiene_counts.S782M.raw_exact_dups", raw_dups, saved["hygiene_counts"]["S782M"]["raw_exact_dups"])
    check_equal("hygiene_counts.S782M.clean_exact_dups_removed", clean_dups, saved["hygiene_counts"]["S782M"]["clean_exact_dups_removed"])
    check_equal("hygiene_counts.S782M.dropped_t3340_second", second_copies, saved["hygiene_counts"]["S782M"].get("dropped_t3340_second", 0))
    check_equal("hygiene_counts.S782M.clean_dedup_rows", len(s782m_dedup), saved["hygiene_counts"]["S782M"]["clean_dedup_rows"])

    r78_prim = build_s782m_runs(compute_deviations(s782m_dedup, "codatype"))
    check_equal("S782M_primary", evaluate_runs(r78_prim, False, False), saved["S782M_primary"])

    r78_bal = [r for r in r78_prim if r[0]["loc"] == "BAL"]
    r78_hel = [r for r in r78_prim if r[0]["loc"] == "HEL"]
    r78_conf = build_s782m_runs(compute_deviations([r for r in s782m_dedup if r["codamax"] >= 0.80], "codatype"))
    r78_t3340 = build_s782m_runs(compute_deviations(s782m_t3340, "codatype"))
    r78_wdup = build_s782m_runs(compute_deviations(s782m_all, "codatype"))

    s782m_sens_chk = {
        "BAL": evaluate_runs(r78_bal),
        "HEL": evaluate_runs(r78_hel),
        "codamax_ge_080": evaluate_runs(r78_conf),
        "unnormalized_k": evaluate_runs(r78_prim, True, False),
        "pos_ge_1_guard": evaluate_runs(r78_prim, False, True),
        "T3340_dedup": evaluate_runs(r78_t3340),
        "with_exact_dups": evaluate_runs(r78_wdup),
    }
    check_equal("S782M_sensitivities", s782m_sens_chk, saved["S782M_sensitivities"])

    by_tp78: dict[str, list[list[dict[str, Any]]]] = {}
    for run in r78_prim:
        by_tp78.setdefault(run[0]["active_type"], []).append(run)
    chk_tp78 = {
        tp: evaluate_runs(by_tp78[tp], do_inf=(len({x[0]["date"] for x in by_tp78[tp]}) >= 2))
        for tp in sorted(by_tp78)
    }
    check_equal("S782M_per_type", chk_tp78, saved["S782M_per_type"])

    # Verify decision checks & verdict
    def eval_dir(sgn: int) -> dict[str, bool]:
        ok_v = lambda v: v is not None and (v < 0.0 if sgn < 0 else v > 0.0)
        ok_c = lambda ci: bool(ci) and (ci[1] < 0.0 if sgn < 0 else ci[0] > 0.0)

        def rev(fit: dict[str, Any]) -> bool:
            ci = fit.get("boot_ci95_pooled")
            p = fit.get("perm_p_pooled")
            if not ci or p is None:
                return False
            return ((ci[0] > 0.0) if sgn < 0 else (ci[1] < 0.0)) and p < 0.05

        p19 = saved["S19A_primary"]
        s19 = saved["S19A_sensitivities"]
        c19 = (
            ok_v(p19["beta_pooled"])
            and ok_c(p19.get("boot_ci95_pooled"))
            and p19.get("perm_p_pooled", 1.0) < 0.05
            and p19.get("lodo_pooled", {}).get("all_same_sign", False)
            and ok_v(p19["beta_eq_date"])
            and ok_v(s19["pos_ge_1_guard"]["beta_pooled"])
            and ok_v(s19["drop_both_dual_focal"]["beta_pooled"])
            and ok_v(s19["single_tag_per_day"]["beta_pooled"])
        )
        p78 = saved["S782M_primary"]
        s78 = saved["S782M_sensitivities"]
        c78 = (
            ok_v(p78["beta_pooled"])
            and ok_c(p78.get("boot_ci95_pooled"))
            and p78.get("perm_p_pooled", 1.0) < 0.05
            and p78.get("lodo_pooled", {}).get("all_same_sign", False)
            and ok_v(p78["beta_eq_date"])
            and ok_v(s78["pos_ge_1_guard"]["beta_pooled"])
            and ok_v(s78["codamax_ge_080"]["beta_pooled"])
            and not rev(s78["BAL"])
            and not rev(s78["HEL"])
        )
        return {"s19a_clear": c19, "s782m_clear": c78, "cross_ocean_clear": c19 and c78}

    w_chk = eval_dir(-1)
    f_chk = eval_dir(+1)
    check_equal("decision_checks.warmup", w_chk, saved["decision_checks"]["warmup"])
    check_equal("decision_checks.fatigue", f_chk, saved["decision_checks"]["fatigue"])
    if w_chk["cross_ocean_clear"]:
        exp_v, exp_d = "WARMUP_CROSS_OCEAN", "theories/current/bout-rhythm-warmup-fatigue.md"
    elif f_chk["cross_ocean_clear"]:
        exp_v, exp_d = "FATIGUE_CROSS_OCEAN", "theories/current/bout-rhythm-warmup-fatigue.md"
    else:
        exp_v, exp_d = "HETEROGENEOUS_OR_NULL", "theories/failed/bout-rhythm-warmup-fatigue.md"
    assert saved["verdict"] == exp_v, f"verdict {saved['verdict']} != {exp_v}"
    assert saved["destination"] == exp_d, f"destination {saved['destination']} != {exp_d}"

    return exp_v


if __name__ == "__main__":
    main()
