#!/usr/bin/env python3
"""Does dive-bottom acoustic foraging activity forecast ensuing surface recovery silence? (S429C)

Implements experiments/s429c-inter-dive-surface-pause/plan.md verbatim.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

SHA_CLALL = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
SHA_TAGS = "4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6"
SEED = 20261224


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_tag_meta(path: Path) -> dict[str, dict]:
    if sha256_file(path) != SHA_TAGS:
        raise ValueError(f"SHA-256 mismatch for {path.name}")
    meta = {}
    with path.open("r", encoding="utf-8-sig") as f:
        f.readline()
        for line in f:
            parts = line.strip().split()
            if len(parts) < 5:
                continue
            tag = parts[1].strip('"')
            loc = parts[2].strip('"')
            meta[tag] = {"region": loc, "year": parts[3].strip('"'), "sex": parts[4].strip('"')}
    return meta


def load_clall(path: Path) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    if sha256_file(path) != SHA_CLALL:
        raise ValueError(f"SHA-256 mismatch for {path.name}")
    raw_t: dict[str, list[float]] = defaultdict(list)
    raw_z: dict[str, list[float]] = defaultdict(list)
    with path.open("r", encoding="utf-8-sig") as f:
        f.readline()
        for line in f:
            parts = line.split()
            if len(parts) < 4:
                continue
            ts = parts[1]
            zs = parts[3]
            if ts == "NA" or zs == "NA":
                continue
            try:
                tv = float(ts)
                zv = float(zs)
            except ValueError:
                continue
            if not (math.isfinite(tv) and math.isfinite(zv)):
                continue
            tag = parts[2].strip('"')
            raw_t[tag].append(tv)
            raw_z[tag].append(zv)
    out = {}
    for tag in sorted(raw_t.keys()):
        t = np.asarray(raw_t[tag], dtype=np.float64)
        z = np.asarray(raw_z[tag], dtype=np.float64)
        order = np.argsort(t, kind="mergesort")
        out[tag] = (t[order], z[order])
    return out


def usual_mask(t: np.ndarray) -> np.ndarray:
    if len(t) == 0:
        return np.zeros(0, dtype=bool)
    if len(t) == 1:
        return np.ones(1, dtype=bool)
    g = np.diff(t)
    return (np.r_[9.0, g] > 0.2) & (np.r_[g, 9.0] > 0.2)


def extract_dive_pairs(
    tags_data: dict[str, tuple[np.ndarray, np.ndarray]],
    tag_meta: dict[str, dict],
    listed_only: bool,
) -> list[dict]:
    rows = []
    for tag in sorted(tags_data.keys()):
        if listed_only and tag not in tag_meta:
            continue
        region = tag_meta[tag]["region"] if tag in tag_meta else "Unlisted"
        t, z = tags_data[tag]
        if len(t) < 2:
            continue
        um = usual_mask(t)
        gaps = np.diff(t)
        splits = np.where(gaps > 600.0)[0] + 1
        starts = np.r_[0, splits]
        ends = np.r_[splits, len(t)]
        n_dives = len(starts)
        if n_dives < 2:
            continue

        for d in range(n_dives - 1):
            s0, e0 = int(starts[d]), int(ends[d])
            s1, e1 = int(starts[d + 1]), int(ends[d + 1])
            td, zd, umd = t[s0:e0], z[s0:e0], um[s0:e0]
            tn, zn = t[s1:e1], z[s1:e1]

            max_z = float(np.max(zd))
            max_z_next = float(np.max(zn))
            if max_z < 200.0 or max_z_next < 200.0:
                continue
            dive_dur = float(td[-1] - td[0])
            if dive_dur < 300.0:
                continue
            surface_gap = float(tn[0] - td[-1])
            if not (600.0 < surface_gap <= 3600.0):
                continue

            # Usual intervals within dive d
            tu = td[umd]
            zu = zd[umd]
            if len(tu) < 2:
                continue
            icis = np.diff(tu)
            valid = (zu[:-1] >= 0.0) & (zu[1:] >= 0.0) & (icis > 0.20) & (icis <= 2.50)
            if int(np.sum(valid)) < 30:
                continue
            mean_ln_ici = float(np.mean(np.log(icis[valid])))

            # Bottom-phase foraging-pause fraction
            bot_mask = zd >= 0.75 * max_z
            tb = td[bot_mask]
            if len(tb) < 20:
                continue
            bot_span = float(tb[-1] - tb[0])
            if bot_span < 60.0:
                continue
            dt_b = np.diff(tb)
            pause_frac = float(np.sum(dt_b[dt_b > 2.50]) / bot_span)

            rows.append(
                {
                    "tag": tag,
                    "region": region,
                    "ln_dive_dur": math.log(dive_dur),
                    "max_dive_z_km": max_z / 1000.0,
                    "pause_frac": pause_frac,
                    "mean_ln_ici": mean_ln_ici,
                    "y": math.log(surface_gap),
                }
            )
    return rows


def ridge_predict(X_tr: np.ndarray, y_tr: np.ndarray, X_te: np.ndarray, lam: float = 1.0) -> np.ndarray:
    mu = np.mean(X_tr, axis=0)
    sd = np.std(X_tr, axis=0, ddof=0)
    sd = np.where(sd == 0.0, 1.0, sd)
    Xs_tr = (X_tr - mu) / sd
    Xs_te = (X_te - mu) / sd
    b0 = float(np.mean(y_tr))
    yc = y_tr - b0
    p = Xs_tr.shape[1]
    A = Xs_tr.T @ Xs_tr + lam * np.eye(p, dtype=np.float64)
    rhs = Xs_tr.T @ yc
    beta = np.linalg.solve(A, rhs)
    return b0 + Xs_te @ beta


def eval_cv(
    X0: np.ndarray,
    X1: np.ndarray,
    y: np.ndarray,
    groups: list[str],
    lam: float = 1.0,
) -> dict:
    uniq = sorted(set(groups))
    g_arr = np.asarray(groups)
    mse0_by_g = {}
    mse1_by_g = {}
    dmse_by_g = {}
    n_by_g = {}
    for g in uniq:
        te = g_arr == g
        tr = ~te
        p0 = ridge_predict(X0[tr], y[tr], X0[te], lam=lam)
        p1 = ridge_predict(X1[tr], y[tr], X1[te], lam=lam)
        m0 = float(np.mean((y[te] - p0) ** 2))
        m1 = float(np.mean((y[te] - p1) ** 2))
        mse0_by_g[g] = m0
        mse1_by_g[g] = m1
        dmse_by_g[g] = m0 - m1
        n_by_g[g] = int(np.sum(te))

    m0_mean = float(np.mean([mse0_by_g[g] for g in uniq]))
    m1_mean = float(np.mean([mse1_by_g[g] for g in uniq]))
    dmse = m0_mean - m1_mean
    pct = 100.0 * dmse / m0_mean if m0_mean > 0 else 0.0
    pos = sum(1 for g in uniq if dmse_by_g[g] > 0.0)
    return {
        "n_groups": len(uniq),
        "n_rows": len(y),
        "mse0": m0_mean,
        "mse1": m1_mean,
        "dmse": dmse,
        "pct_dmse": pct,
        "pos_groups": pos,
        "dmse_by_group": dmse_by_g,
        "n_by_group": n_by_g,
    }


def exact_sign_flip_p(vals: np.ndarray) -> float:
    n = len(vals)
    obs = abs(float(np.mean(vals)))
    cnt = 0
    total = 1 << n
    for mask in range(total):
        s = 0.0
        for i in range(n):
            s += vals[i] if ((mask >> i) & 1) else -vals[i]
        if abs(s / n) >= obs - 1e-15:
            cnt += 1
    return cnt / total


def mc_sign_flip_p(vals: np.ndarray, n_flips: int, rng: np.random.Generator) -> float:
    obs = abs(float(np.mean(vals)))
    signs = rng.choice([-1.0, 1.0], size=(n_flips, len(vals)))
    means = np.abs(np.mean(signs * vals[None, :], axis=1))
    return float((1 + np.sum(means >= obs - 1e-15)) / (n_flips + 1))


def bootstrap_ci(vals: np.ndarray, n_boot: int, rng: np.random.Generator) -> tuple[float, float]:
    idx = rng.integers(0, len(vals), size=(n_boot, len(vals)))
    means = np.mean(vals[idx], axis=1)
    lo, hi = np.quantile(means, [0.025, 0.975])
    return float(lo), float(hi)


def circular_shift_loro_p(
    rows: list[dict],
    X0: np.ndarray,
    X_ac: np.ndarray,
    y: np.ndarray,
    regions: list[str],
    dmse_obs: float,
    n_shifts: int,
    rng: np.random.Generator,
) -> float:
    tag_idx: dict[str, list[int]] = defaultdict(list)
    for i, r in enumerate(rows):
        tag_idx[r["tag"]].append(i)
    multi_tags = [np.asarray(tag_idx[t], dtype=np.int64) for t in sorted(tag_idx.keys()) if len(tag_idx[t]) >= 2]

    ge = 0
    for _ in range(n_shifts):
        X_ac_sh = X_ac.copy()
        for idxs in multi_tags:
            k = int(rng.integers(1, len(idxs)))
            X_ac_sh[idxs] = np.roll(X_ac[idxs], k, axis=0)
        X1_sh = np.hstack([X0, X_ac_sh])
        res_sh = eval_cv(X0, X1_sh, y, regions, lam=1.0)
        if res_sh["dmse"] >= dmse_obs - 1e-15:
            ge += 1
    return float((1 + ge) / (n_shifts + 1))


def run_self_test() -> None:
    print("Running --self-test ...")
    rng = np.random.default_rng(SEED)
    for label, beta_ac in [("Null (no acoustic signal)", 0.0), ("Planted (+0.25 acoustic)", 0.25)]:
        rows = []
        for r_idx in range(7):
            reg = f"R{r_idx}"
            for t_idx in range(10):
                tag = f"{reg}_T{t_idx}"
                for _ in range(8):
                    ld = float(rng.normal(7.5, 0.3))
                    mz = float(rng.normal(0.8, 0.2))
                    pf = float(rng.uniform(0.05, 0.45))
                    ml = float(rng.normal(-0.3, 0.25))
                    y = 6.5 + 0.3 * ld + 0.2 * mz + beta_ac * (pf - 0.25) / 0.12 - beta_ac * (ml + 0.3) / 0.25 + float(rng.normal(0.0, 0.30))
                    rows.append(
                        {
                            "tag": tag,
                            "region": reg,
                            "ln_dive_dur": ld,
                            "max_dive_z_km": mz,
                            "pause_frac": pf,
                            "mean_ln_ici": ml,
                            "y": y,
                        }
                    )
        X0 = np.array([[r["ln_dive_dur"], r["max_dive_z_km"]] for r in rows], dtype=np.float64)
        X_ac = np.array([[r["pause_frac"], r["mean_ln_ici"]] for r in rows], dtype=np.float64)
        X1 = np.hstack([X0, X_ac])
        y = np.array([r["y"] for r in rows], dtype=np.float64)
        regs = [r["region"] for r in rows]
        res = eval_cv(X0, X1, y, regs, lam=1.0)
        p_sh = circular_shift_loro_p(rows, X0, X_ac, y, regs, res["dmse"], 100, np.random.default_rng(SEED + 1))
        print(f"  [{label}] dMSE={res['dmse']:+.6f} ({res['pct_dmse']:+.2f}%), p_shift={p_sh:.4f}")
        if beta_ac == 0.0:
            assert p_sh > 0.10, f"Null failed: p_shift={p_sh}"
        else:
            assert res["dmse"] > 0.0 and p_sh < 0.02, f"Planted failed: dMSE={res['dmse']}, p_shift={p_sh}"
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

    tag_meta = load_tag_meta(args.data_dir / "ListOfTagsUsed.txt")
    tags_data = load_clall(args.data_dir / "clall.txt")

    rows_listed = extract_dive_pairs(tags_data, tag_meta, listed_only=True)
    rows_all = extract_dive_pairs(tags_data, tag_meta, listed_only=False)

    def make_mats(rows):
        X0 = np.array([[r["ln_dive_dur"], r["max_dive_z_km"]] for r in rows], dtype=np.float64)
        X_pf = np.array([[r["pause_frac"]] for r in rows], dtype=np.float64)
        X_ml = np.array([[r["mean_ln_ici"]] for r in rows], dtype=np.float64)
        X_ac = np.hstack([X_pf, X_ml])
        X1 = np.hstack([X0, X_ac])
        y = np.array([r["y"] for r in rows], dtype=np.float64)
        return X0, X_pf, X_ml, X_ac, X1, y

    X0, X_pf, X_ml, X_ac, X1, y = make_mats(rows_listed)
    regions = [r["region"] for r in rows_listed]
    tags_l = [r["tag"] for r in rows_listed]

    # P1: LORO
    p1 = eval_cv(X0, X1, y, regions, lam=1.0)
    reg_vals = np.array([p1["dmse_by_group"][g] for g in sorted(p1["dmse_by_group"].keys())], dtype=np.float64)
    p1["p_region"] = exact_sign_flip_p(reg_vals)
    p1["p_shift"] = circular_shift_loro_p(
        rows_listed, X0, X_ac, y, regions, p1["dmse"], 500, np.random.default_rng(SEED)
    )

    # G1: LOTO (listed)
    g1 = eval_cv(X0, X1, y, tags_l, lam=1.0)
    tag_vals = np.array([g1["dmse_by_group"][g] for g in sorted(g1["dmse_by_group"].keys())], dtype=np.float64)
    rng_g1 = np.random.default_rng(SEED + 10)
    g1["p_tag"] = mc_sign_flip_p(tag_vals, 10000, rng_g1)
    g1["ci95"] = list(bootstrap_ci(tag_vals, 2000, rng_g1))

    # G2: single-feature LORO ablations
    g2_pf = eval_cv(X0, np.hstack([X0, X_pf]), y, regions, lam=1.0)
    g2_pf["p_region"] = exact_sign_flip_p(
        np.array([g2_pf["dmse_by_group"][g] for g in sorted(g2_pf["dmse_by_group"].keys())], dtype=np.float64)
    )
    g2_ml = eval_cv(X0, np.hstack([X0, X_ml]), y, regions, lam=1.0)
    g2_ml["p_region"] = exact_sign_flip_p(
        np.array([g2_ml["dmse_by_group"][g] for g in sorted(g2_ml["dmse_by_group"].keys())], dtype=np.float64)
    )

    # G3: all tags LOTO
    X0_a, _, _, _, X1_a, y_a = make_mats(rows_all)
    tags_a = [r["tag"] for r in rows_all]
    g3 = eval_cv(X0_a, X1_a, y_a, tags_a, lam=1.0)
    tag_vals_a = np.array([g3["dmse_by_group"][g] for g in sorted(g3["dmse_by_group"].keys())], dtype=np.float64)
    rng_g3 = np.random.default_rng(SEED + 20)
    g3["p_tag"] = mc_sign_flip_p(tag_vals_a, 10000, rng_g3)
    g3["ci95"] = list(bootstrap_ci(tag_vals_a, 2000, rng_g3))

    # Frozen decision rules
    if (
        p1["dmse"] > 0.0
        and p1["pct_dmse"] >= 1.0
        and p1["p_region"] <= 0.02
        and p1["p_shift"] <= 0.01
        and g1["dmse"] > 0.0
        and g1["p_tag"] <= 0.01
    ):
        verdict = "ACOUSTICS_FORECAST_SURFACE"
    elif p1["dmse"] <= 0.0 or p1["p_region"] > 0.05 or p1["p_shift"] > 0.05 or p1["pct_dmse"] < 0.5:
        verdict = "NOT_SUPPORTED"
    else:
        verdict = "INCONCLUSIVE"

    print("=== S429C DIVE-BOTTOM ACOUSTICS -> SURFACE RECOVERY SILENCE ===")
    print(
        f"P1 LORO (listed) | regs={p1['n_groups']} tags={g1['n_groups']} pairs={p1['n_rows']} | "
        f"MSE0={p1['mse0']:.6f} MSE1={p1['mse1']:.6f} dMSE={p1['dmse']:+.6f} ({p1['pct_dmse']:+.2f}%) | "
        f"pos={p1['pos_groups']}/{p1['n_groups']} p_reg={p1['p_region']:.4f} p_sh={p1['p_shift']:.4f}"
    )
    for reg in sorted(p1["dmse_by_group"].keys()):
        print(f"    {reg:15s}: n={p1['n_by_group'][reg]:3d}, dMSE={p1['dmse_by_group'][reg]:+.6f}")
    print(
        f"G1 LOTO (listed) | tags={g1['n_groups']} pairs={g1['n_rows']} | "
        f"dMSE={g1['dmse']:+.6f} ({g1['pct_dmse']:+.2f}%) | pos={g1['pos_groups']}/{g1['n_groups']} "
        f"p_tag={g1['p_tag']:.4f} CI=[{g1['ci95'][0]:+.6f}, {g1['ci95'][1]:+.6f}]"
    )
    print(
        f"G2a LORO +pause_frac  | dMSE={g2_pf['dmse']:+.6f} ({g2_pf['pct_dmse']:+.2f}%) | "
        f"pos={g2_pf['pos_groups']}/{g2_pf['n_groups']} p_reg={g2_pf['p_region']:.4f}"
    )
    print(
        f"G2b LORO +mean_ln_ici | dMSE={g2_ml['dmse']:+.6f} ({g2_ml['pct_dmse']:+.2f}%) | "
        f"pos={g2_ml['pos_groups']}/{g2_ml['n_groups']} p_reg={g2_ml['p_region']:.4f}"
    )
    print(
        f"G3 LOTO (all tags)    | tags={g3['n_groups']} pairs={g3['n_rows']} | "
        f"dMSE={g3['dmse']:+.6f} ({g3['pct_dmse']:+.2f}%) | pos={g3['pos_groups']}/{g3['n_groups']} "
        f"p_tag={g3['p_tag']:.4f} CI=[{g3['ci95'][0]:+.6f}, {g3['ci95'][1]:+.6f}]"
    )
    print(f"\nVERDICT: {verdict}")

    out = {
        "verdict": verdict,
        "P1_loro": p1,
        "G1_loto_listed": g1,
        "G2a_loro_pause_frac": g2_pf,
        "G2b_loro_mean_ln_ici": g2_ml,
        "G3_loto_all": g3,
    }
    if args.json_out:
        args.json_out.write_text(json.dumps(out, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
