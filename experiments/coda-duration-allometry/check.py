#!/usr/bin/env python3
"""Independent stdlib-only verifier for experiments/coda-duration-allometry/results.json.

Zero imports from score.py. Independently re-hashes all 5 CSVs and tools/coda-pairs.csv,
re-applies all hygiene/dedup filters, and verifies every number, CI, p-value, RE rollup,
sensitivity, and verdict in results.json.
"""

from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import itertools
import json
import math
import os
import random
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

TOL = 1e-11

EXPECTED_HASHES = {
    "S02": ("S02/pacific_coda_data.csv", "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"),
    "S782M": ("S782M/data_MedSpermWhales_AnalysedCodas.csv", "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"),
    "S01": ("S01/DominicaCodas.csv", "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"),
    "S03": ("S03/codasp.galapagos.20260423.csv", "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"),
    "S19A": ("S19A/dswp-2014-2016-retagged-maor-2025.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"),
}
PAIRS_SHA = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"

PRIMARY_12 = [
    "S02_FP", "S02_PALI", "S02_PO", "S02_REG", "S02_RI", "S02_SH", "S02_SI",
    "S782M_BAL", "S782M_HEL", "S01_EC1", "S01_EC2", "S03_GAL2023",
]
COHORT_IDX = {
    **{c: i for i, c in enumerate(PRIMARY_12)},
    "S19A_FOCAL": 12,
    "S19A_FOCAL_DROP_BOTH_DUAL": 13,
    "S19A_FOCAL_DROP_ALL_PAIRED": 14,
}
S02_CLANS = ("FP", "PALI", "PO", "REG", "RI", "SH", "SI")
S782M_T3340 = {
    *range(135, 149), 278, 279, 1029, 1030, *range(1032, 1039),
    2976, 3090, 3091, 3092, 3095, 3096, 5917, 6101,
}
HEBREW_MONTH = {
    "ינואר": 1, "פברואר": 2, "מרץ": 3, "אפריל": 4, "מאי": 5, "יוני": 6,
    "יולי": 7, "אוגוסט": 8, "ספטמבר": 9, "אוקטובר": 10, "נובמבר": 11, "דצמבר": 12,
}


def approx_eq(a: Any, b: Any, label: str) -> None:
    if isinstance(a, bool) or isinstance(b, bool):
        assert a is b, f"{label}: expected {b}, got {a}"
        return
    if isinstance(a, (int, str, type(None))) and isinstance(b, (int, str, type(None))):
        assert a == b, f"{label}: expected {b!r}, got {a!r}"
        return
    if isinstance(a, list) and isinstance(b, list):
        assert len(a) == len(b), f"{label}: len {len(a)} != {len(b)}"
        for idx, (x, y) in enumerate(zip(a, b)):
            approx_eq(x, y, f"{label}[{idx}]")
        return
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        diff = abs(float(a) - float(b))
        scale = max(1.0, abs(float(a)), abs(float(b)))
        assert diff <= TOL * scale, f"{label}: {a} != {b} (diff={diff})"
        return
    assert a == b, f"{label}: {a!r} != {b!r}"


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def to_float(val: str | None) -> float | None:
    s = (val or "").strip()
    if not s or s.lower() in {"na", "#n/a", "nan", "none"}:
        return None
    try:
        x = float(s)
        return x if math.isfinite(x) else None
    except ValueError:
        return None


def to_int(val: str | None) -> int | None:
    x = to_float(val)
    if x is None or abs(x - round(x)) > 1e-9:
        return None
    return int(round(x))


def read_icis(row: dict[str, str], n: int, max_k: int) -> tuple[float, ...] | None:
    out: list[float] = []
    for k in range(1, n):
        v = to_float(row.get(f"ICI{k}"))
        if v is None or v < 0.015:
            return None
        out.append(v)
    for k in range(n, max_k + 1):
        raw = (row.get(f"ICI{k}") or "").strip()
        if raw:
            v = to_float(raw)
            if v is None or v != 0.0:
                return None
    return tuple(out)


def parse_dmy(raw: str | None, hebrew: bool = False) -> datetime.date | None:
    s = (raw or "").strip()
    if hebrew:
        for tok, num in HEBREW_MONTH.items():
            if tok in s:
                s = s.replace(tok, f"{num:02d}")
    m = re.fullmatch(r"(\d{1,2})[/-](\d{1,2})[/-](\d{4})", s)
    if not m:
        return None
    try:
        return datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
    except ValueError:
        return None


