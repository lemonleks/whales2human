"""Outcome-blind Monte Carlo calibration and power simulation on the S-ONC-BOX skeleton.

Reads ONLY the blinded time-span and circular-mean-bearing skeleton (place, stretch,
track, min_second, max_second, bearing) from experiments/pacific-boxes/gate/clicks-*.csv.gz.
NEVER reads or computes any real click intervals, click counts per bin, or click paces.

Usage (from repository root):
    python3 -I experiments/pacific-pace-follow/power.py
"""
from __future__ import annotations

import collections
import csv
import datetime
import gzip
import hashlib
import math
import pathlib
import sys
import time
import warnings

import numpy as np
from scipy import stats

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MANIFEST = HERE / "inputs.sha256"

ALPHA_EACH = 0.0125  # Familywise alpha = 0.05 across 4 primary tests (Bonferroni 0.05 / 4)
SEED = 20261231
N_MC = 250


def verify_manifest() -> list[pathlib.Path]:
    paths: list[pathlib.Path] = []
    for raw in MANIFEST.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        expected, rel = line.split(None, 1)
        p = ROOT / rel.strip()
        actual = hashlib.sha256(p.read_bytes()).hexdigest()
        if actual != expected.lower():
            raise SystemExit(f"SHA-256 mismatch for {rel}: expected {expected}, got {actual}")
        paths.append(p)
    if len(paths) != 31:
        raise SystemExit(f"Expected 31 click files in manifest, found {len(paths)}")
    return paths


def turn(d: float) -> float:
    return (d + 180.0) % 360.0 - 180.0


def parse_st(st: str) -> datetime.datetime:
    return datetime.datetime.strptime(st, "%Y%m%dT%H%M%S")


