#!/usr/bin/env python3
"""Independent stdlib-only verifier for experiments/terminal-gap-ratio-scaling.

Zero imports from score.py. Independently reads all five CSVs and tools/coda-pairs.csv,
verifies SHA-256 digests, recomputes R_term, within-date OLS slopes, refit date-cluster
bootstrap 95% CIs, within-date permutation p-values, LODO, DerSimonian-Laird RE
meta-analysis (Q, I^2, tau^2, LOCO), all sensitivities, and verdict against results.json.

Usage:
    python3 -I experiments/terminal-gap-ratio-scaling/check.py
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
import pathlib
import random
import statistics
import sys

BASE_SEED = 20261229
Z_95 = 1.959963984540054

PINS = {
    "S02": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "S782M": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    "S01": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "S03": "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d",
    "S19A": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
}

COHORT_NAMES = (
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
)

HEB_MAP = {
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


def locate_inputs() -> pathlib.Path:
    env = os.environ.get("WHALES2HUMAN_INPUTS")
    if env:
        return pathlib.Path(env)
    here = pathlib.Path(__file__).resolve()
    for anc in here.parents:
        cand = anc / "whales2human-inputs"
        if cand.is_dir():
            return cand
    return pathlib.Path("..") / "whales2human-inputs"


def digest_sha256(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            buf = fh.read(65536)
            if not buf:
                break
            h.update(buf)
    return h.hexdigest()


def assert_close(label: str, got, exp, tol: float = 1e-9) -> None:
    if got is None and exp is None:
        return
    if got is None or exp is None or abs(got - exp) > tol:
        raise AssertionError(f"MISMATCH {label}: check={got!r} vs results={exp!r}")


def to_float(raw: str) -> float | None:
    t = (raw or "").strip()
    if not t:
        return None
    try:
        v = float(t)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def to_int(raw: str) -> int | None:
    t = (raw or "").strip()
    if not t:
        return None
    try:
        return int(t)
    except ValueError:
        return None


def read_gaps(row: dict[str, str], m: int, max_k: int) -> tuple[float, ...] | None:
    gaps = []
    for k in range(1, m + 1):
        v = to_float(row.get(f"ICI{k}", ""))
        if v is None or v < 0.015:
            return None
        gaps.append(v)
    for k in range(m + 1, max_k + 1):
        s = (row.get(f"ICI{k}") or "").strip()
        if s:
            v = to_float(s)
            if v is None or abs(v) > 0.0:
                return None
    return tuple(gaps)


def parse_dmy_iso(raw: str, hebrew: bool = False) -> str | None:
    t = (raw or "").strip().replace("/", "-")
    parts = t.split("-")
    if len(parts) != 3:
        return None
    if len(parts[0]) == 4 and parts[0].isdigit():
        y, mo, d = to_int(parts[0]), to_int(parts[1]), to_int(parts[2])
    else:
        d, y = to_int(parts[0]), to_int(parts[2])
        mr = parts[1].strip()
        mo = to_int(mr)
        if mo is None and hebrew:
            mo = HEB_MAP.get(mr)
    if y is None or mo is None or d is None:
        return None
    try:
        return datetime.date(y, mo, d).isoformat()
    except ValueError:
        return None


def r_term_of(icis: tuple[float, ...]) -> float:
    return math.log(icis[-1] / statistics.median(icis[:-1]))


def slope_ols(xs: list[float], ys: list[float]) -> float:
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = 0.0
    sxy = 0.0
    for x, y in zip(xs, ys):
        dx = x - mx
        sxx += dx * dx
        sxy += dx * (y - my)
    return sxy / sxx


def quantile_linear(sorted_vals: list[float], q: float) -> float:
    idx = q * (len(sorted_vals) - 1)
    lo = int(math.floor(idx))
    hi = int(math.ceil(idx))
    if lo == hi:
        return sorted_vals[lo]
    w = idx - lo
    return sorted_vals[lo] * (1.0 - w) + sorted_vals[hi] * w


def load_pairs_csv(path: pathlib.Path) -> tuple[str, dict[str, list[tuple[int, int, int]]]]:
    sha = digest_sha256(path)
    out: dict[str, list[tuple[int, int, int]]] = collections.defaultdict(list)
    with path.open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            tbl = r["table"].strip()
            a = int(r["line"])
            b = int(r["other_line"])
            ct = r.get("click_twice", "").strip()
            behind = int(ct) if ct else max(a, b)
            out[tbl].append((a, b, behind))
    return sha, dict(out)


# The 33 second copies that T-3340 lists in the Mediterranean table.
SECOND_COPIES = {*range(135, 149), 278, 279, 1029, 1030, *range(1032, 1039), 2976, 3090, 3091, 3092, 3095, 3096, 5917, 6101}


def load_dataset_records(inputs_dir: pathlib.Path, pairs_by_tbl: dict[str, list[tuple[int, int, int]]], drop_second: bool = False):
    records = {c: [] for c in COHORT_NAMES}
    counts: dict[str, int] = {}

    # S02
    s02_seen = set()
    s02_coarse = 0
    with (inputs_dir / "S02" / "pacific_coda_data.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            ds = (row.get("date") or "").strip()
            if len(ds) != 10:
                continue
            try:
                iso = datetime.date.fromisoformat(ds).isoformat()
            except ValueError:
                continue
            clan = (row.get("clan_name") or "").strip()
            if clan not in {"REG", "SH", "FP", "PALI", "PO", "RI", "SI"}:
                continue
            nc = to_int(row.get("nclicks", ""))
            if nc is None or not (4 <= nc <= 10):
                continue
            if to_int(row.get("coda_type", "")) is None:
                continue
            icis = read_gaps(row, nc - 1, 30)
            if icis is None:
                continue
            cname = f"S02_{clan}"
            key = (cname, iso, nc, tuple(round(x, 6) for x in icis))
            if key in s02_seen:
                continue
            s02_seen.add(key)
            coarse = ("1992-06-01" <= iso <= "1993-04-30") and all(
                abs(g - 0.005 * round(g / 0.005)) < 0.000051 for g in icis
            )
            if coarse:
                s02_coarse += 1
            records[cname].append((iso, nc, r_term_of(icis), coarse, (max(icis) / min(icis)) >= 1.3))
    counts["S02"] = sum(len(records[f"S02_{c}"]) for c in ("REG", "SH", "FP", "PALI", "PO", "RI", "SI"))
    counts["S02_coarse"] = s02_coarse

    # S782M
    s7_seen = set()
    counts["S782M_second"] = 0
    with (inputs_dir / "S782M" / "data_MedSpermWhales_AnalysedCodas.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if (row.get("codacontam") or "").strip().lower() != "clean":
                continue
            y, mo, da = to_int(row.get("year", "")), to_int(row.get("month", "")), to_int(row.get("day", ""))
            if y is None or mo is None or da is None:
                continue
            try:
                iso = datetime.date(y, mo, da).isoformat()
            except ValueError:
                continue
            loc = (row.get("loc") or "").strip()
            if loc not in {"BAL", "HEL"}:
                continue
            nc = to_int(row.get("nclicks", ""))
            if nc is None or not (4 <= nc <= 10):
                continue
            icis = read_gaps(row, nc - 1, 9)
            if icis is None:
                continue
            if drop_second and to_int(row.get("codanum", "")) in SECOND_COPIES:
                counts["S782M_second"] += 1
                continue
            cname = f"S782M_{loc}"
            key = (cname, iso, nc, tuple(round(x, 6) for x in icis))
            if key in s7_seen:
                continue
            s7_seen.add(key)
            records[cname].append((iso, nc, r_term_of(icis), False, (max(icis) / min(icis)) >= 1.3))
    counts["S782M"] = len(records["S782M_BAL"]) + len(records["S782M_HEL"])

    # S01
    s01_elig = []
    with (inputs_dir / "S01" / "DominicaCodas.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for lineno, row in enumerate(csv.DictReader(f), 2):
            iso = parse_dmy_iso(row.get("Date", ""), hebrew=False)
            if iso is None:
                continue
            clan = (row.get("Clan") or "").strip()
            if clan not in {"EC1", "EC2"}:
                continue
            ct = (row.get("CodaType") or "").strip().lower()
            if ct in {"", "na", "#n/a", "unk", "noise", "-noise", "i"} or ct.endswith("-noise"):
                continue
            nc = to_int(row.get("nClicks", ""))
            if nc is None or not (4 <= nc <= 10):
                continue
            icis = read_gaps(row, nc - 1, 9)
            if icis is None:
                continue
            s01_elig.append((f"S01_{clan}", lineno, iso, nc, icis))

    s01_lines = {x[1] for x in s01_elig}
    s01_pairs = [p for p in pairs_by_tbl.get("DominicaCodas", []) if p[0] in s01_lines and p[1] in s01_lines]
    s01_drop = {p[2] for p in s01_pairs}
    s01_seen = set()
    for cname, lineno, iso, nc, icis in s01_elig:
        if lineno in s01_drop:
            continue
        key = (cname, iso, nc, tuple(round(x, 6) for x in icis))
        if key in s01_seen:
            continue
        s01_seen.add(key)
        records[cname].append((iso, nc, r_term_of(icis), False, (max(icis) / min(icis)) >= 1.3))
    counts["S01"] = len(records["S01_EC1"]) + len(records["S01_EC2"])
    counts["S01_pairs_matched"] = len(s01_pairs)

    # S03
    s03_seen = set()
    with (inputs_dir / "S03" / "codasp.galapagos.20260423.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            ds = (row.get("date") or "").strip()
            if len(ds) != 8 or not ds.isdigit():
                continue
            try:
                iso = datetime.date(int(ds[:4]), int(ds[4:6]), int(ds[6:8])).isoformat()
            except ValueError:
                continue
            raw_vals = [(row.get(f"ICI{k}") or "").strip() for k in range(1, 26)]
            m = 0
            empty = False
            hole = False
            for rv in raw_vals:
                if rv == "":
                    empty = True
                else:
                    if empty:
                        hole = True
                        break
                    m += 1
            if hole:
                continue
            nc = m + 1
            if not (4 <= nc <= 10):
                continue
            gaps = []
            bad = False
            for k in range(m):
                v = to_float(raw_vals[k])
                if v is None or v < 0.015:
                    bad = True
                    break
                gaps.append(v)
            if bad:
                continue
            icis = tuple(gaps)
            key = ("S03_GAL", iso, nc, tuple(round(x, 6) for x in icis))
            if key in s03_seen:
                continue
            s03_seen.add(key)
            records["S03_GAL"].append((iso, nc, r_term_of(icis), False, (max(icis) / min(icis)) >= 1.3))
    counts["S03"] = len(records["S03_GAL"])

    # S19A
    s19_elig = []
    s19_dates = set()
    with (inputs_dir / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for lineno, row in enumerate(csv.DictReader(f), 2):
            foc = to_float(row.get("Focal", ""))
            if foc is None or foc != 1.0:
                continue
            iso = parse_dmy_iso(row.get("Date", ""), hebrew=True)
            if iso is None:
                continue
            s19_dates.add(iso)
            tag = (row.get("Tag") or "").strip()
            tsto = to_float(row.get("TsTo", ""))
            if tsto is None or (tag == "sw106a" and tsto >= 30625.0):
                continue
            ct = (row.get("guy_coda_type") or "").strip().lower()
            if ct in {"", "na", "#n/a", "unk", "noise", "-noise", "i"} or ct.endswith("-noise"):
                continue
            nc = to_int(row.get("nClicks", ""))
            if nc is None or not (4 <= nc <= 10):
                continue
            icis = read_gaps(row, nc - 1, 40)
            if icis is None:
                continue
            s19_elig.append((lineno, iso, nc, icis))

    s19_lines = {x[0] for x in s19_elig}
    s19_pairs = [p for p in pairs_by_tbl.get("S19A", []) if p[0] in s19_lines and p[1] in s19_lines]
    s19_drop_once = {p[2] for p in s19_pairs}
    s19_drop_both = {x for p in s19_pairs for x in (p[0], p[1])}

    s19_seen = set()
    for lineno, iso, nc, icis in s19_elig:
        if lineno in s19_drop_once:
            continue
        key = (iso, nc, tuple(round(x, 6) for x in icis))
        if key in s19_seen:
            continue
        s19_seen.add(key)
        records["S19A_FOCAL"].append((iso, nc, r_term_of(icis), False, (max(icis) / min(icis)) >= 1.3))

    s19_both_recs = []
    s19_both_seen = set()
    for lineno, iso, nc, icis in s19_elig:
        if lineno in s19_drop_both:
            continue
        key = (iso, nc, tuple(round(x, 6) for x in icis))
        if key in s19_both_seen:
            continue
        s19_both_seen.add(key)
        s19_both_recs.append((iso, nc, r_term_of(icis), False, (max(icis) / min(icis)) >= 1.3))

    counts["S19A"] = len(records["S19A_FOCAL"])
    counts["S19A_both"] = len(s19_both_recs)
    counts["S19A_dates"] = len(s19_dates)
    counts["S19A_pairs_matched"] = len(s19_pairs)
    return records, s19_both_recs, counts


def compute_cohort(recs: list[tuple[str, int, float, bool, bool]], c_idx: int, spec_idx: int) -> dict:
    by_date: dict[str, list[tuple[int, float, float]]] = collections.defaultdict(list)
    for iso, nc, rt, _c, _nr in recs:
        by_date[iso].append((nc, math.log(nc - 1), rt))

    qual_dates = []
    date_xs = []
    date_ys = []
    date_slopes = []
    date_n_means: dict[int, list[float]] = collections.defaultdict(list)
    for d in sorted(by_date):
        pts = by_date[d]
        if len(pts) < 5 or len({p[0] for p in pts}) < 2:
            continue
        xs = [p[1] for p in pts]
        ys = [p[2] for p in pts]
        qual_dates.append(d)
        date_xs.append(xs)
        date_ys.append(ys)
        date_slopes.append(slope_ols(xs, ys))
        by_n_d: dict[int, list[float]] = collections.defaultdict(list)
        for nv, _xv, yv in pts:
            by_n_d[nv].append(yv)
        for nv, vals in by_n_d.items():
            date_n_means[nv].append(sum(vals) / len(vals))

    nd = len(qual_dates)
    per_n = {}
    for nv in range(4, 11):
        vals = [r[2] for r in recs if r[1] == nv]
        dvals = date_n_means.get(nv, [])
        per_n[str(nv)] = {
            "count": len(vals),
            "coda_mean": (sum(vals) / len(vals)) if vals else None,
            "equal_date_mean": (sum(dvals) / len(dvals)) if dvals else None,
            "qual_dates_present": len(dvals),
        }

    if nd == 0:
        return {
            "n_codas": len(recs),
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
            "per_n": per_n,
        }

    eq_slope = sum(date_slopes) / nd
    med_slope = quantile_linear(sorted(date_slopes), 0.5)
    npos = sum(1 for b in date_slopes if b > 0.0)
    fpos = npos / nd

    sxx_p = 0.0
    sxy_p = 0.0
    nq_codas = 0
    for xs, ys in zip(date_xs, date_ys):
        nq_codas += len(xs)
        mx = sum(xs) / len(xs)
        my = sum(ys) / len(ys)
        for x, y in zip(xs, ys):
            dx = x - mx
            sxx_p += dx * dx
            sxy_p += dx * (y - my)
    pooled = sxy_p / sxx_p

    rb = random.Random(BASE_SEED + 1000 * spec_idx + c_idx)
    bdraws = []
    for _ in range(1000):
        tot = 0.0
        for _ in range(nd):
            idx = rb.randrange(nd)
            tot += slope_ols(date_xs[idx], date_ys[idx])
        bdraws.append(tot / nd)
    bs = sorted(bdraws)
    ci_lo = quantile_linear(bs, 0.025)
    ci_hi = quantile_linear(bs, 0.975)
    bm = sum(bdraws) / 1000
    bse = math.sqrt(sum((v - bm) ** 2 for v in bdraws) / 999)

    rp = random.Random(BASE_SEED + 100000 + 1000 * spec_idx + c_idx)
    y_copies = [list(ys) for ys in date_ys]
    abs_obs = abs(eq_slope)
    ge = 0
    for _ in range(2000):
        tot = 0.0
        for di in range(nd):
            yc = y_copies[di]
            rp.shuffle(yc)
            # Independently recompute literal OLS slope on shuffled y (checks dot-product equivalence)
            tot += slope_ols(date_xs[di], yc)
        if abs(tot / nd) >= abs_obs - 1e-15:
            ge += 1
    p_perm = (1 + ge) / 2001

    if nd >= 2:
        tot_s = sum(date_slopes)
        lp = [(qual_dates[i], (tot_s - date_slopes[i]) / (nd - 1)) for i in range(nd)]
        lvals = [p[1] for p in lp]
        lmin, lmax = min(lvals), max(lvals)
        if eq_slope > 0.0:
            lsame = all(v > 0.0 for v in lvals)
            tdate, tslope = min(lp, key=lambda p: (p[1], p[0]))
        elif eq_slope < 0.0:
            lsame = all(v < 0.0 for v in lvals)
            tdate, tslope = max(lp, key=lambda p: (p[1], p[0]))
        else:
            lsame = False
            tdate, tslope = lp[0]
    else:
        lmin = lmax = lsame = tdate = tslope = None

    if nd < 5:
        cls = "UNDERPOWERED"
    elif eq_slope > 0.0 and ci_lo > 0.0 and p_perm < 0.05:
        cls = "GROWS"
    elif eq_slope < 0.0 and ci_hi < 0.0 and p_perm < 0.05:
        cls = "SHRINKS"
    else:
        cls = "NULL"

    return {
        "n_codas": len(recs),
        "n_all_dates": len(by_date),
        "n_qualifying_dates": nd,
        "n_qualifying_codas": nq_codas,
        "equal_date_slope": eq_slope,
        "median_date_slope": med_slope,
        "frac_positive_dates": fpos,
        "n_positive_dates": npos,
        "pooled_within_date_slope": pooled,
        "boot_ci_low": ci_lo,
        "boot_ci_high": ci_hi,
        "boot_se": bse,
        "p_perm": p_perm,
        "lodo_min": lmin,
        "lodo_max": lmax,
        "lodo_same_sign": lsame,
        "lodo_top_leverage_date": tdate,
        "lodo_top_leverage_slope": tslope,
        "classification": cls,
        "per_n": per_n,
    }


def dl_meta(items: list[tuple[str, float, float]]) -> dict:
    k = len(items)
    ws = [1.0 / (s * s) for _, _, s in items]
    sw = sum(ws)
    sw2 = sum(w * w for w in ws)
    mu_fe = sum(w * b for (_, b, _), w in zip(items, ws)) / sw
    se_fe = math.sqrt(1.0 / sw)
    q = sum(w * ((b - mu_fe) ** 2) for (_, b, _), w in zip(items, ws))
    df = k - 1
    i2 = max(0.0, (q - df) / q) * 100.0 if q > 0.0 else 0.0
    c_den = sw - sw2 / sw
    tau2 = max(0.0, (q - df) / c_den) if c_den > 0.0 else 0.0
    wre = [1.0 / (s * s + tau2) for _, _, s in items]
    swre = sum(wre)
    mu_re = sum(w * b for (_, b, _), w in zip(items, wre)) / swre
    se_re = math.sqrt(1.0 / swre)
    ci_lo = mu_re - Z_95 * se_re
    ci_hi = mu_re + Z_95 * se_re
    z = mu_re / se_re
    p = math.erfc(abs(z) / math.sqrt(2.0))
    weights = {n: (w / swre) * 100.0 for (n, _, _), w in zip(items, wre)}
    betas = [b for _, b, _ in items]
    eq_m = sum(betas) / k
    eq_sd = math.sqrt(sum((b - eq_m) ** 2 for b in betas) / (k - 1))
    return {
        "k": k,
        "df": df,
        "equal_cohort_mean": eq_m,
        "equal_cohort_sd": eq_sd,
        "fe_mean": mu_fe,
        "fe_se": se_fe,
        "cochran_q": q,
        "i2_pct": i2,
        "tau2": tau2,
        "re_mean": mu_re,
        "re_se": se_re,
        "re_ci_low": ci_lo,
        "re_ci_high": ci_hi,
        "re_z": z,
        "re_p": p,
        "re_weights_pct": weights,
    }


def check_cohort_dict(label: str, got: dict, exp: dict) -> None:
    int_keys = ("n_codas", "n_all_dates", "n_qualifying_dates", "n_qualifying_codas", "n_positive_dates")
    flt_keys = (
        "equal_date_slope", "median_date_slope", "frac_positive_dates", "pooled_within_date_slope",
        "boot_ci_low", "boot_ci_high", "boot_se", "p_perm", "lodo_min", "lodo_max", "lodo_top_leverage_slope",
    )
    for k in int_keys:
        assert got[k] == exp[k], f"{label}.{k}: {got[k]} != {exp[k]}"
    for k in flt_keys:
        assert_close(f"{label}.{k}", got[k], exp[k])
    assert got["lodo_same_sign"] == exp["lodo_same_sign"], f"{label}.lodo_same_sign"
    assert got["lodo_top_leverage_date"] == exp["lodo_top_leverage_date"], f"{label}.lodo_top_leverage_date"
    assert got["classification"] == exp["classification"], f"{label}.classification"
    for nv in range(4, 11):
        gn = got["per_n"][str(nv)]
        en = exp["per_n"][str(nv)]
        assert gn["count"] == en["count"], f"{label}.per_n[{nv}].count"
        assert gn["qual_dates_present"] == en["qual_dates_present"], f"{label}.per_n[{nv}].qual_dates_present"
        assert_close(f"{label}.per_n[{nv}].coda_mean", gn["coda_mean"], en["coda_mean"])
        assert_close(f"{label}.per_n[{nv}].equal_date_mean", gn["equal_date_mean"], en["equal_date_mean"])


def check_meta_dict(label: str, got: dict, exp: dict) -> None:
    assert got["k"] == exp["k"] and got["df"] == exp["df"], f"{label} k/df mismatch"
    for k in (
        "equal_cohort_mean", "equal_cohort_sd", "fe_mean", "fe_se", "cochran_q",
        "i2_pct", "tau2", "re_mean", "re_se", "re_ci_low", "re_ci_high", "re_z", "re_p",
    ):
        assert_close(f"{label}.{k}", got[k], exp[k])
    assert set(got["re_weights_pct"]) == set(exp["re_weights_pct"])
    for cname, w in got["re_weights_pct"].items():
        assert_close(f"{label}.weight[{cname}]", w, exp["re_weights_pct"][cname])


def check_rollup(label: str, cohorts: dict[str, dict], exp_rollup: dict) -> dict:
    elig = [
        (c, cohorts[c]["equal_date_slope"], cohorts[c]["boot_se"])
        for c in COHORT_NAMES[:12]
        if cohorts[c]["n_qualifying_dates"] >= 2 and cohorts[c]["boot_se"] is not None and cohorts[c]["boot_se"] > 0.0
    ]
    assert [x[0] for x in elig] == exp_rollup["cohorts_included"], f"{label}.cohorts_included"
    meta = dl_meta(elig)
    check_meta_dict(f"{label}.meta", meta, exp_rollup["meta"])

    loco = {}
    for j, (omit, _, _) in enumerate(elig):
        sub = [item for i, item in enumerate(elig) if i != j]
        if len(sub) >= 2:
            loco[omit] = dl_meta(sub)
            check_meta_dict(f"{label}.loco[{omit}]", loco[omit], exp_rollup["loco"][omit])
    assert set(loco) == set(exp_rollup["loco"])
    lmeans = [v["re_mean"] for v in loco.values()]
    assert_close(f"{label}.loco_re_mean_min", min(lmeans) if lmeans else None, exp_rollup["loco_re_mean_min"])
    assert_close(f"{label}.loco_re_mean_max", max(lmeans) if lmeans else None, exp_rollup["loco_re_mean_max"])
    all_gt0 = bool(lmeans) and all(v["re_ci_low"] > 0.0 for v in loco.values())
    all_lt0 = bool(lmeans) and all(v["re_ci_high"] < 0.0 for v in loco.values())
    assert all_gt0 == exp_rollup["loco_all_ci_gt_0"]
    assert all_lt0 == exp_rollup["loco_all_ci_lt_0"]

    npos = sum(1 for c in COHORT_NAMES[:12] if (cohorts[c]["equal_date_slope"] or 0.0) > 0.0 and cohorts[c]["equal_date_slope"] is not None)
    nneg = sum(1 for c in COHORT_NAMES[:12] if (cohorts[c]["equal_date_slope"] or 0.0) < 0.0 and cohorts[c]["equal_date_slope"] is not None)
    ng = sum(1 for c in COHORT_NAMES[:12] if cohorts[c]["classification"] == "GROWS")
    ns = sum(1 for c in COHORT_NAMES[:12] if cohorts[c]["classification"] == "SHRINKS")
    nn = sum(1 for c in COHORT_NAMES[:12] if cohorts[c]["classification"] == "NULL")
    nu = sum(1 for c in COHORT_NAMES[:12] if cohorts[c]["classification"] == "UNDERPOWERED")
    assert npos == exp_rollup["n_pos_sign"]
    assert nneg == exp_rollup["n_neg_sign"]
    assert ng == exp_rollup["n_grows"]
    assert ns == exp_rollup["n_shrinks"]
    assert nn == exp_rollup["n_null"]
    assert nu == exp_rollup["n_underpowered"]
    return {
        "meta": meta,
        "n_pos_sign": npos,
        "n_neg_sign": nneg,
        "n_grows": ng,
        "n_shrinks": ns,
        "loco_all_ci_gt_0": all_gt0,
        "loco_all_ci_lt_0": all_lt0,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Independent verifier for terminal-gap-ratio-scaling.")
    ap.add_argument("--inputs-dir", type=pathlib.Path, default=locate_inputs())
    ap.add_argument(
        "--coda-pairs",
        type=pathlib.Path,
        default=pathlib.Path(__file__).resolve().parents[2] / "tools" / "coda-pairs.csv",
    )
    ap.add_argument(
        "--results",
        type=pathlib.Path,
        default=pathlib.Path(__file__).resolve().parent / "results.json",
    )
    args = ap.parse_args()

    res = json.loads(args.results.read_text(encoding="utf-8"))

    verdict = verify(args, res, drop_second=False)
    corrected = verify(args, {**res, **res["corrected_t3340"]}, drop_second=True)
    print(
        f"CHECK PASS: 5 CSVs + coda-pairs.csv verified, 13 primary cohorts + 4 sensitivities + "
        f"DL RE meta-analysis + 12 LOCO folds matched within 1e-9 in both runs: "
        f"frozen verdict={verdict}, corrected verdict={corrected}."
    )
    return 0


def verify(args: argparse.Namespace, res: dict, drop_second: bool) -> str:
    # 1. Verify SHA-256 digests
    paths = {
        "S02": args.inputs_dir / "S02" / "pacific_coda_data.csv",
        "S782M": args.inputs_dir / "S782M" / "data_MedSpermWhales_AnalysedCodas.csv",
        "S01": args.inputs_dir / "S01" / "DominicaCodas.csv",
        "S03": args.inputs_dir / "S03" / "codasp.galapagos.20260423.csv",
        "S19A": args.inputs_dir / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv",
    }
    for sid, p in paths.items():
        got_sha = digest_sha256(p)
        assert got_sha == PINS[sid], f"SHA mismatch for {sid}"
        assert res["checksums"][sid] == got_sha, f"results.json checksum mismatch for {sid}"

    pairs_sha, pairs_by_tbl = load_pairs_csv(args.coda_pairs)
    assert res["checksums"]["coda_pairs_csv"] == pairs_sha

    # 2. Load & verify counts
    records, s19_both_recs, counts = load_dataset_records(args.inputs_dir, pairs_by_tbl, drop_second)
    for sid in ("S02", "S782M", "S01", "S03", "S19A"):
        assert counts[sid] == res["dataset_stats"][sid]["retained_unique"], f"{sid} retained_unique mismatch"
    assert counts["S782M_second"] == res["dataset_stats"]["S782M"]["excluded"].get("t3340_second", 0)
    assert counts["S02_coarse"] == res["dataset_stats"]["S02"]["coarse_step_rows_retained"]
    assert counts["S01_pairs_matched"] == res["dataset_stats"]["S01"]["coda_pairs_matched"]
    assert counts["S19A_dates"] == res["dataset_stats"]["S19A"]["canonical_focal_iso_dates"] == 14
    assert counts["S19A_pairs_matched"] == res["dataset_stats"]["S19A"]["coda_pairs_matched_dual_focal"]
    assert counts["S19A_both"] == res["dataset_stats"]["S19A"]["retained_unique_drop_both"]

    # 3. Primary 13 cohorts + RE rollup
    primary_got = {}
    for c_idx, cname in enumerate(COHORT_NAMES):
        got = compute_cohort(records[cname], c_idx, spec_idx=0)
        check_cohort_dict(f"primary.{cname}", got, res["primary"]["cohorts"][cname])
        primary_got[cname] = got
    p_roll = check_rollup("primary", primary_got, res["primary"]["rollup_12"])

    # 4. S02_FINE_GRID
    fine_got = {}
    for c_idx, cname in enumerate(COHORT_NAMES[:12]):
        if cname.startswith("S02_"):
            sub = [r for r in records[cname] if not r[3]]
            got = compute_cohort(sub, c_idx, spec_idx=1)
        else:
            got = primary_got[cname]
        check_cohort_dict(f"s02_fine_grid.{cname}", got, res["sensitivities"]["s02_fine_grid"]["cohorts"][cname])
        fine_got[cname] = got
    f_roll = check_rollup("s02_fine_grid", fine_got, res["sensitivities"]["s02_fine_grid"]["rollup_12"])

    # 5. S02_POST1993
    p93_got = {}
    for c_idx, cname in enumerate(COHORT_NAMES[:12]):
        if cname.startswith("S02_"):
            sub = [r for r in records[cname] if r[0] >= "1994-01-01"]
            got = compute_cohort(sub, c_idx, spec_idx=2)
        else:
            got = primary_got[cname]
        check_cohort_dict(f"s02_post1993.{cname}", got, res["sensitivities"]["s02_post1993"]["cohorts"][cname])
        p93_got[cname] = got
    p93_roll = check_rollup("s02_post1993", p93_got, res["sensitivities"]["s02_post1993"]["rollup_12"])

    # 6. NON_REGULAR_ONLY
    nr_got = {}
    for c_idx, cname in enumerate(COHORT_NAMES):
        sub = [r for r in records[cname] if r[4]]
        got = compute_cohort(sub, c_idx, spec_idx=3)
        check_cohort_dict(f"non_regular_only.{cname}", got, res["sensitivities"]["non_regular_only"]["cohorts"][cname])
        nr_got[cname] = got
    check_rollup("non_regular_only", nr_got, res["sensitivities"]["non_regular_only"]["rollup_12"])

    # 7. S19A_FOCAL_DROP_BOTH
    got_both = compute_cohort(s19_both_recs, 12, spec_idx=4)
    check_cohort_dict("s19a_focal_drop_both", got_both, res["sensitivities"]["s19a_focal_drop_both"])

    # 8. Verdict & destination
    pm, fm, p93m = p_roll["meta"], f_roll["meta"], p93_roll["meta"]
    s19_cls = primary_got["S19A_FOCAL"]["classification"]
    grows_ok = (
        pm["re_mean"] > 0.0 and pm["re_ci_low"] > 0.0 and pm["re_p"] < 0.05
        and p_roll["loco_all_ci_gt_0"] and p_roll["n_pos_sign"] >= 8 and p_roll["n_grows"] >= 5
        and fm["re_mean"] > 0.0 and fm["re_ci_low"] > 0.0
        and p93m["re_mean"] > 0.0 and p93m["re_ci_low"] > 0.0
        and s19_cls != "SHRINKS"
    )
    shrinks_ok = (
        pm["re_mean"] < 0.0 and pm["re_ci_high"] < 0.0 and pm["re_p"] < 0.05
        and p_roll["loco_all_ci_lt_0"] and p_roll["n_neg_sign"] >= 8 and p_roll["n_shrinks"] >= 5
        and fm["re_mean"] < 0.0 and fm["re_ci_high"] < 0.0
        and p93m["re_mean"] < 0.0 and p93m["re_ci_high"] < 0.0
        and s19_cls != "GROWS"
    )
    if grows_ok:
        verdict, dest = "GROWS_WITH_LENGTH", "theories/current/terminal-gap-ratio-scaling.md"
    elif shrinks_ok:
        verdict, dest = "SHRINKS_WITH_LENGTH", "theories/current/terminal-gap-ratio-scaling.md"
    else:
        verdict, dest = "HETEROGENEOUS_OR_NULL", "theories/failed/terminal-gap-ratio-scaling.md"

    assert verdict == res["verdict"], f"Verdict mismatch: {verdict} vs {res['verdict']}"
    assert dest == res["destination"], f"Destination mismatch: {dest} vs {res['destination']}"

    return verdict


if __name__ == "__main__":
    raise SystemExit(main())