def quant(sorted_x: list[float], p: float) -> float:
    idx = p * (len(sorted_x) - 1)
    lo = math.floor(idx)
    hi = math.ceil(idx)
    if lo == hi:
        return sorted_x[lo]
    return sorted_x[lo] * (1.0 - (idx - lo)) + sorted_x[hi] * (idx - lo)


def indep_score_cohort(rows: list[dict[str, Any]], cid: int, seed: int, b_boot: int, b_perm: int) -> dict[str, Any]:
    by_d: dict[str, list[tuple[float, float, int]]] = defaultdict(list)
    nc_hist: Counter[int] = Counter()
    for r in rows:
        n = r["n"]
        by_d[r["date"]].append((math.log(n - 1), math.log(r["dur"]), n))
        nc_hist[n] += 1

    dates = sorted(by_d)
    per_date = []
    for d in dates:
        pts = by_d[d]
        m = len(pts)
        mx = sum(p[0] for p in pts) / m
        my = sum(p[1] for p in pts) / m
        w = sum((p[0] - mx) ** 2 for p in pts)
        s = sum((p[0] - mx) * (p[1] - my) for p in pts)
        yss = sum((p[1] - my) ** 2 for p in pts)
        per_date.append((d, w, s, s - w, yss, m))

    eff = [t for t in per_date if t[1] > 0.0]
    tw = sum(t[1] for t in eff)
    ts = sum(t[2] for t in eff)
    td = ts - tw
    tyss = sum(t[4] for t in eff)
    n_eff = len(eff)
    if tw <= 0.0 or n_eff == 0:
        return {
            "n_codas": len(rows),
            "n_dates": len(dates),
            "n_eff_dates": n_eff,
            "n_codas_eff": sum(t[5] for t in eff),
            "n_by_click_count": {str(k): nc_hist.get(k, 0) for k in range(4, 11)},
            "alpha": None,
            "delta": None,
            "se_boot": None,
            "boot_ci95_alpha": None,
            "boot_ci95_delta": None,
            "p_flip": None,
            "status": "UNDERPOWERED",
        }
    alpha = ts / tw
    delta = alpha - 1.0
    r2 = (ts * ts) / (tw * tyss)
    eq_mean = sum(t[2] / t[1] for t in eff) / n_eff
    frac_sub = sum(1 for t in eff if (t[2] / t[1]) < 1.0) / n_eff

    rng_b = random.Random(seed + cid)
    draws = []
    skipped = 0
    nd = len(dates)
    for _ in range(b_boot):
        bw = 0.0
        bs = 0.0
        for _ in range(nd):
            _, wd, sd, _, _, _ = per_date[rng_b.randrange(nd)]
            bw += wd
            bs += sd
        if bw > 0.0:
            draws.append(bs / bw)
        else:
            skipped += 1
    draws.sort()
    ci_lo, ci_hi = quant(draws, 0.025), quant(draws, 0.975)
    m_b = sum(draws) / len(draws)
    se = math.sqrt(sum((v - m_b) ** 2 for v in draws) / (len(draws) - 1))

    deltas = [t[3] for t in eff]
    obs_abs = abs(sum(deltas))
    n_eff = len(eff)
    if n_eff <= 18:
        mode = "exact"
        n_flips = 1 << n_eff
        ge = 0
        for signs in itertools.product((-1.0, 1.0), repeat=n_eff):
            val = abs(sum(sgn * dl for sgn, dl in zip(signs, deltas)))
            if val >= obs_abs - 1e-12:
                ge += 1
        p_flip = ge / n_flips
    else:
        mode = "sampled"
        n_flips = b_perm
        rng_f = random.Random(seed + 1000 + cid)
        ge = 0
        for _ in range(b_perm):
            val = abs(sum(dl if rng_f.getrandbits(1) else -dl for dl in deltas))
            if val >= obs_abs - 1e-12:
                ge += 1
        p_flip = (1 + ge) / (b_perm + 1)

    lodo = [(d, (ts - w_s[1]) / (tw - w_s[0])) for d, *w_s in [(t[0], t[1], t[2]) for t in eff]]
    lodo_min = min(a for _, a in lodo)
    lodo_max = max(a for _, a in lodo)
    if delta < 0.0:
        c_date, c_alpha = max(lodo, key=lambda x: x[1])
        preserves = all(a < 1.0 for _, a in lodo)
    else:
        c_date, c_alpha = min(lodo, key=lambda x: x[1])
        preserves = all(a > 1.0 for _, a in lodo)

    top_t = max(eff, key=lambda t: t[1])
    return {
        "n_codas": len(rows),
        "n_dates": nd,
        "n_eff_dates": n_eff,
        "n_codas_eff": sum(t[5] for t in eff),
        "n_by_click_count": {str(k): nc_hist.get(k, 0) for k in range(4, 11)},
        "alpha": alpha,
        "delta": delta,
        "eqdate_mean_alpha": eq_mean,
        "frac_dates_sublinear": frac_sub,
        "r2_within": r2,
        "total_w": tw,
        "total_s": ts,
        "total_delta": td,
        "se_boot": se,
        "boot_ci95_alpha": [ci_lo, ci_hi],
        "boot_ci95_delta": [ci_lo - 1.0, ci_hi - 1.0],
        "boot_skipped": skipped,
        "sign_flip_mode": mode,
        "n_sign_flips": n_flips,
        "sign_flip_ge_count": ge,
        "p_flip": p_flip,
        "lodo_alpha_range": [lodo_min, lodo_max],
        "lodo_delta_range": [lodo_min - 1.0, lodo_max - 1.0],
        "lodo_closest_to_1_date": c_date,
        "lodo_closest_to_1_alpha": c_alpha,
        "lodo_preserves_sign": preserves,
        "top_w_date": top_t[0],
        "top_w_share": top_t[1] / tw,
        "top_w_codas": top_t[5],
        "status": "OK" if (n_eff >= 3 and se > 0.0) else "UNDERPOWERED",
    }


