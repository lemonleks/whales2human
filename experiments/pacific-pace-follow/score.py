"""Strictly causal cross-whale click-pace following, convergence, and next-minute
forecast on Ocean Networks Canada 4-channel box arrays (S-ONC-BOX, 2024).

Frozen before inspecting any real click interval, pace, or cross-whale pace statistic.

Usage (from repository root):
    python3 -I experiments/pacific-pace-follow/score.py --cutoff-check   # synthetic cutoff invariance check (no real outcomes)
    python3 -I experiments/pacific-pace-follow/score.py                  # full prespecified scoring + rival & sensitivity checks
"""
from __future__ import annotations

import argparse
import collections
import csv
import datetime
import gzip
import hashlib
import json
import math
import pathlib
import sys
import warnings

import numpy as np
from scipy import stats

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MANIFEST = HERE / "inputs.sha256"

# Frozen protocol constants (all declared in plan.md)
DEDUP_MS = 120             # multipath/bounce deduplication (exact together.py once(): > 0.12 s)
ICI_MIN_S = 0.30           # hunting-click interval floor (exact T-1171)
ICI_MAX_S = 2.00           # hunting-click interval ceiling (exact T-1171)
REG_BAND = 0.25            # +-25% around within-bin raw median (exact T-1171, strictly within bin)
MIN_N_10S = 5              # minimum intervals in a 10-second bin (exact T-1171)
MIN_N_60S = 10             # minimum intervals in a 60-second bin (matches T-2331 >=5 per 30 s)
MAX_STEP_10S = 0.30        # |delta log-ICI| glitch ceiling for 10-second steps (exact T-1171)
MIN_AZ_CLICKS = 5          # minimum pre-cutoff clicks to compute causal azimuth
SEP_SIMUL_DEG = 15.0       # minimum causal angular separation for simultaneous companions (exact T-2331)
SEP_HOUR_DEG = 30.0        # minimum angular separation for same-site hour-mate (matches T-4259 same-whale exclusion)
SHARED_CLICK_MS = 5        # exclude pair if any kept click within +-5 ms in pre-cutoff window
ECHO_LAG_MS = 8000         # causal prefix echo max lag (exact shared_clicks.py 8.0 s)
ECHO_WIN_MS = 20           # causal prefix echo match window (exact shared_clicks.py 0.02 s)
ECHO_SHARE = 0.40          # causal prefix echo fraction (exact shared_clicks.py 0.40)
ECHO_MIN_CLICKS = 12       # minimum clicks per 60 s slice for prefix echo check (exact shared_clicks.py)
HOUR_MIN_M = 10.0          # hour-mate minimum separation in minutes
HOUR_MAX_M = 180.0         # hour-mate maximum separation in minutes (3 hours)
ALPHA_EACH = 0.0125        # familywise alpha = 0.05 across 4 primary tests (Bonferroni 0.05 / 4)
MIN_RUNS = 16              # minimum merged runs required for non-inconclusive verdict
MIN_DF_EFF = 6.0           # minimum Kish effective df required for non-inconclusive verdict
MIN_MOMENTS_10S = 500      # minimum distinct 10-s target moments
MIN_MOMENTS_60S = 200      # minimum distinct 60-s target moments
N_SHIFT_REPS = 2000        # run-clustered circular time-shift permutations
PERM_SEED = 20261231
CONTEXT_MIN_REG = 20       # minimum regular intervals for track-level shared-pace benchmark


def turn(deg: float) -> float:
    return (deg + 180.0) % 360.0 - 180.0


def parse_st(st: str) -> datetime.datetime:
    return datetime.datetime.strptime(st, "%Y%m%dT%H%M%S")


def verify_manifest() -> list[pathlib.Path]:
    paths: list[pathlib.Path] = []
    for raw in MANIFEST.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        expected, rel = line.split(None, 1)
        p = ROOT / rel.strip()
        if not p.exists():
            raise SystemExit(f"Missing input file: {rel}")
        actual = hashlib.sha256(p.read_bytes()).hexdigest()
        if actual != expected.lower():
            raise SystemExit(f"SHA-256 mismatch for {rel}: expected {expected}, got {actual}")
        paths.append(p)
    if len(paths) != 31:
        raise SystemExit(f"Expected 31 files in inputs.sha256, found {len(paths)}")
    return paths