def load_blinded_skeleton(paths: list[pathlib.Path]):
    """Load ONLY (place, stretch, track) -> (min_s, max_s, circular_mean_az). No ICIs or click counts."""
    tracks: dict[tuple[str, str, int], list[float]] = {}
    for p in paths:
        place = p.name.split("-")[1]
        with gzip.open(p, "rt", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                if row["what"] != "kept":
                    continue
                key = (place, row["stretch"], int(row["track"]))
                s = float(row["second"])
                rad = math.radians(float(row["bearing"]))
                if key not in tracks:
                    tracks[key] = [s, s, math.sin(rad), math.cos(rad)]
                else:
                    v = tracks[key]
                    if s < v[0]:
                        v[0] = s
                    if s > v[1]:
                        v[1] = s
                    v[2] += math.sin(rad)
                    v[3] += math.cos(rad)

    by_stretch: dict[tuple[str, str], list[tuple[int, float, float, float]]] = collections.defaultdict(list)
    all_dates: set[str] = set()
    for (pl, st, tr), (t0, t1, ss, cc) in sorted(tracks.items()):
        by_stretch[(pl, st)].append((tr, t0, t1, math.degrees(math.atan2(ss, cc))))
        all_dates.add(st[:8])

    ds = sorted(datetime.date(int(d[:4]), int(d[4:6]), int(d[6:8])) for d in all_dates)
    run_of_date: dict[str, int] = {}
    rid = 0
    for i, d in enumerate(ds):
        if i > 0 and (d - ds[i - 1]).days > 1:
            rid += 1
        run_of_date[d.strftime("%Y%m%d")] = rid
    n_runs = rid + 1

    stretches_by_site: dict[str, list[tuple[datetime.datetime, str]]] = collections.defaultdict(list)
    for pl, st in sorted(by_stretch):
        stretches_by_site[pl].append((parse_st(st), st))

    hour_mates: dict[tuple[str, str], list[str]] = {}
    for pl, lst in stretches_by_site.items():
        for dt1, st1 in lst:
            mates = sorted(
                (abs((dt2 - dt1).total_seconds()) / 60.0, st2)
                for dt2, st2 in lst
                if st2 != st1 and 10.0 <= abs((dt2 - dt1).total_seconds()) / 60.0 <= 180.0
            )
            hour_mates[(pl, st1)] = [st2 for _, st2 in mates]

    track_list: list[tuple[str, str, int, int, float, float, float]] = []
    st_track_ids: dict[tuple[str, str], list[int]] = collections.defaultdict(list)
    for (pl, st), trs in sorted(by_stretch.items()):
        r_id = run_of_date[st[:8]]
        for tr, t0, t1, az in trs:
            tid = len(track_list)
            track_list.append((pl, st, r_id, tr, t0, t1, az))
            st_track_ids[(pl, st)].append(tid)

    T_tot = len(track_list)
    track_run = np.array([x[2] for x in track_list], dtype=int)
    active_base = np.zeros((T_tot, 60), dtype=bool)
    for tid, (_, _, _, _, t0, t1, _) in enumerate(track_list):
        b0 = max(0, int(math.ceil(t0 / 10.0)))
        b1 = min(60, int(math.floor(t1 / 10.0)))
        if b1 > b0:
            active_base[tid, b0:b1] = True

    adj_list: list[list[int]] = [[] for _ in range(T_tot)]
    hm_track = np.full(T_tot, -1, dtype=int)
    for (pl, st), tids in st_track_ids.items():
        for a in tids:
            for b in tids:
                if a != b and abs(turn(track_list[a][6] - track_list[b][6])) >= 15.0:
                    adj_list[a].append(b)
        for a in tids:
            az_a = track_list[a][6]
            found = -1
            for st2 in hour_mates[(pl, st)]:
                cands = [tid2 for tid2 in st_track_ids[(pl, st2)] if abs(turn(az_a - track_list[tid2][6])) >= 30.0]
                if cands:
                    found = max(cands, key=lambda t2: (int(active_base[t2].sum()), -t2))
                    break
            hm_track[a] = found

    return track_list, track_run, n_runs, active_base, adj_list, hm_track


def kish_df(inv: np.ndarray, G: int, w: np.ndarray) -> float:
    W = np.bincount(inv, weights=w, minlength=G)
    g_eff = float((W.sum() ** 2) / np.sum(W ** 2))
    return max(2.0, g_eff - 1.0)


def bincount_gram(inv: np.ndarray, G: int, X: np.ndarray, y: np.ndarray, w: np.ndarray):
    p = X.shape[1]
    XtX = np.zeros((G, p, p))
    Xty = np.zeros((G, p))
    for i in range(p):
        wi = w * X[:, i]
        Xty[:, i] = np.bincount(inv, weights=wi * y, minlength=G)
        for j in range(i, p):
            val = np.bincount(inv, weights=wi * X[:, j], minlength=G)
            XtX[:, i, j] = val
            if j != i:
                XtX[:, j, i] = val
    return XtX, Xty


def jackknife_beta(inv: np.ndarray, G: int, X: np.ndarray, y: np.ndarray, w: np.ndarray):
    XtX, Xty = bincount_gram(inv, G, X, y, w)
    tA, tB = XtX.sum(0), Xty.sum(0)
    b_all = float(np.linalg.solve(tA, tB)[-1])
    b_loo = np.linalg.solve(tA[None] - XtX, (tB[None] - Xty)[:, :, None])[:, -1, 0]
    se = math.sqrt(((G - 1.0) / G) * float(np.sum((b_loo - b_loo.mean()) ** 2)))
    return b_all, se, b_all / max(se, 1e-12)


def jackknife_diff_beta(inv: np.ndarray, G: int, X1: np.ndarray, X2: np.ndarray, y: np.ndarray, w: np.ndarray):
    A1, B1 = bincount_gram(inv, G, X1, y, w)
    A2, B2 = bincount_gram(inv, G, X2, y, w)
    tA1, tB1, tA2, tB2 = A1.sum(0), B1.sum(0), A2.sum(0), B2.sum(0)
    d_all = float(np.linalg.solve(tA1, tB1)[-1] - np.linalg.solve(tA2, tB2)[-1])
    b1_loo = np.linalg.solve(tA1[None] - A1, (tB1[None] - B1)[:, :, None])[:, -1, 0]
    b2_loo = np.linalg.solve(tA2[None] - A2, (tB2[None] - B2)[:, :, None])[:, -1, 0]
    d_loo = b1_loo - b2_loo
    se = math.sqrt(((G - 1.0) / G) * float(np.sum((d_loo - d_loo.mean()) ** 2)))
    return d_all, se, d_all / max(se, 1e-12)


def cv_err_fast(inv: np.ndarray, G: int, X: np.ndarray, y: np.ndarray, w: np.ndarray) -> np.ndarray:
    XtX, Xty = bincount_gram(inv, G, X, y, w)
    tA, tB = XtX.sum(0), Xty.sum(0)
    betas = np.linalg.solve(tA[None] - XtX, (tB[None] - Xty)[:, :, None])[:, :, 0]
    pred = np.einsum("ij,ij->i", X, betas[inv])
    return np.bincount(inv, weights=w * (y - pred) ** 2, minlength=G)


def jackknife_skill(e_base: np.ndarray, e_new: np.ndarray, e_denom: np.ndarray):
    G = len(e_base)
    num = e_base - e_new
    tn, td = float(num.sum()), float(e_denom.sum())
    s_all = tn / td
    s_loo = (tn - num) / (td - e_denom)
    se = math.sqrt(((G - 1.0) / G) * float(np.sum((s_loo - s_loo.mean()) ** 2)))
    return s_all, se, s_all / max(se, 1e-12)


def main() -> int:
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    t0 = time.time()
    paths = verify_manifest()
    track_list, track_run, n_runs, active_base, adj_list, hm_track = load_blinded_skeleton(paths)
    T_tot = len(track_list)

    edge_B, edge_A = [], []
    for B in range(T_tot):
        for A in adj_list[B]:
            edge_B.append(B)
            edge_A.append(A)
    edge_B_arr = np.array(edge_B, dtype=int)
    edge_A_arr = np.array(edge_A, dtype=int)

    def build_indices(active_mask: np.ndarray, drop_run: int | None = None):
        act_bins = [np.flatnonzero(active_mask[t]) for t in range(T_tot)]
        shift_map = np.full((T_tot, 60), -1, dtype=int)
        for t in range(T_tot):
            ab = act_bins[t]
            L = len(ab)
            if L > 0:
                sh = max(3, L // 2) if L >= 6 else (L // 2)
                for pos, bb in enumerate(ab):
                    shift_map[t, bb] = ab[(pos + sh) % L]

        act60 = active_mask.reshape(T_tot, 10, 6).sum(2) >= 2
        act60_bins = [np.flatnonzero(act60[t]) for t in range(T_tot)]

        b10_B, b10_A, b10_bin, b10_Ash, b10_w, b10_r, b10_H, b10_Hbin = [], [], [], [], [], [], [], []
        for B in range(T_tot):
            if drop_run is not None and track_run[B] == drop_run:
                continue
            nbrs = adj_list[B]
            if not nbrs:
                continue
            actB = active_mask[B]
            H = int(hm_track[B])
            hbins = act_bins[H] if H >= 0 else np.array([], dtype=int)
            for b in range(2, 60):
                if not (actB[b - 2] and actB[b - 1] and actB[b]):
                    continue
                js = [A for A in nbrs if active_mask[A, b - 2] and active_mask[A, b - 1]]
                if not js:
                    continue
                w = 1.0 / len(js)
                r = int(track_run[B])
                hb = int(hbins[(b - 1) % len(hbins)]) if len(hbins) > 0 else -1
                for A in js:
                    b10_B.append(B)
                    b10_A.append(A)
                    b10_bin.append(b)
                    b10_Ash.append(int(shift_map[A, b - 1]))
                    b10_w.append(w)
                    b10_r.append(r)
                    b10_H.append(H if hb >= 0 else -1)
                    b10_Hbin.append(hb)

        b60_B, b60_A, b60_m, b60_w, b60_r, b60_has2, b60_H, b60_Hm = [], [], [], [], [], [], [], []
        for B in range(T_tot):
            if drop_run is not None and track_run[B] == drop_run:
                continue
            nbrs = adj_list[B]
            if not nbrs:
                continue
            H = int(hm_track[B])
            h60 = act60_bins[H] if H >= 0 else np.array([], dtype=int)
            for m in range(1, 10):
                if not (act60[B, m - 1] and act60[B, m]):
                    continue
                js = [A for A in nbrs if act60[A, m - 1]]
                if not js:
                    continue
                w = 1.0 / len(js)
                r = int(track_run[B])
                h2 = 1.0 if (m >= 2 and act60[B, m - 2]) else 0.0
                hm_m = int(h60[(m - 1) % len(h60)]) if len(h60) > 0 else -1
                for A in js:
                    b60_B.append(B)
                    b60_A.append(A)
                    b60_m.append(m)
                    b60_w.append(w)
                    b60_r.append(r)
                    b60_has2.append(h2)
                    b60_H.append(H if hm_m >= 0 else -1)
                    b60_Hm.append(hm_m)

        return (
            tuple(map(np.array, (b10_B, b10_A, b10_bin, b10_Ash, b10_w, b10_r, b10_H, b10_Hbin))),
            tuple(map(np.array, (b60_B, b60_A, b60_m, b60_w, b60_r, b60_has2, b60_H, b60_Hm))),
        )

    idx_full = build_indices(active_base)
    r_counts = collections.Counter(idx_full[0][5].tolist())
    dom_run = r_counts.most_common(1)[0][0]
    idx_nodom = build_indices(active_base, drop_run=dom_run)

    print("S-ONC-BOX Outcome-Blind Calibration & Power Simulation", flush=True)
    print(f"Manifest verified: {len(paths)} files (0 real click intervals read)", flush=True)
    print(
        f"Skeleton: {T_tot} kept tracks, {n_runs} total merged runs, "
        f"10s candidate rows={len(idx_full[0][0])}, 60s candidate rows={len(idx_full[1][0])}, "
        f"dominant run={dom_run} ({100.0 * r_counts[dom_run] / len(idx_full[0][0]):.1f}% of 10s rows)",
        flush=True,
    )
    print(
        f"Rule: 4-test primary family (T1 Follow, T2 Converge_moment, T3 Converge_dynamic, T4 Forecast_moment), "
        f"Bonferroni alpha_each={ALPHA_EACH:.4f} (2-sided for T1-T3, 1-sided {ALPHA_EACH/2:.5f} for T4), "
        f"Kish df_eff = max(2, G_eff - 1), N_MC={N_MC}, seed={SEED}",
        flush=True,
    )
    print(
        f"\n{'Scenario':44s} | {'df_e':>4s} | {'T1_fol':>6s} {'P1':>5s} | {'T2_cMo':>6s} {'P2':>5s} | "
        f"{'T3_cDy':>6s} {'P3':>5s} | {'T4_skM':>6s} {'P4':>5s} | {'Fam4':>5s} | {'Fail':>4s}",
        flush=True,
    )
    print("-" * 134, flush=True)

    def run_mc(rng, sigma_run=0.14, follow_g=0.0, conv_10s=0.0, conv_60s=0.0, drop_dominant=False, miss_prob=0.0):
        sigma_tr = 0.14
        rho = 0.80
        sig_stat = 0.08
        sig_eps = sig_stat * math.sqrt(1.0 - rho * rho)
        sig_meas = 0.025
        eff_conv = max(conv_10s, 1.0 - (1.0 - conv_60s) ** (1.0 / 6.0)) if conv_60s > 0 else conv_10s
        static_idx = None if miss_prob > 0 else (idx_nodom if drop_dominant else idx_full)
        need_loop = (follow_g != 0.0 or eff_conv != 0.0)
        out = np.zeros((N_MC, 11))  # b1,s1, b2,s2, b3,s3, s4val,s4, fam4, df_e, failed

        for mc in range(N_MC):
            try:
                if miss_prob > 0:
                    act = active_base & (rng.random((T_tot, 60)) >= miss_prob)
                    i10, i60 = build_indices(act, drop_run=dom_run if drop_dominant else None)
                else:
                    act = active_base
                    i10, i60 = static_idx

                run_mu = rng.normal(0.0, sigma_run, size=n_runs)
                base = run_mu[track_run] + rng.normal(0.0, sigma_tr, size=T_tot)
                P = np.zeros((T_tot, 60))
                x = rng.normal(0.0, sig_stat, size=T_tot)
                P[:, 0] = base + x
                eps_all = rng.normal(0.0, sig_eps, size=(T_tot, 60))
                dP_prev = np.zeros(T_tot)
                for b in range(1, 60):
                    P_next = base + rho * x + eps_all[:, b]
                    if need_loop:
                        ok = act[edge_B_arr, b - 1] & act[edge_B_arr, b] & act[edge_A_arr, b - 1] & (act[edge_A_arr, b - 2] if b >= 2 else False)
                        if ok.any():
                            eb = edge_B_arr[ok]
                            ea = edge_A_arr[ok]
                            deg = np.bincount(eb, minlength=T_tot)
                            nz = deg > 0
                            if follow_g != 0.0:
                                s_df = np.bincount(eb, weights=dP_prev[ea], minlength=T_tot)
                                P_next[nz] += follow_g * (s_df[nz] / deg[nz])
                            if eff_conv != 0.0:
                                s_pa = np.bincount(eb, weights=P[ea, b - 1], minlength=T_tot)
                                P_next[nz] += eff_conv * (s_pa[nz] / deg[nz] - P[nz, b - 1])
                    dP_prev = P_next - P[:, b - 1]
                    P[:, b] = P_next
                    x = P[:, b] - base

                obs = P + rng.normal(0.0, sig_meas, size=(T_tot, 60))
                obs[~act] = np.nan

                B10, A10, b10, Ash10, w10, r10, H10, Hb10 = i10
                pb2 = obs[B10, b10 - 2]
                pb1 = obs[B10, b10 - 1]
                pb0 = obs[B10, b10]
                pa2 = obs[A10, b10 - 2]
                pa1 = obs[A10, b10 - 1]
                pa_sh = obs[A10, Ash10]
                db_prev = pb1 - pb2
                y10 = pb0 - pb1
                da_prev = pa1 - pa2
                keep10 = (np.abs(db_prev) <= 0.30) & (np.abs(y10) <= 0.30) & (np.abs(da_prev) <= 0.30)
                w10, r10, H10, Hb10 = w10[keep10], r10[keep10], H10[keep10], Hb10[keep10]
                y10, db_prev, pb1, da_prev, pa1, pa_sh = (a[keep10] for a in (y10, db_prev, pb1, da_prev, pa1, pa_sh))
                ph10 = np.where(H10 >= 0, obs[np.maximum(H10, 0), np.maximum(Hb10, 0)], np.nan)

                ur10, inv10 = np.unique(r10, return_inverse=True)
                G10 = len(ur10)
                df10 = kish_df(inv10, G10, w10)
                if G10 < 16 or df10 < 6.0 or len(y10) < 500:
                    out[mc, 10] = 1.0
                    continue
                tc2_10 = float(stats.t.ppf(1.0 - ALPHA_EACH / 2.0, df=df10))
                ones10 = np.ones(len(y10))

                b1, _, t1 = jackknife_beta(inv10, G10, np.column_stack([ones10, db_prev, pb1, da_prev]), y10, w10)
                s1 = abs(t1) > tc2_10

                mk10 = np.isfinite(ph10)
                urm10, invm10 = np.unique(r10[mk10], return_inverse=True)
                Gm10 = len(urm10)
                df10m = kish_df(invm10, Gm10, w10[mk10])
                tc2_10m = float(stats.t.ppf(1.0 - ALPHA_EACH / 2.0, df=df10m))
                b2, _, t2 = jackknife_diff_beta(
                    invm10, Gm10,
                    np.column_stack([ones10[mk10], db_prev[mk10], pb1[mk10], pa1[mk10]]),
                    np.column_stack([ones10[mk10], db_prev[mk10], pb1[mk10], ph10[mk10]]),
                    y10[mk10], w10[mk10],
                )
                s2 = abs(t2) > tc2_10m

                b3, _, t3 = jackknife_diff_beta(
                    inv10, G10,
                    np.column_stack([ones10, db_prev, pb1, pa1]),
                    np.column_stack([ones10, db_prev, pb1, pa_sh]),
                    y10, w10,
                )
                s3 = abs(t3) > tc2_10

                obs60 = np.nanmean(obs.reshape(T_tot, 10, 6), axis=2)
                B60, A60, m60, w60, r60, h2_60, H60, Hm60 = i60
                y60 = obs60[B60, m60]
                pb60 = obs60[B60, m60 - 1]
                pa60 = obs60[A60, m60 - 1]
                pb60_2 = np.where(h2_60 > 0, obs60[B60, np.maximum(0, m60 - 2)], pb60)
                dp60 = np.where(h2_60 > 0, pb60 - pb60_2, 0.0)
                ph60 = np.where(H60 >= 0, obs60[np.maximum(H60, 0), np.maximum(Hm60, 0)], np.nan)

                X_own = np.column_stack([np.ones(len(y60)), pb60, dp60, h2_60])
                X_add = np.column_stack([X_own, pa60])

                mk60 = np.isfinite(ph60)
                ur60m, inv60m = np.unique(r60[mk60], return_inverse=True)
                G60m = len(ur60m)
                df60m = kish_df(inv60m, G60m, w60[mk60])
                if G60m < 16 or df60m < 6.0 or mk60.sum() < 200:
                    out[mc, 10] = 1.0
                    continue
                e_om = cv_err_fast(inv60m, G60m, X_own[mk60], y60[mk60], w60[mk60])
                e_hm = cv_err_fast(inv60m, G60m, np.column_stack([X_own[mk60], ph60[mk60]]), y60[mk60], w60[mk60])
                e_am = cv_err_fast(inv60m, G60m, X_add[mk60], y60[mk60], w60[mk60])
                sk4, _, t4 = jackknife_skill(e_hm, e_am, e_om)
                s4 = t4 > float(stats.t.ppf(1.0 - ALPHA_EACH / 2.0, df=df60m))

                fam4 = s1 or s2 or s3 or s4
                out[mc] = [b1, s1, b2, s2, b3, s3, 100.0 * sk4, s4, fam4, df10, 0.0]
            except Exception:
                out[mc, 10] = 1.0
        return out

    scenarios = [
        ("H0a: Zero shared pace (r=0.00, NO listen)",   0.00, 0.00, 0.00, 0.00, False, 0.0),
        ("H0b: Shared pace (r~0.43, NO listening)",     0.14, 0.00, 0.00, 0.00, False, 0.0),
        ("H0c: Strong shared pace (r~0.68, NO listen)", 0.24, 0.00, 0.00, 0.00, False, 0.0),
        ("H1a: Follow=0.05 (10s)",                      0.14, 0.05, 0.00, 0.00, False, 0.0),
        ("H1a: Follow=0.06 (10s)",                      0.14, 0.06, 0.00, 0.00, False, 0.0),
        ("H1a: Follow=0.08 (10s)",                      0.14, 0.08, 0.00, 0.00, False, 0.0),
        ("H1b: Converge=0.03 per 10s",                  0.14, 0.00, 0.03, 0.00, False, 0.0),
        ("H1b: Converge=0.04 per 10s",                  0.14, 0.00, 0.04, 0.00, False, 0.0),
        ("H1c: Close 20% gap per 60s (T-2331 scale)",   0.14, 0.00, 0.00, 0.20, False, 0.0),
        ("H1c: Close 20% gap/60s, NO dominant run",     0.14, 0.00, 0.00, 0.20, True,  0.0),
        ("H1a: Follow=0.06, 20% missing bins",          0.14, 0.06, 0.00, 0.00, False, 0.2),
    ]

    rng = np.random.default_rng(SEED)
    for name, sr, fg, c10, c60, dd, mp in scenarios:
        arr = run_mc(rng, sr, fg, c10, c60, dd, mp)
        ok = arr[:, 10] == 0.0
        n_fail = int((~ok).sum())
        # Denominator includes ALL draws (unsupported/failed counted as non-detections!)
        p1 = 100.0 * arr[:, 1].mean()
        p2 = 100.0 * arr[:, 3].mean()
        p3 = 100.0 * arr[:, 5].mean()
        p4 = 100.0 * arr[:, 7].mean()
        pf = 100.0 * arr[:, 8].mean()
        print(
            f"{name:44s} | {arr[ok, 9].mean():4.1f} | {arr[ok, 0].mean():+6.3f} {p1:4.1f}% | "
            f"{arr[ok, 2].mean():+6.3f} {p2:4.1f}% | {arr[ok, 4].mean():+6.3f} {p3:4.1f}% | "
            f"{arr[ok, 6].mean():+5.2f}% {p4:4.1f}% | {pf:4.1f}% | {n_fail:4d}",
            flush=True,
        )
    print(f"\nCompleted in {time.time() - t0:.1f}s", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