def indep_dl(items: list[tuple[str, float, float]]) -> dict[str, Any]:
    k = len(items)
    ws = [1.0 / (se * se) for _, _, se in items]
    sw = sum(ws)
    sw2 = sum(w * w for w in ws)
    fe = sum(w * d for w, (_, d, _) in zip(ws, items)) / sw
    q = sum(w * (d - fe) ** 2 for w, (_, d, _) in zip(ws, items))
    df = k - 1
    i2 = max(0.0, (q - df) / q) * 100.0 if q > 0.0 else 0.0
    tau2 = max(0.0, (q - df) / (sw - sw2 / sw))
    wre = [1.0 / (se * se + tau2) for _, _, se in items]
    swre = sum(wre)
    d_re = sum(w * d for w, (_, d, _) in zip(wre, items)) / swre
    se_re = 1.0 / math.sqrt(swre)
    z = d_re / se_re
    p = math.erfc(abs(z) / math.sqrt(2.0))
    return {
        "k": k,
        "delta_fe": fe,
        "alpha_fe": 1.0 + fe,
        "q_stat": q,
        "df": df,
        "i2_pct": i2,
        "tau2": tau2,
        "delta_re": d_re,
        "alpha_re": 1.0 + d_re,
        "se_re": se_re,
        "ci95_delta": [d_re - 1.96 * se_re, d_re + 1.96 * se_re],
        "ci95_alpha": [1.0 + d_re - 1.96 * se_re, 1.0 + d_re + 1.96 * se_re],
        "z_re": z,
        "p_re": p,
        "weights_pct": {name: 100.0 * w / swre for (name, _, _), w in zip(items, wre)},
    }


def check_cohort_dict(got: dict[str, Any], exp: dict[str, Any], label: str) -> None:
    for key, val in got.items():
        assert key in exp, f"{label}: missing key {key}"
        approx_eq(val, exp[key], f"{label}.{key}")