def dedup_clicks(ms: np.ndarray, az: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Stable chronological sort + strictly causal multipath dedup (> 120 ms from preceding raw click)."""
    if len(ms) == 0:
        return ms, az
    order = np.argsort(ms, kind="stable")
    ms = ms[order]
    az = az[order]
    keep = np.empty(len(ms), dtype=bool)
    keep[0] = True
    if len(ms) > 1:
        keep[1:] = (ms[1:] - ms[:-1]) > DEDUP_MS
    return ms[keep], az[keep]


def bin_pace(ms: np.ndarray, a_s: int, b_s: int, min_n: int) -> float:
    """Strictly causal log-median regular ICI inside half-open bin [a_s, b_s).
    Requires BOTH endpoints of every interval strictly inside [a_s * 1000, b_s * 1000)."""
    a_ms = a_s * 1000
    b_ms = b_s * 1000
    i0 = int(np.searchsorted(ms, a_ms, side="left"))
    i1 = int(np.searchsorted(ms, b_ms, side="left"))
    if i1 - i0 < min_n + 1:
        return float("nan")
    seg = ms[i0:i1]
    dts = (seg[1:] - seg[:-1]) * 1e-3
    dts = dts[(dts >= ICI_MIN_S) & (dts <= ICI_MAX_S)]
    if len(dts) < min_n:
        return float("nan")
    m0 = float(np.median(dts))
    reg = dts[(dts >= (1.0 - REG_BAND) * m0) & (dts <= (1.0 + REG_BAND) * m0)]
    if len(reg) < min_n:
        return float("nan")
    return float(math.log(float(np.median(reg))))


def causal_azimuth(ms: np.ndarray, az: np.ndarray, a_s: int, b_s: int) -> float:
    """Circular mean azimuth of kept clicks strictly inside [max(0, a_s), b_s)."""
    a_ms = max(0, a_s) * 1000
    b_ms = b_s * 1000
    i0 = int(np.searchsorted(ms, a_ms, side="left"))
    i1 = int(np.searchsorted(ms, b_ms, side="left"))
    if i1 - i0 < MIN_AZ_CLICKS:
        return float("nan")
    rad = np.radians(az[i0:i1])
    return float(math.degrees(math.atan2(float(np.mean(np.sin(rad))), float(np.mean(np.cos(rad))))))


def has_shared_click(ms_a: np.ndarray, ms_b: np.ndarray, a_s: int, b_s: int) -> bool:
    """True if any kept click of A and B inside [max(0, a_s), b_s) falls within +-5 ms."""
    a_ms = max(0, a_s) * 1000
    b_ms = b_s * 1000
    pa = ms_a[np.searchsorted(ms_a, a_ms, "left"):np.searchsorted(ms_a, b_ms, "left")]
    pb = ms_b[np.searchsorted(ms_b, a_ms, "left"):np.searchsorted(ms_b, b_ms, "left")]
    if len(pa) == 0 or len(pb) == 0:
        return False
    idx = np.searchsorted(pb, pa)
    if np.any((idx < len(pb)) & (np.abs(pb[np.minimum(idx, len(pb) - 1)] - pa) <= SHARED_CLICK_MS)):
        return True
    if np.any((idx > 0) & (np.abs(pa - pb[np.maximum(idx - 1, 0)]) <= SHARED_CLICK_MS)):
        return True
    return False


def causal_prefix_echo(ms_a: np.ndarray, ms_b: np.ndarray, t_s: int) -> bool:
    """Strictly pre-cutoff prefix echo screen using only clicks with ms < t_s * 1000."""
    t_ms = t_s * 1000
    pa = ms_a[:np.searchsorted(ms_a, t_ms, "left")]
    pb = ms_b[:np.searchsorted(ms_b, t_ms, "left")]
    if len(pa) < ECHO_MIN_CLICKS or len(pb) < ECHO_MIN_CLICKS:
        return False
    start = int(max(pa[0], pb[0]))
    if t_ms - start <= 0:
        return False
    # Build strictly completed pre-cutoff 60 s slices, or single pre-cutoff overlap slice if < 60 s
    if t_ms - start >= 60000:
        slices = [(s, s + 60000) for s in range(start, t_ms - 59999, 60000)]
    else:
        slices = [(start, t_ms)]
    yes = 0
    n = 0
    for s0, s1 in slices:
        p = pa[(pa >= s0) & (pa < s1)]
        q_in = pb[(pb >= s0) & (pb < s1)]
        if min(len(p), len(q_in)) < ECHO_MIN_CLICKS:
            continue
        q = pb[(pb >= s0 - ECHO_LAG_MS) & (pb < min(t_ms, s1 + ECHO_LAG_MS))]
        d = q[None, :].astype(np.float64) - p[:, None].astype(np.float64)
        near = np.abs(d) < ECHO_LAG_MS
        late = np.broadcast_to((p[:, None] - s0).astype(np.float64), d.shape)
        best = 0
        for slope in np.arange(-5, 6) * 3e-4:
            e = np.sort((d - slope * late)[near])
            if len(e):
                cnt = int((np.searchsorted(e, e + ECHO_WIN_MS) - np.arange(len(e))).max())
                if cnt > best:
                    best = cnt
        n += 1
        if best >= ECHO_SHARE * min(len(p), len(q_in)):
            yes += 1
    return n > 0 and yes >= max(1, n / 2.0)


def extract_causal_state(ms_a: np.ndarray, az_a: np.ndarray, ms_b: np.ndarray, az_b: np.ndarray, t_s: int, mode: str) -> dict[str, float]:
    """Single pure causal feature builder at cutoff t_s (used for cutoff invariance audit)."""
    if mode == "10s":
        b = t_s // 10
        w_az = 20
        pB2 = bin_pace(ms_b, (b - 2) * 10, (b - 1) * 10, MIN_N_10S)
        pB1 = bin_pace(ms_b, (b - 1) * 10, b * 10, MIN_N_10S)
        pA2 = bin_pace(ms_a, (b - 2) * 10, (b - 1) * 10, MIN_N_10S)
        pA1 = bin_pace(ms_a, (b - 1) * 10, b * 10, MIN_N_10S)
        azB = causal_azimuth(ms_b, az_b, t_s - w_az, t_s)
        azA = causal_azimuth(ms_a, az_a, t_s - w_az, t_s)
        sep = abs(turn(azA - azB)) if (math.isfinite(azA) and math.isfinite(azB)) else float("nan")
        shared = float(has_shared_click(ms_a, ms_b, t_s - w_az, t_s))
        echo = float(causal_prefix_echo(ms_a, ms_b, t_s))
        return {"pB2": pB2, "pB1": pB1, "pA2": pA2, "pA1": pA1, "azB": azB, "azA": azA, "sep": sep, "shared": shared, "echo": echo}
    else:
        m = t_s // 60
        w_az = 120
        pB2 = bin_pace(ms_b, (m - 2) * 60, (m - 1) * 60, MIN_N_60S) if m >= 2 else float("nan")
        pB1 = bin_pace(ms_b, (m - 1) * 60, m * 60, MIN_N_60S)
        pA1 = bin_pace(ms_a, (m - 1) * 60, m * 60, MIN_N_60S)
        azB = causal_azimuth(ms_b, az_b, t_s - w_az, t_s)
        azA = causal_azimuth(ms_a, az_a, t_s - w_az, t_s)
        sep = abs(turn(azA - azB)) if (math.isfinite(azA) and math.isfinite(azB)) else float("nan")
        shared = float(has_shared_click(ms_a, ms_b, t_s - w_az, t_s))
        echo = float(causal_prefix_echo(ms_a, ms_b, t_s))
        return {"pB2": pB2, "pB1": pB1, "pA1": pA1, "azB": azB, "azA": azA, "sep": sep, "shared": shared, "echo": echo}


def run_synthetic_cutoff_check() -> bool:
    """Verify strict cutoff invariance on synthetic click streams (0 real data touched)."""
    rng = np.random.default_rng(777)
    n_cases = 200
    future_leaks = 0
    past_misses = 0
    for mode, t_s in (("10s", 180), ("60s", 180)):
        for _ in range(n_cases):
            # Generate synthetic clicks across [0, 360 s] with ~0.6 s spacing
            ms_a = np.cumsum(rng.integers(520, 680, size=600))
            ms_a = ms_a[ms_a < 360000]
            az_a = 40.0 + rng.normal(0.0, 0.4, size=len(ms_a))
            ms_b = np.cumsum(rng.integers(550, 720, size=600))
            ms_b = ms_b[ms_b < 360000]
            az_b = -25.0 + rng.normal(0.0, 0.4, size=len(ms_b))
            ms_a, az_a = dedup_clicks(ms_a, az_a)
            ms_b, az_b = dedup_clicks(ms_b, az_b)
            base = extract_causal_state(ms_a, az_a, ms_b, az_b, t_s, mode)

            # Perturbation 1: inject clicks at exact boundary t_s * 1000, t_s * 1000 + 1, and scramble all >= t_s * 1000
            t_ms = t_s * 1000
            ma_fut = np.concatenate([ms_a[ms_a < t_ms], np.array([t_ms, t_ms + 1, t_ms + 400, t_ms + 900])])
            aa_fut = np.concatenate([az_a[ms_a < t_ms], np.array([-25.0, -25.0, -25.0, -25.0])])
            mb_fut = np.concatenate([ms_b[ms_b < t_ms], np.array([t_ms, t_ms + 1, t_ms + 350, t_ms + 800])])
            ab_fut = np.concatenate([az_b[ms_b < t_ms], np.array([40.0, 40.0, 40.0, 40.0])])
            ma_fut, aa_fut = dedup_clicks(ma_fut, aa_fut)
            mb_fut, ab_fut = dedup_clicks(mb_fut, ab_fut)
            after = extract_causal_state(ma_fut, aa_fut, mb_fut, ab_fut, t_s, mode)
            for k in base:
                v0, v1 = base[k], after[k]
                if not ((math.isnan(v0) and math.isnan(v1)) or v0 == v1):
                    future_leaks += 1

            # Perturbation 2: shift pre-cutoff clicks of B by +50 ms scaling (must change pB1!)
            mb_past = ms_b.copy()
            pre = mb_past < t_ms
            mb_past[pre] = np.round(mb_past[pre] * 0.90).astype(np.int64)
            mb_past, ab_past = dedup_clicks(mb_past, az_b)
            moved = extract_causal_state(ms_a, az_a, mb_past, ab_past, t_s, mode)
            if math.isfinite(base["pB1"]) and base["pB1"] == moved["pB1"]:
                past_misses += 1

    print(
        f"SYNTHETIC CUTOFF CHECK ({2 * n_cases} cases across 10s & 60s cutoffs): "
        f"future_leaks={future_leaks}, past_sensitivity_misses={past_misses}"
    )
    return future_leaks == 0 and past_misses == 0


def kish_df(inv: np.ndarray, G: int, w: np.ndarray) -> tuple[float, float]:
    W = np.bincount(inv, weights=w, minlength=G)
    g_eff = float((W.sum() ** 2) / np.sum(W ** 2))
    return g_eff, max(2.0, g_eff - 1.0)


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


def jackknife_beta(run_ids: np.ndarray, X: np.ndarray, y: np.ndarray, w: np.ndarray) -> dict[str, float]:
    ur, inv = np.unique(run_ids, return_inverse=True)
    G = len(ur)
    g_eff, df_eff = kish_df(inv, G, w)
    XtX, Xty = bincount_gram(inv, G, X, y, w)
    tA, tB = XtX.sum(0), Xty.sum(0)
    b_all = float(np.linalg.solve(tA, tB)[-1])
    b_loo = np.linalg.solve(tA[None] - XtX, (tB[None] - Xty)[:, :, None])[:, -1, 0]
    se = math.sqrt(((G - 1.0) / G) * float(np.sum((b_loo - b_loo.mean()) ** 2)))
    t_stat = b_all / max(se, 1e-12)
    p2 = float(2.0 * stats.t.sf(abs(t_stat), df=df_eff))
    tc95 = float(stats.t.ppf(0.975, df=df_eff))
    tc_bonf = float(stats.t.ppf(1.0 - ALPHA_EACH / 2.0, df=df_eff))
    return {
        "est": b_all,
        "se": se,
        "t": t_stat,
        "p_two_sided": p2,
        "ci95_lo": b_all - tc95 * se,
        "ci95_hi": b_all + tc95 * se,
        "ci_bonf_lo": b_all - tc_bonf * se,
        "ci_bonf_hi": b_all + tc_bonf * se,
        "G": int(G),
        "g_eff": g_eff,
        "df_eff": df_eff,
        "loo_min": float(b_loo.min()),
        "loo_max": float(b_loo.max()),
    }


def jackknife_diff_beta(run_ids: np.ndarray, X1: np.ndarray, X2: np.ndarray, y: np.ndarray, w: np.ndarray) -> dict[str, float]:
    ur, inv = np.unique(run_ids, return_inverse=True)
    G = len(ur)
    g_eff, df_eff = kish_df(inv, G, w)
    A1, B1 = bincount_gram(inv, G, X1, y, w)
    A2, B2 = bincount_gram(inv, G, X2, y, w)
    tA1, tB1, tA2, tB2 = A1.sum(0), B1.sum(0), A2.sum(0), B2.sum(0)
    b1_all = float(np.linalg.solve(tA1, tB1)[-1])
    b2_all = float(np.linalg.solve(tA2, tB2)[-1])
    d_all = b1_all - b2_all
    b1_loo = np.linalg.solve(tA1[None] - A1, (tB1[None] - B1)[:, :, None])[:, -1, 0]
    b2_loo = np.linalg.solve(tA2[None] - A2, (tB2[None] - B2)[:, :, None])[:, -1, 0]
    d_loo = b1_loo - b2_loo
    se = math.sqrt(((G - 1.0) / G) * float(np.sum((d_loo - d_loo.mean()) ** 2)))
    t_stat = d_all / max(se, 1e-12)
    p2 = float(2.0 * stats.t.sf(abs(t_stat), df=df_eff))
    tc95 = float(stats.t.ppf(0.975, df=df_eff))
    tc_bonf = float(stats.t.ppf(1.0 - ALPHA_EACH / 2.0, df=df_eff))
    return {
        "est": d_all,
        "b1": b1_all,
        "b2": b2_all,
        "se": se,
        "t": t_stat,
        "p_two_sided": p2,
        "ci95_lo": d_all - tc95 * se,
        "ci95_hi": d_all + tc95 * se,
        "ci_bonf_lo": d_all - tc_bonf * se,
        "ci_bonf_hi": d_all + tc_bonf * se,
        "G": int(G),
        "g_eff": g_eff,
        "df_eff": df_eff,
        "loo_min": float(d_loo.min()),
        "loo_max": float(d_loo.max()),
    }


def cv_errors_per_run(run_ids: np.ndarray, X: np.ndarray, y: np.ndarray, w: np.ndarray):
    ur, inv = np.unique(run_ids, return_inverse=True)
    G = len(ur)
    XtX, Xty = bincount_gram(inv, G, X, y, w)
    tA, tB = XtX.sum(0), Xty.sum(0)
    betas = np.linalg.solve(tA[None] - XtX, (tB[None] - Xty)[:, :, None])[:, :, 0]
    pred = np.einsum("ij,ij->i", X, betas[inv])
    err = np.bincount(inv, weights=w * (y - pred) ** 2, minlength=G)
    return ur, inv, err, pred


def jackknife_skill_test(run_ids: np.ndarray, w: np.ndarray, e_base: np.ndarray, e_new: np.ndarray, e_denom: np.ndarray) -> dict[str, float]:
    ur, inv = np.unique(run_ids, return_inverse=True)
    G = len(ur)
    g_eff, df_eff = kish_df(inv, G, w)
    num = e_base - e_new
    tn, td = float(num.sum()), float(e_denom.sum())
    s_all = tn / td
    s_loo = (tn - num) / (td - e_denom)
    se = math.sqrt(((G - 1.0) / G) * float(np.sum((s_loo - s_loo.mean()) ** 2)))
    t_stat = s_all / max(se, 1e-12)
    p1 = float(stats.t.sf(t_stat, df=df_eff))
    p2 = float(2.0 * stats.t.sf(abs(t_stat), df=df_eff))
    tc95 = float(stats.t.ppf(0.975, df=df_eff))
    tc_bonf = float(stats.t.ppf(1.0 - ALPHA_EACH / 2.0, df=df_eff))
    return {
        "est": s_all,
        "se": se,
        "t": t_stat,
        "p_one_sided_pos": p1,
        "p_two_sided": p2,
        "ci95_lo": s_all - tc95 * se,
        "ci95_hi": s_all + tc95 * se,
        "ci_bonf_lo": s_all - tc_bonf * se,
        "ci_bonf_hi": s_all + tc_bonf * se,
        "G": int(G),
        "g_eff": g_eff,
        "df_eff": df_eff,
        "loo_min": float(s_loo.min()),
        "loo_max": float(s_loo.max()),
        "mse_base": float(e_base.sum() / w.sum()),
        "mse_new": float(e_new.sum() / w.sum()),
    }


def load_tracks(paths: list[pathlib.Path]):
    raw: dict[tuple[str, str, int], tuple[list[int], list[float]]] = {}
    counts = collections.Counter()
    for p in paths:
        place = p.name.split("-")[1]
        with gzip.open(p, "rt", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                w = row["what"]
                counts[w] += 1
                if w != "kept":
                    continue
                key = (place, row["stretch"], int(row["track"]))
                if key not in raw:
                    raw[key] = ([], [])
                raw[key][0].append(int(round(float(row["second"]) * 1000.0)))
                raw[key][1].append(float(row["bearing"]))

    tracks = []
    st_tids: dict[tuple[str, str], list[int]] = collections.defaultdict(list)
    all_dates: set[str] = set()
    site_dates: dict[str, set[str]] = collections.defaultdict(set)
    for (pl, st, tr), (ms_l, az_l) in sorted(raw.items()):
        ms_arr, az_arr = dedup_clicks(np.array(ms_l, dtype=np.int64), np.array(az_l, dtype=np.float64))
        rad = np.radians(az_arr)
        az_full = float(math.degrees(math.atan2(float(np.mean(np.sin(rad))), float(np.mean(np.cos(rad))))))
        p10 = np.array([bin_pace(ms_arr, b * 10, (b + 1) * 10, MIN_N_10S) for b in range(60)], dtype=np.float64)
        p60 = np.array([bin_pace(ms_arr, m * 60, (m + 1) * 60, MIN_N_60S) for m in range(10)], dtype=np.float64)
        # Track-level pace for context benchmark only (all regular intervals in [0.30, 2.00] s)
        dts = (ms_arr[1:] - ms_arr[:-1]) * 1e-3 if len(ms_arr) > 1 else np.array([], dtype=np.float64)
        dts = dts[(dts >= ICI_MIN_S) & (dts <= ICI_MAX_S)]
        if len(dts) >= CONTEXT_MIN_REG:
            m0 = float(np.median(dts))
            reg = dts[(dts >= (1.0 - REG_BAND) * m0) & (dts <= (1.0 + REG_BAND) * m0)]
            tr_pace = float(math.log(float(np.median(reg)))) if len(reg) >= CONTEXT_MIN_REG else float("nan")
        else:
            tr_pace = float("nan")

        tid = len(tracks)
        tracks.append({
            "tid": tid, "place": pl, "stretch": st, "dt": parse_st(st), "date": st[:8], "track": tr,
            "ms": ms_arr, "az": az_arr, "az_full": az_full, "p10": p10, "p60": p60,
            "valid10": np.flatnonzero(np.isfinite(p10)), "valid60": np.flatnonzero(np.isfinite(p60)),
            "tr_pace": tr_pace, "n_dedup": len(ms_arr),
        })
        st_tids[(pl, st)].append(tid)
        all_dates.add(st[:8])
        site_dates[pl].add(st[:8])

    # Merged UTC-date runs across all sites (gap <= 1 day)
    ds = sorted(datetime.date(int(d[:4]), int(d[4:6]), int(d[6:8])) for d in all_dates)
    run_of_date: dict[str, int] = {}
    rid = 0
    for i, d in enumerate(ds):
        if i > 0 and (d - ds[i - 1]).days > 1:
            rid += 1
        run_of_date[d.strftime("%Y%m%d")] = rid

    # Per-site consecutive-day runs
    srun_of: dict[tuple[str, str], int] = {}
    srid = 0
    for pl in sorted(site_dates):
        sds = sorted(datetime.date(int(d[:4]), int(d[4:6]), int(d[6:8])) for d in site_dates[pl])
        for i, d in enumerate(sds):
            if i > 0 and (d - sds[i - 1]).days > 1:
                srid += 1
            srun_of[(pl, d.strftime("%Y%m%d"))] = srid
        srid += 1

    for tr in tracks:
        tr["run"] = run_of_date[tr["date"]]
        tr["site_run"] = srun_of[(tr["place"], tr["date"])]

    return tracks, st_tids, counts, run_of_date


def select_hour_mate_bin(
    tracks: list[dict],
    st_tids: dict[tuple[str, str], list[int]],
    hour_mates: dict[tuple[str, str], list[str]],
    pl: str,
    st: str,
    az_b: float,
    bin_idx: int,
    scale: str,
) -> tuple[int, int, float]:
    """Deterministic 1-to-1 single-bin hour-mate selector using ONLY causal az_b and non-pace criteria."""
    vkey = "valid10" if scale == "10s" else "valid60"
    pkey = "p10" if scale == "10s" else "p60"
    for st2 in hour_mates[(pl, st)]:
        cands = [
            tid2 for tid2 in st_tids[(pl, st2)]
            if len(tracks[tid2][vkey]) > 0 and abs(turn(tracks[tid2]["az_full"] - az_b)) >= SEP_HOUR_DEG
        ]
        if cands:
            chosen = max(cands, key=lambda t2: (len(tracks[t2][vkey]), -tracks[t2]["track"]))
            vb = tracks[chosen][vkey]
            hb = int(vb[bin_idx % len(vb)])
            return chosen, hb, float(tracks[chosen][pkey][hb])
    return -1, -1, float("nan")


def main() -> int:
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    parser = argparse.ArgumentParser()
    parser.add_argument("--cutoff-check", action="store_true", help="Run synthetic cutoff-invariance verification only")
    parser.add_argument("--json", type=pathlib.Path, default=None, help="Optional JSON summary output path")
    args = parser.parse_args()

    ok_syn = run_synthetic_cutoff_check()
    if not ok_syn:
        raise SystemExit("FAILED synthetic cutoff invariance check!")
    if args.cutoff_check:
        return 0

    paths = verify_manifest()
    tracks, st_tids, raw_counts, run_of_date = load_tracks(paths)

    # Real-data cutoff invariance spot-check across first 50 multi-whale stretches
    real_leaks = 0
    checked_pairs = 0
    for (pl, st), tids in sorted(st_tids.items())[:50]:
        if len(tids) < 2:
            continue
        ta, tb = tracks[tids[0]], tracks[tids[1]]
        for mode, t_s in (("10s", 180), ("60s", 180)):
            t_ms = t_s * 1000
            base = extract_causal_state(ta["ms"], ta["az"], tb["ms"], tb["az"], t_s, mode)
            ma = np.concatenate([ta["ms"][ta["ms"] < t_ms], np.array([t_ms, t_ms + 1, t_ms + 500], dtype=np.int64)])
            aa = np.concatenate([ta["az"][ta["ms"] < t_ms], np.array([0.0, 0.0, 0.0])])
            mb = np.concatenate([tb["ms"][tb["ms"] < t_ms], np.array([t_ms, t_ms + 1, t_ms + 500], dtype=np.int64)])
            ab = np.concatenate([tb["az"][tb["ms"] < t_ms], np.array([0.0, 0.0, 0.0])])
            ma, aa = dedup_clicks(ma, aa)
            mb, ab = dedup_clicks(mb, ab)
            after = extract_causal_state(ma, aa, mb, ab, t_s, mode)
            for k in base:
                v0, v1 = base[k], after[k]
                if not ((math.isnan(v0) and math.isnan(v1)) or v0 == v1):
                    real_leaks += 1
            checked_pairs += 1
    print(f"REAL-DATA CUTOFF CHECK ({checked_pairs} pair-cutoffs): future_leaks={real_leaks}")
    if real_leaks != 0:
        raise SystemExit("FAILED real-data cutoff invariance check!")

    # Hour-mate stretch map (same site, 10 min .. 3 h apart, sorted nearest first)
    stretches_by_site: dict[str, list[tuple[datetime.datetime, str]]] = collections.defaultdict(list)
    for pl, st in sorted(st_tids):
        stretches_by_site[pl].append((parse_st(st), st))
    hour_mates: dict[tuple[str, str], list[str]] = {}
    for pl, lst in stretches_by_site.items():
        for dt1, st1 in lst:
            mates = sorted(
                (abs((dt2 - dt1).total_seconds()) / 60.0, st2)
                for dt2, st2 in lst
                if st2 != st1 and HOUR_MIN_M <= abs((dt2 - dt1).total_seconds()) / 60.0 <= HOUR_MAX_M
            )
            hour_mates[(pl, st1)] = [st2 for _, st2 in mates]

    # Precompute shifted 10 s bin map for every track (half-span circular shift inside track's valid 10 s bins, >= 3 bins when L >= 6)
    shift_bin_10s = np.full((len(tracks), 60), -1, dtype=int)
    for tr in tracks:
        vb = tr["valid10"]
        L = len(vb)
        if L >= 2:
            sh = max(3, L // 2) if L >= 6 else (L // 2)
            for pos, bb in enumerate(vb):
                shift_bin_10s[tr["tid"], bb] = int(vb[(pos + sh) % L])

    # --- Build 10-second dataset (strictly causal) ---
    excl_10s = collections.Counter()
    rows_10s = []  # dicts for clarity + zero column-index bugs
    rows_10s_unclipped = []

    for (pl, st), tids in sorted(st_tids.items()):
        if len(tids) < 2:
            continue
        for b in range(2, 60):
            t_s = b * 10
            # Precompute causal azimuths in [t_s - 20, t_s) for active tracks in this stretch
            az_cache = {tid: causal_azimuth(tracks[tid]["ms"], tracks[tid]["az"], t_s - 20, t_s) for tid in tids}
            for B in tids:
                pB = tracks[B]["p10"]
                if not (math.isfinite(pB[b - 2]) and math.isfinite(pB[b - 1])):
                    continue
                db_prev = pB[b - 1] - pB[b - 2]
                if not math.isfinite(az_cache[B]):
                    excl_10s["B_missing_causal_az"] += 1
                    continue
                # Find all causally qualifying companions A at cutoff t_s (BEFORE looking at B's target pB[b]!)
                cands_clip = []
                cands_all = []
                for A in tids:
                    if A == B:
                        continue
                    pA = tracks[A]["p10"]
                    if not (math.isfinite(pA[b - 2]) and math.isfinite(pA[b - 1])):
                        continue
                    if not math.isfinite(az_cache[A]):
                        excl_10s["A_missing_causal_az"] += 1
                        continue
                    if abs(turn(az_cache[A] - az_cache[B])) < SEP_SIMUL_DEG:
                        excl_10s["sep_lt_15deg"] += 1
                        continue
                    if has_shared_click(tracks[A]["ms"], tracks[B]["ms"], t_s - 20, t_s):
                        excl_10s["shared_click_5ms"] += 1
                        continue
                    if causal_prefix_echo(tracks[A]["ms"], tracks[B]["ms"], t_s):
                        excl_10s["causal_prefix_echo"] += 1
                        continue
                    da_prev = pA[b - 1] - pA[b - 2]
                    cands_all.append((A, pA[b - 1], da_prev))
                    if abs(db_prev) <= MAX_STEP_10S and abs(da_prev) <= MAX_STEP_10S:
                        cands_clip.append((A, pA[b - 1], da_prev))
                    else:
                        excl_10s["pre_step_gt_030"] += 1

                if not cands_all:
                    continue
                if not math.isfinite(pB[b]):
                    excl_10s["B_missing_target_10s"] += len(cands_clip)
                    continue
                y = pB[b] - pB[b - 1]

                # Unclipped sensitivity dataset
                w_all = 1.0 / len(cands_all)
                for A, pa1, da_prev in cands_all:
                    rows_10s_unclipped.append((tracks[B]["run"], pl, B, A, b, y, db_prev, pB[b - 1], da_prev, pa1, w_all))

                if not cands_clip:
                    continue
                if abs(y) > MAX_STEP_10S:
                    excl_10s["target_step_gt_030"] += len(cands_clip)
                    continue

                # Hour-mate (strictly causal using az_cache[B]!)
                h_tid, h_bin, pH = select_hour_mate_bin(tracks, st_tids, hour_mates, pl, st, az_cache[B], b - 1, "10s")
                w = 1.0 / len(cands_clip)
                for A, pa1, da_prev in cands_clip:
                    pA = tracks[A]["p10"]
                    sh_b = int(shift_bin_10s[A, b - 1])
                    pa_sh = float(pA[sh_b]) if sh_b >= 0 else float("nan")
                    # Future-cue control: A's change AFTER B's target bin (b -> b+1) and simultaneous change (b-1 -> b)
                    da_same = float(pA[b] - pA[b - 1]) if (math.isfinite(pA[b]) and abs(pA[b] - pA[b - 1]) <= MAX_STEP_10S) else float("nan")
                    da_fut = float(pA[b + 1] - pA[b]) if (b + 1 < 60 and math.isfinite(pA[b]) and math.isfinite(pA[b + 1]) and abs(pA[b + 1] - pA[b]) <= MAX_STEP_10S) else float("nan")
                    pa_fut = float(pA[b]) if math.isfinite(pA[b]) else float("nan")
                    rows_10s.append({
                        "run": tracks[B]["run"], "site_run": tracks[B]["site_run"], "place": pl, "stretch": st,
                        "B": B, "A": A, "b": b, "w": w, "y": y, "db_prev": db_prev, "pb1": pB[b - 1],
                        "da_prev": da_prev, "pa1": pa1, "pa_sh": pa_sh, "pH": pH,
                        "da_same": da_same, "da_fut": da_fut, "pa_fut": pa_fut,
                        "sep": abs(turn(az_cache[A] - az_cache[B])), "n_comp": len(cands_clip),
                    })

    # --- Build 60-second dataset (strictly causal) ---
    excl_60s = collections.Counter()
    rows_60s = []

    # Causal 30-day place baseline per stretch (only strictly earlier stretches at same place)
    tr_by_place: dict[str, list[tuple[datetime.datetime, float]]] = collections.defaultdict(list)
    for tr in tracks:
        if math.isfinite(tr["tr_pace"]):
            tr_by_place[tr["place"]].append((tr["dt"], tr["tr_pace"]))

    for (pl, st), tids in sorted(st_tids.items()):
        if len(tids) < 2:
            continue
        dt_now = parse_st(st)
        past_vals = [v for dt0, v in tr_by_place[pl] if 0.0 < (dt_now - dt0).total_seconds() <= 30.0 * 86400.0]
        place_prior = float(np.mean(past_vals)) if len(past_vals) >= 5 else float("nan")

        for m in range(1, 10):
            t_s = m * 60
            az_cache = {tid: causal_azimuth(tracks[tid]["ms"], tracks[tid]["az"], t_s - 120, t_s) for tid in tids}
            for B in tids:
                pB = tracks[B]["p60"]
                if not math.isfinite(pB[m - 1]):
                    continue
                if not math.isfinite(az_cache[B]):
                    excl_60s["B_missing_causal_az"] += 1
                    continue
                cands = []
                for A in tids:
                    if A == B:
                        continue
                    pA = tracks[A]["p60"]
                    if not math.isfinite(pA[m - 1]):
                        continue
                    if not math.isfinite(az_cache[A]):
                        excl_60s["A_missing_causal_az"] += 1
                        continue
                    if abs(turn(az_cache[A] - az_cache[B])) < SEP_SIMUL_DEG:
                        excl_60s["sep_lt_15deg"] += 1
                        continue
                    if has_shared_click(tracks[A]["ms"], tracks[B]["ms"], t_s - 120, t_s):
                        excl_60s["shared_click_5ms"] += 1
                        continue
                    if causal_prefix_echo(tracks[A]["ms"], tracks[B]["ms"], t_s):
                        excl_60s["causal_prefix_echo"] += 1
                        continue
                    cands.append((A, pA[m - 1]))
                if not cands:
                    continue
                if not math.isfinite(pB[m]):
                    excl_60s["B_missing_target_60s"] += len(cands)
                    continue
                has_m2 = 1.0 if (m >= 2 and math.isfinite(pB[m - 2])) else 0.0
                dpb = (pB[m - 1] - pB[m - 2]) if has_m2 > 0 else 0.0
                _, _, pH = select_hour_mate_bin(tracks, st_tids, hour_mates, pl, st, az_cache[B], m - 1, "60s")
                pa_group = float(np.mean([v for _, v in cands]))
                w = 1.0 / len(cands)
                for A, pa1 in cands:
                    rows_60s.append({
                        "run": tracks[B]["run"], "site_run": tracks[B]["site_run"], "place": pl, "stretch": st,
                        "B": B, "A": A, "m": m, "w": w, "y": pB[m], "pb1": pB[m - 1], "dpb": dpb, "has_m2": has_m2,
                        "pa1": pa1, "pa_group": pa_group, "pH": pH, "place_prior": place_prior,
                        "sep": abs(turn(az_cache[A] - az_cache[B])), "n_comp": len(cands),
                    })

    # Convert to NumPy arrays
    r10 = np.array([r["run"] for r in rows_10s], dtype=int)
    sr10 = np.array([r["site_run"] for r in rows_10s], dtype=int)
    pl10 = np.array([r["place"] for r in rows_10s])
    w10 = np.array([r["w"] for r in rows_10s])
    y10 = np.array([r["y"] for r in rows_10s])
    db10 = np.array([r["db_prev"] for r in rows_10s])
    pb10 = np.array([r["pb1"] for r in rows_10s])
    da10 = np.array([r["da_prev"] for r in rows_10s])
    pa10 = np.array([r["pa1"] for r in rows_10s])
    pash10 = np.array([r["pa_sh"] for r in rows_10s])
    pH10 = np.array([r["pH"] for r in rows_10s])
    dafut10 = np.array([r["da_fut"] for r in rows_10s])
    dasame10 = np.array([r["da_same"] for r in rows_10s])
    pafut10 = np.array([r["pa_fut"] for r in rows_10s])
    A10_arr = np.array([r["A"] for r in rows_10s], dtype=int)
    b10_arr = np.array([r["b"] for r in rows_10s], dtype=int)

    n_moments_10s = len({(r["B"], r["b"]) for r in rows_10s})
    n_moments_60s = len({(r["B"], r["m"]) for r in rows_60s})
    ones10 = np.ones(len(rows_10s))

    # --- Primary Family (T1 - T4) ---
    # T1: 10-second Follow
    X_t1 = np.column_stack([ones10, db10, pb10, da10])
    res_t1 = jackknife_beta(r10, X_t1, y10, w10)

    # Run-clustered circular time-shift permutation for T1 (and dynamic shift check!)
    rng = np.random.default_rng(PERM_SEED)
    # Build per-track valid ΔpA sequence for shifting
    valid_da_bins = {}
    for tr in tracks:
        p = tr["p10"]
        vbs = [
            bb for bb in range(2, 60)
            if math.isfinite(p[bb - 2]) and math.isfinite(p[bb - 1]) and abs(p[bb - 1] - p[bb - 2]) <= MAX_STEP_10S
        ]
        if vbs:
            valid_da_bins[tr["tid"]] = (np.array(vbs, dtype=int), np.array([p[bb - 1] - p[bb - 2] for bb in vbs]))
    # Map each row in rows_10s to its track A's position in valid_da_bins[A]
    row_pos = np.empty(len(rows_10s), dtype=int)
    row_len = np.empty(len(rows_10s), dtype=int)
    for i, r in enumerate(rows_10s):
        vbs, _ = valid_da_bins[r["A"]]
        row_pos[i] = int(np.searchsorted(vbs, r["b"]))
        row_len[i] = len(vbs)
    # Precompute residuals of y10 and X_base=[1, db10, pb10] once via Frisch-Waugh-Lovell!
    Xb = np.column_stack([ones10, db10, pb10])
    Xbw = Xb * w10[:, None]
    Gram_b = Xbw.T @ Xb
    y_res = y10 - Xb @ np.linalg.solve(Gram_b, Xbw.T @ y10)

    def fwl_slope(z: np.ndarray) -> float:
        z_res = z - Xb @ np.linalg.solve(Gram_b, Xbw.T @ z)
        return float(np.sum(w10 * z_res * y_res) / np.sum(w10 * z_res * z_res))

    # Verify FWL matches OLS to machine precision
    assert abs(fwl_slope(da10) - res_t1["est"]) < 1e-10
    ur10_list = sorted(set(r10.tolist()))
    run_idx_map = {rv: idx for idx, rv in enumerate(ur10_list)}
    row_run_idx = np.array([run_idx_map[r] for r in r10], dtype=int)
    shift_betas = np.empty(N_SHIFT_REPS)
    # Pre-group indices by track A for fast vectorized shift lookup
    rows_by_A: dict[int, tuple[np.ndarray, np.ndarray, np.ndarray, int]] = {}
    for A_tid in sorted(set(A10_arr.tolist())):
        idxs = np.flatnonzero(A10_arr == A_tid)
        vbs, vals = valid_da_bins[A_tid]
        rows_by_A[A_tid] = (idxs, row_pos[idxs], vals, int(run_idx_map[tracks[A_tid]["run"]]))

    for rep in range(N_SHIFT_REPS):
        run_shifts = rng.integers(3, 58, size=len(ur10_list))
        da_sh = np.empty_like(da10)
        for A_tid, (idxs, poss, vals, ridx) in rows_by_A.items():
            L = len(vals)
            if L >= 6:
                sh = 3 + int(run_shifts[ridx] % (L - 5))
                da_sh[idxs] = vals[(poss + sh) % L]
            elif L >= 2:
                sh = 1 + int(run_shifts[ridx] % (L - 1))
                da_sh[idxs] = vals[(poss + sh) % L]
            else:
                da_sh[idxs] = vals[0]
        shift_betas[rep] = fwl_slope(da_sh)
    sh_mean = float(shift_betas.mean())
    sh_sd = float(shift_betas.std(ddof=1))
    p_shift_t1 = float((1 + np.sum(np.abs(shift_betas - sh_mean) >= abs(res_t1["est"] - sh_mean))) / (N_SHIFT_REPS + 1))

    # T2: 10-second Moment-Specific Convergence (matched hour-mate)
    mk10 = np.isfinite(pH10)
    res_t2 = jackknife_diff_beta(
        r10[mk10],
        np.column_stack([ones10[mk10], db10[mk10], pb10[mk10], pa10[mk10]]),
        np.column_stack([ones10[mk10], db10[mk10], pb10[mk10], pH10[mk10]]),
        y10[mk10], w10[mk10],
    )
    res_conv_raw = jackknife_beta(r10, np.column_stack([ones10, db10, pb10, pa10]), y10, w10)

    # T3: 10-second Dynamic Convergence (within-track circularly shifted pA)
    mk_sh = np.isfinite(pash10)
    res_t3 = jackknife_diff_beta(
        r10[mk_sh],
        np.column_stack([ones10[mk_sh], db10[mk_sh], pb10[mk_sh], pa10[mk_sh]]),
        np.column_stack([ones10[mk_sh], db10[mk_sh], pb10[mk_sh], pash10[mk_sh]]),
        y10[mk_sh], w10[mk_sh],
    )

    # T4: 60-second Strictly Causal Out-of-Sample Forecast (Own+A vs Own+HourMate, plus Own+A vs Own)
    r60 = np.array([r["run"] for r in rows_60s], dtype=int)
    sr60 = np.array([r["site_run"] for r in rows_60s], dtype=int)
    pl60 = np.array([r["place"] for r in rows_60s])
    w60 = np.array([r["w"] for r in rows_60s])
    y60 = np.array([r["y"] for r in rows_60s])
    pb60 = np.array([r["pb1"] for r in rows_60s])
    dp60 = np.array([r["dpb"] for r in rows_60s])
    hm2_60 = np.array([r["has_m2"] for r in rows_60s])
    pa60 = np.array([r["pa1"] for r in rows_60s])
    pag60 = np.array([r["pa_group"] for r in rows_60s])
    pH60 = np.array([r["pH"] for r in rows_60s])
    pp60 = np.array([r["place_prior"] for r in rows_60s])

    X_own60 = np.column_stack([np.ones(len(y60)), pb60, dp60, hm2_60])
    X_add60 = np.column_stack([X_own60, pa60])
    X_grp60 = np.column_stack([X_own60, pag60])

    ur60, inv60, e_own60, pred_own60 = cv_errors_per_run(r60, X_own60, y60, w60)
    _, _, e_add60, pred_add60 = cv_errors_per_run(r60, X_add60, y60, w60)
    _, _, e_grp60, _ = cv_errors_per_run(r60, X_grp60, y60, w60)
    res_f60_own = jackknife_skill_test(r60, w60, e_own60, e_add60, e_own60)
    res_f60_grp = jackknife_skill_test(r60, w60, e_own60, e_grp60, e_own60)

    # T-2331 place-baseline scale (on rows with causal 30-day place baseline, else training-fold mean)
    # Build leave-one-run-out training mean baseline for all rows
    _, _, e_mean60, _ = cv_errors_per_run(r60, np.ones((len(y60), 1)), y60, w60)
    _, _, e_onlyA60, _ = cv_errors_per_run(r60, np.column_stack([np.ones(len(y60)), pa60]), y60, w60)
    res_f60_onlyA = jackknife_skill_test(r60, w60, e_mean60, e_onlyA60, e_mean60)
    res_f60_own_vs_mean = jackknife_skill_test(r60, w60, e_mean60, e_own60, e_mean60)
    res_f60_add_t2331scale = jackknife_skill_test(r60, w60, e_own60, e_add60, e_mean60)

    mk60 = np.isfinite(pH60)
    ur60m, inv60m, e_own60m, _ = cv_errors_per_run(r60[mk60], X_own60[mk60], y60[mk60], w60[mk60])
    _, _, e_hm60m, pred_hm60m = cv_errors_per_run(r60[mk60], np.column_stack([X_own60[mk60], pH60[mk60]]), y60[mk60], w60[mk60])
    _, _, e_ad60m, pred_ad60m = cv_errors_per_run(r60[mk60], X_add60[mk60], y60[mk60], w60[mk60])
    res_t4 = jackknife_skill_test(r60[mk60], w60[mk60], e_hm60m, e_ad60m, e_own60m)

    # --- Rival Checks ---
    # 1. Future-cue asymmetry for Follow (past da_prev vs future da_fut on common subset)
    mk_fut = np.isfinite(dafut10)
    res_fut_follow = jackknife_diff_beta(
        r10[mk_fut],
        np.column_stack([ones10[mk_fut], db10[mk_fut], pb10[mk_fut], da10[mk_fut]]),
        np.column_stack([ones10[mk_fut], db10[mk_fut], pb10[mk_fut], dafut10[mk_fut]]),
        y10[mk_fut], w10[mk_fut],
    )
    # Same-bin simultaneous pace change correlation (da_same -> y10)
    mk_same = np.isfinite(dasame10)
    res_same_follow = jackknife_beta(
        r10[mk_same],
        np.column_stack([ones10[mk_same], db10[mk_same], pb10[mk_same], dasame10[mk_same]]),
        y10[mk_same], w10[mk_same],
    )
    # Future-cue check for Converge (past pa1 vs future pa_fut on common subset)
    mk_pfut = np.isfinite(pafut10)
    res_fut_conv = jackknife_diff_beta(
        r10[mk_pfut],
        np.column_stack([ones10[mk_pfut], db10[mk_pfut], pb10[mk_pfut], pa10[mk_pfut]]),
        np.column_stack([ones10[mk_pfut], db10[mk_pfut], pb10[mk_pfut], pafut10[mk_pfut]]),
        y10[mk_pfut], w10[mk_pfut],
    )

    # 2. Dominant-run omission across T1-T4
    run_weights_10 = collections.Counter()
    for rv, wv in zip(r10.tolist(), w10.tolist()):
        run_weights_10[rv] += wv
    dom_run = max(run_weights_10, key=run_weights_10.get)
    dom_share = run_weights_10[dom_run] / sum(run_weights_10.values())
    dom_dates = sorted(d for d, rr in run_of_date.items() if rr == dom_run)

    nd10 = r10 != dom_run
    res_t1_nodom = jackknife_beta(r10[nd10], X_t1[nd10], y10[nd10], w10[nd10])
    nd10m = mk10 & nd10
    res_t2_nodom = jackknife_diff_beta(
        r10[nd10m],
        np.column_stack([ones10[nd10m], db10[nd10m], pb10[nd10m], pa10[nd10m]]),
        np.column_stack([ones10[nd10m], db10[nd10m], pb10[nd10m], pH10[nd10m]]),
        y10[nd10m], w10[nd10m],
    )
    nd10s = mk_sh & nd10
    res_t3_nodom = jackknife_diff_beta(
        r10[nd10s],
        np.column_stack([ones10[nd10s], db10[nd10s], pb10[nd10s], pa10[nd10s]]),
        np.column_stack([ones10[nd10s], db10[nd10s], pb10[nd10s], pash10[nd10s]]),
        y10[nd10s], w10[nd10s],
    )
    nd60m = mk60 & (r60 != dom_run)
    _, _, e_on, _ = cv_errors_per_run(r60[nd60m], X_own60[nd60m], y60[nd60m], w60[nd60m])
    _, _, e_hn, _ = cv_errors_per_run(r60[nd60m], np.column_stack([X_own60[nd60m], pH60[nd60m]]), y60[nd60m], w60[nd60m])
    _, _, e_an, _ = cv_errors_per_run(r60[nd60m], X_add60[nd60m], y60[nd60m], w60[nd60m])
    res_t4_nodom = jackknife_skill_test(r60[nd60m], w60[nd60m], e_hn, e_an, e_on)

    # 3. Equal-merged-run weighting sensitivity + site-run clustering + unclipped 10s sensitivity
    w10_eq = np.array([wv / run_weights_10[rv] for rv, wv in zip(r10.tolist(), w10.tolist())])
    res_t1_eq = jackknife_beta(r10, X_t1, y10, w10_eq)
    res_t1_srun = jackknife_beta(sr10, X_t1, y10, w10)
    ru = np.array([x[0] for x in rows_10s_unclipped], dtype=int)
    wu = np.array([x[10] for x in rows_10s_unclipped])
    yu = np.array([x[5] for x in rows_10s_unclipped])
    Xu = np.column_stack([np.ones(len(yu)), [x[6] for x in rows_10s_unclipped], [x[7] for x in rows_10s_unclipped], [x[8] for x in rows_10s_unclipped]])
    res_t1_unclipped = jackknife_beta(ru, Xu, yu, wu)

    # 4. Per-site breakdown for T1, T2, T3, T4
    per_site = {}
    for site in ("BACNH", "CQSH", "CBCH", "KEMFH"):
        ms10 = pl10 == site
        ms60 = pl60 == site
        entry = {"n_10s": int(ms10.sum()), "n_60s": int(ms60.sum()), "runs_10s": int(len(set(r10[ms10].tolist())))}
        if entry["runs_10s"] >= 3:
            jb = jackknife_beta(r10[ms10], X_t1[ms10], y10[ms10], w10[ms10])
            entry["T1_follow"] = jb["est"]
            entry["T1_se"] = jb["se"]
            m2 = ms10 & mk10
            if len(set(r10[m2].tolist())) >= 3:
                entry["T2_cMom"] = jackknife_diff_beta(
                    r10[m2],
                    np.column_stack([ones10[m2], db10[m2], pb10[m2], pa10[m2]]),
                    np.column_stack([ones10[m2], db10[m2], pb10[m2], pH10[m2]]),
                    y10[m2], w10[m2],
                )["est"]
            m3 = ms10 & mk_sh
            if len(set(r10[m3].tolist())) >= 3:
                entry["T3_cDyn"] = jackknife_diff_beta(
                    r10[m3],
                    np.column_stack([ones10[m3], db10[m3], pb10[m3], pa10[m3]]),
                    np.column_stack([ones10[m3], db10[m3], pb10[m3], pash10[m3]]),
                    y10[m3], w10[m3],
                )["est"]
        m4 = ms60 & mk60
        if len(set(r60[m4].tolist())) >= 3:
            _, _, eo_s, _ = cv_errors_per_run(r60[m4], X_own60[m4], y60[m4], w60[m4])
            _, _, eh_s, _ = cv_errors_per_run(r60[m4], np.column_stack([X_own60[m4], pH60[m4]]), y60[m4], w60[m4])
            _, _, ea_s, _ = cv_errors_per_run(r60[m4], X_add60[m4], y60[m4], w60[m4])
            entry["T4_skM"] = jackknife_skill_test(r60[m4], w60[m4], eh_s, ea_s, eo_s)["est"]
        per_site[site] = entry

    # --- Context Benchmark (NO vote in listener verdict): Track-level shared pace in S-ONC-BOX ---
    valid_tr = [tr for tr in tracks if math.isfinite(tr["tr_pace"])]
    all_p = np.array([tr["tr_pace"] for tr in valid_tr])
    global_var = float(np.var(all_p, ddof=1))

    def pair_likeness(pair_list: list[tuple[int, float, float]]):
        """Intraclass likeness 1 - E[(p1-p2)^2]/(2*global_var) with run-cluster jackknife SE."""
        if not pair_list:
            return {"n_pairs": 0, "G": 0, "r": float("nan"), "se": float("nan")}
        pruns = np.array([x[0] for x in pair_list], dtype=int)
        d2 = np.array([(x[1] - x[2]) ** 2 for x in pair_list])
        ur, inv = np.unique(pruns, return_inverse=True)
        G = len(ur)
        s_d2 = np.bincount(inv, weights=d2, minlength=G)
        s_n = np.bincount(inv, minlength=G).astype(float)
        r_all = 1.0 - float(s_d2.sum() / s_n.sum()) / (2.0 * global_var)
        if G >= 3:
            r_loo = 1.0 - ((s_d2.sum() - s_d2) / (s_n.sum() - s_n)) / (2.0 * global_var)
            se = math.sqrt(((G - 1.0) / G) * float(np.sum((r_loo - r_loo.mean()) ** 2)))
            _, dfe = kish_df(inv, G, np.ones(len(d2)))
            tc = float(stats.t.ppf(0.975, df=dfe))
            return {"n_pairs": len(pair_list), "G": G, "r": r_all, "se": se, "ci95_lo": r_all - tc * se, "ci95_hi": r_all + tc * se}
        return {"n_pairs": len(pair_list), "G": G, "r": r_all, "se": float("nan")}

    sim_all, sim_near, sim_far, sim_n2, sim_n3p = [], [], [], [], []
    for (pl, st), tids in sorted(st_tids.items()):
        vt = [t for t in tids if math.isfinite(tracks[t]["tr_pace"])]
        k_st = len(vt)
        for i in range(len(vt)):
            for j in range(i + 1, len(vt)):
                t1, t2 = tracks[vt[i]], tracks[vt[j]]
                sep = abs(turn(t1["az_full"] - t2["az_full"]))
                if sep < SEP_SIMUL_DEG:
                    continue
                item = (t1["run"], t1["tr_pace"], t2["tr_pace"])
                sim_all.append(item)
                (sim_near if sep <= 45.0 else sim_far).append(item)
                (sim_n2 if k_st == 2 else sim_n3p).append(item)

    hour_pairs, day13_pairs, far_day_pairs = [], [], []
    by_pl_vt: dict[str, list[dict]] = collections.defaultdict(list)
    for tr in valid_tr:
        by_pl_vt[tr["place"]].append(tr)
    for pl, vlist in by_pl_vt.items():
        for i in range(len(vlist)):
            t1 = vlist[i]
            for j in range(i + 1, len(vlist)):
                t2 = vlist[j]
                if t1["stretch"] == t2["stretch"]:
                    continue
                dmin = abs((t2["dt"] - t1["dt"]).total_seconds()) / 60.0
                if HOUR_MIN_M <= dmin <= HOUR_MAX_M:
                    if abs(turn(t1["az_full"] - t2["az_full"])) >= SEP_HOUR_DEG:
                        hour_pairs.append((t1["run"], t1["tr_pace"], t2["tr_pace"]))
                elif 1440.0 <= dmin <= 4320.0:
                    day13_pairs.append((t1["run"], t1["tr_pace"], t2["tr_pace"]))
                elif dmin > 4320.0:
                    far_day_pairs.append((t1["run"], t1["tr_pace"], t2["tr_pace"]))

    context = {
        "n_valid_tracks": len(valid_tr),
        "median_ici_s": float(math.exp(float(np.median(all_p)))),
        "iqr_ici_s": [float(math.exp(float(np.percentile(all_p, 25)))), float(math.exp(float(np.percentile(all_p, 75))))],
        "simultaneous_all": pair_likeness(sim_all),
        "simultaneous_15_45deg": pair_likeness(sim_near),
        "simultaneous_gt45deg": pair_likeness(sim_far),
        "simultaneous_2tracks": pair_likeness(sim_n2),
        "simultaneous_3plus_tracks": pair_likeness(sim_n3p),
        "same_site_10m_3h_ge30deg": pair_likeness(hour_pairs),
        "same_site_1_3d": pair_likeness(day13_pairs),
        "same_site_gt3d": pair_likeness(far_day_pairs),
    }

    # --- Prespecified Verdict Logic ---
    floor_ok = (
        res_t1["G"] >= MIN_RUNS and res_t1["df_eff"] >= MIN_DF_EFF and n_moments_10s >= MIN_MOMENTS_10S
        and res_t4["G"] >= MIN_RUNS and res_t4["df_eff"] >= MIN_DF_EFF and n_moments_60s >= MIN_MOMENTS_60S
    )
    t1_pass = res_t1["p_two_sided"] <= ALPHA_EACH
    t1_rivals_ok = (
        p_shift_t1 <= ALPHA_EACH
        and (res_t1["est"] * res_t1_nodom["est"] > 0)
        and (abs(res_fut_follow["b1"]) > abs(res_fut_follow["b2"]) and res_fut_follow["p_two_sided"] < 0.05)
    )
    t2_pass = res_t2["p_two_sided"] <= ALPHA_EACH
    t2_rivals_ok = (res_t2["b1"] * res_t2["est"] > 0) and (res_t2["est"] * res_t2_nodom["est"] > 0) and (res_fut_conv["est"] * res_t2["est"] > 0)
    t3_pass = res_t3["p_two_sided"] <= ALPHA_EACH
    t3_rivals_ok = (res_t3["b1"] * res_t3["est"] > 0) and (res_t3["est"] * res_t3_nodom["est"] > 0) and (res_fut_conv["est"] * res_t3["est"] > 0)
    t4_pass = res_t4["p_one_sided_pos"] <= (ALPHA_EACH / 2.0)
    t4_rivals_ok = (res_t4_nodom["est"] > 0.0) and (res_f60_own["est"] > 0.0)

    any_pass = t1_pass or t2_pass or t3_pass or t4_pass
    any_confirmed = (t1_pass and t1_rivals_ok) or (t2_pass and t2_rivals_ok) or (t3_pass and t3_rivals_ok) or (t4_pass and t4_rivals_ok)

    if not floor_ok:
        verdict = "INCONCLUSIVE_UNDERPOWERED"
    elif any_confirmed:
        verdict = "LISTENER_SUPPORTED"
    elif any_pass:
        verdict = "INCONCLUSIVE_RIVAL_NOT_EXCLUDED"
    else:
        verdict = "NOT_SUPPORTED"

    # Largest single-case misses (for transparent reporting)
    # 60s misses where Own+A hurt most vs Own+HourMate
    mk60_idxs = np.flatnonzero(mk60)
    diff_sq = (y60[mk60] - pred_ad60m) ** 2 - (y60[mk60] - pred_hm60m) ** 2
    worst_i = int(mk60_idxs[int(np.argmax(diff_sq))])
    worst_r = rows_60s[worst_i]

    # --- Print Clean Report ---
    print("\n=== S-ONC-BOX CAUSAL CLICK-PACE LISTENER TEST ===")
    print(f"VERDICT: {verdict} (sample floor ok={floor_ok})")
    print(f"Raw click rows: {dict(raw_counts)}; kept tracks={len(tracks)}, valid-pace tracks={len(valid_tr)}")
    print(
        f"10s scored rows={len(rows_10s)} ({n_moments_10s} target moments, {res_t1['G']} merged runs, "
        f"G_eff={res_t1['g_eff']:.2f}, df_eff={res_t1['df_eff']:.2f}); hour-matched={int(mk10.sum())} ({res_t2['G']} runs)"
    )
    print(f"10s exclusions: {dict(excl_10s)}")
    print(
        f"60s scored rows={len(rows_60s)} ({n_moments_60s} target moments, {res_f60_own['G']} merged runs); "
        f"hour-matched={int(mk60.sum())} ({res_t4['G']} runs, G_eff={res_t4['g_eff']:.2f}, df_eff={res_t4['df_eff']:.2f})"
    )
    print(f"60s exclusions: {dict(excl_60s)}")
    print(f"Dominant merged run: run {dom_run} ({dom_dates[0]}..{dom_dates[-1]}), share={100.0 * dom_share:.1f}% of 10s weight")

    print("\n--- PRIMARY 4-TEST FAMILY (Bonferroni alpha_each=0.0125, Kish df_eff) ---")
    print(
        f"T1 Follow (10s daA->dyB)    : est={res_t1['est']:+.5f}, SE={res_t1['se']:.5f}, t={res_t1['t']:+.3f}, "
        f"p={res_t1['p_two_sided']:.4f} | 95% [{res_t1['ci95_lo']:+.5f}, {res_t1['ci95_hi']:+.5f}] | "
        f"98.75% [{res_t1['ci_bonf_lo']:+.5f}, {res_t1['ci_bonf_hi']:+.5f}] | pass={t1_pass} "
        f"(shift null={sh_mean:+.5f}+/-{sh_sd:.5f}, p_shift={p_shift_t1:.4f})"
    )
    print(
        f"T2 Converge_moment (A - H)  : est={res_t2['est']:+.5f} (bA={res_t2['b1']:+.5f}, bH={res_t2['b2']:+.5f}), "
        f"SE={res_t2['se']:.5f}, t={res_t2['t']:+.3f}, p={res_t2['p_two_sided']:.4f} | "
        f"95% [{res_t2['ci95_lo']:+.5f}, {res_t2['ci95_hi']:+.5f}] | 98.75% [{res_t2['ci_bonf_lo']:+.5f}, {res_t2['ci_bonf_hi']:+.5f}] | pass={t2_pass}"
    )
    print(
        f"T3 Converge_dynamic (A-Shf) : est={res_t3['est']:+.5f} (bA={res_t3['b1']:+.5f}, bSh={res_t3['b2']:+.5f}), "
        f"SE={res_t3['se']:.5f}, t={res_t3['t']:+.3f}, p={res_t3['p_two_sided']:.4f} | "
        f"95% [{res_t3['ci95_lo']:+.5f}, {res_t3['ci95_hi']:+.5f}] | 98.75% [{res_t3['ci_bonf_lo']:+.5f}, {res_t3['ci_bonf_hi']:+.5f}] | pass={t3_pass}"
    )
    print(
        f"T4 Forecast_moment (60s CV) : est={100*res_t4['est']:+.3f}%, SE={100*res_t4['se']:.3f}%, t={res_t4['t']:+.3f}, "
        f"p1={res_t4['p_one_sided_pos']:.4f} (p2={res_t4['p_two_sided']:.4f}) | "
        f"95% [{100*res_t4['ci95_lo']:+.3f}%, {100*res_t4['ci95_hi']:+.3f}%] | "
        f"98.75% [{100*res_t4['ci_bonf_lo']:+.3f}%, {100*res_t4['ci_bonf_hi']:+.3f}%] | pass={t4_pass}"
    )

    print("\n--- SECONDARY & DIRECT-BENCHMARK COMPARISONS (NO VOTE) ---")
    print(f"Raw 10s Converge (T-1171 style)     : est={res_conv_raw['est']:+.5f}, SE={res_conv_raw['se']:.5f}, p={res_conv_raw['p_two_sided']:.4f}")
    print(f"60s CV Own vs Mean baseline         : skill={100*res_f60_own_vs_mean['est']:+.2f}% (95% [{100*res_f60_own_vs_mean['ci95_lo']:+.2f}%, {100*res_f60_own_vs_mean['ci95_hi']:+.2f}%])")
    print(f"60s CV Companion-alone vs Mean      : skill={100*res_f60_onlyA['est']:+.2f}% (95% [{100*res_f60_onlyA['ci95_lo']:+.2f}%, {100*res_f60_onlyA['ci95_hi']:+.2f}%])")
    print(f"60s CV Own+A vs Own (rel to Own)    : skill={100*res_f60_own['est']:+.3f}% (95% [{100*res_f60_own['ci95_lo']:+.3f}%, {100*res_f60_own['ci95_hi']:+.3f}%])")
    print(f"60s CV Own+A vs Own (T-2331 scale)  : skill={100*res_f60_add_t2331scale['est']:+.3f}% (95% [{100*res_f60_add_t2331scale['ci95_lo']:+.3f}%, {100*res_f60_add_t2331scale['ci95_hi']:+.3f}%])")
    print(f"60s CV Own+GroupA vs Own            : skill={100*res_f60_grp['est']:+.3f}% (95% [{100*res_f60_grp['ci95_lo']:+.3f}%, {100*res_f60_grp['ci95_hi']:+.3f}%])")

    print("\n--- RIVAL & SENSITIVITY CHECKS ---")
    print(f"Future-cue Follow (past - future)   : diff={res_fut_follow['est']:+.5f} (past={res_fut_follow['b1']:+.5f}, fut={res_fut_follow['b2']:+.5f}, p={res_fut_follow['p_two_sided']:.4f}, n={int(mk_fut.sum())})")
    print(f"Same-10s-bin Follow (da_same->dyB)  : est={res_same_follow['est']:+.5f}, SE={res_same_follow['se']:.5f}, p={res_same_follow['p_two_sided']:.4f}, n={int(mk_same.sum())}")
    print(f"Future-cue Converge (past - future) : diff={res_fut_conv['est']:+.5f} (past={res_fut_conv['b1']:+.5f}, fut={res_fut_conv['b2']:+.5f}, p={res_fut_conv['p_two_sided']:.4f}, n={int(mk_pfut.sum())})")
    print(
        f"Leave-dominant-run-out              : T1={res_t1_nodom['est']:+.5f} (p={res_t1_nodom['p_two_sided']:.4f}), "
        f"T2={res_t2_nodom['est']:+.5f} (p={res_t2_nodom['p_two_sided']:.4f}), "
        f"T3={res_t3_nodom['est']:+.5f} (p={res_t3_nodom['p_two_sided']:.4f}), "
        f"T4={100*res_t4_nodom['est']:+.3f}% (p1={res_t4_nodom['p_one_sided_pos']:.4f})"
    )
    print(
        f"T1 sensitivities                    : equal-run-wt={res_t1_eq['est']:+.5f} (p={res_t1_eq['p_two_sided']:.4f}), "
        f"site-run-SE={res_t1_srun['se']:.5f} (p={res_t1_srun['p_two_sided']:.4f}), "
        f"unclipped={res_t1_unclipped['est']:+.5f} (p={res_t1_unclipped['p_two_sided']:.4f}, n={len(rows_10s_unclipped)})"
    )
    print("Per-site breakdown:")
    for site, e in per_site.items():
        t4_str = f"{100*e['T4_skM']:+.2f}%" if "T4_skM" in e else "   n/a"
        print(f"  {site:6s}: n10={e['n_10s']:5d}, n60={e['n_60s']:4d}, runs={e['runs_10s']:2d}, T1={e.get('T1_follow', float('nan')):+.4f}, T2={e.get('T2_cMom', float('nan')):+.4f}, T3={e.get('T3_cDyn', float('nan')):+.4f}, T4={t4_str}")

    print("\n--- CONTEXT BENCHMARK: SHARED CLICK PACE IN S-ONC-BOX (NO VOTE) ---")
    print(f"Track median ICI: {context['median_ici_s']:.3f} s (IQR {context['iqr_ici_s'][0]:.3f}..{context['iqr_ici_s'][1]:.3f} s, n={context['n_valid_tracks']} tracks)")
    for k in ("simultaneous_all", "simultaneous_15_45deg", "simultaneous_gt45deg", "simultaneous_2tracks", "simultaneous_3plus_tracks", "same_site_10m_3h_ge30deg", "same_site_1_3d", "same_site_gt3d"):
        c = context[k]
        ci = f"[{c['ci95_lo']:+.3f}, {c['ci95_hi']:+.3f}]" if "ci95_lo" in c else "n/a"
        print(f"  {k:28s}: r={c['r']:+.3f} (95% {ci}), pairs={c['n_pairs']:5d}, runs={c['G']:2d}")

    print(
        f"\nLargest 60s Own+A miss vs Own+HourMate: {worst_r['place']} {worst_r['stretch']} m={worst_r['m']} "
        f"B={tracks[worst_r['B']]['track']} A={tracks[worst_r['A']]['track']} sep={worst_r['sep']:.1f}deg "
        f"y={worst_r['y']:+.4f} pb1={worst_r['pb1']:+.4f} pa1={worst_r['pa1']:+.4f} pH={worst_r['pH']:+.4f}"
    )

    if args.json:
        summary = {
            "verdict": verdict,
            "floor_ok": floor_ok,
            "raw_counts": dict(raw_counts),
            "n_tracks": len(tracks),
            "n_10s_rows": len(rows_10s),
            "n_10s_moments": n_moments_10s,
            "n_60s_rows": len(rows_60s),
            "n_60s_moments": n_moments_60s,
            "excl_10s": dict(excl_10s),
            "excl_60s": dict(excl_60s),
            "dominant_run": {"run": dom_run, "dates": dom_dates, "weight_share_10s": dom_share},
            "T1_follow": {**res_t1, "pass": t1_pass, "shift_mean": sh_mean, "shift_sd": sh_sd, "p_shift": p_shift_t1, "rivals_ok": t1_rivals_ok},
            "T2_converge_moment": {**res_t2, "pass": t2_pass, "rivals_ok": t2_rivals_ok},
            "T3_converge_dynamic": {**res_t3, "pass": t3_pass, "rivals_ok": t3_rivals_ok},
            "T4_forecast_moment": {**res_t4, "pass": t4_pass, "rivals_ok": t4_rivals_ok},
            "secondary": {
                "conv_raw_10s": res_conv_raw,
                "f60_own_vs_mean": res_f60_own_vs_mean,
                "f60_onlyA_vs_mean": res_f60_onlyA,
                "f60_add_vs_own": res_f60_own,
                "f60_add_t2331scale": res_f60_add_t2331scale,
                "f60_group_vs_own": res_f60_grp,
            },
            "rivals": {
                "future_follow": res_fut_follow,
                "same_bin_follow": res_same_follow,
                "future_converge": res_fut_conv,
                "nodom": {"T1": res_t1_nodom, "T2": res_t2_nodom, "T3": res_t3_nodom, "T4": res_t4_nodom},
                "T1_equal_run_wt": res_t1_eq,
                "T1_site_run_se": res_t1_srun,
                "T1_unclipped": res_t1_unclipped,
            },
            "per_site": per_site,
            "context_shared_pace": context,
        }
        args.json.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
