#!/usr/bin/env python3
"""Opening vs. closing gap relative variability across four coda archives (S02, S782M, S01, S19A).

Implements experiments/cross-ocean-coda-opening-vs-closing-var/plan.md verbatim.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

SHAS = {
    "pacific_coda_data.csv": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "med.csv": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    "DominicaCodas.csv": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "S19A.csv": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
}
SEED = 20261224


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_s02_date(s: str) -> str:
    s = s.strip()
    parts = s.split("-")
    if len(parts) == 3 and len(parts[0]) == 4:
        return f"{int(parts[0]):04d}-{int(parts[1]):02d}-{int(parts[2]):02d}"
    return ""


def parse_med_date(s: str) -> str:
    s = s.strip()
    parts = s.split("/")
    if len(parts) == 3:
        m, d, y = int(parts[0]), int(parts[1]), int(parts[2])
        return f"{y:04d}-{m:02d}-{d:02d}"
    return ""


def parse_s01_date(s: str) -> str:
    s = s.strip()
    if "/" in s:
        parts = s.split("/")
        if len(parts) == 3:
            d, m, y = int(parts[0]), int(parts[1]), int(parts[2])
            return f"{y:04d}-{m:02d}-{d:02d}"
    elif "-" in s:
        parts = s.split("-")
        if len(parts) == 3:
            if len(parts[0]) == 4:
                y, m, d = int(parts[0]), int(parts[1]), int(parts[2])
            else:
                d, m, y = int(parts[0]), int(parts[1]), int(parts[2])
            return f"{y:04d}-{m:02d}-{d:02d}"
    return ""


def bad_str(s: str) -> bool:
    u = s.strip().upper()
    return u in ("", "NA", "#N/A", "NAN", "NONE")


def parse_icis(row: dict, m: int) -> list[float] | None:
    icis = []
    for k in range(1, m + 1):
        val = row.get(f"ICI{k}", "").strip()
        if not val or val.upper() == "NA":
            return None
        try:
            v = float(val)
        except ValueError:
            return None
        if not (math.isfinite(v) and v > 0.0):
            return None
        icis.append(v)
    return icis


def load_all_datasets(data_dir: Path) -> dict[str, list[dict]]:
    for fname, exp_sha in SHAS.items():
        if sha256_file(data_dir / fname) != exp_sha:
            raise ValueError(f"SHA-256 mismatch for {fname}")

    # S02
    s02 = []
    with (data_dir / "pacific_coda_data.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            dt = parse_s02_date(row.get("date", ""))
            grp = row.get("grpvar", "").strip()
            ctype = row.get("coda_type", "").strip()
            if not dt or bad_str(grp) or bad_str(ctype):
                continue
            try:
                nc = int(float(row["nclicks"]))
            except (ValueError, KeyError):
                continue
            m = nc - 1
            if m < 4:
                continue
            icis = parse_icis(row, m)
            if icis is not None:
                s02.append({"date": dt, "group": grp, "ctype": ctype, "m": m, "icis": icis})

    # S782M (clean only)
    s782m = []
    with (data_dir / "med.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if row.get("codacontam", "").strip().lower() != "clean":
                continue
            dt = parse_med_date(row.get("date", ""))
            grp = row.get("grpvar", "").strip()
            ctype = row.get("codatype", "").strip()
            if not dt or bad_str(grp) or bad_str(ctype):
                continue
            try:
                nc = int(float(row["nclicks"]))
            except (ValueError, KeyError):
                continue
            m = nc - 1
            if m < 4:
                continue
            icis = parse_icis(row, m)
            if icis is not None:
                s782m.append({"date": dt, "group": grp, "ctype": ctype, "m": m, "icis": icis})

    # S01 + codaNUM2018 -> date map for S19A
    s01 = []
    cnum_to_date: dict[str, str] = {}
    with (data_dir / "DominicaCodas.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            dt = parse_s01_date(row.get("Date", ""))
            cnum = row.get("codaNUM2018", "").strip()
            if dt and cnum:
                cnum_to_date[cnum] = dt
            grp = row.get("Unit", "").strip()
            ctype = row.get("CodaType", "").strip()
            if not dt or bad_str(grp) or bad_str(ctype):
                continue
            try:
                nc = int(float(row["nClicks"]))
            except (ValueError, KeyError):
                continue
            m = nc - 1
            if m < 4:
                continue
            icis = parse_icis(row, m)
            if icis is not None:
                s01.append({"date": dt, "group": grp, "ctype": ctype, "m": m, "icis": icis})

    # S19A: Focal in {'1', '1.0'}, modal tag date from S01, exclude BOTH copies of cross-tag dups <= 0.002s
    raw_s19a = []
    tag_date_votes: dict[str, Counter] = defaultdict(Counter)
    with (data_dir / "S19A.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            tag = row.get("Tag", "").strip()
            cnum = row.get("codaNUM2018", "").strip()
            if tag and cnum in cnum_to_date:
                tag_date_votes[tag][cnum_to_date[cnum]] += 1
            if row.get("Focal", "").strip() not in ("1", "1.0"):
                continue
            ctype = row.get("decision_tree_coda_type", "").strip()
            if bad_str(ctype):
                ctype = row.get("guy_coda_type", "").strip()
            if not tag or bad_str(ctype):
                continue
            try:
                nc = int(float(row["nClicks"]))
            except (ValueError, KeyError):
                continue
            m = nc - 1
            if m < 4:
                continue
            icis = parse_icis(row, m)
            if icis is not None:
                raw_s19a.append({"tag": tag, "ctype": ctype, "m": m, "icis": icis})

    tag_modal_date = {
        tag: sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
        for tag, cnt in tag_date_votes.items()
        if cnt
    }
    dated_s19a = []
    for r in raw_s19a:
        dt = tag_modal_date.get(r["tag"], "")
        if dt:
            dated_s19a.append({"date": dt, "group": r["tag"], "ctype": r["ctype"], "m": r["m"], "icis": r["icis"]})

    # Exclude BOTH copies of cross-tag duplicates within (date, m) at max |diff| <= 0.002
    by_dm: dict[tuple[str, int], list[int]] = defaultdict(list)
    for idx, r in enumerate(dated_s19a):
        by_dm[(r["date"], r["m"])].append(idx)
    dup_flags = [False] * len(dated_s19a)
    for idxs in by_dm.values():
        n_i = len(idxs)
        for a_pos in range(n_i):
            ia = idxs[a_pos]
            ra = dated_s19a[ia]
            for b_pos in range(a_pos + 1, n_i):
                ib = idxs[b_pos]
                rb = dated_s19a[ib]
                if ra["group"] == rb["group"]:
                    continue
                if max(abs(x - y) for x, y in zip(ra["icis"], rb["icis"])) <= 0.002:
                    dup_flags[ia] = True
                    dup_flags[ib] = True
    s19a = [r for r, bad in zip(dated_s19a, dup_flags) if not bad]

    return {"S02": s02, "S782M": s782m, "S01": s01, "S19A": s19a}


def sign_flip_p(vals: np.ndarray, rng: np.random.Generator) -> float:
    n = len(vals)
    if n == 0:
        return 1.0
    obs = abs(float(np.mean(vals)))
    if n <= 14:
        total = 1 << n
        cnt = 0
        for mask in range(total):
            s = 0.0
            for i in range(n):
                s += vals[i] if ((mask >> i) & 1) else -vals[i]
            if abs(s / n) >= obs - 1e-15:
                cnt += 1
        return cnt / total
    signs = rng.choice([-1.0, 1.0], size=(10000, n))
    means = np.abs(np.mean(signs * vals[None, :], axis=1))
    return float((1 + np.sum(means >= obs - 1e-15)) / 10001)


def boot_ci(vals: np.ndarray, rng: np.random.Generator) -> tuple[float, float]:
    if len(vals) == 0:
        return (math.nan, math.nan)
    idx = rng.integers(0, len(vals), size=(2000, len(vals)))
    means = np.mean(vals[idx], axis=1)
    lo, hi = np.quantile(means, [0.025, 0.975])
    return float(lo), float(hi)


def score_dataset(
    rows: list[dict],
    min_ici_floor: float | None,
    use_iqr: bool,
    arch_filter: str | None,
    seed: int,
) -> dict:
    cells: dict[tuple[str, str, str, int], list[list[float]]] = defaultdict(list)
    for r in rows:
        if min_ici_floor is not None and min(r["icis"]) <= min_ici_floor:
            continue
        cells[(r["date"], r["group"], r["ctype"], r["m"])].append(r["icis"])

    by_date: dict[str, list[float]] = defaultdict(list)
    n_cells = 0
    n_codas = 0
    for (dt, _grp, _ct, _m), mat_list in sorted(cells.items()):
        if len(mat_list) < 10:
            continue
        mat = np.asarray(mat_list, dtype=np.float64)
        if arch_filter is not None:
            rel = mat / np.sum(mat, axis=1, keepdims=True)
            meds = np.median(rel, axis=0)
            ratio = float(np.max(meds) / np.min(meds))
            is_even = ratio <= 1.5
            if (arch_filter == "even" and not is_even) or (arch_filter == "uneven" and is_even):
                continue

        ln1 = np.log(mat[:, 0])
        lnm = np.log(mat[:, -1])
        if use_iqr:
            q1_75, q1_25 = np.quantile(ln1, [0.75, 0.25])
            qm_75, qm_25 = np.quantile(lnm, [0.75, 0.25])
            s1 = float(q1_75 - q1_25)
            sm = float(qm_75 - qm_25)
        else:
            s1 = float(np.std(ln1, ddof=1))
            sm = float(np.std(lnm, ddof=1))
        if s1 <= 0.0 or sm <= 0.0:
            continue
        v = math.log(sm / s1)
        by_date[dt].append(v)
        n_cells += 1
        n_codas += len(mat_list)

    dates = sorted(by_date.keys())
    date_vals = np.array([float(np.mean(by_date[d])) for d in dates], dtype=np.float64)
    rng = np.random.default_rng(seed)
    v_bar = float(np.mean(date_vals)) if len(date_vals) else math.nan
    pos_d = int(np.sum(date_vals > 0.0)) if len(date_vals) else 0
    p_d = sign_flip_p(date_vals, rng)
    ci = list(boot_ci(date_vals, rng))
    return {
        "n_dates": len(dates),
        "n_cells": n_cells,
        "n_codas": n_codas,
        "v_bar": v_bar,
        "pos_dates": pos_d,
        "p_date": p_d,
        "ci95": ci,
    }


def run_self_test() -> None:
    print("Running --self-test ...")
    rng = np.random.default_rng(SEED)
    for label, mult in [("Equal jitter (1.0x)", 1.0), ("Planted closing 2.0x", 2.0)]:
        rows = []
        for d in range(40):
            dt = f"2020-01-{d+1:02d}"
            for _ in range(25):
                g1 = math.exp(math.log(0.20) + float(rng.normal(0.0, 0.08)))
                g2 = math.exp(math.log(0.20) + float(rng.normal(0.0, 0.08)))
                g3 = math.exp(math.log(0.20) + float(rng.normal(0.0, 0.08)))
                g4 = math.exp(math.log(0.20) + float(rng.normal(0.0, 0.08 * mult)))
                rows.append({"date": dt, "group": "G1", "ctype": "5R", "m": 4, "icis": [g1, g2, g3, g4]})
        res = score_dataset(rows, None, False, None, SEED + 1)
        print(f"  [{label}] v_bar={res['v_bar']:+.4f}, p_date={res['p_date']:.4f}")
        if mult == 1.0:
            assert res["p_date"] > 0.10, f"Null failed: {res}"
        else:
            assert abs(res["v_bar"] - math.log(2.0)) < 0.15 and res["p_date"] < 0.01, f"Planted failed: {res}"
    print("Self-test PASSED.")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path)
    ap.add_argument("--json-out", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        run_self_test()
        return
    if not args.data_dir:
        raise SystemExit("--data-dir required")

    ds = load_all_datasets(args.data_dir)
    specs = [
        ("P1", None, False, None),
        ("G1_gt50ms", 0.050, False, None),
        ("G2_iqr", None, True, None),
        ("G3_even", None, False, "even"),
        ("G3_uneven", None, False, "uneven"),
    ]
    results: dict[str, dict] = {}
    print("=== CROSS-OCEAN CODA OPENING VS CLOSING GAP RELATIVE VARIABILITY ===")
    for s_idx, (sname, flr, u_iqr, arch) in enumerate(specs):
        results[sname] = {}
        print(f"\n-- {sname} --")
        for d_idx, dname in enumerate(("S02", "S782M", "S01", "S19A")):
            r = score_dataset(ds[dname], flr, u_iqr, arch, SEED + s_idx * 100 + d_idx)
            results[sname][dname] = r
            print(
                f"  {dname:5s} | dates={r['n_dates']:3d} cells={r['n_cells']:4d} codas={r['n_codas']:5d} | "
                f"v_bar={r['v_bar']:+.4f} (pos={r['pos_dates']}/{r['n_dates']}) "
                f"p_date={r['p_date']:.4f} CI=[{r['ci95'][0]:+.4f}, {r['ci95'][1]:+.4f}]"
            )

    oceans = ("S02", "S782M", "S01")
    p1_o = [results["P1"][o] for o in oceans]
    signs_p1 = [1 if r["v_bar"] > 0 else -1 for r in p1_o]
    same_sign_all = len(set(signs_p1)) == 1
    sgn = signs_p1[0]
    g1_ok = sum(
        1 for o in oceans if (results["G1_gt50ms"][o]["v_bar"] * sgn > 0 and results["G1_gt50ms"][o]["p_date"] <= 0.025)
    )
    g2_ok = sum(
        1 for o in oceans if (results["G2_iqr"][o]["v_bar"] * sgn > 0 and results["G2_iqr"][o]["p_date"] <= 0.025)
    )

    sig_pos = sum(1 for r in p1_o if r["v_bar"] > 0 and r["p_date"] <= 0.05)
    sig_neg = sum(1 for r in p1_o if r["v_bar"] < 0 and r["p_date"] <= 0.05)

    if (
        same_sign_all
        and all(abs(r["v_bar"]) >= 0.05 and r["p_date"] <= 0.01 for r in p1_o)
        and g1_ok >= 2
        and g2_ok >= 2
    ):
        verdict = "CROSS_OCEAN_ASYMMETRY"
    elif max(sig_pos, sig_neg) < 2 or results["P1"]["S02"]["p_date"] > 0.05:
        verdict = "NOT_SUPPORTED"
    else:
        verdict = "PARTIAL_OR_MIXED"

    print(f"\nVERDICT: {verdict}")
    out = {"verdict": verdict, "results": results}
    if args.json_out:
        args.json_out.write_text(json.dumps(out, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