def check_meta_dict(cohort_map: dict[str, dict[str, Any]], names: list[str], exp: dict[str, Any], label: str) -> None:
    items = [(c, cohort_map[c]["delta"], cohort_map[c]["se_boot"]) for c in names if cohort_map[c]["status"] == "OK"]
    got = indep_dl(items)
    for k in ("k", "delta_fe", "alpha_fe", "q_stat", "df", "i2_pct", "tau2", "delta_re", "alpha_re", "se_re", "ci95_delta", "ci95_alpha", "z_re", "p_re"):
        approx_eq(got[k], exp[k], f"{label}.{k}")
    for c in exp["cohorts"]:
        approx_eq(got["weights_pct"][c], exp["weights_pct"][c], f"{label}.weights_pct.{c}")
    for i, entry in enumerate(exp["loco"]):
        sub = [it for it in items if it[0] != entry["omitted"]]
        sub_dl = indep_dl(sub)
        approx_eq(sub_dl["delta_re"], entry["delta_re"], f"{label}.loco[{i}].delta_re")
        approx_eq(sub_dl["alpha_re"], entry["alpha_re"], f"{label}.loco[{i}].alpha_re")
        approx_eq(sub_dl["p_re"], entry["p_re"], f"{label}.loco[{i}].p_re")
        approx_eq(sub_dl["i2_pct"], entry["i2_pct"], f"{label}.loco[{i}].i2_pct")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data-dir", type=Path, default=Path(os.environ.get("WHALES_DATA_DIR", str(Path.home() / "whales2human-inputs"))))
    ap.add_argument("--pairs-csv", type=Path, default=Path(__file__).resolve().parents[2] / "tools" / "coda-pairs.csv")
    ap.add_argument("--results", type=Path, default=Path(__file__).resolve().with_name("results.json"))
    args = ap.parse_args()

    res = json.loads(args.results.read_text(encoding="utf-8"))
    seed = res["seed"]
    b_boot = res["boot_draws"]
    b_perm = res["perm_draws"]

    # 1. Verify SHA-256 digests
    for key, (rel, expected_sha) in EXPECTED_HASHES.items():
        actual_sha = file_sha256(args.data_dir / rel)
        assert actual_sha == expected_sha, f"SHA mismatch {key}"
        assert res["inputs"][key]["sha256"] == actual_sha
    assert file_sha256(args.pairs_csv) == PAIRS_SHA
    assert res["pairs_register"]["sha256"] == PAIRS_SHA

    # 2. Load pairs
    s01_second: set[int] = set()
    s19a_second: set[int] = set()
    s19a_pairs: list[tuple[int, int]] = []
    with args.pairs_csv.open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            tbl = r["table"].strip()
            l1, l2 = int(r["line"]), int(r["other_line"])
            ct = int(r["click_twice"] or 0)
            b = ct if ct else max(l1, l2)
            if tbl == "DominicaCodas":
                s01_second.add(b)
            elif tbl == "S19A":
                s19a_second.add(b)
                s19a_pairs.append((l1, l2))

    data: dict[str, list[dict[str, Any]]] = defaultdict(list)
    hyg: dict[str, Counter[str]] = defaultdict(Counter)

    # S02
    seen: set[tuple[Any, ...]] = set()
    with (args.data_dir / EXPECTED_HASHES["S02"][0]).open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            hyg["S02"]["raw_rows"] += 1
            clan = (r.get("clan_name") or "").strip()
            if clan not in S02_CLANS:
                hyg["S02"]["drop_clan"] += 1
                continue
            ds = (r.get("date") or "").strip()
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", ds):
                hyg["S02"]["drop_date"] += 1
                continue
            try:
                d = datetime.date.fromisoformat(ds)
            except ValueError:
                hyg["S02"]["drop_date"] += 1
                continue
            gv = to_int(r.get("grpvar"))
            ct = to_int(r.get("coda_type"))
            cn = (r.get("coda_number") or "").strip()
            if gv is None or ct is None or not cn:
                hyg["S02"]["drop_id"] += 1
                continue
            n = to_int(r.get("nclicks"))
            if n is None or not (4 <= n <= 10):
                hyg["S02"]["drop_n_range"] += 1
                continue
            gaps = read_icis(r, n, 30)
            if gaps is None:
                hyg["S02"]["drop_bad_or_short_ici"] += 1
                continue
            dur = sum(gaps)
            dc = to_float(r.get("duration"))
            if dc is None or dc <= 0.0 or abs(dc - dur) > 0.005:
                hyg["S02"]["drop_dur_mismatch"] += 1
                continue
            key = (d.isoformat(), clan, n, tuple(round(g, 6) for g in gaps))
            if key in seen:
                hyg["S02"]["drop_exact_dup"] += 1
                continue
            seen.add(key)
            hyg["S02"]["kept"] += 1
            coarse = (datetime.date(1992, 6, 1) <= d <= datetime.date(1993, 4, 30)) and all(
                abs(g * 1000.0 - 5.0 * round(g * 1000.0 / 5.0)) < 0.051 for g in gaps
            )
            data[f"S02_{clan}"].append({
                "date": d.isoformat(), "year": d.year, "n": n, "dur": dur,
                "coarse": coarse, "numeric_coda_num": cn.isdigit(),
            })

    # S782M
    seen = set()
    with (args.data_dir / EXPECTED_HASHES["S782M"][0]).open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            hyg["S782M"]["raw_rows"] += 1
            loc = (r.get("loc") or "").strip()
            if loc not in {"BAL", "HEL"}:
                hyg["S782M"]["drop_loc"] += 1
                continue
            if (r.get("codacontam") or "").strip().lower() != "clean":
                hyg["S782M"]["drop_contam"] += 1
                continue
            cnum = to_int(r.get("codanum"))
            if cnum is None:
                hyg["S782M"]["drop_codanum"] += 1
                continue
            y, m, da = to_int(r.get("year")), to_int(r.get("month")), to_int(r.get("day"))
            if y is None or m is None or da is None:
                hyg["S782M"]["drop_date"] += 1
                continue
            try:
                d = datetime.date(y, m, da)
            except ValueError:
                hyg["S782M"]["drop_date"] += 1
                continue
            n = to_int(r.get("nclicks"))
            if n is None or not (4 <= n <= 10):
                hyg["S782M"]["drop_n_range"] += 1
                continue
            gaps = read_icis(r, n, 9)
            if gaps is None:
                hyg["S782M"]["drop_bad_or_short_ici"] += 1
                continue
            dur = sum(gaps)
            dc = to_float(r.get("duration"))
            if dc is None or dc <= 0.0 or abs(dc - dur) > 0.005:
                hyg["S782M"]["drop_dur_mismatch"] += 1
                continue
            key = (d.isoformat(), loc, n, tuple(round(g, 6) for g in gaps))
            if key in seen:
                hyg["S782M"]["drop_exact_dup"] += 1
                continue
            seen.add(key)
            hyg["S782M"]["kept"] += 1
            is_t3340 = cnum in S782M_T3340
            if is_t3340:
                hyg["S782M"]["drop_t3340_second"] += 1
            data[f"S782M_{loc}"].append({
                "date": d.isoformat(), "year": d.year, "n": n, "dur": dur,
                "t3340_second": is_t3340,
            })
    hyg["S782M"]["kept_t3340_dedup"] = hyg["S782M"]["kept"] - hyg["S782M"]["drop_t3340_second"]

    # S01
    seen = set()
    with (args.data_dir / EXPECTED_HASHES["S01"][0]).open("r", encoding="utf-8-sig", newline="") as f:
        for ln, r in enumerate(csv.DictReader(f), 2):
            hyg["S01"]["raw_rows"] += 1
            if ln in s01_second:
                hyg["S01"]["drop_coda_pairs"] += 1
                continue
            clan = (r.get("Clan") or "").strip()
            if clan not in {"EC1", "EC2"}:
                hyg["S01"]["drop_clan"] += 1
                continue
            ct = (r.get("CodaType") or "").strip().lower()
            if ct in {"", "na", "#n/a", "nan", "none", "unk", "noise", "-noise"} or ct.endswith("-noise"):
                hyg["S01"]["drop_noise_or_unclassified"] += 1
                continue
            d = parse_dmy(r.get("Date"), hebrew=False)
            if d is None:
                hyg["S01"]["drop_date"] += 1
                continue
            n = to_int(r.get("nClicks"))
            if n is None or not (4 <= n <= 10):
                hyg["S01"]["drop_n_range"] += 1
                continue
            gaps = read_icis(r, n, 9)
            if gaps is None:
                hyg["S01"]["drop_bad_or_short_ici"] += 1
                continue
            dur = sum(gaps)
            dc = to_float(r.get("Duration"))
            if dc is None or dc <= 0.0 or abs(dc - dur) > 0.005:
                hyg["S01"]["drop_dur_mismatch"] += 1
                continue
            key = (d.isoformat(), clan, n, tuple(round(g, 6) for g in gaps))
            if key in seen:
                hyg["S01"]["drop_exact_dup"] += 1
                continue
            seen.add(key)
            hyg["S01"]["kept"] += 1
            data[f"S01_{clan}"].append({"date": d.isoformat(), "year": d.year, "n": n, "dur": dur})

    # S03
    seen = set()
    with (args.data_dir / EXPECTED_HASHES["S03"][0]).open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            hyg["S03"]["raw_rows"] += 1
            m_d = re.fullmatch(r"(\d{4})(\d{2})(\d{2})", (r.get("date") or "").strip())
            if not m_d:
                hyg["S03"]["drop_date"] += 1
                continue
            d = datetime.date(int(m_d.group(1)), int(m_d.group(2)), int(m_d.group(3)))
            glist: list[float] = []
            blank = bad = False
            for k in range(1, 26):
                raw_v = (r.get(f"ICI{k}") or "").strip()
                if not raw_v:
                    blank = True
                elif blank:
                    bad = True
                    break
                else:
                    v = to_float(raw_v)
                    if v is None or v < 0.015:
                        bad = True
                        break
                    glist.append(v)
            if bad or not glist:
                hyg["S03"]["drop_bad_or_short_ici"] += 1
                continue
            n = len(glist) + 1
            if not (4 <= n <= 10):
                hyg["S03"]["drop_n_range"] += 1
                continue
            gaps = tuple(glist)
            dur = sum(gaps)
            dc = to_float(r.get("codadur"))
            if dc is None or dc <= 0.0 or abs(dc - dur) > 0.005:
                hyg["S03"]["drop_dur_mismatch"] += 1
                continue
            key = (d.isoformat(), "S03_GAL2023", n, tuple(round(g, 6) for g in gaps))
            if key in seen:
                hyg["S03"]["drop_exact_dup"] += 1
                continue
            seen.add(key)
            hyg["S03"]["kept"] += 1
            data["S03_GAL2023"].append({"date": d.isoformat(), "year": d.year, "n": n, "dur": dur})

    # S19A
    with (args.data_dir / EXPECTED_HASHES["S19A"][0]).open("r", encoding="utf-8-sig", newline="") as f:
        s19a_rows = list(enumerate(csv.DictReader(f), 2))
    iso_dates = {parse_dmy(r.get("Date"), hebrew=True).isoformat() for _, r in s19a_rows}
    assert len(iso_dates) == 14
    foc_lines = {ln for ln, r in s19a_rows if to_float(r.get("Focal")) == 1.0}
    dual_lines = {ln for l1, l2 in s19a_pairs if (l1 in foc_lines and l2 in foc_lines) for ln in (l1, l2)}
    all_pair_lines = {ln for l1, l2 in s19a_pairs for ln in (l1, l2)}

    s19a_seen_p: set[tuple[Any, ...]] = set()
    s19a_seen_d: set[tuple[Any, ...]] = set()
    s19a_seen_a: set[tuple[Any, ...]] = set()
    for ln, r in s19a_rows:
        hyg["S19A"]["raw_rows"] += 1
        if to_float(r.get("Focal")) != 1.0:
            hyg["S19A"]["drop_nonfocal"] += 1
            continue
        tsto = to_float(r.get("TsTo"))
        assert tsto is not None
        if (r.get("Tag") or "").strip() == "sw106a" and tsto >= 30625.0:
            hyg["S19A"]["drop_sw106a_post_tagoff"] += 1
            continue
        d = parse_dmy(r.get("Date"), hebrew=True)
        assert d is not None
        n = to_int(r.get("nClicks"))
        if n is None or not (4 <= n <= 10):
            hyg["S19A"]["drop_n_range"] += 1
            continue
        gaps = read_icis(r, n, 40)
        if gaps is None:
            hyg["S19A"]["drop_bad_or_short_ici"] += 1
            continue
        dur = sum(gaps)
        dc = to_float(r.get("Duration"))
        if dc is None or dc <= 0.0 or abs(dc - dur) > 0.005:
            hyg["S19A"]["drop_dur_mismatch"] += 1
            continue
        key = (d.isoformat(), "S19A_FOCAL", n, tuple(round(g, 6) for g in gaps))
        rec = {"date": d.isoformat(), "year": d.year, "n": n, "dur": dur}
        if ln in s19a_second:
            hyg["S19A"]["drop_coda_pairs_second"] += 1
        elif key not in s19a_seen_p:
            s19a_seen_p.add(key)
            hyg["S19A"]["kept_primary"] += 1
            data["S19A_FOCAL"].append(rec)
        if ln in dual_lines:
            hyg["S19A"]["drop_both_dual_focal"] += 1
        elif key not in s19a_seen_d:
            s19a_seen_d.add(key)
            hyg["S19A"]["kept_drop_both_dual"] += 1
            data["S19A_FOCAL_DROP_BOTH_DUAL"].append(rec)
        if ln in all_pair_lines:
            hyg["S19A"]["drop_all_paired"] += 1
        elif key not in s19a_seen_a:
            s19a_seen_a.add(key)
            hyg["S19A"]["kept_drop_all_paired"] += 1
            data["S19A_FOCAL_DROP_ALL_PAIRED"].append(rec)

    # 3. Verify hygiene counts
    for corp in ("S01", "S02", "S03", "S782M", "S19A"):
        for k, v in res["hygiene"][corp].items():
            if k in hyg[corp]:
                assert hyg[corp][k] == v, f"hygiene.{corp}.{k}: {hyg[corp][k]} != {v}"

    # 4. Verify primary 12 cohorts & S19A validation
    prim_computed = {c: indep_score_cohort(data[c], COHORT_IDX[c], seed, b_boot, b_perm) for c in PRIMARY_12}
    for c in PRIMARY_12:
        check_cohort_dict(prim_computed[c], res["primary_12_cohorts"][c], f"primary.{c}")

    for sc in ("S19A_FOCAL", "S19A_FOCAL_DROP_BOTH_DUAL", "S19A_FOCAL_DROP_ALL_PAIRED"):
        got_s = indep_score_cohort(data[sc], COHORT_IDX[sc], seed, b_boot, b_perm)
        check_cohort_dict(got_s, res["s19a_validation"][sc], f"s19a.{sc}")

    # 5. Verify meta-analyses
    check_meta_dict(prim_computed, PRIMARY_12, res["meta_12"], "meta_12")
    check_meta_dict(prim_computed, [f"S02_{c}" for c in S02_CLANS], res["meta_s02_7"], "meta_s02_7")

    # 6. Verify all 5 sensitivities
    # 6a. S02_fine_grid
    fg = dict(prim_computed)
    for c in S02_CLANS:
        cn = f"S02_{c}"
        fg[cn] = indep_score_cohort([r for r in data[cn] if not r["coarse"]], COHORT_IDX[cn], seed, b_boot, b_perm)
        check_cohort_dict(fg[cn], res["sensitivities"]["S02_fine_grid"]["cohorts"][cn], f"sens.fine.{cn}")
    check_meta_dict(fg, [f"S02_{c}" for c in S02_CLANS], res["sensitivities"]["S02_fine_grid"]["meta_s02_7"], "sens.fine.s02")
    check_meta_dict(fg, PRIMARY_12, res["sensitivities"]["S02_fine_grid"]["meta_12"], "sens.fine.12")

    # 6b. S02_post1993
    p93 = dict(prim_computed)
    for c in S02_CLANS:
        cn = f"S02_{c}"
        p93[cn] = indep_score_cohort([r for r in data[cn] if r["year"] > 1993], COHORT_IDX[cn], seed, b_boot, b_perm)
        check_cohort_dict(p93[cn], res["sensitivities"]["S02_post1993"]["cohorts"][cn], f"sens.p93.{cn}")
    check_meta_dict(p93, [f"S02_{c}" for c in S02_CLANS], res["sensitivities"]["S02_post1993"]["meta_s02_7"], "sens.p93.s02")
    check_meta_dict(p93, PRIMARY_12, res["sensitivities"]["S02_post1993"]["meta_12"], "sens.p93.12")

    # 6c. S02_REG_omit_2000_04_09
    odom = dict(prim_computed)
    odom["S02_REG"] = indep_score_cohort(
        [r for r in data["S02_REG"] if r["date"] != "2000-04-09"], COHORT_IDX["S02_REG"], seed, b_boot, b_perm
    )
    check_cohort_dict(odom["S02_REG"], res["sensitivities"]["S02_REG_omit_2000_04_09"]["S02_REG"], "sens.odom.REG")
    check_meta_dict(odom, [f"S02_{c}" for c in S02_CLANS], res["sensitivities"]["S02_REG_omit_2000_04_09"]["meta_s02_7"], "sens.odom.s02")
    check_meta_dict(odom, PRIMARY_12, res["sensitivities"]["S02_REG_omit_2000_04_09"]["meta_12"], "sens.odom.12")

    # 6d. S02_numeric_coda_number
    ncn = dict(prim_computed)
    for c in S02_CLANS:
        cn = f"S02_{c}"
        ncn[cn] = indep_score_cohort([r for r in data[cn] if r["numeric_coda_num"]], COHORT_IDX[cn], seed, b_boot, b_perm)
        check_cohort_dict(ncn[cn], res["sensitivities"]["S02_numeric_coda_number"]["cohorts"][cn], f"sens.ncn.{cn}")
    check_meta_dict(ncn, [f"S02_{c}" for c in S02_CLANS], res["sensitivities"]["S02_numeric_coda_number"]["meta_s02_7"], "sens.ncn.s02")
    check_meta_dict(ncn, PRIMARY_12, res["sensitivities"]["S02_numeric_coda_number"]["meta_12"], "sens.ncn.12")

    # 6e. S782M_t3340_dedup & T-3340-excluded paired sensitivities
    t33 = dict(prim_computed)
    for loc in ("BAL", "HEL"):
        cn = f"S782M_{loc}"
        t33[cn] = indep_score_cohort([r for r in data[cn] if not r["t3340_second"]], COHORT_IDX[cn], seed, b_boot, b_perm)
        check_cohort_dict(t33[cn], res["sensitivities"]["S782M_t3340_dedup"][cn], f"sens.t33.{cn}")
    check_meta_dict(t33, PRIMARY_12, res["sensitivities"]["S782M_t3340_dedup"]["meta_12"], "sens.t33.12")

    assert hyg["S782M"]["drop_t3340_second"] == res["hygiene"]["S782M"]["drop_t3340_second"]
    assert hyg["S782M"]["kept_t3340_dedup"] == res["hygiene"]["S782M"]["kept_t3340_dedup"]

    corr = res["corrected_t3340"]
    for sname, smap in (
        ("S02_fine_grid", fg),
        ("S02_post1993", p93),
        ("S02_REG_omit_2000_04_09", odom),
        ("S02_numeric_coda_number", ncn),
    ):
        paired = {**smap, "S782M_BAL": t33["S782M_BAL"], "S782M_HEL": t33["S782M_HEL"]}
        check_meta_dict(paired, PRIMARY_12, corr["sensitivities_meta_12"][sname], f"corrected_t3340.{sname}")

    # 7. Verify verdicts (both T-3340-excluded and frozen exact-match)
    v = res["verdict"]
    m12 = res["meta_12"]
    n_neg = sum(1 for c in PRIMARY_12 if prim_computed[c]["delta"] < 0.0)
    n_pos = sum(1 for c in PRIMARY_12 if prim_computed[c]["delta"] > 0.0)
    assert v["n_cohorts_negative"] == n_neg and v["n_cohorts_positive"] == n_pos
    sub_ok = (
        m12["delta_re"] < 0.0
        and m12["ci95_delta"][1] < 0.0
        and m12["p_re"] < 0.01
        and n_neg >= 8
        and m12["loco_all_negative"]
        and res["sensitivities"]["S02_fine_grid"]["meta_12"]["delta_re"] < 0.0
        and res["sensitivities"]["S02_post1993"]["meta_12"]["delta_re"] < 0.0
        and res["sensitivities"]["S02_REG_omit_2000_04_09"]["meta_12"]["delta_re"] < 0.0
    )
    assert sub_ok and v["verdict"] == "SUBLINEAR_COMPRESSION"
    assert v["destination"] == "theories/current/coda-duration-allometry.md"

    vt = corr["verdict"]
    mt = res["sensitivities"]["S782M_t3340_dedup"]["meta_12"]
    n_neg_t = sum(1 for c in PRIMARY_12 if t33[c]["delta"] < 0.0)
    n_pos_t = sum(1 for c in PRIMARY_12 if t33[c]["delta"] > 0.0)
    assert vt["n_cohorts_negative"] == n_neg_t and vt["n_cohorts_positive"] == n_pos_t
    sub_ok_t = (
        mt["delta_re"] < 0.0
        and mt["ci95_delta"][1] < 0.0
        and mt["p_re"] < 0.01
        and n_neg_t >= 8
        and mt["loco_all_negative"]
        and corr["sensitivities_meta_12"]["S02_fine_grid"]["delta_re"] < 0.0
        and corr["sensitivities_meta_12"]["S02_post1993"]["delta_re"] < 0.0
        and corr["sensitivities_meta_12"]["S02_REG_omit_2000_04_09"]["delta_re"] < 0.0
    )
    assert sub_ok_t and vt["verdict"] == "SUBLINEAR_COMPRESSION"
    assert vt["destination"] == "theories/current/coda-duration-allometry.md"

    print(
        f"CHECK PASS: 5 SHA-256 + coda-pairs.csv, 12 primary cohorts (T-3340 excluded & frozen exact-match) + "
        f"S19A_FOCAL + all sensitivities verified to tol={TOL:.0e}; "
        f"T-3340-excluded alpha_RE={mt['alpha_re']:.4f}, delta_RE={mt['delta_re']:+.4f} "
        f"(frozen exact-match: alpha_RE={m12['alpha_re']:.4f}, delta_RE={m12['delta_re']:+.4f}), "
        f"verdict={vt['verdict']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
