#!/usr/bin/env python3
"""Within-coda adjacent-gap timing residual correlation across four coda archives (S02, S782M, S01, S19A).

Implements experiments/cross-ocean-coda-adjacent-gap-corr/plan.md verbatim.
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
    p = s.strip().split("-")
    if len(p) == 3 and len(p[0]) == 4:
        return f"{int(p[0]):04d}-{int(p[1]):02d}-{int(p[2]):02d}"
    return ""


def parse_med_date(s: str) -> str:
    p = s.strip().split("/")
    if len(p) == 3:
        return f"{int(p[2]):04d}-{int(p[0]):02d}-{int(p[1]):02d}"
    return ""


def parse_s01_date(s: str) -> str:
    s = s.strip()
    if "/" in s:
        p = s.split("/")
        if len(p) == 3:
            return f"{int(p[2]):04d}-{int(p[1]):02d}-{int(p[0]):02d}"
    elif "-" in s:
        p = s.split("-")
        if len(p) == 3:
            if len(p[0]) == 4:
                return f"{int(p[0]):04d}-{int(p[1]):02d}-{int(p[2]):02d}"
            return f"{int(p[2]):04d}-{int(p[1]):02d}-{int(p[0]):02d}"
    return ""


def bad_str(s: str) -> bool:
    return s.strip().upper() in ("", "NA", "#N/A", "NAN", "NONE")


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
    for fn, sh in SHAS.items():
        if sha256_file(data_dir / fn) != sh:
            raise ValueError(f"SHA-256 mismatch for {fn}")

    s02 = []
    with (data_dir / "pacific_coda_data.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            dt = parse_s02_date(row.get("date", ""))
            grp = row.get("grpvar", "").strip()
            ct = row.get("coda_type", "").strip()
            if not dt or bad_str(grp) or bad_str(ct):
                continue
            try:
                m = int(float(row["nclicks"])) - 1
            except (ValueError, KeyError):
                continue
            if m >= 4:
                icis = parse_icis(row, m)
                if icis is not None:
                    s02.append({"date": dt, "group": grp, "ctype": ct, "m": m, "icis": icis})

    s782m = []
    with (data_dir / "med.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if row.get("codacontam", "").strip().lower() != "clean":
                continue
            dt = parse_med_date(row.get("date", ""))
            grp = row.get("grpvar", "").strip()
            ct = row.get("codatype", "").strip()
            if not dt or bad_str(grp) or bad_str(ct):
                continue
            try:
                m = int(float(row["nclicks"])) - 1
            except (ValueError, KeyError):
                continue
            if m >= 4:
                icis = parse_icis(row, m)
                if icis is not None:
                    s782m.append({"date": dt, "group": grp, "ctype": ct, "m": m, "icis": icis})

    s01 = []
    cnum_to_date: dict[str, str] = {}
    with (data_dir / "DominicaCodas.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            dt = parse_s01_date(row.get("Date", ""))
            cn = row.get("codaNUM2018", "").strip()
            if dt and cn:
                cnum_to_date[cn] = dt
            grp = row.get("Unit", "").strip()
            ct = row.get("CodaType", "").strip()
            if not dt or bad_str(grp) or bad_str(ct):
                continue
            try:
                m = int(float(row["nClicks"])) - 1
            except (ValueError, KeyError):
                continue
            if m >= 4:
                icis = parse_icis(row, m)
                if icis is not None:
                    s01.append({"date": dt, "group": grp, "ctype": ct, "m": m, "icis": icis})

    raw_s19a = []
    votes: dict[str, Counter] = defaultdict(Counter)
    with (data_dir / "S19A.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            tag = row.get("Tag", "").strip()
            cn = row.get("codaNUM2018", "").strip()
            if tag and cn in cnum_to_date:
                votes[tag][cnum_to_date[cn]] += 1
            if row.get("Focal", "").strip() not in ("1", "1.0"):
                continue
            ct = row.get("decision_tree_coda_type", "").strip()
            if bad_str(ct):
                ct = row.get("guy_coda_type", "").strip()
            if not tag or bad_str(ct):
                continue
            try:
                m = int(float(row["nClicks"])) - 1
            except (ValueError, KeyError):
                continue
            if m >= 4:
                icis = parse_icis(row, m)
                if icis is not None:
                    raw_s19a.append({"tag": tag, "ctype": ct, "m": m, "icis": icis})

    modal = {t: sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[0][0] for t, c in votes.items() if c}
    dated = [
        {"date": modal[r["tag"]], "group": r["tag"], "ctype": r["ctype"], "m": r["m"], "icis": r["icis"]}
        for r in raw_s19a
        if r["tag"] in modal
    ]
    by_dm: dict[tuple[str, int], list[int]] = defaultdict(list)
    for idx, r in enumerate(dated):
        by_dm[(r["date"], r["m"])].append(idx)
    dup = [False] * len(dated)
    for idxs in by_dm.values():
        for a in range(len(idxs)):
            ia = idxs[a]
            for b in range(a + 1, len(idxs)):
                ib = idxs[b]
                if dated[ia]["group"] != dated[ib]["group"]:
                    if max(abs(x - y) for x, y in zip(dated[ia]["icis"], dated[ib]["icis"])) <= 0.002:
                        dup[ia] = True
                        dup[ib] = True
    s19a = [r for r, b in zip(dated, dup) if not b]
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
    min_m: int,
    arch_filter: str | None,
    seed: int,
) -> dict:
    cells: dict[tuple[str, str, str, int], list[list[float]]] = defaultdict(list)
    for r in rows:
        if r["m"] < min_m:
            continue
        if min_ici_floor is not None and min(r["icis"]) <= min_ici_floor:
            continue
        cells[(r["date"], r["group"], r["ctype"], r["m"])].append(r["icis"])

    by_date: dict[str, list[float]] = defaultdict(list)
    n_cells = 0
    n_codas = 0
    for (dt, _grp, _ct, m), mat_list in sorted(cells.items()):
        if len(mat_list) < 10:
            continue
        mat = np.asarray(mat_list, dtype=np.float64)
        if arch_filter is not None:
            rel = mat / np.sum(mat, axis=1, keepdims=True)
            meds = np.median(rel, axis=0)
            is_even = float(np.max(meds) / np.min(meds)) <= 1.5
            if (arch_filter == "even" and not is_even) or (arch_filter == "uneven" and is_even):
                continue

        L = np.log(mat)
        E = L - np.mean(L, axis=0, keepdims=True)
        R = E - np.mean(E, axis=1, keepdims=True)
        S = np.sum(R * R, axis=1)
        valid = S > 1e-18
        if not np.any(valid):
            continue
        Rv = R[valid]
        Sv = S[valid]
        r1 = np.sum(Rv[:, :-1] * Rv[:, 1:], axis=1) / Sv
        adj = r1 + (1.0 / m)
        by_date[dt].append(float(np.mean(adj)))
        n_cells += 1
        n_codas += int(np.sum(valid))

    dates = sorted(by_date.keys())
    date_vals = np.array([float(np.mean(by_date[d])) for d in dates], dtype=np.float64)
    rng = np.random.default_rng(seed)
    adj_bar = float(np.mean(date_vals)) if len(date_vals) else math.nan
    pos_d = int(np.sum(date_vals > 0.0)) if len(date_vals) else 0
    p_d = sign_flip_p(date_vals, rng)
    ci = list(boot_ci(date_vals, rng))
    return {
        "n_dates": len(dates),
        "n_cells": n_cells,
        "n_codas": n_codas,
        "adj_bar": adj_bar,
        "pos_dates": pos_d,
        "p_date": p_d,
        "ci95": ci,
    }


def run_self_test() -> None:
    print("Running --self-test ...")
    rng = np.random.default_rng(SEED)
    # 1. Exchangeable interval noise (uneven template [0.40, 0.40, 0.15, 0.15])
    base = np.array([0.40, 0.40, 0.15, 0.15], dtype=np.float64)
    rows_null = []
    rows_wk = []
    rows_drift = []
    for d in range(40):
        dt = f"2020-01-{d+1:02d}"
        for _ in range(25):
            # Null: global tempo + independent gap noise
            tempo = float(rng.normal(0.0, 0.10))
            icis_null = (base * np.exp(tempo + rng.normal(0.0, 0.06, size=4))).tolist()
            rows_null.append({"date": dt, "group": "G1", "ctype": "1+1+3", "m": 4, "icis": icis_null})

            # Wing-Kristofferson click-boundary jitter: click times jittered independently
            t0 = np.r_[0.0, np.cumsum(base * math.exp(tempo))]
            t_jit = t0 + rng.normal(0.0, 0.008, size=5)
            icis_wk = np.maximum(np.diff(t_jit), 0.01).tolist()
            rows_wk.append({"date": dt, "group": "G1", "ctype": "1+1+3", "m": 4, "icis": icis_wk})

            # Smooth within-coda tempo drift (linear ramp across gaps)
            slope = float(rng.normal(0.0, 0.08))
            ramp = slope * np.array([-1.5, -0.5, 0.5, 1.5])
            icis_dr = (base * np.exp(tempo + ramp + rng.normal(0.0, 0.02, size=4))).tolist()
            rows_drift.append({"date": dt, "group": "G1", "ctype": "1+1+3", "m": 4, "icis": icis_dr})

    r_null = score_dataset(rows_null, None, 4, None, SEED + 1)
    r_wk = score_dataset(rows_wk, None, 4, None, SEED + 2)
    r_dr = score_dataset(rows_drift, None, 4, None, SEED + 3)
    print(f"  [Exchangeable null]      adj_bar={r_null['adj_bar']:+.4f}, p_date={r_null['p_date']:.4f}")
    print(f"  [Wing-Kristofferson (-)] adj_bar={r_wk['adj_bar']:+.4f}, p_date={r_wk['p_date']:.4f}")
    print(f"  [Within-coda drift (+)]  adj_bar={r_dr['adj_bar']:+.4f}, p_date={r_dr['p_date']:.4f}")
    assert r_null["p_date"] > 0.10, f"Null failed: {r_null}"
    assert r_wk["adj_bar"] < -0.05 and r_wk["p_date"] < 0.01, f"WK failed: {r_wk}"
    assert r_dr["adj_bar"] > 0.05 and r_dr["p_date"] < 0.01, f"Drift failed: {r_dr}"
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
        ("P1", None, 4, None),
        ("G1_gt50ms", 0.050, 4, None),
        ("G2_even", None, 4, "even"),
        ("G2_uneven", None, 4, "uneven"),
        ("G3_m5plus", None, 5, None),
    ]
    results: dict[str, dict] = {}
    print("=== CROSS-OCEAN WITHIN-CODA ADJACENT-GAP RESIDUAL CORRELATION ===")
    for s_idx, (sname, flr, min_m, arch) in enumerate(specs):
        results[sname] = {}
        print(f"\n-- {sname} --")
        for d_idx, dname in enumerate(("S02", "S782M", "S01", "S19A")):
            r = score_dataset(ds[dname], flr, min_m, arch, SEED + s_idx * 100 + d_idx)
            results[sname][dname] = r
            print(
                f"  {dname:5s} | dates={r['n_dates']:3d} cells={r['n_cells']:4d} codas={r['n_codas']:5d} | "
                f"adj_bar={r['adj_bar']:+.4f} (pos={r['pos_dates']}/{r['n_dates']}) "
                f"p_date={r['p_date']:.4f} CI=[{r['ci95'][0]:+.4f}, {r['ci95'][1]:+.4f}]"
            )

    oceans = ("S02", "S782M", "S01")
    p1_o = [results["P1"][o] for o in oceans]
    signs = [1 if r["adj_bar"] > 0 else -1 for r in p1_o]
    same_sign = len(set(signs)) == 1
    sgn = signs[0]
    g1_ok = sum(
        1 for o in oceans if (results["G1_gt50ms"][o]["adj_bar"] * sgn > 0 and results["G1_gt50ms"][o]["p_date"] <= 0.025)
    )
    sig_pos = sum(1 for r in p1_o if r["adj_bar"] > 0 and r["p_date"] <= 0.05)
    sig_neg = sum(1 for r in p1_o if r["adj_bar"] < 0 and r["p_date"] <= 0.05)

    if (
        same_sign
        and all(abs(r["adj_bar"]) >= 0.03 and r["p_date"] <= 0.01 for r in p1_o)
        and g1_ok >= 2
    ):
        verdict = "CROSS_OCEAN_ADJACENT_COUPLING"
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
