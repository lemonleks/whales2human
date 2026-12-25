#!/usr/bin/env python3
"""Does preceding search-click pace or acceleration forecast ensuing feeding-buzz duration? (S299R)

Implements experiments/s299r-buzz-train-duration-preceding/plan.md verbatim.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

SHA_S299R = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"
SEED = 20261224
SONAR_TYPES = {"CAS", "HPS", "MPS"}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_float(s: str) -> float | None:
    s = s.strip()
    if not s or s.upper() == "NA":
        return None
    try:
        v = float(s)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def load_s299r_pairs(path: Path, pre_sonar_only: bool, min_depth: float | None = None) -> list[dict]:
    if sha256_file(path) != SHA_S299R:
        raise ValueError(f"SHA-256 mismatch for {path.name}")

    seen: set[tuple[str, float]] = set()
    by_tag: dict[str, list[dict]] = defaultdict(list)
    first_sonar: dict[str, float] = {}

    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            ind = row["ind"].strip()
            st = parse_float(row["sfromtot"])
            if st is None:
                continue
            key = (ind, st)
            if key in seen:
                continue
            seen.add(key)

            exp = row["ExposureType"].strip()
            if exp in SONAR_TYPES:
                if ind not in first_sonar or st < first_sonar[ind]:
                    first_sonar[ind] = st

            by_tag[ind].append(
                {
                    "ind": ind,
                    "sfromtot": st,
                    "duration": parse_float(row["duration"]),
                    "label": row["label"].strip(),
                    "Focal": row["Focal"].strip().upper() == "TRUE",
                    "ExposureType": exp,
                    "depth_last": parse_float(row["depth_last"]),
                    "vspeed_mean": parse_float(row["vspeed_mean"]),
                    "pitch_mean": parse_float(row["pitch_mean"]),
                    "odba_rms": parse_float(row["odba_rms"]),
                    "fluken": parse_float(row["fluken"]),
                    "ICI_first": parse_float(row["ICI_first"]),
                    "ICI_med": parse_float(row["ICI_med"]),
                }
            )

    pairs = []
    for ind in sorted(by_tag.keys()):
        rows = sorted(by_tag[ind], key=lambda r: r["sfromtot"])
        t_cut = first_sonar.get(ind, math.inf)
        cluster = ind[:8]
        for i in range(len(rows) - 1):
            a = rows[i]
            b = rows[i + 1]
            if a["label"] != "RC" or b["label"] != "BUZZ":
                continue
            if not (a["Focal"] and b["Focal"]):
                continue
            if a["ExposureType"] != "BP" or b["ExposureType"] != "BP":
                continue
            if pre_sonar_only and not (a["sfromtot"] < t_cut and b["sfromtot"] < t_cut):
                continue
            if a["duration"] is None or b["duration"] is None:
                continue
            if a["duration"] <= 0.0 or b["duration"] <= 0.0:
                continue
            gap = b["sfromtot"] - (a["sfromtot"] + a["duration"])
            if not (-1.0 <= gap <= 60.0):
                continue
            if a["ICI_first"] is None or a["ICI_med"] is None:
                continue
            if a["ICI_first"] <= 0.0 or a["ICI_med"] <= 0.0:
                continue
            req = ("depth_last", "vspeed_mean", "pitch_mean", "odba_rms", "fluken")
            if any(a[k] is None for k in req):
                continue
            if min_depth is not None and a["depth_last"] < min_depth:
                continue

            pairs.append(
                {
                    "ind": ind,
                    "cluster": cluster,
                    "depth_last": a["depth_last"],
                    "vspeed_mean": a["vspeed_mean"],
                    "pitch_mean": a["pitch_mean"],
                    "odba_rms": a["odba_rms"],
                    "fluken": a["fluken"],
                    "ln_rc_dur": math.log(a["duration"]),
                    "ln_ici_med": math.log(a["ICI_med"]),
                    "ln_accel": math.log(a["ICI_first"]) - math.log(a["ICI_med"]),
                    "y": math.log(b["duration"]),
                }
            )
    return pairs


def ridge_predict(X_tr: np.ndarray, y_tr: np.ndarray, X_te: np.ndarray, lam: float = 1.0) -> np.ndarray:
    mu = np.mean(X_tr, axis=0)
    sd = np.std(X_tr, axis=0, ddof=0)
    sd = np.where(sd == 0.0, 1.0, sd)
    Xs_tr = (X_tr - mu) / sd
    Xs_te = (X_te - mu) / sd
    b0 = float(np.mean(y_tr))
    yc = y_tr - b0
    p = Xs_tr.shape[1]
    beta = np.linalg.solve(Xs_tr.T @ Xs_tr + lam * np.eye(p, dtype=np.float64), Xs_tr.T @ yc)
    return b0 + Xs_te @ beta


def eval_lodco(X0: np.ndarray, X1: np.ndarray, y: np.ndarray, clusters: list[str], lam: float = 1.0) -> dict:
    uniq = sorted(set(clusters))
    c_arr = np.asarray(clusters)
    m0_by, m1_by, dm_by, n_by = {}, {}, {}, {}
    for c in uniq:
        te = c_arr == c
        tr = ~te
        p0 = ridge_predict(X0[tr], y[tr], X0[te], lam=lam)
        p1 = ridge_predict(X1[tr], y[tr], X1[te], lam=lam)
        m0 = float(np.mean((y[te] - p0) ** 2))
        m1 = float(np.mean((y[te] - p1) ** 2))
        m0_by[c] = m0
        m1_by[c] = m1
        dm_by[c] = m0 - m1
        n_by[c] = int(np.sum(te))

    m0_mean = float(np.mean([m0_by[c] for c in uniq]))
    m1_mean = float(np.mean([m1_by[c] for c in uniq]))
    dmse = m0_mean - m1_mean
    pct = 100.0 * dmse / m0_mean if m0_mean > 0 else 0.0
    pos = sum(1 for c in uniq if dm_by[c] > 0.0)
    vals = np.array([dm_by[c] for c in uniq], dtype=np.float64)
    p_cl = exact_sign_flip_p(vals)
    return {
        "n_clusters": len(uniq),
        "n_rows": len(y),
        "mse0": m0_mean,
        "mse1": m1_mean,
        "dmse": dmse,
        "pct_dmse": pct,
        "pos_clusters": pos,
        "p_cluster": p_cl,
        "dmse_by_cluster": dm_by,
        "n_by_cluster": n_by,
    }


def exact_sign_flip_p(vals: np.ndarray) -> float:
    n = len(vals)
    obs = abs(float(np.mean(vals)))
    total = 1 << n
    cnt = 0
    for mask in range(total):
        s = 0.0
        for i in range(n):
            s += vals[i] if ((mask >> i) & 1) else -vals[i]
        if abs(s / n) >= obs - 1e-15:
            cnt += 1
    return cnt / total


def bootstrap_ci(vals: np.ndarray, n_boot: int, rng: np.random.Generator) -> tuple[float, float]:
    idx = rng.integers(0, len(vals), size=(n_boot, len(vals)))
    means = np.mean(vals[idx], axis=1)
    lo, hi = np.quantile(means, [0.025, 0.975])
    return float(lo), float(hi)


def circular_shift_lodco_p(
    pairs: list[dict],
    X0: np.ndarray,
    X_ac: np.ndarray,
    y: np.ndarray,
    clusters: list[str],
    dmse_obs: float,
    n_shifts: int,
    rng: np.random.Generator,
) -> float:
    tag_idx: dict[str, list[int]] = defaultdict(list)
    for i, r in enumerate(pairs):
        tag_idx[r["ind"]].append(i)
    multi = [np.asarray(tag_idx[t], dtype=np.int64) for t in sorted(tag_idx.keys()) if len(tag_idx[t]) >= 2]

    ge = 0
    for _ in range(n_shifts):
        X_sh = X_ac.copy()
        for idxs in multi:
            k = int(rng.integers(1, len(idxs)))
            X_sh[idxs] = np.roll(X_ac[idxs], k, axis=0)
        res_sh = eval_lodco(X0, np.hstack([X0, X_sh]), y, clusters, lam=1.0)
        if res_sh["dmse"] >= dmse_obs - 1e-15:
            ge += 1
    return float((1 + ge) / (n_shifts + 1))


def make_mats(pairs: list[dict]):
    c0 = ["depth_last", "vspeed_mean", "pitch_mean", "odba_rms", "fluken", "ln_rc_dur"]
    X0 = np.array([[r[k] for k in c0] for r in pairs], dtype=np.float64)
    X_med = np.array([[r["ln_ici_med"]] for r in pairs], dtype=np.float64)
    X_acc = np.array([[r["ln_accel"]] for r in pairs], dtype=np.float64)
    X_ac = np.hstack([X_med, X_acc])
    X1 = np.hstack([X0, X_ac])
    y = np.array([r["y"] for r in pairs], dtype=np.float64)
    clusters = [r["cluster"] for r in pairs]
    return X0, X_med, X_acc, X_ac, X1, y, clusters


def run_self_test() -> None:
    print("Running --self-test ...")
    rng = np.random.default_rng(SEED)
    for label, beta_ac in [("Null (no acoustic signal)", 0.0), ("Planted (+0.30 acoustic)", 0.30)]:
        pairs = []
        for c in range(12):
            cl = f"sw16_{100+c}"
            ind = f"{cl}a"
            for _ in range(40):
                d = float(rng.normal(400.0, 120.0))
                vs = float(rng.normal(0.0, 0.5))
                pm = float(rng.normal(0.0, 0.4))
                od = float(rng.uniform(0.5, 2.0))
                fl = float(rng.integers(0, 5))
                lr = float(rng.normal(3.5, 0.8))
                lm = float(rng.normal(-0.4, 0.3))
                la = float(rng.normal(0.1, 0.25))
                y = 2.0 + 0.001 * d + 0.1 * lr + beta_ac * lm / 0.3 + beta_ac * la / 0.25 + float(rng.normal(0.0, 0.5))
                pairs.append(
                    {
                        "ind": ind,
                        "cluster": cl,
                        "depth_last": d,
                        "vspeed_mean": vs,
                        "pitch_mean": pm,
                        "odba_rms": od,
                        "fluken": fl,
                        "ln_rc_dur": lr,
                        "ln_ici_med": lm,
                        "ln_accel": la,
                        "y": y,
                    }
                )
        X0, _, _, X_ac, X1, y, clusters = make_mats(pairs)
        res = eval_lodco(X0, X1, y, clusters, lam=1.0)
        p_sh = circular_shift_lodco_p(pairs, X0, X_ac, y, clusters, res["dmse"], 100, np.random.default_rng(SEED + 1))
        print(f"  [{label}] dMSE={res['dmse']:+.6f} ({res['pct_dmse']:+.2f}%), p_cl={res['p_cluster']:.4f}, p_sh={p_sh:.4f}")
        if beta_ac == 0.0:
            assert p_sh > 0.10, f"Null failed: p_sh={p_sh}"
        else:
            assert res["dmse"] > 0.0 and p_sh < 0.02, f"Planted failed: dMSE={res['dmse']}, p_sh={p_sh}"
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

    csv_path = args.data_dir / "s299r_supplement.csv"
    pairs_p1 = load_s299r_pairs(csv_path, pre_sonar_only=True, min_depth=None)
    pairs_g1 = load_s299r_pairs(csv_path, pre_sonar_only=True, min_depth=200.0)
    pairs_g3 = load_s299r_pairs(csv_path, pre_sonar_only=False, min_depth=None)

    X0, X_med, X_acc, X_ac, X1, y, clusters = make_mats(pairs_p1)
    p1 = eval_lodco(X0, X1, y, clusters, lam=1.0)
    p1["n_tags"] = len(set(r["ind"] for r in pairs_p1))
    p1["p_shift"] = circular_shift_lodco_p(
        pairs_p1, X0, X_ac, y, clusters, p1["dmse"], 500, np.random.default_rng(SEED)
    )
    cl_vals = np.array([p1["dmse_by_cluster"][c] for c in sorted(p1["dmse_by_cluster"].keys())], dtype=np.float64)
    p1["ci95"] = list(bootstrap_ci(cl_vals, 2000, np.random.default_rng(SEED + 5)))

    g2a = eval_lodco(X0, np.hstack([X0, X_med]), y, clusters, lam=1.0)
    g2b = eval_lodco(X0, np.hstack([X0, X_acc]), y, clusters, lam=1.0)

    X0_1, _, _, X_ac_1, X1_1, y_1, cl_1 = make_mats(pairs_g1)
    g1 = eval_lodco(X0_1, X1_1, y_1, cl_1, lam=1.0)
    g1["n_tags"] = len(set(r["ind"] for r in pairs_g1))
    g1["p_shift"] = circular_shift_lodco_p(
        pairs_g1, X0_1, X_ac_1, y_1, cl_1, g1["dmse"], 500, np.random.default_rng(SEED + 10)
    )

    X0_3, _, _, X_ac_3, X1_3, y_3, cl_3 = make_mats(pairs_g3)
    g3 = eval_lodco(X0_3, X1_3, y_3, cl_3, lam=1.0)
    g3["n_tags"] = len(set(r["ind"] for r in pairs_g3))
    g3["p_shift"] = circular_shift_lodco_p(
        pairs_g3, X0_3, X_ac_3, y_3, cl_3, g3["dmse"], 500, np.random.default_rng(SEED + 20)
    )

    if (
        p1["dmse"] > 0.0
        and p1["pct_dmse"] >= 1.0
        and p1["p_cluster"] <= 0.01
        and p1["p_shift"] <= 0.01
        and g1["dmse"] > 0.0
        and g1["p_cluster"] <= 0.025
    ):
        verdict = "ACOUSTICS_FORECAST_BUZZ_DUR"
    elif p1["dmse"] <= 0.0 or p1["p_cluster"] > 0.05 or p1["p_shift"] > 0.05 or p1["pct_dmse"] < 0.5:
        verdict = "NOT_SUPPORTED"
    else:
        verdict = "INCONCLUSIVE"

    print("=== S299R PRECEDING SEARCH-CLICK PACE/ACCEL -> BUZZ DURATION ===")
    print(
        f"P1 pre-sonar LODCO     | cl={p1['n_clusters']} tags={p1['n_tags']} pairs={p1['n_rows']} | "
        f"MSE0={p1['mse0']:.6f} MSE1={p1['mse1']:.6f} dMSE={p1['dmse']:+.6f} ({p1['pct_dmse']:+.2f}%) | "
        f"pos={p1['pos_clusters']}/{p1['n_clusters']} p_cl={p1['p_cluster']:.4f} p_sh={p1['p_shift']:.4f} "
        f"CI=[{p1['ci95'][0]:+.6f}, {p1['ci95'][1]:+.6f}]"
    )
    print(
        f"G1 depth>=200m LODCO   | cl={g1['n_clusters']} tags={g1['n_tags']} pairs={g1['n_rows']} | "
        f"dMSE={g1['dmse']:+.6f} ({g1['pct_dmse']:+.2f}%) | pos={g1['pos_clusters']}/{g1['n_clusters']} "
        f"p_cl={g1['p_cluster']:.4f} p_sh={g1['p_shift']:.4f}"
    )
    print(
        f"G2a +ln(ICI_med) alone | dMSE={g2a['dmse']:+.6f} ({g2a['pct_dmse']:+.2f}%) | "
        f"pos={g2a['pos_clusters']}/{g2a['n_clusters']} p_cl={g2a['p_cluster']:.4f}"
    )
    print(
        f"G2b +ln_accel alone    | dMSE={g2b['dmse']:+.6f} ({g2b['pct_dmse']:+.2f}%) | "
        f"pos={g2b['pos_clusters']}/{g2b['n_clusters']} p_cl={g2b['p_cluster']:.4f}"
    )
    print(
        f"G3 all-BP LODCO        | cl={g3['n_clusters']} tags={g3['n_tags']} pairs={g3['n_rows']} | "
        f"dMSE={g3['dmse']:+.6f} ({g3['pct_dmse']:+.2f}%) | pos={g3['pos_clusters']}/{g3['n_clusters']} "
        f"p_cl={g3['p_cluster']:.4f} p_sh={g3['p_shift']:.4f}"
    )
    print(f"\nVERDICT: {verdict}")

    out = {
        "verdict": verdict,
        "P1_pre_sonar": p1,
        "G1_deep200": g1,
        "G2a_ln_ici_med": g2a,
        "G2b_ln_accel": g2b,
        "G3_all_bp": g3,
    }
    if args.json_out:
        args.json_out.write_text(json.dumps(out, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
