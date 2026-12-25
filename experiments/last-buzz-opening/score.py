#!/usr/bin/env python3
"""Primary scorer for cross-ocean raw-click replication of T-2660 (last hunting buzz opening).

Tests whether the last hunting buzz of a dive opens slower/longer after fixing buzz onset
at the first 3 consecutive gaps < 1/15 s (> 15 Hz), controlling BOTH pre-buzz and post-buzz
vertical motion, with penultimate buzz placebo (left == 1).

Cohorts (zero overlap with S590Z Dominica 2014-2018 & 2024):
  1. Primary: S429C clean unexposed tags with location != "Dominica" (clall.txt + ListOfTagsUsed.txt)
  2. Secondary: S101B + S243C Northern Norway male tags (Data_Sheet_1.ZIP + data_sheet_2/3.zip)

Usage:
  python3 -I experiments/last-buzz-opening/score.py --self-test
  python3 -I experiments/last-buzz-opening/score.py --data-dir DIR --out results.json
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import shlex
import struct
import sys
import zipfile
import zlib
from collections import defaultdict
from pathlib import Path

import numpy as np

EXPECTED_SHA256 = {
    "ListOfTagsUsed.txt": "4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6",
    "clall.txt": "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2",
    "Data_Sheet_1.ZIP": "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5",
    "data_sheet_2.zip": "8570ec455897b00bd1295b0309d14320a253b2d0811f3d9b9708a76877c5a476",
    "data_sheet_3.zip": "dd62b9ca0150e62d8506d0577e5868fa3eeacadb4135265ca11557a28b17b9c4",
}
EXPECTED_BTAB_SHA256 = "23bf8dd42abd08d3535e000504d25b77a7b0f4cd8f226d878baa098356c44c57"

SEED = 20261225
N_BOOT = 10000
N_MC_PERM = 100000
DIVE_GAP_S = 480.0
MIN_DIVE_CLICKS = 100
MIN_DIVE_ZMAX = 250.0
BUZZ_SPLIT_S = 0.2785
MIN_RUN_CLICKS = 20
MIN_BUZZ_DEPTH = 100.0
CLEAN_MARGIN_S = 60.0
MIN_TAG_BUZZES = 10
MAT_KINDS = {1: "i1", 2: "u1", 3: "i2", 4: "u2", 5: "i4", 6: "u4", 7: "f4", 9: "f8", 12: "i8", 13: "u8"}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_inputs(data_dir: Path) -> dict[str, str]:
    digests = {}
    for name, expected in EXPECTED_SHA256.items():
        p = data_dir / name
        if not p.exists():
            raise FileNotFoundError(f"Missing input file: {p}")
        got = sha256_file(p)
        if got != expected:
            raise ValueError(f"SHA-256 mismatch for {name}: got {got}, expected {expected}")
        digests[name] = got
    with zipfile.ZipFile(data_dir / "Data_Sheet_1.ZIP") as z:
        btab_got = hashlib.sha256(z.read("IsojunnoMiller_2018_btab.csv")).hexdigest()
        if btab_got != EXPECTED_BTAB_SHA256:
            raise ValueError(f"SHA-256 mismatch for IsojunnoMiller_2018_btab.csv: {btab_got}")
        digests["IsojunnoMiller_2018_btab.csv"] = btab_got
    return digests


# ------------------------------------------------------------------ statistics
def logistic_fit(a: np.ndarray, y: np.ndarray) -> np.ndarray:
    ridge = 1e-6 * len(y)
    b = np.zeros(a.shape[1], dtype=float)
    eye = np.eye(a.shape[1], dtype=float)
    for _ in range(100):
        eta = np.clip(a @ b, -35.0, 35.0)
        p = 1.0 / (1.0 + np.exp(-eta))
        g = a.T @ (p - y) + ridge * b
        v = p * (1.0 - p)
        h = (a * v[:, None]).T @ a + ridge * eye
        step = np.linalg.solve(h, g)
        size = float(np.max(np.abs(step)))
        if size > 5.0:
            step = step * (5.0 / size)
        b -= step
        if size < 1e-9:
            break
    else:
        raise RuntimeError("logistic fit did not converge")
    return b


def sigmoid(eta: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-np.clip(eta, -35.0, 35.0)))


def build_design(units: np.ndarray, x: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    ids, code = np.unique(units, return_inverse=True)
    if x.shape[1] == 0:
        z = np.empty((len(x), 0), dtype=float)
    else:
        mu = np.mean(x, axis=0)
        sd = np.std(x, axis=0, ddof=0)
        z = np.zeros_like(x, dtype=float)
        nz = sd > 0.0
        z[:, nz] = (x[:, nz] - mu[nz]) / sd[nz]
    ind = np.eye(len(ids), dtype=float)[code]
    return ids, code, np.concatenate([ind, z], axis=1)


def exact_signflip_p(u: np.ndarray, seed: int = SEED) -> tuple[float, float]:
    k = len(u)
    if k == 0:
        return float("nan"), float("nan")
    obs = float(np.sum(u))
    abs_obs = abs(obs)
    eps = 1e-9 * (1.0 + float(np.sum(np.abs(u))))
    if k <= 22:
        def all_sums(v: np.ndarray) -> np.ndarray:
            s = np.zeros(1, dtype=float)
            for e in v:
                s = np.concatenate([s + e, s - e])
            return s

        left = all_sums(u[: k // 2])
        right = np.sort(all_sums(u[k // 2 :]))
        hits_one = int(np.sum(len(right) - np.searchsorted(right, obs - eps - left, side="left")))
        hits_two_hi = int(np.sum(len(right) - np.searchsorted(right, abs_obs - eps - left, side="left")))
        hits_two_lo = int(np.sum(np.searchsorted(right, -abs_obs + eps - left, side="right")))
        total = len(left) * len(right)
        return float(hits_one / total), float(min(1.0, (hits_two_hi + hits_two_lo) / total))
    rng = np.random.default_rng(seed)
    chunk = 20000
    hits_one = 0
    hits_two = 0
    done = 0
    while done < N_MC_PERM:
        m = min(chunk, N_MC_PERM - done)
        signs = rng.choice(np.array([-1.0, 1.0]), size=(m, k))
        s = signs @ u
        hits_one += int(np.sum(s >= obs - eps))
        hits_two += int(np.sum(np.abs(s) >= abs_obs - eps))
        done += m
    return float((hits_one + 1) / (N_MC_PERM + 1)), float((hits_two + 1) / (N_MC_PERM + 1))


def cluster_boot_ci(d: np.ndarray, n_tgt: np.ndarray, seed: int = SEED, n_boot: int = N_BOOT) -> tuple[float, float]:
    k = len(d)
    if k == 0 or np.sum(n_tgt) == 0:
        return float("nan"), float("nan")
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, k, size=(n_boot, k))
    num = np.sum(d[idx], axis=1)
    den = np.sum(n_tgt[idx], axis=1)
    ok = den > 0
    vals = 100.0 * num[ok] / den[ok]
    lo, hi = np.percentile(vals, [2.5, 97.5])
    return float(lo), float(hi)


def filter_eligible_rows(rows: list[dict], target_key: str, cov_keys: list[str], feat_key: str, require_multi: bool = False) -> list[dict]:
    kept = []
    for r in rows:
        if require_multi and r["n_buzz_dive"] < 2:
            continue
        fv = r.get(feat_key)
        if fv is None or not math.isfinite(fv):
            continue
        ok = True
        for ck in cov_keys:
            cv = r.get(ck)
            if cv is None or not math.isfinite(cv):
                ok = False
                break
        if ok:
            kept.append(r)
    # Require >= 1 target, >= 2 non-target, >= 2 dives per tag (iterate until fixed point)
    while True:
        by_tag = defaultdict(list)
        for r in kept:
            by_tag[r["tag"]].append(r)
        good_tags = set()
        for t, tr in by_tag.items():
            nt = sum(1 for r in tr if r[target_key])
            nn = len(tr) - nt
            nd = len({(r["tag"], r["dive_idx"]) for r in tr})
            if nt >= 1 and nn >= 2 and nd >= 2:
                good_tags.add(t)
        nxt = [r for r in kept if r["tag"] in good_tags]
        if len(nxt) == len(kept):
            return nxt
        kept = nxt


def score_binary(rows: list[dict], target_key: str, cov_keys: list[str], feat_key: str, *,
                 higher_is_slow: bool = True, unit_key: str = "tag",
                 require_multi: bool = False, fixed_median: float | None = None,
                 seed: int = SEED) -> dict:
    sub = filter_eligible_rows(rows, target_key, cov_keys, feat_key, require_multi=require_multi)
    if not sub:
        return {"n_rows": 0, "n_tags": 0, "n_dives": 0, "n_target": 0, "status": "EMPTY"}
    fvals = np.array([r[feat_key] for r in sub], dtype=float)
    med = float(np.median(fvals)) if fixed_median is None else float(fixed_median)
    y = (fvals > med).astype(float) if higher_is_slow else (fvals < med).astype(float)
    if y.sum() == 0 or y.sum() == len(y):
        return {"n_rows": len(sub), "n_tags": len({r["tag"] for r in sub}), "n_dives": len({(r["tag"], r["dive_idx"]) for r in sub}),
                "n_target": int(sum(1 for r in sub if r[target_key])), "median": med, "status": "DEGENERATE_Y"}
    x = np.array([[float(r[k]) for k in cov_keys] for r in sub], dtype=float)
    tgt = np.array([1.0 if r[target_key] else 0.0 for r in sub], dtype=float)
    tgt_b = tgt.astype(bool)
    tags = np.array([r["tag"] for r in sub])
    ids, code, a = build_design(tags, x)

    b_full = logistic_fit(a, y)
    p = sigmoid(a @ b_full)
    v = p * (1.0 - p)
    gamma = np.linalg.solve((a * v[:, None]).T @ a + 1e-9 * np.eye(a.shape[1]), a.T @ (v * tgt))
    u_tag = np.bincount(code, (tgt - a @ gamma) * (y - p), minlength=len(ids))

    b_non = logistic_fit(a[~tgt_b], y[~tgt_b])
    e = sigmoid(a[tgt_b] @ b_non)
    d_tag = np.bincount(code[tgt_b], y[tgt_b] - e, minlength=len(ids))
    n_tag = np.bincount(code[tgt_b], minlength=len(ids)).astype(float)

    n_tgt_tot = float(np.sum(n_tag))
    obs_tot = float(np.sum(y[tgt_b]))
    exp_tot = float(np.sum(e))
    excess_pts = 100.0 * (obs_tot - exp_tot) / n_tgt_tot
    loo_pts = min(100.0 * (float(np.sum(d_tag)) - d_tag[i]) / (n_tgt_tot - n_tag[i])
                  for i in range(len(ids)) if n_tag[i] < n_tgt_tot) if len(ids) > 1 else excess_pts

    if unit_key == "tag":
        u_unit, d_unit, n_unit = u_tag, d_tag, n_tag
    else:
        u_ids, u_code = np.unique(np.array([r[unit_key] for r in sub]), return_inverse=True)
        u_unit = np.bincount(u_code, (tgt - a @ gamma) * (y - p), minlength=len(u_ids))
        d_unit = np.bincount(u_code[tgt_b], y[tgt_b] - e, minlength=len(u_ids))
        n_unit = np.bincount(u_code[tgt_b], minlength=len(u_ids)).astype(float)

    p_one, p_two = exact_signflip_p(u_unit, seed=seed)
    ci_lo, ci_hi = cluster_boot_ci(d_unit, n_unit, seed=seed)
    n_dives = len({(r["tag"], r["dive_idx"]) for r in sub})
    return {
        "status": "OK",
        "n_rows": int(len(sub)),
        "n_tags": int(len(ids)),
        "n_units": int(len(u_unit)),
        "n_dives": int(n_dives),
        "n_target": int(n_tgt_tot),
        "median": med,
        "observed": obs_tot,
        "expected": exp_tot,
        "excess_pts": excess_pts,
        "ci_lo_pts": ci_lo,
        "ci_hi_pts": ci_hi,
        "loo_min_pts": float(loo_pts),
        "u_sum": float(np.sum(u_tag)),
        "n_pos_tags": int(np.sum(u_tag > 0.0)),
        "n_pos_units": int(np.sum(u_unit > 0.0)),
        "p_one": p_one,
        "p_two": p_two,
    }


def score_continuous_log(rows: list[dict], target_key: str, cov_keys: list[str], feat_key: str, *,
                         floor: float = 1e-6, higher_is_slow: bool = True,
                         require_multi: bool = False, seed: int = SEED) -> dict:
    sub = filter_eligible_rows(rows, target_key, cov_keys, feat_key, require_multi=require_multi)
    sub = [r for r in sub if r[feat_key] > 0.0]
    if not sub:
        return {"n_rows": 0, "n_tags": 0, "status": "EMPTY"}
    y = np.log(np.maximum(np.array([r[feat_key] for r in sub], dtype=float), floor))
    if not higher_is_slow:
        y = -y
    x = np.array([[float(r[k]) for k in cov_keys] for r in sub], dtype=float)
    tgt = np.array([1.0 if r[target_key] else 0.0 for r in sub], dtype=float)
    tags = np.array([r["tag"] for r in sub])
    ids, code, a = build_design(tags, x)
    # Full OLS with tiny ridge on covariates
    x_full = np.concatenate([a, tgt[:, None]], axis=1)
    reg = 1e-9 * np.eye(x_full.shape[1])
    beta = np.linalg.solve(x_full.T @ x_full + reg, x_full.T @ y)
    b_last = float(beta[-1])
    # Residualized per-tag numerator/denominator for sign-flip & bootstrap
    b_null = np.linalg.solve(a.T @ a + 1e-9 * np.eye(a.shape[1]), a.T @ y)
    ry = y - a @ b_null
    g_t = np.linalg.solve(a.T @ a + 1e-9 * np.eye(a.shape[1]), a.T @ tgt)
    rt = tgt - a @ g_t
    u_tag = np.bincount(code, rt * ry, minlength=len(ids))
    den_tag = np.bincount(code, rt * rt, minlength=len(ids))
    p_one, p_two = exact_signflip_p(u_tag, seed=seed)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(ids), size=(N_BOOT, len(ids)))
    num_b = np.sum(u_tag[idx], axis=1)
    den_b = np.sum(den_tag[idx], axis=1)
    ok = den_b > 0
    b_boot = num_b[ok] / den_b[ok]
    lo, hi = np.percentile(b_boot, [2.5, 97.5])
    return {
        "status": "OK",
        "n_rows": int(len(sub)),
        "n_tags": int(len(ids)),
        "n_target": int(np.sum(tgt)),
        "beta_log": b_last,
        "pct_shift": float((math.exp(b_last) - 1.0) * 100.0),
        "ci_lo_pct": float((math.exp(float(lo)) - 1.0) * 100.0),
        "ci_hi_pct": float((math.exp(float(hi)) - 1.0) * 100.0),
        "n_pos_tags": int(np.sum(u_tag > 0.0)),
        "p_one": p_one,
        "p_two": p_two,
    }


# ------------------------------------------------------------ feature helpers
def first_fast_onset(gaps: np.ndarray, a: int, b: int, hz: float) -> int | None:
    """First click index i in [a, b-5] with 3 consecutive gaps < 1/hz."""
    thr = 1.0 / hz
    last_start = b - 5
    if last_start < a:
        return None
    # gaps[i] is t[i+1] - t[i]
    g_slice = gaps[a : b]  # indices a .. b-1
    fast = g_slice < thr
    if len(fast) < 3:
        return None
    hits = np.flatnonzero(fast[:-2] & fast[1:-1] & fast[2:])
    for h in hits:
        idx = a + int(h)
        if idx <= last_start:
            return idx
        break
    return None


def extract_run_features(t: np.ndarray, gaps: np.ndarray, a: int, b: int) -> dict:
    feat: dict[str, float | None] = {
        "open_gap_cut": float(np.median(gaps[a : a + 5])),
        "dur_cut_s": float(t[b] - t[a]),
    }
    for hz in (10, 15, 20):
        i_on = first_fast_onset(gaps, a, b, float(hz))
        if i_on is None:
            feat[f"open_gap_{hz}"] = None
            feat[f"ramp_{hz}_s"] = None
            feat[f"leadin_{hz}_s"] = None
            feat[f"dur_{hz}_s"] = None
            continue
        feat[f"open_gap_{hz}"] = float(np.median(gaps[i_on : i_on + 5]))
        feat[f"leadin_{hz}_s"] = float(t[i_on] - t[a])
        feat[f"dur_{hz}_s"] = float(t[b] - t[i_on])
        # First index minimizing 5-gap rolling median in [i_on, b-5]
        n_win = (b - 5) - i_on + 1
        win = np.lib.stride_tricks.sliding_window_view(gaps[i_on : b], 5)[:n_win]
        meds = np.median(win, axis=1)
        i_peak = i_on + int(np.argmin(meds))
        feat[f"ramp_{hz}_s"] = float(t[i_peak] - t[i_on])
    return feat


def window_vz(td: np.ndarray, zd: np.ndarray, lo: float, hi: float) -> float | None:
    i0 = int(np.searchsorted(td, lo, side="left"))
    i1 = int(np.searchsorted(td, hi, side="right"))
    if i1 - i0 < 2:
        return None
    dt = float(td[i1 - 1] - td[i0])
    if dt < 5.0:
        return None
    return float((zd[i1 - 1] - zd[i0]) / dt)


# ----------------------------------------------------------- Cohort 1: S429C
def load_non_dom_meta(tags_path: Path) -> dict[str, dict]:
    meta = {}
    with tags_path.open("r", encoding="utf-8") as f:
        next(f)
        for line in f:
            parts = shlex.split(line)
            if len(parts) < 5:
                continue
            tag, loc, yr, sex = parts[1], parts[2], parts[3], parts[4]
            if loc == "Dominica":
                continue
            day_key = tag.rstrip("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ")
            meta[tag] = {"location": loc, "year": yr, "sex": sex, "date_cluster": f"{loc}:{yr}:{day_key}"}
    return meta


def extract_s429c_rows(data_dir: Path) -> tuple[list[dict], dict]:
    meta = load_non_dom_meta(data_dir / "ListOfTagsUsed.txt")
    raw: dict[str, tuple[list[float], list[float]]] = defaultdict(lambda: ([], []))
    with (data_dir / "clall.txt").open("r", encoding="utf-8") as f:
        next(f)
        for line in f:
            parts = line.split()
            if len(parts) < 4:
                continue
            tag = parts[2].strip('"')
            if tag not in meta:
                continue
            if parts[1] in ("NA", "NaN", "nan", "") or parts[3] in ("NA", "NaN", "nan", ""):
                continue
            t_val = float(parts[1])
            z_val = float(parts[3])
            if not (math.isfinite(t_val) and math.isfinite(z_val)):
                continue
            raw[tag][0].append(t_val)
            raw[tag][1].append(z_val)

    all_rows: list[dict] = []
    stats = {
        "n_non_dom_meta_tags": len(meta),
        "n_tags_in_clall": len(raw),
        "n_tags_with_any_buzz": 0,
        "n_tags_ge10_buzzes": 0,
        "n_foraging_dives": 0,
        "n_runs_total": 0,
        "n_runs_ge20_depth100": 0,
        "n_silent_terminal": 0,
        "by_region_raw": defaultdict(lambda: {"tags": 0, "buzzes": 0, "last": 0}),
    }

    for tag in sorted(raw.keys()):
        ts_list, zs_list = raw[tag]
        ts = np.asarray(ts_list, dtype=float)
        zs = np.asarray(zs_list, dtype=float)
        order = np.argsort(ts, kind="mergesort")
        ts = ts[order]
        zs = zs[order]
        keep = np.ones(len(ts), dtype=bool)
        keep[1:] = ts[1:] > ts[:-1]
        ts = ts[keep]
        zs = zs[keep]
        if len(ts) < MIN_DIVE_CLICKS:
            continue
        tag_end_t = float(ts[-1])
        gaps_all = np.diff(ts)
        splits = np.flatnonzero(gaps_all >= DIVE_GAP_S) + 1
        bounds = np.concatenate(([0], splits, [len(ts)]))

        tag_rows: list[dict] = []
        dive_idx = 0
        for da, db in zip(bounds[:-1], bounds[1:]):
            if db - da < MIN_DIVE_CLICKS:
                continue
            td = ts[da:db]
            zd = zs[da:db]
            if float(np.max(zd)) < MIN_DIVE_ZMAX:
                continue
            stats["n_foraging_dives"] += 1
            dive_start_t = float(td[0])
            dive_end_t = float(td[-1])
            clean_dive = (tag_end_t - dive_end_t) >= CLEAN_MARGIN_S
            dg = np.diff(td)
            cuts = np.flatnonzero(dg >= BUZZ_SPLIT_S)
            r_starts = np.concatenate(([0], cuts + 1))
            r_ends = np.concatenate((cuts, [len(td) - 1]))
            qual = []
            for ra, rb in zip(r_starts, r_ends):
                stats["n_runs_total"] += 1
                if (rb - ra + 1) < MIN_RUN_CLICKS:
                    continue
                mdepth = float(np.mean(zd[ra : rb + 1]))
                if mdepth < MIN_BUZZ_DEPTH:
                    continue
                qual.append((int(ra), int(rb), mdepth))
            if not qual:
                continue
            stats["n_runs_ge20_depth100"] += len(qual)
            dive_idx += 1
            n_bd = len(qual)
            deepest_so_far = 0.0
            for k0, (ra, rb, mdepth) in enumerate(qual):
                k = k0 + 1
                left = n_bd - 1 - k0
                feats = extract_run_features(td, dg, ra, rb)
                t_a = float(td[ra])
                t_b = float(td[rb])
                vz_bef = window_vz(td, zd, t_a - 30.0, t_a - 2.0)
                if vz_bef is None:
                    vz_bef = window_vz(td, zd, t_a - 60.0, t_a - 2.0)
                vz_aft = window_vz(td, zd, t_b + 2.0, t_b + 30.0)
                if vz_aft is None:
                    vz_aft = window_vz(td, zd, t_b + 2.0, t_b + 60.0)
                silent_term = (rb == len(td) - 1)
                if silent_term:
                    stats["n_silent_terminal"] += 1
                vz_in = float((zd[rb] - zd[ra]) / (t_b - t_a)) if t_b > t_a else None
                d_rel = 0.0 if k == 1 else (mdepth - deepest_so_far)
                if mdepth > deepest_so_far:
                    deepest_so_far = mdepth
                row = {
                    "tag": tag,
                    "location": meta[tag]["location"],
                    "year": meta[tag]["year"],
                    "date_cluster": meta[tag]["date_cluster"],
                    "dive_idx": dive_idx,
                    "n_buzz_dive": n_bd,
                    "k": k,
                    "ln_k": math.log(k),
                    "time_in_dive": t_a - dive_start_t,
                    "depth": mdepth,
                    "depth_rel": d_rel,
                    "vz_before": vz_bef,
                    "vz_before_sq": (vz_bef * vz_bef) if vz_bef is not None else None,
                    "heading_down_before": (1.0 if vz_bef > 0.0 else 0.0) if vz_bef is not None else None,
                    "vz_after": vz_aft,
                    "vz_after_sq": (vz_aft * vz_aft) if vz_aft is not None else None,
                    "heading_down_after": (1.0 if vz_aft > 0.0 else 0.0) if vz_aft is not None else None,
                    "vz_inside": vz_in,
                    "last": (left == 0),
                    "penult": (left == 1),
                    "left": left,
                    "clean": clean_dive,
                    "silent_terminal": silent_term,
                }
                row.update(feats)
                tag_rows.append(row)

        if tag_rows:
            stats["n_tags_with_any_buzz"] += 1
            loc = meta[tag]["location"]
            stats["by_region_raw"][loc]["tags"] += 1
            stats["by_region_raw"][loc]["buzzes"] += len(tag_rows)
            stats["by_region_raw"][loc]["last"] += sum(1 for r in tag_rows if r["last"])
            if len(tag_rows) >= MIN_TAG_BUZZES:
                stats["n_tags_ge10_buzzes"] += 1
                all_rows.extend(tag_rows)

    stats["by_region_raw"] = dict(stats["by_region_raw"])
    return all_rows, stats


# ------------------------------------------------------ Cohort 2: S101B+S243C
def mat_element(b: bytes, o: int) -> tuple[int, bytes, int]:
    kind, n = struct.unpack_from("<II", b, o)
    if kind >> 16:
        return kind & 0xFFFF, b[o + 4 : o + 4 + (kind >> 16)], o + 8
    pad = (-n) % 8 if kind != 15 else 0
    return kind, b[o + 8 : o + 8 + n], o + 8 + n + pad


def mat_matrix(b: bytes):
    _, flags_b, o = mat_element(b, 0)
    _, dims_b, o = mat_element(b, o)
    _, name_b, o = mat_element(b, o)
    dims = np.frombuffer(dims_b, dtype="<i4")
    name = name_b.decode("latin1")
    if flags_b[0] == 2:
        _, width_b, o = mat_element(b, o)
        _, names_b, o = mat_element(b, o)
        w = struct.unpack("<i", width_b[:4])[0]
        fnames = [names_b[i : i + w].split(b"\0")[0].decode("latin1") for i in range(0, len(names_b), w)]
        out = [{} for _ in range(int(np.prod(dims)))]
        for rec in out:
            for fn in fnames:
                _, db, o = mat_element(b, o)
                rec[fn] = mat_matrix(db)[1] if len(db) else None
        return name, out
    if flags_b[0] >= 6:
        kind, db, o = mat_element(b, o)
        return name, np.frombuffer(db, dtype="<" + MAT_KINDS[kind]).reshape(dims, order="F")
    return name, None


def mat_load(raw: bytes) -> dict:
    o = 128
    out = {}
    while o < len(raw):
        kind, db, o = mat_element(raw, o)
        if kind == 15:
            kind, db, _ = mat_element(zlib.decompress(db), 0)
        if kind == 14:
            name, val = mat_matrix(db)
            out[name] = val
    return out


def parse_float_opt(val: str) -> float | None:
    if val in ("", "NA", "NaN", "nan"):
        return None
    v = float(val)
    return v if math.isfinite(v) else None


def extract_norway_rows(data_dir: Path) -> tuple[list[dict], dict]:
    # 1. Raw click times per tag from data_sheet_2.zip & data_sheet_3.zip
    clicks_by_tag: dict[str, np.ndarray] = {}
    for zname in ("data_sheet_2.zip", "data_sheet_3.zip"):
        with zipfile.ZipFile(data_dir / zname) as z:
            for member in sorted(z.namelist()):
                if not member.endswith(".mat"):
                    continue
                tag = Path(member).stem.removeprefix("C_table_")
                t = np.unique(mat_load(z.read(member))["sfromtot"].ravel().astype(float))
                clicks_by_tag[tag] = t

    # 2. Load ltab 0.5-s depth bins and btab audited buzzes
    ltab_t: dict[str, list[float]] = defaultdict(list)
    ltab_z: dict[str, list[float]] = defaultdict(list)
    btab_by_tag: dict[str, list[dict]] = defaultdict(list)
    with zipfile.ZipFile(data_dir / "Data_Sheet_1.ZIP") as z:
        with z.open("IsojunnoMiller_2018_ltab.csv") as fh:
            for r in csv.DictReader(io.TextIOWrapper(fh, encoding="utf-8", newline="")):
                tag = r["ind"]
                if tag not in clicks_by_tag:
                    continue
                dur = parse_float_opt(r["duration"])
                dep = parse_float_opt(r["depth"])
                sfr = parse_float_opt(r["sfromtot"])
                if dur is None or dep is None or sfr is None or abs(dur - 0.5) > 1e-6:
                    continue
                ltab_t[tag].append(sfr + 0.25)
                ltab_z[tag].append(dep)
        with z.open("IsojunnoMiller_2018_btab.csv") as fh:
            for r in csv.DictReader(io.TextIOWrapper(fh, encoding="utf-8", newline="")):
                tag = r["ind"]
                if tag not in clicks_by_tag:
                    continue
                sfr = parse_float_opt(r["sfromtot"])
                dur = parse_float_opt(r["duration"])
                dep = parse_float_opt(r["depth_mean"])
                vsp = parse_float_opt(r["vspeed_mean"])
                if sfr is None or dur is None or dur <= 0.0 or dep is None or vsp is None:
                    continue
                btab_by_tag[tag].append({
                    "start": sfr,
                    "end": sfr + dur,
                    "dur": dur,
                    "depth": dep,
                    "vspeed": vsp,
                    "odba": parse_float_opt(r["odba_rms"]),
                    "pitch_var": parse_float_opt(r["pitch_var"]),
                    "rmax": parse_float_opt(r["rMax"]),
                })

    all_rows: list[dict] = []
    stats = {
        "n_mat_tags": len(clicks_by_tag),
        "n_btab_valid": sum(len(v) for v in btab_by_tag.values()),
        "n_btab_matched_dive": 0,
        "n_btab_matched_run": 0,
        "n_btab_with_ltab_h1h2": 0,
        "n_dives_with_buzz": 0,
    }

    for tag in sorted(clicks_by_tag.keys()):
        ts = clicks_by_tag[tag]
        if len(ts) < 2:
            continue
        tag_end_t = float(ts[-1])
        gaps_all = np.diff(ts)
        splits = np.flatnonzero(gaps_all >= DIVE_GAP_S) + 1
        bounds = np.concatenate(([0], splits, [len(ts)]))
        dives = []
        for da, db in zip(bounds[:-1], bounds[1:]):
            td = ts[da:db]
            dg = np.diff(td)
            cuts = np.flatnonzero(dg >= BUZZ_SPLIT_S)
            r_starts = np.concatenate(([0], cuts + 1))
            r_ends = np.concatenate((cuts, [len(td) - 1]))
            runs = [(int(ra), int(rb), float(td[ra]), float(td[rb])) for ra, rb in zip(r_starts, r_ends)]
            dives.append((float(td[0]), float(td[-1]), td, dg, runs))

        lt_arr = np.asarray(ltab_t[tag], dtype=float)
        lz_arr = np.asarray(ltab_z[tag], dtype=float)
        if len(lt_arr):
            ord_l = np.argsort(lt_arr, kind="mergesort")
            lt_arr = lt_arr[ord_l]
            lz_arr = lz_arr[ord_l]

        by_dive: dict[int, list[dict]] = defaultdict(list)
        for b in sorted(btab_by_tag[tag], key=lambda x: x["start"]):
            mid = 0.5 * (b["start"] + b["end"])
            d_hit = None
            for di, (d0, d1, _, _, _) in enumerate(dives):
                if d0 - 5.0 <= mid <= d1 + 5.0:
                    d_hit = di
                    break
            if d_hit is None:
                continue
            by_dive[d_hit].append(b)
            stats["n_btab_matched_dive"] += 1

        tag_rows: list[dict] = []
        for di in sorted(by_dive.keys()):
            d0, d1, td, dg, runs = dives[di]
            clean_dive = (tag_end_t - d1) >= CLEAN_MARGIN_S
            blist = by_dive[di]
            stats["n_dives_with_buzz"] += 1
            n_bd = len(blist)
            deepest_so_far = 0.0
            for k0, b in enumerate(blist):
                k = k0 + 1
                left = n_bd - 1 - k0
                d_rel = 0.0 if k == 1 else (b["depth"] - deepest_so_far)
                if b["depth"] > deepest_so_far:
                    deepest_so_far = b["depth"]

                # Find run with largest overlap with [s - 0.5, end + 0.5]
                lo_s, hi_s = b["start"] - 0.5, b["end"] + 0.5
                best_ov = 0.0
                best_run = None
                for ra, rb, rt0, rt1 in runs:
                    ov = min(rt1, hi_s) - max(rt0, lo_s)
                    if ov > best_ov:
                        best_ov = ov
                        best_run = (ra, rb)
                feats: dict[str, float | None] = {
                    "open_gap_cut": None,
                    "dur_cut_s": None,
                    "open_gap_10": None, "ramp_10_s": None, "leadin_10_s": None, "dur_10_s": None,
                    "open_gap_15": None, "ramp_15_s": None, "leadin_15_s": None, "dur_15_s": None,
                    "open_gap_20": None, "ramp_20_s": None, "leadin_20_s": None, "dur_20_s": None,
                }
                if best_run is not None and (best_run[1] - best_run[0] + 1) >= MIN_RUN_CLICKS:
                    feats = extract_run_features(td, dg, best_run[0], best_run[1])
                    stats["n_btab_matched_run"] += 1

                # ltab first-half and second-half vertical velocity
                mid_b = 0.5 * (b["start"] + b["end"])
                vz_h1 = None
                vz_h2 = None
                if len(lt_arr):
                    i0 = int(np.searchsorted(lt_arr, b["start"], side="left"))
                    im = int(np.searchsorted(lt_arr, mid_b, side="left"))
                    i1 = int(np.searchsorted(lt_arr, b["end"], side="right"))
                    if im - i0 >= 2 and lt_arr[im - 1] > lt_arr[i0]:
                        vz_h1 = float((lz_arr[im - 1] - lz_arr[i0]) / (lt_arr[im - 1] - lt_arr[i0]))
                    if i1 - im >= 2 and lt_arr[i1 - 1] > lt_arr[im]:
                        vz_h2 = float((lz_arr[i1 - 1] - lz_arr[im]) / (lt_arr[i1 - 1] - lt_arr[im]))
                if vz_h1 is not None and vz_h2 is not None:
                    stats["n_btab_with_ltab_h1h2"] += 1

                row = {
                    "tag": tag,
                    "date_cluster": tag[:8],
                    "dive_idx": di + 1,
                    "n_buzz_dive": n_bd,
                    "k": k,
                    "ln_k": math.log(k),
                    "time_in_dive": b["start"] - d0,
                    "depth": b["depth"],
                    "depth_rel": d_rel,
                    "vspeed_mean": b["vspeed"],
                    "vspeed_sq": b["vspeed"] * b["vspeed"],
                    "heading_down": 1.0 if b["vspeed"] > 0.0 else 0.0,
                    "vz_h1": vz_h1,
                    "vz_h2": vz_h2,
                    "log1p_odba": math.log1p(b["odba"]) if (b["odba"] is not None and b["odba"] >= 0.0) else None,
                    "sqrt_pitch_var": math.sqrt(b["pitch_var"]) if (b["pitch_var"] is not None and b["pitch_var"] >= 0.0) else None,
                    "btab_duration": b["dur"],
                    "btab_rmax": b["rmax"],
                    "last": (left == 0),
                    "penult": (left == 1),
                    "left": left,
                    "clean": clean_dive,
                }
                row.update(feats)
                tag_rows.append(row)

        if len(tag_rows) >= MIN_TAG_BUZZES:
            all_rows.extend(tag_rows)
    return all_rows, stats


# ------------------------------------------------------------------ verdict
def compute_verdict(p1_res: dict, clean_res: dict, multi_res: dict, penult_res: dict,
                    c1_coverage_ok: bool, c2_p1_res: dict | None = None) -> tuple[str, str]:
    if not c1_coverage_ok:
        if c2_p1_res is not None and c2_p1_res.get("n_tags", 0) >= 15 and c2_p1_res.get("n_target", 0) >= 150:
            return "INCONCLUSIVE", "Cohort 1 missed coverage gate; see Cohort 2 Norway (primary-available fallback)."
        return "INCONCLUSIVE", "Cohort 1 missed coverage gate."
    if p1_res.get("status") != "OK":
        return "INCONCLUSIVE", "Primary P1 status not OK."

    ex = p1_res["excess_pts"]
    p1 = p1_res["p_one"]
    loo = p1_res["loo_min_pts"]
    ci_hi = p1_res["ci_hi_pts"]
    pos_frac = p1_res["n_pos_tags"] / max(1, p1_res["n_tags"])
    clean_ex = clean_res.get("excess_pts", float("nan"))
    multi_ex = multi_res.get("excess_pts", float("nan"))
    pen_ex = penult_res.get("excess_pts", float("nan"))
    pen_p = penult_res.get("p_one", 1.0)

    pen_fails = (math.isfinite(pen_ex) and pen_ex >= 0.5 * ex and pen_p <= 0.05)
    supports = (
        ex >= 5.0
        and p1 <= 0.025
        and loo >= 2.5
        and pos_frac > 0.5
        and math.isfinite(clean_ex) and clean_ex >= 4.0
        and math.isfinite(multi_ex) and multi_ex >= 4.0
        and not pen_fails
    )
    if supports:
        # Check for sharp contradiction with Cohort 2
        if c2_p1_res and c2_p1_res.get("status") == "OK":
            if c2_p1_res["excess_pts"] <= -5.0 and c2_p1_res["p_two"] <= 0.05:
                return "INCONCLUSIVE", "Cohort 1 supported but Cohort 2 sharply contradicted."
        return "SUPPORTED", "Cohort 1 P1 passed all pre-registered support and penultimate-placebo gates."

    fails_support = (ex < 5.0 or p1 > 0.05 or pen_fails)
    if fails_support and (ci_hi < 11.2 or (ex <= 0.0 and p1 > 0.20)):
        return "FAIL", "Cohort 1 P1 failed support gates and ruled out the T-2660 +11.2 pt magnitude (or <= 0)."
    return "INCONCLUSIVE", "Cohort 1 P1 neither passed all support gates nor ruled out +11.2 pts."


# ------------------------------------------------------------------ self-test
def make_synthetic_rows(mode: str, seed: int) -> list[dict]:
    rng = np.random.default_rng(seed)
    rows = []
    n_tags = 16
    dives_per_tag = 12
    buzz_per_dive = 10
    for ti in range(n_tags):
        tag = f"syn_{ti:02d}"
        for di in range(dives_per_tag):
            for k0 in range(buzz_per_dive):
                k = k0 + 1
                left = buzz_per_dive - 1 - k0
                vz_b = float(rng.normal(0.0, 0.5))
                if left == 0:
                    vz_a = float(rng.normal(-1.0, 0.3))  # terminal ascent
                elif left == 1:
                    vz_a = float(rng.normal(-0.2, 0.4))
                else:
                    vz_a = float(rng.normal(0.0, 0.5))
                base_logit = 0.3 * vz_b - 0.1 * (k / 5.0)
                lead_logit = 0.0
                if mode == "ascent_confound":
                    base_logit += -2.0 * vz_a
                elif mode == "detector_cut":
                    lead_logit = 2.0 if left == 0 else 0.0
                elif mode == "planted_true":
                    base_logit += 1.5 if left == 0 else 0.0
                elif mode == "null":
                    pass
                og15 = math.exp(base_logit + float(rng.normal(0.0, 0.6)))
                lead = math.exp(lead_logit + float(rng.normal(0.0, 0.6)))
                rows.append({
                    "tag": tag,
                    "date_cluster": tag,
                    "dive_idx": di,
                    "n_buzz_dive": buzz_per_dive,
                    "k": k,
                    "ln_k": math.log(k),
                    "time_in_dive": float(k * 60.0),
                    "depth": float(600.0 + rng.normal(0.0, 50.0)),
                    "depth_rel": float(rng.normal(0.0, 40.0)),
                    "vz_before": vz_b,
                    "vz_before_sq": vz_b * vz_b,
                    "heading_down_before": 1.0 if vz_b > 0.0 else 0.0,
                    "vz_after": vz_a,
                    "vz_after_sq": vz_a * vz_a,
                    "heading_down_after": 1.0 if vz_a > 0.0 else 0.0,
                    "open_gap_15": og15,
                    "leadin_15_s": lead,
                    "last": (left == 0),
                    "penult": (left == 1),
                    "clean": True,
                })
    return rows


def run_self_test() -> None:
    pre = ["ln_k", "time_in_dive", "depth", "depth_rel", "vz_before", "vz_before_sq", "heading_down_before"]
    prepost = pre + ["vz_after", "vz_after_sq", "heading_down_after"]

    # 1. Ascent-confound trap
    r1 = make_synthetic_rows("ascent_confound", 101)
    s1_pre = score_binary(r1, "last", pre, "open_gap_15", seed=101)
    s1_pp = score_binary(r1, "last", prepost, "open_gap_15", seed=101)
    assert s1_pre["excess_pts"] > 8.0 and s1_pre["p_one"] < 0.01, f"Ascent trap pre failed: {s1_pre}"
    assert abs(s1_pp["excess_pts"]) < 8.0 and s1_pp["p_one"] > 0.10, f"Ascent trap pre+post failed: {s1_pp}"
    print(f"[PASS] Ascent-confound trap: pre={s1_pre['excess_pts']:+.2f} pts (p={s1_pre['p_one']:.4f}) -> pre+post={s1_pp['excess_pts']:+.2f} pts (p={s1_pp['p_one']:.4f})")

    # 2. Detector-cut trap
    r2 = make_synthetic_rows("detector_cut", 102)
    s2_og = score_binary(r2, "last", prepost, "open_gap_15", seed=102)
    s2_ld = score_binary(r2, "last", prepost, "leadin_15_s", seed=102)
    assert abs(s2_og["excess_pts"]) < 8.0 and s2_og["p_one"] > 0.10 and s2_og["ci_lo_pts"] <= 0.0 <= s2_og["ci_hi_pts"], f"Detector trap og15 failed: {s2_og}"
    assert s2_ld["excess_pts"] > 10.0 and s2_ld["p_one"] < 0.01, f"Detector trap leadin failed: {s2_ld}"
    print(f"[PASS] Detector-cut trap: open_gap_15={s2_og['excess_pts']:+.2f} pts (p={s2_og['p_one']:.4f}) vs leadin_15_s={s2_ld['excess_pts']:+.2f} pts (p={s2_ld['p_one']:.4f})")

    # 3. Planted true signal (with null penultimate)
    r3 = make_synthetic_rows("planted_true", 103)
    s3_last = score_binary(r3, "last", prepost, "open_gap_15", seed=103)
    s3_pen = score_binary([r for r in r3 if not r["last"]], "penult", prepost, "open_gap_15", require_multi=True, seed=103)
    assert s3_last["excess_pts"] > 10.0 and s3_last["p_one"] < 0.005, f"Planted last failed: {s3_last}"
    assert abs(s3_pen["excess_pts"]) < 8.0 and s3_pen["p_one"] > 0.10, f"Planted penult failed: {s3_pen}"
    print(f"[PASS] Planted true signal: last={s3_last['excess_pts']:+.2f} pts (p={s3_last['p_one']:.5f}), penult={s3_pen['excess_pts']:+.2f} pts (p={s3_pen['p_one']:.4f})")

    # 4. 200-world calibration (null FA <= 5%, planted power >= 85%)
    n_worlds = 200
    fa = 0
    hits = 0
    for w in range(n_worlds):
        rn = make_synthetic_rows("null", 1000 + w)
        sn = score_binary(rn, "last", prepost, "open_gap_15", seed=1000 + w)
        if sn["p_one"] <= 0.025 and sn["excess_pts"] >= 5.0:
            fa += 1
        rp = make_synthetic_rows("planted_true", 2000 + w)
        sp = score_binary(rp, "last", prepost, "open_gap_15", seed=2000 + w)
        if sp["p_one"] <= 0.025 and sp["excess_pts"] >= 5.0:
            hits += 1
    fa_rate = fa / n_worlds
    power = hits / n_worlds
    assert fa_rate <= 0.05, f"Null FA rate too high: {fa_rate:.3f}"
    assert power >= 0.85, f"Power too low: {power:.3f}"
    print(f"[PASS] 200-world calibration: null FA={fa_rate:.3f} (<=0.05), planted power={power:.3f} (>=0.85)")


# ---------------------------------------------------------------------- main
def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--data-dir", type=Path)
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()

    if args.self_test:
        run_self_test()
        return
    if not args.data_dir or not args.out:
        ap.error("--data-dir and --out are required unless --self-test is passed")

    digests = verify_inputs(args.data_dir)
    print("SHA-256 verification: ALL INPUTS OK")

    # Cohort 1: S429C non-Dominica
    c1_rows, c1_stats = extract_s429c_rows(args.data_dir)
    c1_pre = ["ln_k", "time_in_dive", "depth", "depth_rel", "vz_before", "vz_before_sq", "heading_down_before"]
    c1_pp = c1_pre + ["vz_after", "vz_after_sq", "heading_down_after"]
    c1_ppi = c1_pp + ["vz_inside"]

    c1_nonlast = [r for r in c1_rows if not r["last"]]
    c1_clean = [r for r in c1_rows if r["clean"]]

    c1_results = {
        "stats": c1_stats,
        "primary_open_gap_15_prepost": score_binary(c1_rows, "last", c1_pp, "open_gap_15"),
        "open_gap_15_preonly": score_binary(c1_rows, "last", c1_pre, "open_gap_15"),
        "open_gap_15_prepost_inside": score_binary(c1_rows, "last", c1_ppi, "open_gap_15"),
        "open_gap_15_clean": score_binary(c1_clean, "last", c1_pp, "open_gap_15"),
        "open_gap_15_multi": score_binary(c1_rows, "last", c1_pp, "open_gap_15", require_multi=True),
        "open_gap_15_date_cluster": score_binary(c1_rows, "last", c1_pp, "open_gap_15", unit_key="date_cluster"),
        "open_gap_15_penult": score_binary(c1_nonlast, "penult", c1_pp, "open_gap_15", require_multi=True),
        "open_gap_15_cont_log": score_continuous_log(c1_rows, "last", c1_pp, "open_gap_15"),
        "open_gap_15_cont_log_preonly": score_continuous_log(c1_rows, "last", c1_pre, "open_gap_15"),
        "open_gap_15_cont_log_penult": score_continuous_log(c1_nonlast, "penult", c1_pp, "open_gap_15", require_multi=True),
        "ramp_15_s_prepost": score_binary(c1_rows, "last", c1_pp, "ramp_15_s"),
        "ramp_15_s_preonly": score_binary(c1_rows, "last", c1_pre, "ramp_15_s"),
        "ramp_15_s_penult": score_binary(c1_nonlast, "penult", c1_pp, "ramp_15_s", require_multi=True),
        "leadin_15_s_prepost": score_binary(c1_rows, "last", c1_pp, "leadin_15_s"),
        "leadin_15_s_preonly": score_binary(c1_rows, "last", c1_pre, "leadin_15_s"),
        "leadin_15_s_penult": score_binary(c1_nonlast, "penult", c1_pp, "leadin_15_s", require_multi=True),
        "open_gap_cut_prepost": score_binary(c1_rows, "last", c1_pp, "open_gap_cut"),
        "dur_15_s_prepost": score_binary(c1_rows, "last", c1_pp, "dur_15_s"),
        "dur_15_s_penult": score_binary(c1_nonlast, "penult", c1_pp, "dur_15_s", require_multi=True),
        "dur_cut_s_prepost": score_binary(c1_rows, "last", c1_pp, "dur_cut_s"),
        "open_gap_10_prepost": score_binary(c1_rows, "last", c1_pp, "open_gap_10"),
        "ramp_10_s_prepost": score_binary(c1_rows, "last", c1_pp, "ramp_10_s"),
        "open_gap_20_prepost": score_binary(c1_rows, "last", c1_pp, "open_gap_20"),
        "ramp_20_s_prepost": score_binary(c1_rows, "last", c1_pp, "ramp_20_s"),
        "by_region": {},
    }
    for loc in sorted({r["location"] for r in c1_rows}):
        loc_rows = [r for r in c1_rows if r["location"] == loc]
        c1_results["by_region"][loc] = {
            "open_gap_15_prepost": score_binary(loc_rows, "last", c1_pp, "open_gap_15"),
            "open_gap_15_preonly": score_binary(loc_rows, "last", c1_pre, "open_gap_15"),
        }

    # Cohort 2: S101B + S243C Norway
    c2_rows, c2_stats = extract_norway_rows(args.data_dir)
    c2_core = ["ln_k", "time_in_dive", "depth", "depth_rel", "vspeed_mean", "vspeed_sq", "heading_down"]
    c2_enh = c2_core + ["vz_h1", "vz_h2", "log1p_odba", "sqrt_pitch_var"]
    c2_nonlast = [r for r in c2_rows if not r["last"]]
    c2_clean = [r for r in c2_rows if r["clean"]]

    c2_results = {
        "stats": c2_stats,
        "primary_open_gap_15_enh": score_binary(c2_rows, "last", c2_enh, "open_gap_15"),
        "open_gap_15_core": score_binary(c2_rows, "last", c2_core, "open_gap_15"),
        "open_gap_15_clean_enh": score_binary(c2_clean, "last", c2_enh, "open_gap_15"),
        "open_gap_15_multi_enh": score_binary(c2_rows, "last", c2_enh, "open_gap_15", require_multi=True),
        "open_gap_15_date_cluster": score_binary(c2_rows, "last", c2_enh, "open_gap_15", unit_key="date_cluster"),
        "open_gap_15_penult_enh": score_binary(c2_nonlast, "penult", c2_enh, "open_gap_15", require_multi=True),
        "open_gap_15_cont_log_enh": score_continuous_log(c2_rows, "last", c2_enh, "open_gap_15"),
        "open_gap_15_cont_log_penult_enh": score_continuous_log(c2_nonlast, "penult", c2_enh, "open_gap_15", require_multi=True),
        "ramp_15_s_enh": score_binary(c2_rows, "last", c2_enh, "ramp_15_s"),
        "ramp_15_s_penult_enh": score_binary(c2_nonlast, "penult", c2_enh, "ramp_15_s", require_multi=True),
        "leadin_15_s_enh": score_binary(c2_rows, "last", c2_enh, "leadin_15_s"),
        "leadin_15_s_penult_enh": score_binary(c2_nonlast, "penult", c2_enh, "leadin_15_s", require_multi=True),
        "open_gap_cut_enh": score_binary(c2_rows, "last", c2_enh, "open_gap_cut"),
        "dur_15_s_enh": score_binary(c2_rows, "last", c2_enh, "dur_15_s"),
        "dur_15_s_penult_enh": score_binary(c2_nonlast, "penult", c2_enh, "dur_15_s", require_multi=True),
        "btab_duration_enh": score_binary(c2_rows, "last", c2_enh, "btab_duration"),
        "btab_rmax_slower_enh": score_binary(c2_rows, "last", c2_enh, "btab_rmax", higher_is_slow=False),
        "open_gap_10_enh": score_binary(c2_rows, "last", c2_enh, "open_gap_10"),
        "open_gap_20_enh": score_binary(c2_rows, "last", c2_enh, "open_gap_20"),
    }

    c1_p1 = c1_results["primary_open_gap_15_prepost"]
    c1_cov_ok = (c1_p1.get("n_tags", 0) >= 10 and c1_p1.get("n_target", 0) >= 80)
    verdict, reason = compute_verdict(
        c1_p1,
        c1_results["open_gap_15_clean"],
        c1_results["open_gap_15_multi"],
        c1_results["open_gap_15_penult"],
        c1_cov_ok,
        c2_results["primary_open_gap_15_enh"],
    )

    out = {
        "inputs_sha256": digests,
        "verdict": verdict,
        "verdict_reason": reason,
        "cohort1_coverage_ok": c1_cov_ok,
        "cohort1_s429c_non_dominica": c1_results,
        "cohort2_norway_s101b_s243c": c2_results,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")

    def fmt(lbl: str, d: dict) -> None:
        if d.get("status") != "OK":
            print(f"  {lbl:34s} status={d.get('status')} n_tags={d.get('n_tags', 0)} n_tgt={d.get('n_target', 0)}")
            return
        print(
            f"  {lbl:34s} tags={d['n_tags']:2d} tgt={d['n_target']:3d} "
            f"obs={d['observed']:5.0f} exp={d['expected']:6.2f} "
            f"excess={d['excess_pts']:+6.2f} [{d['ci_lo_pts']:+6.2f}, {d['ci_hi_pts']:+6.2f}] "
            f"loo={d['loo_min_pts']:+6.2f} pos={d['n_pos_tags']:2d}/{d['n_tags']:2d} p1={d['p_one']:.5f}"
        )

    print(f"\n=== VERDICT: {verdict} — {reason} ===")
    print("\n--- Cohort 1: S429C non-Dominica ---")
    print("  stats:", json.dumps(c1_stats))
    for k in (
        "primary_open_gap_15_prepost", "open_gap_15_preonly", "open_gap_15_prepost_inside",
        "open_gap_15_clean", "open_gap_15_multi", "open_gap_15_date_cluster", "open_gap_15_penult",
        "ramp_15_s_prepost", "ramp_15_s_penult", "leadin_15_s_prepost", "leadin_15_s_penult",
        "open_gap_cut_prepost", "dur_15_s_prepost", "dur_15_s_penult", "dur_cut_s_prepost",
        "open_gap_10_prepost", "open_gap_20_prepost",
    ):
        fmt(k, c1_results[k])

    print("\n--- Cohort 2: Norway S101B+S243C ---")
    print("  stats:", json.dumps(c2_stats))
    for k in (
        "primary_open_gap_15_enh", "open_gap_15_core", "open_gap_15_clean_enh",
        "open_gap_15_multi_enh", "open_gap_15_date_cluster", "open_gap_15_penult_enh",
        "ramp_15_s_enh", "ramp_15_s_penult_enh", "leadin_15_s_enh", "leadin_15_s_penult_enh",
        "open_gap_cut_enh", "dur_15_s_enh", "dur_15_s_penult_enh", "btab_duration_enh",
        "btab_rmax_slower_enh", "open_gap_10_enh", "open_gap_20_enh",
    ):
        fmt(k, c2_results[k])


if __name__ == "__main__":
    main()
