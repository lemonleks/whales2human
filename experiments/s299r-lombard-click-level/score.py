#!/usr/bin/env python3
"""Within-whale Lombard effect in regular search-click level on S299R pre-exposure baseline.

Implements experiments/s299r-lombard-click-level/plan.md verbatim.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

EXPECTED_SHA256 = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"
SONAR_TYPES = {"CAS", "HPS", "MPS"}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_float(raw: str | None) -> float | None:
    if raw is None:
        return None
    s = raw.strip()
    if not s or s.upper() in {"NA", "NAN", "NULL"}:
        return None
    try:
        v = float(s)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def load_s299r_pre(data_dir: Path) -> dict[str, list[dict]]:
    p = data_dir / "s299r_supplement.csv"
    if not p.exists():
        p = data_dir / "Supplement_data.csv"
    if not p.exists():
        raise FileNotFoundError(f"Missing S299R file in {data_dir}")
    if sha256_file(p) != EXPECTED_SHA256:
        raise ValueError(f"SHA-256 mismatch for {p.name}")

    first_sonar: dict[str, float] = {}
    raw_by_tag: dict[str, list[dict]] = defaultdict(list)

    with p.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            ind = (row.get("ind", "") or "").strip()
            t0 = parse_float(row.get("sfromtot"))
            et = (row.get("ExposureType", "") or "").strip()
            if not ind or t0 is None:
                continue
            if et in SONAR_TYPES:
                if ind not in first_sonar or t0 < first_sonar[ind]:
                    first_sonar[ind] = t0
                continue
            if et != "BP" or (row.get("label", "") or "").strip() != "RC":
                continue
            dur = parse_float(row.get("duration"))
            zp = parse_float(row.get("zpeak0"))
            r2 = parse_float(row.get("rms2_25"))
            r1 = parse_float(row.get("rms1_25"))
            df = parse_float(row.get("depth_first"))
            vs = parse_float(row.get("vspeed_mean"))
            pm = parse_float(row.get("pitch_mean"))
            od = parse_float(row.get("odba_rms"))
            fl = parse_float(row.get("fluken"))
            im = parse_float(row.get("ICI_med"))
            if any(v is None for v in (dur, zp, r2, r1, df, vs, pm, od, fl, im)):
                continue
            if dur <= 0.0 or not (0.20 <= im <= 2.50):
                continue
            raw_by_tag[ind].append({
                "ind": ind,
                "cluster": ind[:8],
                "t0": t0,
                "dur": dur,
                "zpeak0": zp,
                "rms2_25": r2,
                "rms1_25": r1,
                "odba": od,
                "x0": [df, vs, pm, od, fl, math.log(im), math.log(dur)],
            })

    out: dict[str, list[dict]] = {}
    for ind in sorted(raw_by_tag):
        cut = first_sonar.get(ind, math.inf)
        recs = sorted([r for r in raw_by_tag[ind] if r["t0"] < cut], key=lambda x: x["t0"])
        if len(recs) >= 20:
            out[ind] = recs
    return out


CLIP_DB = 187.9


def log_phi_and_imr(u: float) -> tuple[float, float]:
    """Return (ln Phi(u), phi(u) / Phi(u)) stably for all real u."""
    if u > -25.0:
        Phi = 0.5 * math.erfc(-u / math.sqrt(2.0))
        phi = math.exp(-0.5 * u * u) / math.sqrt(2.0 * math.pi)
        return math.log(Phi), phi / Phi
    # Asymptotic Mills ratio for large negative u
    inv_u = 1.0 / u
    inv_u2 = inv_u * inv_u
    imr = -u - inv_u + 2.0 * inv_u * inv_u2
    log_Phi = -0.5 * u * u - 0.5 * math.log(2.0 * math.pi) - math.log(imr)
    return log_Phi, imr


def tobit_right_censored_slope(X_cov: np.ndarray, cue: np.ndarray, y: np.ndarray, cap: float = CLIP_DB) -> float:
    """Exact right-censored normal (Tobit) MLE via Olsen (1978) globally concave Newton-Raphson."""
    n = len(y)
    # Standardize covariates + cue for numerical conditioning
    X_raw = np.column_stack([X_cov, cue])
    mu = X_raw.mean(axis=0)
    sd = X_raw.std(axis=0, ddof=1)
    sd_s = np.where(sd > 0.0, sd, 1.0)
    Z = np.column_stack([np.ones(n, dtype=np.float64), (X_raw - mu) / sd_s])
    p = Z.shape[1]

    # Shift y by cap so censoring threshold is 0.0
    ys = y - cap
    cens = ys >= 0.0
    unc = ~cens

    # Initialize from OLS on uncensored (or all) rows
    beta0 = np.linalg.solve(Z.T @ Z + 1e-8 * np.eye(p), Z.T @ ys)
    resid = ys - Z @ beta0
    sig0 = max(float(np.std(resid, ddof=1)), 0.5)
    gamma = 1.0 / sig0
    theta = beta0 * gamma

    def obj_grad_hess(th: np.ndarray, gm: float):
        eta = Z @ th
        ll = 0.0
        g_th = np.zeros(p, dtype=np.float64)
        g_gm = 0.0
        H_tt = np.zeros((p, p), dtype=np.float64)
        H_tg = np.zeros(p, dtype=np.float64)
        H_gg = 0.0

        # Uncensored
        Zu = Z[unc]
        yu = ys[unc]
        zu = gm * yu - eta[unc]
        nu = len(yu)
        ll += nu * math.log(gm) - 0.5 * float(np.dot(zu, zu))
        g_th += Zu.T @ zu
        g_gm += nu / gm - float(np.dot(zu, yu))
        H_tt -= Zu.T @ Zu
        H_tg += Zu.T @ yu
        H_gg -= nu / (gm * gm) + float(np.dot(yu, yu))

        # Right-censored at ys >= 0 (cap shifted to 0 -> u_i = eta_i)
        Zc = Z[cens]
        uc = eta[cens]
        if len(uc) > 0:
            imr = np.empty(len(uc), dtype=np.float64)
            w = np.empty(len(uc), dtype=np.float64)
            for idx, uval in enumerate(uc):
                lp, lam = log_phi_and_imr(float(uval))
                ll += lp
                imr[idx] = lam
                w[idx] = max(lam * (lam + float(uval)), 1e-12)
            g_th += Zc.T @ imr
            H_tt -= (Zc * w[:, None]).T @ Zc

        grad = np.r_[g_th, g_gm]
        H = np.zeros((p + 1, p + 1), dtype=np.float64)
        H[:p, :p] = H_tt
        H[:p, p] = H_tg
        H[p, :p] = H_tg
        H[p, p] = H_gg
        return ll, grad, H

    for _ in range(60):
        ll, grad, H = obj_grad_hess(theta, gamma)
        if float(np.max(np.abs(grad))) < 1e-10:
            break
        step = np.linalg.solve(-H + 1e-10 * np.eye(p + 1), grad)
        alpha = 1.0
        while alpha > 1e-8:
            gm_new = gamma + alpha * float(step[-1])
            if gm_new > 1e-6:
                th_new = theta + alpha * step[:-1]
                ll_new, _, _ = obj_grad_hess(th_new, gm_new)
                if ll_new >= ll - 1e-12:
                    theta, gamma = th_new, gm_new
                    break
            alpha *= 0.5
        else:
            break

    beta_std = theta / gamma
    return float(beta_std[-1] / sd_s[-1])


def eval_tobit_posthoc(by_tag: dict[str, list[dict]], exclude_tags: set[str] | None = None, seed: int = 20261224) -> dict:
    tag_slopes = {}
    clip_counts = {}
    by_cluster: dict[str, list[str]] = defaultdict(list)
    n_rows = 0
    n_clipped = 0
    for ind in sorted(by_tag):
        if exclude_tags and ind in exclude_tags:
            continue
        v = by_tag[ind]
        X = np.asarray([r["x0"] for r in v], dtype=np.float64)
        c = np.asarray([r["rms2_25"] for r in v], dtype=np.float64)
        y = np.asarray([r["zpeak0"] for r in v], dtype=np.float64)
        nc = int(np.sum(y >= CLIP_DB))
        clip_counts[ind] = {"n": len(y), "clipped": nc}
        n_rows += len(y)
        n_clipped += nc
        sl = tobit_right_censored_slope(X, c, y, cap=CLIP_DB)
        tag_slopes[ind] = sl
        by_cluster[ind[:8]].append(ind)

    clusters = sorted(by_cluster)
    cl_vals = [float(np.mean([tag_slopes[t] for t in by_cluster[cl]])) for cl in clusters]
    b_cl = float(np.mean(cl_vals))
    rng = np.random.default_rng(seed)
    p_cl = exact_sign_flip(cl_vals)
    ci_lo, ci_hi = boot_ci(cl_vals, rng)
    return {
        "n_rows": n_rows,
        "n_clipped": n_clipped,
        "n_tags": len(tag_slopes),
        "n_clusters": len(clusters),
        "b_cluster": b_cl,
        "pos_clusters": sum(1 for v in cl_vals if v > 0.0),
        "p_cluster": p_cl,
        "ci_lo": ci_lo,
        "ci_hi": ci_hi,
        "clip_counts": clip_counts,
        "tag_slopes": tag_slopes,
    }


def ols_last_slope(X_cov: np.ndarray, cue: np.ndarray, y: np.ndarray, add_intercept: bool = True) -> float:
    n = len(y)
    if add_intercept:
        A = np.column_stack([np.ones(n, dtype=np.float64), X_cov, cue])
    else:
        A = np.column_stack([X_cov, cue])
    beta = np.linalg.solve(A.T @ A, A.T @ y)
    return float(beta[-1])


def exact_sign_flip(vals: list[float]) -> float:
    c = len(vals)
    if c == 0:
        return 1.0
    obs = abs(sum(vals) / c)
    tot = 1 << c
    cnt = 0
    for mask in range(tot):
        s = 0.0
        for i in range(c):
            s += vals[i] if ((mask >> i) & 1) else -vals[i]
        if abs(s / c) >= obs - 1e-15:
            cnt += 1
    return cnt / tot


def boot_ci(vals: list[float], rng: np.random.Generator, n_boot: int = 2000) -> tuple[float, float]:
    arr = np.asarray(vals, dtype=np.float64)
    idx = rng.integers(0, len(arr), size=(n_boot, len(arr)))
    lo, hi = np.quantile(arr[idx].mean(axis=1), [0.025, 0.975], method="linear")
    return float(lo), float(hi)


def eval_within_tag_ols(
    tag_arrays: dict[str, tuple[np.ndarray, np.ndarray, np.ndarray]],
    add_intercept: bool = True,
    n_shifts: int = 500,
    seed: int = 20261224,
) -> dict:
    """Evaluate within-tag OLS slope(y ~ X_cov + cue) aggregated to equal-day-cluster mean."""
    tags = sorted(tag_arrays.keys())
    tag_slopes: dict[str, float] = {}
    by_cluster: dict[str, list[str]] = defaultdict(list)
    n_rows = 0

    # Precompute projection matrices per tag for fast circular-shift null
    # For y ~ M + cue where M = [1, X_cov], partial slope is (c^T Q y) / (c^T Q c)
    # where Q = I - M (M^T M)^{-1} M^T, y_perp = Q y, c_perp = Q c!
    tag_proj = {}
    for tag in tags:
        X_cov, cue, y = tag_arrays[tag]
        n = len(y)
        n_rows += n
        if add_intercept:
            M = np.column_stack([np.ones(n, dtype=np.float64), X_cov])
        else:
            M = X_cov
        # QR factorization of M gives exact orthogonal projector Q = I - Qm Qm^T
        Qm, _ = np.linalg.qr(M, mode="reduced")
        y_perp = y - Qm @ (Qm.T @ y)
        c_perp = cue - Qm @ (Qm.T @ cue)
        den = float(np.dot(c_perp, c_perp))
        sl = float(np.dot(c_perp, y_perp) / den) if den > 0.0 else 0.0
        tag_slopes[tag] = sl
        by_cluster[tag[:8]].append(tag)
        tag_proj[tag] = (Qm, y_perp, cue, n)

    clusters = sorted(by_cluster.keys())
    n_cl = len(clusters)
    cl_vals = [float(np.mean([tag_slopes[t] for t in by_cluster[cl]])) for cl in clusters]
    b_cluster = float(np.mean(cl_vals))
    pos_cl = sum(1 for v in cl_vals if v > 0.0)

    rng = np.random.default_rng(seed)
    p_cluster = exact_sign_flip(cl_vals)
    ci_lo, ci_hi = boot_ci(cl_vals, rng)

    # 500-shift within-tag circular-shift null
    rng_s = np.random.default_rng(seed)
    null_means = np.zeros(n_shifts, dtype=np.float64)
    for cl in clusters:
        tlist = by_cluster[cl]
        w = 1.0 / (n_cl * len(tlist))
        for tag in tlist:
            Qm, y_perp, cue, n = tag_proj[tag]
            offs = rng_s.integers(1, n, size=n_shifts)
            svals = np.empty(n_shifts, dtype=np.float64)
            for k, off in enumerate(offs):
                cs = np.roll(cue, int(off))
                cp = cs - Qm @ (Qm.T @ cs)
                den = float(np.dot(cp, cp))
                svals[k] = float(np.dot(cp, y_perp) / den) if den > 0.0 else 0.0
            null_means += w * svals

    null_mean = float(null_means.mean())
    null_sd = float(null_means.std(ddof=1)) if n_shifts > 1 else 0.0
    p_shift = float((1 + np.sum(np.abs(null_means - null_mean) >= abs(b_cluster - null_mean) - 1e-15)) / (n_shifts + 1))

    return {
        "n_rows": n_rows,
        "n_tags": len(tags),
        "n_clusters": n_cl,
        "b_cluster": b_cluster,
        "pos_clusters": pos_cl,
        "p_cluster": p_cluster,
        "p_shift": p_shift,
        "null_mean": null_mean,
        "null_sd": null_sd,
        "ci_lo": ci_lo,
        "ci_hi": ci_hi,
        "cluster_means": {cl: v for cl, v in zip(clusters, cl_vals)},
    }


def fit_ridge(X_tr: np.ndarray, y_tr: np.ndarray, X_te: np.ndarray, lam: float = 1.0):
    mu = X_tr.mean(axis=0)
    sd = X_tr.std(axis=0, ddof=1)
    sd_s = np.where(sd > 0.0, sd, 1.0)
    Z_tr = (X_tr - mu) / sd_s
    Z_te = (X_te - mu) / sd_s
    ym = float(y_tr.mean())
    yc = y_tr - ym
    p = Z_tr.shape[1]
    beta = np.linalg.solve(Z_tr.T @ Z_tr + lam * np.eye(p, dtype=np.float64), Z_tr.T @ yc)
    return ym + Z_te @ beta, beta, sd_s


def lodco_diff(rows: list[dict], cue_arr: np.ndarray, lam: float = 1.0) -> dict:
    clusters = sorted({r["cluster"] for r in rows})
    X0 = np.asarray([r["dx0"] for r in rows], dtype=np.float64)
    X1 = np.column_stack([X0, cue_arr])
    y = np.asarray([r["dy"] for r in rows], dtype=np.float64)
    cl_arr = np.asarray([r["cluster"] for r in rows])

    m0s, m1s, dms, rels, betas = [], [], [], [], []
    se0_all, se1_all = [], []
    for cl in clusters:
        te = cl_arr == cl
        tr = ~te
        p0, _, _ = fit_ridge(X0[tr], y[tr], X0[te], lam=lam)
        p1, b1, sd1 = fit_ridge(X1[tr], y[tr], X1[te], lam=lam)
        se0 = (y[te] - p0) ** 2
        se1 = (y[te] - p1) ** 2
        m0 = float(se0.mean())
        m1 = float(se1.mean())
        dm = m0 - m1
        rg = 100.0 * dm / m0 if m0 > 0.0 else 0.0
        m0s.append(m0)
        m1s.append(m1)
        dms.append(dm)
        rels.append(rg)
        betas.append(float(b1[-1] / sd1[-1]))
        se0_all.append(se0)
        se1_all.append(se1)

    pm0 = float(np.concatenate(se0_all).mean())
    pm1 = float(np.concatenate(se1_all).mean())
    prel = 100.0 * (pm0 - pm1) / pm0 if pm0 > 0.0 else 0.0
    return {
        "n_diffs": len(rows),
        "n_clusters": len(clusters),
        "eq_mse0": float(np.mean(m0s)),
        "eq_mse1": float(np.mean(m1s)),
        "eq_rel_gain": float(np.mean(rels)),
        "pooled_rel_gain": prel,
        "pos_clusters": sum(1 for d in dms if d > 0.0),
        "mean_beta_raw": float(np.mean(betas)),
        "cluster_dmse": dms,
        "cluster_rel": rels,
    }


def eval_p2_diff(by_tag: dict[str, list[dict]], n_shifts: int = 500, seed: int = 20261224) -> dict:
    rows = []
    for ind in sorted(by_tag):
        recs = by_tag[ind]
        for i in range(1, len(recs)):
            gap = recs[i]["t0"] - (recs[i - 1]["t0"] + recs[i - 1]["dur"])
            if not (0.0 <= gap <= 120.0):
                continue
            dx0 = [a - b for a, b in zip(recs[i]["x0"], recs[i - 1]["x0"])]
            rows.append({
                "ind": ind,
                "cluster": ind[:8],
                "dx0": dx0,
                "dy": recs[i]["zpeak0"] - recs[i - 1]["zpeak0"],
                "drms": recs[i]["rms2_25"] - recs[i - 1]["rms2_25"],
            })

    cue = np.asarray([r["drms"] for r in rows], dtype=np.float64)
    res = lodco_diff(rows, cue, lam=1.0)
    rng = np.random.default_rng(seed)
    res["p_cluster"] = exact_sign_flip(res["cluster_dmse"])
    res["ci_lo"], res["ci_hi"] = boot_ci(res["cluster_rel"], rng)

    t_idxs: dict[str, list[int]] = defaultdict(list)
    for i, r in enumerate(rows):
        t_idxs[r["ind"]].append(i)
    groups = [np.asarray(t_idxs[k], dtype=np.int64) for k in sorted(t_idxs)]

    rng_s = np.random.default_rng(seed)
    null_g = np.empty(n_shifts, dtype=np.float64)
    for s in range(n_shifts):
        sh = cue.copy()
        for g in groups:
            if len(g) > 1:
                off = int(rng_s.integers(1, len(g)))
                sh[g] = np.roll(cue[g], off)
        null_g[s] = lodco_diff(rows, sh, lam=1.0)["eq_rel_gain"]
    res["p_shift"] = float((1 + np.sum(null_g >= res["eq_rel_gain"] - 1e-15)) / (n_shifts + 1))
    return res


def build_g3_dive_demeaned(by_tag: dict[str, list[dict]]) -> dict[str, tuple[np.ndarray, np.ndarray, np.ndarray]]:
    out = {}
    for ind, recs in sorted(by_tag.items()):
        # Split into dives at > 600 s gaps
        dives = []
        cur = [recs[0]]
        for r in recs[1:]:
            if r["t0"] - cur[-1]["t0"] > 600.0:
                if len(cur) >= 10:
                    dives.append(cur)
                cur = [r]
            else:
                cur.append(r)
        if len(cur) >= 10:
            dives.append(cur)

        xs, cs, ys = [], [], []
        for dv in dives:
            X = np.asarray([r["x0"] for r in dv], dtype=np.float64)
            c = np.asarray([r["rms2_25"] for r in dv], dtype=np.float64)
            y = np.asarray([r["zpeak0"] for r in dv], dtype=np.float64)
            xs.append(X - X.mean(axis=0))
            cs.append(c - c.mean())
            ys.append(y - y.mean())
        if xs:
            Xa = np.vstack(xs)
            ca = np.concatenate(cs)
            ya = np.concatenate(ys)
            if len(ya) >= 20:
                out[ind] = (Xa, ca, ya)
    return out


def decide_verdict(p1: dict, p2: dict, g1: dict, g3: dict) -> str:
    pos_frac = p1["pos_clusters"] / p1["n_clusters"]
    if (
        p1["b_cluster"] >= 0.10
        and p1["p_cluster"] <= 0.01
        and p1["p_shift"] <= 0.01
        and pos_frac >= 0.75
        and p2["eq_rel_gain"] >= 1.0
        and p2["p_shift"] <= 0.01
        and g1["b_cluster"] > 0.0
        and g1["p_shift"] <= 0.025
        and g3["b_cluster"] > 0.0
        and g3["p_shift"] <= 0.025
    ):
        return "LOMBARD_SUPPORTED"
    if p1["b_cluster"] <= 0.0 or p1["p_cluster"] > 0.05 or p1["p_shift"] > 0.05:
        return "NOT_SUPPORTED"
    return "INCONCLUSIVE_OR_CONFOUNDED"


def run_self_test() -> None:
    print("Running --self-test ...")
    rng = np.random.default_rng(20261224)
    by_null: dict[str, list[dict]] = {}
    by_pos: dict[str, list[dict]] = {}
    for c in range(12):
        ind = f"sw20_{100+c:03d}a"
        n = 120
        noise = np.zeros(n)
        for i in range(1, n):
            noise[i] = 0.75 * noise[i - 1] + rng.normal(0.0, 2.0)
        recs_n, recs_p = [], []
        t_cur = 0.0
        for i in range(n):
            t_cur += 20.0
            x0 = rng.normal(0.0, 1.0, size=7).tolist()
            y_base = 165.0 + 1.5 * x0[0] - 0.8 * x0[3] + float(rng.normal(0.0, 1.5))
            r2 = 95.0 + float(noise[i])
            recs_n.append({"ind": ind, "cluster": ind[:8], "t0": t_cur, "dur": 10.0, "zpeak0": y_base, "rms2_25": r2, "rms1_25": r2, "odba": x0[3], "x0": x0})
            recs_p.append({"ind": ind, "cluster": ind[:8], "t0": t_cur, "dur": 10.0, "zpeak0": y_base + 0.40 * float(noise[i]), "rms2_25": r2, "rms1_25": r2, "odba": x0[3], "x0": x0})
        by_null[ind] = recs_n
        by_pos[ind] = recs_p

    arr_n = {k: (np.asarray([r["x0"] for r in v]), np.asarray([r["rms2_25"] for r in v]), np.asarray([r["zpeak0"] for r in v])) for k, v in by_null.items()}
    arr_p = {k: (np.asarray([r["x0"] for r in v]), np.asarray([r["rms2_25"] for r in v]), np.asarray([r["zpeak0"] for r in v])) for k, v in by_pos.items()}
    p1_n = eval_within_tag_ols(arr_n, n_shifts=150, seed=101)
    p2_n = eval_p2_diff(by_null, n_shifts=100, seed=101)
    p1_p = eval_within_tag_ols(arr_p, n_shifts=150, seed=102)
    p2_p = eval_p2_diff(by_pos, n_shifts=100, seed=102)
    print(f"  [AR(1) null]    P1 b={p1_n['b_cluster']:+.4f} p_sh={p1_n['p_shift']:.4f} | P2 rel={p2_n['eq_rel_gain']:+.3f}%")
    print(f"  [Planted +0.40] P1 b={p1_p['b_cluster']:+.4f} p_sh={p1_p['p_shift']:.4f} | P2 rel={p2_p['eq_rel_gain']:+.3f}%")
    assert p1_n["p_shift"] > 0.10 and p2_n["eq_rel_gain"] < 0.5
    assert abs(p1_p["b_cluster"] - 0.40) < 0.05 and p1_p["p_shift"] < 0.01 and p2_p["eq_rel_gain"] > 5.0
    print("Self-test PASSED.")


def fmt_ols(label: str, r: dict) -> str:
    return (
        f"{label:28s} | n={r['n_rows']:4d} tags={r['n_tags']:2d} cl={r['n_clusters']:2d} | "
        f"b={r['b_cluster']:+.4f} dB/dB (pos={r['pos_clusters']}/{r['n_clusters']}) | "
        f"p_cl={r['p_cluster']:.4f} p_sh={r['p_shift']:.4f} CI=[{r['ci_lo']:+.4f}, {r['ci_hi']:+.4f}]"
    )


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=str, default=os.environ.get("W2H_DATA_DIR", "."))
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--json-out", type=str, default="")
    args = ap.parse_args()

    if args.self_test:
        run_self_test()
        return 0

    by_tag = load_s299r_pre(Path(args.data_dir))
    arr_p1 = {k: (np.asarray([r["x0"] for r in v]), np.asarray([r["rms2_25"] for r in v]), np.asarray([r["zpeak0"] for r in v])) for k, v in by_tag.items()}
    arr_s1 = {k: (np.asarray([r["x0"] for r in v]), np.asarray([r["rms1_25"] for r in v]), np.asarray([r["zpeak0"] for r in v])) for k, v in by_tag.items()}

    # G1: low flow noise (odba_rms <= median_tag(odba_rms))
    arr_g1 = {}
    for k, v in by_tag.items():
        med_od = float(np.median([r["odba"] for r in v]))
        sub = [r for r in v if r["odba"] <= med_od]
        if len(sub) >= 20:
            arr_g1[k] = (np.asarray([r["x0"] for r in sub]), np.asarray([r["rms2_25"] for r in sub]), np.asarray([r["zpeak0"] for r in sub]))

    # G2: lag-1 causal noise vs strictly-future noise placebo (on interior consecutive RC trains)
    arr_g2_prev, arr_g2_fut = {}, {}
    for k, v in by_tag.items():
        xs, cp, cf, ys = [], [], [], []
        for i in range(1, len(v) - 1):
            g_prev = v[i]["t0"] - (v[i - 1]["t0"] + v[i - 1]["dur"])
            g_next = v[i + 1]["t0"] - (v[i]["t0"] + v[i]["dur"])
            if 0.0 <= g_prev <= 120.0 and 0.0 <= g_next <= 120.0:
                xs.append(v[i]["x0"] + [v[i - 1]["zpeak0"]])
                cp.append(v[i - 1]["rms2_25"])
                cf.append(v[i + 1]["rms2_25"])
                ys.append(v[i]["zpeak0"])
        if len(ys) >= 20:
            Xa = np.asarray(xs, dtype=np.float64)
            ya = np.asarray(ys, dtype=np.float64)
            arr_g2_prev[k] = (Xa, np.asarray(cp, dtype=np.float64), ya)
            arr_g2_fut[k] = (Xa, np.asarray(cf, dtype=np.float64), ya)

    arr_g3 = build_g3_dive_demeaned(by_tag)

    p1 = eval_within_tag_ols(arr_p1, add_intercept=True)
    s1 = eval_within_tag_ols(arr_s1, add_intercept=True)
    g1 = eval_within_tag_ols(arr_g1, add_intercept=True)
    g2_prev = eval_within_tag_ols(arr_g2_prev, add_intercept=True)
    g2_fut = eval_within_tag_ols(arr_g2_fut, add_intercept=True)
    g3 = eval_within_tag_ols(arr_g3, add_intercept=False)
    p2 = eval_p2_diff(by_tag)

    # Post hoc 1: right-censored normal (Tobit MLE at 187.9 dB)
    tobit_all = eval_tobit_posthoc(by_tag)
    tobit_no_182b = eval_tobit_posthoc(by_tag, exclude_tags={"sw17_182b"})

    # Post hoc 2: duplicate (ind, sfromtot) audit & deduplicated P1
    by_tag_dedup = {}
    n_dups = 0
    for k, v in by_tag.items():
        seen = set()
        kept = []
        for r in v:
            key = (r["ind"], r["t0"])
            if key in seen:
                n_dups += 1
                continue
            seen.add(key)
            kept.append(r)
        by_tag_dedup[k] = kept
    arr_dedup = {k: (np.asarray([r["x0"] for r in v]), np.asarray([r["rms2_25"] for r in v]), np.asarray([r["zpeak0"] for r in v])) for k, v in by_tag_dedup.items()}
    p1_dedup = eval_within_tag_ols(arr_dedup, add_intercept=True, n_shifts=500)

    verdict = decide_verdict(p1, p2, g1, g3)

    print("=== P1, SECONDARY & GUARDS (Within-Tag Partial OLS, Equal-Cluster Mean) ===")
    print(fmt_ols("P1: zpeak0 ~ rms2_25", p1))
    print(fmt_ols("S1: zpeak0 ~ rms1_25", s1))
    print(fmt_ols("G1: low ODBA (<= med)", g1))
    print(fmt_ols("G2: lag-1 rms2_25[i-1]", g2_prev))
    print(fmt_ols("G2: future rms2_25[i+1]", g2_fut))
    print(fmt_ols("G3: within-dive demeaned", g3))

    print("\n=== P2: STRICTLY CAUSAL FIRST-DIFFERENCE LODCO RIDGE (lambda=1.0) ===")
    print(
        f"P2: dzpeak0 ~ drms2_25       | n={p2['n_diffs']:4d} cl={p2['n_clusters']:2d} | "
        f"M0={p2['eq_mse0']:.6f} M1={p2['eq_mse1']:.6f} | "
        f"rel={p2['eq_rel_gain']:+.3f}% (pool {p2['pooled_rel_gain']:+.3f}%) "
        f"pos={p2['pos_clusters']}/{p2['n_clusters']} | beta={p2['mean_beta_raw']:+.4f} | "
        f"p_cl={p2['p_cluster']:.4f} p_sh={p2['p_shift']:.4f} CI=[{p2['ci_lo']:+.3f}%, {p2['ci_hi']:+.3f}%]"
    )

    print("\n=== POST HOC: RIGHT-CENSORED TOBIT MLE (>= 187.9 dB) & DUPLICATE AUDIT ===")
    print(
        f"Tobit all 15 tags            | n={tobit_all['n_rows']:4d} clip={tobit_all['n_clipped']:3d} ({100*tobit_all['n_clipped']/tobit_all['n_rows']:.1f}%) | "
        f"b={tobit_all['b_cluster']:+.4f} dB/dB (pos={tobit_all['pos_clusters']}/{tobit_all['n_clusters']}) | "
        f"p_cl={tobit_all['p_cluster']:.4f} CI=[{tobit_all['ci_lo']:+.4f}, {tobit_all['ci_hi']:+.4f}]"
    )
    print(
        f"Tobit excl sw17_182b         | n={tobit_no_182b['n_rows']:4d} clip={tobit_no_182b['n_clipped']:3d} ({100*tobit_no_182b['n_clipped']/tobit_no_182b['n_rows']:.1f}%) | "
        f"b={tobit_no_182b['b_cluster']:+.4f} dB/dB (pos={tobit_no_182b['pos_clusters']}/{tobit_no_182b['n_clusters']}) | "
        f"p_cl={tobit_no_182b['p_cluster']:.4f} CI=[{tobit_no_182b['ci_lo']:+.4f}, {tobit_no_182b['ci_hi']:+.4f}]"
    )
    for tg, cc in tobit_all["clip_counts"].items():
        print(f"  {tg}: {cc['clipped']:3d}/{cc['n']:3d} clipped ({100*cc['clipped']/cc['n']:5.1f}%), tobit_b={tobit_all['tag_slopes'][tg]:+.4f}")
    print(f"Duplicate (ind, sfromtot) rows: {n_dups}")
    print(fmt_ols("P1 dedup (3232 rows)", p1_dedup))
    print(f"\nVERDICT: {verdict}")

    out = {
        "p1": p1,
        "s1": s1,
        "g1": g1,
        "g2_prev": g2_prev,
        "g2_fut": g2_fut,
        "g3": g3,
        "p2": p2,
        "tobit_all": tobit_all,
        "tobit_no_182b": tobit_no_182b,
        "n_dups": n_dups,
        "p1_dedup": p1_dedup,
        "verdict": verdict,
    }
    if args.json_out:
        Path(args.json_out).write_text(json.dumps(out, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
