"""Post-review sensitivity and audit checks for T-5205 (PR #5205).

Addresses review feedback from @DenisSergeevitch and @cheack without altering the
frozen pre-scoring plan/scorer (commit e9d8c8f0f6):
  1. Counts exactly how many retrospective hour-mate matches come from strictly
     later stretches (st2 > st) vs strictly earlier stretches (st2 < st), and
     computes a past-only hour-mate (st2 < st) sensitivity for T2 and T4.
  2. Computes the refit leave-one-merged-run-out CV jackknife for T4 (dropping
     each run BEFORE refitting the remaining G-1 cross-validation folds) beside
     the frozen stored-error jackknife.
  3. Lists the 2 rows flagged by the 60-second causal prefix-echo screen.

Pure Python standard library only (no NumPy/SciPy, no imports from score.py).

Usage (from repository root):
    python3 -I experiments/pacific-pace-follow/review_checks.py
"""
from __future__ import annotations

import bisect
import collections
import csv
import datetime
import gzip
import hashlib
import json
import math
import pathlib
import statistics

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MANIFEST = HERE / "inputs.sha256"
RESULTS_JSON = HERE / "results.json"

# Frozen constants from plan.md
DEDUP_MS = 120
ICI_MIN_S = 0.30
ICI_MAX_S = 2.00
REG_BAND = 0.25
MIN_N_10S = 5
MIN_N_60S = 10
MAX_STEP_10S = 0.30
MIN_AZ_CLICKS = 5
SEP_SIMUL_DEG = 15.0
SEP_HOUR_DEG = 30.0
SHARED_CLICK_MS = 5
ECHO_LAG_MS = 8000
ECHO_WIN_MS = 20
ECHO_SHARE = 0.40
ECHO_MIN_CLICKS = 12
HOUR_MIN_M = 10.0
HOUR_MAX_M = 180.0
ALPHA_EACH = 0.0125
SLOPES = [k * 3e-4 for k in range(-5, 6)]


def _betacf(a: float, b: float, x: float) -> float:
    eps, fpmin = 3.0e-15, 1.0e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    d = 1.0 / (fpmin if abs(d) < fpmin else d)
    h = d
    for m in range(1, 201):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        d = 1.0 / (fpmin if abs(d) < fpmin else d)
        c = 1.0 + aa / c
        c = fpmin if abs(c) < fpmin else c
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        d = 1.0 / (fpmin if abs(d) < fpmin else d)
        c = 1.0 + aa / c
        c = fpmin if abs(c) < fpmin else c
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < eps:
            break
    return h


def _betainc(a: float, b: float, x: float) -> float:
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    bt = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1.0 - x))
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def student_t_sf(t_val: float, df: float) -> float:
    ib = 0.5 * _betainc(0.5 * df, 0.5, df / (df + t_val * t_val))
    return ib if t_val >= 0.0 else (1.0 - ib)


def student_t_ppf(q: float, df: float) -> float:
    lo, hi = 0.0, 1.0
    while 1.0 - student_t_sf(hi, df) < q:
        hi *= 2.0
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        if 1.0 - student_t_sf(mid, df) < q:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def solve_linear(A: list[list[float]], b: list[float]) -> list[float]:
    n = len(b)
    M = [row[:] + [rhs] for row, rhs in zip(A, b)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        diag = M[col][col]
        for r in range(col + 1, n):
            fac = M[r][col] / diag
            for c in range(col, n + 1):
                M[r][c] -= fac * M[col][c]
    x = [0.0] * n
    for r in range(n - 1, -1, -1):
        x[r] = (M[r][n] - sum(M[r][c] * x[c] for c in range(r + 1, n))) / M[r][r]
    return x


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
        if hashlib.sha256(p.read_bytes()).hexdigest() != expected.lower():
            raise SystemExit(f"SHA-256 mismatch: {rel}")
        paths.append(p)
    assert len(paths) == 31
    return paths


def bin_pace(ms: list[int], a_s: int, b_s: int, min_n: int) -> float:
    i0, i1 = bisect.bisect_left(ms, a_s * 1000), bisect.bisect_left(ms, b_s * 1000)
    if i1 - i0 < min_n + 1:
        return float("nan")
    dts = [(ms[k] - ms[k - 1]) * 1e-3 for k in range(i0 + 1, i1) if ICI_MIN_S <= (ms[k] - ms[k - 1]) * 1e-3 <= ICI_MAX_S]
    if len(dts) < min_n:
        return float("nan")
    m0 = statistics.median(dts)
    reg = [dt for dt in dts if (1.0 - REG_BAND) * m0 <= dt <= (1.0 + REG_BAND) * m0]
    return math.log(statistics.median(reg)) if len(reg) >= min_n else float("nan")


def causal_az(ms: list[int], az: list[float], a_s: int, b_s: int) -> float:
    i0, i1 = bisect.bisect_left(ms, max(0, a_s) * 1000), bisect.bisect_left(ms, b_s * 1000)
    if i1 - i0 < MIN_AZ_CLICKS:
        return float("nan")
    ss = sum(math.sin(math.radians(az[k])) for k in range(i0, i1))
    cc = sum(math.cos(math.radians(az[k])) for k in range(i0, i1))
    return math.degrees(math.atan2(ss, cc))


def shared_click(ma: list[int], mb: list[int], a_s: int, b_s: int) -> bool:
    a_ms, b_ms = max(0, a_s) * 1000, b_s * 1000
    ia0, ia1 = bisect.bisect_left(ma, a_ms), bisect.bisect_left(ma, b_ms)
    ib0, ib1 = bisect.bisect_left(mb, a_ms), bisect.bisect_left(mb, b_ms)
    if ia1 <= ia0 or ib1 <= ib0:
        return False
    j = ib0
    for i in range(ia0, ia1):
        t = ma[i]
        while j < ib1 and mb[j] < t - SHARED_CLICK_MS:
            j += 1
        if j < ib1 and abs(mb[j] - t) <= SHARED_CLICK_MS:
            return True
    return False


def make_prefix_echo_checker(tracks: list[dict]):
    cache: dict[tuple[int, int, int, int, int], bool | None] = {}

    def check_slice(a_id: int, b_id: int, s0: int, s1: int, q_hi: int) -> bool | None:
        key = (a_id, b_id, s0, s1, q_hi)
        if key in cache:
            return cache[key]
        ma, mb = tracks[a_id]["ms"], tracks[b_id]["ms"]
        p = ma[bisect.bisect_left(ma, s0):bisect.bisect_left(ma, s1)]
        q_in_len = bisect.bisect_left(mb, s1) - bisect.bisect_left(mb, s0)
        m_min = min(len(p), q_in_len)
        if m_min < ECHO_MIN_CLICKS:
            cache[key] = None
            return None
        q = mb[bisect.bisect_left(mb, s0 - ECHO_LAG_MS):bisect.bisect_left(mb, q_hi)]
        pairs = []
        j0, nq = 0, len(q)
        for pv in p:
            lo, hi = pv - ECHO_LAG_MS, pv + ECHO_LAG_MS
            while j0 < nq and q[j0] <= lo:
                j0 += 1
            j = j0
            late = float(pv - s0)
            while j < nq and q[j] < hi:
                pairs.append((float(q[j] - pv), late))
                j += 1
        thresh = ECHO_SHARE * m_min
        hit = False
        if pairs:
            for sl in SLOPES:
                e = sorted(d - sl * lt for d, lt in pairs)
                ne, hi_i, best = len(e), 0, 0
                for lo_i in range(ne):
                    lim = e[lo_i] + ECHO_WIN_MS
                    while hi_i < ne and e[hi_i] <= lim:
                        hi_i += 1
                    if hi_i - lo_i > best:
                        best = hi_i - lo_i
                if best >= thresh:
                    hit = True
                    break
        cache[key] = hit
        return hit

    def is_echo(a_id: int, b_id: int, t_s: int) -> bool:
        t_ms = t_s * 1000
        ma, mb = tracks[a_id]["ms"], tracks[b_id]["ms"]
        if bisect.bisect_left(ma, t_ms) < ECHO_MIN_CLICKS or bisect.bisect_left(mb, t_ms) < ECHO_MIN_CLICKS:
            return False
        start = max(ma[0], mb[0])
        if t_ms - start <= 0:
            return False
        slices = [(s, s + 60000) for s in range(start, t_ms - 59999, 60000)] if (t_ms - start >= 60000) else [(start, t_ms)]
        yes = n = 0
        for s0, s1 in slices:
            res = check_slice(a_id, b_id, s0, s1, min(t_ms, s1 + ECHO_LAG_MS))
            if res is not None:
                n += 1
                if res:
                    yes += 1
        return n > 0 and yes >= max(1, n / 2.0)

    return is_echo


def gram_by_run(runs: list[int], X: list[list[float]], y: list[float], w: list[float]):
    uniq = sorted(set(runs))
    rmap = {r: idx for idx, r in enumerate(uniq)}
    G, p = len(uniq), len(X[0])
    A = [[[0.0] * p for _ in range(p)] for _ in range(G)]
    B = [[0.0] * p for _ in range(G)]
    W = [0.0] * G
    for r, row, yv, wv in zip(runs, X, y, w):
        g = rmap[r]
        W[g] += wv
        Ag, Bg = A[g], B[g]
        for i in range(p):
            wi = wv * row[i]
            Bg[i] += wi * yv
            for j in range(p):
                Ag[i][j] += wi * row[j]
    return uniq, rmap, G, p, A, B, W


def kish_from_W(W: list[float]) -> tuple[float, float]:
    s1, s2 = sum(W), sum(v * v for v in W)
    ge = (s1 * s1) / s2
    return ge, max(2.0, ge - 1.0)


def cv_errors_per_run(runs: list[int], X: list[list[float]], y: list[float], w: list[float]):
    uniq, rmap, G, p, A, B, W = gram_by_run(runs, X, y, w)
    tA = [[sum(A[g][i][j] for g in range(G)) for j in range(p)] for i in range(p)]
    tB = [sum(B[g][i] for g in range(G)) for i in range(p)]
    betas = [
        solve_linear([[tA[i][j] - A[g][i][j] for j in range(p)] for i in range(p)], [tB[i] - B[g][i] for i in range(p)])
        for g in range(G)
    ]
    err = [0.0] * G
    for r, row, yv, wv in zip(runs, X, y, w):
        g = rmap[r]
        pred = sum(row[j] * betas[g][j] for j in range(p))
        err[g] += wv * (yv - pred) ** 2
    return uniq, err, W


def skill_both_jackknives(
    runs: list[int],
    X_base: list[list[float]],
    X_new: list[list[float]],
    X_den: list[list[float]],
    y: list[float],
    w: list[float],
) -> dict[str, dict[str, float]]:
    """Compute BOTH stored-error LOO jackknife (frozen score.py) AND refit LOO-CV jackknife."""
    uniq, e_base, W = cv_errors_per_run(runs, X_base, y, w)
    _, e_new, _ = cv_errors_per_run(runs, X_new, y, w)
    _, e_den, _ = cv_errors_per_run(runs, X_den, y, w)
    G = len(uniq)
    ge, dfe = kish_from_W(W)

    num = [eb - en for eb, en in zip(e_base, e_new)]
    tn, td = sum(num), sum(e_den)
    s_all = tn / td

    # Method 1 (frozen score.py): stored-error jackknife (leaves dropped run in other CV folds' fits)
    s_loo_stored = [(tn - num[g]) / (td - e_den[g]) for g in range(G)]

    # Method 2 (refit sensitivity): drop run r_drop completely, refit all G-1 CV folds from scratch
    s_loo_refit = []
    for r_drop in uniq:
        keep = [i for i, r in enumerate(runs) if r != r_drop]
        rk = [runs[i] for i in keep]
        yk = [y[i] for i in keep]
        wk = [w[i] for i in keep]
        _, eb_k, _ = cv_errors_per_run(rk, [X_base[i] for i in keep], yk, wk)
        _, en_k, _ = cv_errors_per_run(rk, [X_new[i] for i in keep], yk, wk)
        _, ed_k, _ = cv_errors_per_run(rk, [X_den[i] for i in keep], yk, wk)
        s_loo_refit.append((sum(eb_k) - sum(en_k)) / sum(ed_k))

    def summarize(loo: list[float]) -> dict[str, float]:
        mu = sum(loo) / G
        se = math.sqrt(((G - 1.0) / G) * sum((v - mu) ** 2 for v in loo))
        t_stat = s_all / max(se, 1e-12)
        p1 = student_t_sf(t_stat, dfe)
        p2 = 2.0 * student_t_sf(abs(t_stat), dfe)
        tc95 = student_t_ppf(0.975, dfe)
        tc_b = student_t_ppf(1.0 - ALPHA_EACH / 2.0, dfe)
        return {
            "est": s_all, "se": se, "t": t_stat, "p1": p1, "p2": p2,
            "ci95_lo": s_all - tc95 * se, "ci95_hi": s_all + tc95 * se,
            "ci_bonf_lo": s_all - tc_b * se, "ci_bonf_hi": s_all + tc_b * se,
            "G": G, "g_eff": ge, "df_eff": dfe, "loo_min": min(loo), "loo_max": max(loo),
        }

    return {"stored_error": summarize(s_loo_stored), "refit_cv": summarize(s_loo_refit)}


def jk_diff_beta(runs: list[int], X1: list[list[float]], X2: list[list[float]], y: list[float], w: list[float]) -> dict[str, float]:
    _, _, G, p1, A1, B1, W = gram_by_run(runs, X1, y, w)
    _, _, _, p2, A2, B2, _ = gram_by_run(runs, X2, y, w)
    ge, dfe = kish_from_W(W)
    tA1 = [[sum(A1[g][i][j] for g in range(G)) for j in range(p1)] for i in range(p1)]
    tB1 = [sum(B1[g][i] for g in range(G)) for i in range(p1)]
    tA2 = [[sum(A2[g][i][j] for g in range(G)) for j in range(p2)] for i in range(p2)]
    tB2 = [sum(B2[g][i] for g in range(G)) for i in range(p2)]
    b1_all = solve_linear(tA1, tB1)[-1]
    b2_all = solve_linear(tA2, tB2)[-1]
    d_all = b1_all - b2_all
    d_loo = []
    for g in range(G):
        mA1 = [[tA1[i][j] - A1[g][i][j] for j in range(p1)] for i in range(p1)]
        mB1 = [tB1[i] - B1[g][i] for i in range(p1)]
        mA2 = [[tA2[i][j] - A2[g][i][j] for j in range(p2)] for i in range(p2)]
        mB2 = [tB2[i] - B2[g][i] for i in range(p2)]
        d_loo.append(solve_linear(mA1, mB1)[-1] - solve_linear(mA2, mB2)[-1])
    mu = sum(d_loo) / G
    se = math.sqrt(((G - 1.0) / G) * sum((v - mu) ** 2 for v in d_loo))
    t_stat = d_all / max(se, 1e-12)
    p2v = 2.0 * student_t_sf(abs(t_stat), dfe)
    tc_b = student_t_ppf(1.0 - ALPHA_EACH / 2.0, dfe)
    return {
        "est": d_all, "b1": b1_all, "b2": b2_all, "se": se, "t": t_stat, "p2": p2v,
        "ci_bonf_lo": d_all - tc_b * se, "ci_bonf_hi": d_all + tc_b * se, "G": G, "df_eff": dfe,
    }


def main() -> int:
    paths = verify_manifest()
    ref = json.loads(RESULTS_JSON.read_text(encoding="utf-8"))

    raw: dict[tuple[str, str, int], list[tuple[int, float]]] = {}
    for p in paths:
        pl = p.name.split("-")[1]
        with gzip.open(p, "rt", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                if row["what"] != "kept":
                    continue
                raw.setdefault((pl, row["stretch"], int(row["track"])), []).append(
                    (int(round(float(row["second"]) * 1000.0)), float(row["bearing"]))
                )

    tracks = []
    st_tids: dict[tuple[str, str], list[int]] = collections.defaultdict(list)
    all_dates: set[str] = set()
    for (pl, st, tr), pairs in sorted(raw.items()):
        pairs.sort(key=lambda x: x[0])
        ms = [pairs[0][0]]
        az = [pairs[0][1]]
        for i in range(1, len(pairs)):
            if pairs[i][0] - pairs[i - 1][0] > DEDUP_MS:
                ms.append(pairs[i][0])
                az.append(pairs[i][1])
        az_full = math.degrees(math.atan2(sum(math.sin(math.radians(a)) for a in az), sum(math.cos(math.radians(a)) for a in az)))
        p10 = [bin_pace(ms, b * 10, (b + 1) * 10, MIN_N_10S) for b in range(60)]
        p60 = [bin_pace(ms, m * 60, (m + 1) * 60, MIN_N_60S) for m in range(10)]
        tid = len(tracks)
        tracks.append({
            "tid": tid, "place": pl, "stretch": st, "dt": parse_st(st), "date": st[:8], "track": tr,
            "ms": ms, "az": az, "az_full": az_full, "p10": p10, "p60": p60,
            "valid10": [b for b in range(60) if math.isfinite(p10[b])],
            "valid60": [m for m in range(10) if math.isfinite(p60[m])],
        })
        st_tids[(pl, st)].append(tid)
        all_dates.add(st[:8])

    ds = sorted(datetime.date(int(d[:4]), int(d[4:6]), int(d[6:8])) for d in all_dates)
    run_of_date = {}
    rid = 0
    for i, d in enumerate(ds):
        if i > 0 and (d - ds[i - 1]).days > 1:
            rid += 1
        run_of_date[d.strftime("%Y%m%d")] = rid
    for tr in tracks:
        tr["run"] = run_of_date[tr["date"]]

    stretches_by_site = collections.defaultdict(list)
    for pl, st in sorted(st_tids):
        stretches_by_site[pl].append((parse_st(st), st))
    hm_both, hm_past = {}, {}
    for pl, lst in stretches_by_site.items():
        for dt1, st1 in lst:
            both = sorted(
                (abs((dt2 - dt1).total_seconds()) / 60.0, st2)
                for dt2, st2 in lst
                if st2 != st1 and HOUR_MIN_M <= abs((dt2 - dt1).total_seconds()) / 60.0 <= HOUR_MAX_M
            )
            past = sorted(
                ((dt1 - dt2).total_seconds() / 60.0, st2)
                for dt2, st2 in lst
                if HOUR_MIN_M <= (dt1 - dt2).total_seconds() / 60.0 <= HOUR_MAX_M
            )
            hm_both[(pl, st1)] = [st2 for _, st2 in both]
            hm_past[(pl, st1)] = [st2 for _, st2 in past]

    def pick_hm(hm_map: dict, pl: str, st: str, az_b: float, bin_idx: int, scale: str) -> tuple[str | None, float]:
        vk, pk = ("valid10", "p10") if scale == "10s" else ("valid60", "p60")
        for st2 in hm_map[(pl, st)]:
            cands = [t2 for t2 in st_tids[(pl, st2)] if tracks[t2][vk] and abs(turn(tracks[t2]["az_full"] - az_b)) >= SEP_HOUR_DEG]
            if cands:
                ch = max(cands, key=lambda t2: (len(tracks[t2][vk]), -tracks[t2]["track"]))
                vb = tracks[ch][vk]
                return st2, tracks[ch][pk][vb[bin_idx % len(vb)]]
        return None, float("nan")

    is_echo = make_prefix_echo_checker(tracks)

    # 10s rows
    rows10 = []
    for (pl, st), tids in sorted(st_tids.items()):
        if len(tids) < 2:
            continue
        for b in range(2, 60):
            t_s = b * 10
            azc = {tid: causal_az(tracks[tid]["ms"], tracks[tid]["az"], t_s - 20, t_s) for tid in tids}
            for B in tids:
                pB = tracks[B]["p10"]
                if not (math.isfinite(pB[b - 2]) and math.isfinite(pB[b - 1]) and math.isfinite(azc[B])):
                    continue
                db_prev = pB[b - 1] - pB[b - 2]
                cands = []
                for A in tids:
                    if A == B:
                        continue
                    pA = tracks[A]["p10"]
                    if not (math.isfinite(pA[b - 2]) and math.isfinite(pA[b - 1]) and math.isfinite(azc[A])):
                        continue
                    if abs(turn(azc[A] - azc[B])) < SEP_SIMUL_DEG:
                        continue
                    if shared_click(tracks[A]["ms"], tracks[B]["ms"], t_s - 20, t_s):
                        continue
                    if is_echo(A, B, t_s):
                        continue
                    da = pA[b - 1] - pA[b - 2]
                    if abs(db_prev) <= MAX_STEP_10S and abs(da) <= MAX_STEP_10S:
                        cands.append((A, pA[b - 1]))
                if not cands or not math.isfinite(pB[b]):
                    continue
                y = pB[b] - pB[b - 1]
                if abs(y) > MAX_STEP_10S:
                    continue
                st_b, pH_both = pick_hm(hm_both, pl, st, azc[B], b - 1, "10s")
                st_p, pH_past = pick_hm(hm_past, pl, st, azc[B], b - 1, "10s")
                is_later = (st_b is not None and st_b > st)
                w = 1.0 / len(cands)
                for A, pa1 in cands:
                    rows10.append((tracks[B]["run"], w, y, db_prev, pB[b - 1], pa1, pH_both, is_later, pH_past))

    # 60s rows + capture the 2 prefix-echo rows
    rows60 = []
    echo60_rows = []
    for (pl, st), tids in sorted(st_tids.items()):
        if len(tids) < 2:
            continue
        for m in range(1, 10):
            t_s = m * 60
            azc = {tid: causal_az(tracks[tid]["ms"], tracks[tid]["az"], t_s - 120, t_s) for tid in tids}
            for B in tids:
                pB = tracks[B]["p60"]
                if not (math.isfinite(pB[m - 1]) and math.isfinite(azc[B])):
                    continue
                cands = []
                for A in tids:
                    if A == B:
                        continue
                    pA = tracks[A]["p60"]
                    if not (math.isfinite(pA[m - 1]) and math.isfinite(azc[A])):
                        continue
                    if abs(turn(azc[A] - azc[B])) < SEP_SIMUL_DEG:
                        continue
                    if shared_click(tracks[A]["ms"], tracks[B]["ms"], t_s - 120, t_s):
                        continue
                    if is_echo(A, B, t_s):
                        echo60_rows.append((pl, st, m, tracks[B]["track"], tracks[A]["track"], abs(turn(azc[A] - azc[B]))))
                        continue
                    cands.append((A, pA[m - 1]))
                if not cands or not math.isfinite(pB[m]):
                    continue
                h2 = 1.0 if (m >= 2 and math.isfinite(pB[m - 2])) else 0.0
                dpb = (pB[m - 1] - pB[m - 2]) if h2 > 0 else 0.0
                st_b, pH_both = pick_hm(hm_both, pl, st, azc[B], m - 1, "60s")
                st_p, pH_past = pick_hm(hm_past, pl, st, azc[B], m - 1, "60s")
                is_later = (st_b is not None and st_b > st)
                w = 1.0 / len(cands)
                for A, pa1 in cands:
                    rows60.append((tracks[B]["run"], w, pB[m], pB[m - 1], dpb, h2, pa1, pH_both, is_later, pH_past))

    m10_both = [r for r in rows10 if math.isfinite(r[6])]
    m10_later = sum(1 for r in m10_both if r[7])
    m10_past = [r for r in rows10 if math.isfinite(r[8])]
    t2_past = jk_diff_beta(
        [r[0] for r in m10_past],
        [[1.0, r[3], r[4], r[5]] for r in m10_past],
        [[1.0, r[3], r[4], r[8]] for r in m10_past],
        [r[2] for r in m10_past], [r[1] for r in m10_past],
    )

    m60_both = [r for r in rows60 if math.isfinite(r[7])]
    m60_later = sum(1 for r in m60_both if r[8])
    t4_both = skill_both_jackknives(
        [r[0] for r in m60_both],
        [[1.0, r[3], r[4], r[5], r[7]] for r in m60_both],
        [[1.0, r[3], r[4], r[5], r[6]] for r in m60_both],
        [[1.0, r[3], r[4], r[5]] for r in m60_both],
        [r[2] for r in m60_both], [r[1] for r in m60_both],
    )

    m60_past = [r for r in rows60 if math.isfinite(r[9])]
    t4_past = skill_both_jackknives(
        [r[0] for r in m60_past],
        [[1.0, r[3], r[4], r[5], r[9]] for r in m60_past],
        [[1.0, r[3], r[4], r[5], r[6]] for r in m60_past],
        [[1.0, r[3], r[4], r[5]] for r in m60_past],
        [r[2] for r in m60_past], [r[1] for r in m60_past],
    )

    # Also refit jackknife for secondary Own+A vs Own (full 2,826 rows)
    own_add_jk = skill_both_jackknives(
        [r[0] for r in rows60],
        [[1.0, r[3], r[4], r[5]] for r in rows60],
        [[1.0, r[3], r[4], r[5], r[6]] for r in rows60],
        [[1.0, r[3], r[4], r[5]] for r in rows60],
        [r[2] for r in rows60], [r[1] for r in rows60],
    )

    # Verify stored_error matches frozen results.json
    assert abs(t4_both["stored_error"]["est"] - ref["T4_forecast_moment"]["est"]) < 1e-12
    assert abs(t4_both["stored_error"]["se"] - ref["T4_forecast_moment"]["se"]) < 1e-12

    print("POST-REVIEW SENSITIVITY & AUDIT CHECKS (T-5205 / PR #5205)")
    print(f"Verified 31 SHA-256 inputs (stdlib only). Frozen totals: 10s={len(rows10)}, 60s={len(rows60)}")
    print("\n1. Retrospective hour-mate direction audit (both-sided 10..180 min vs past-only):")
    print(f"   10s matched={len(m10_both)}: strictly later stretch (st2 > st) = {m10_later}/{len(m10_both)} ({100.0*m10_later/len(m10_both):.1f}%), earlier = {len(m10_both)-m10_later}")
    print(f"   60s matched={len(m60_both)}: strictly later stretch (st2 > st) = {m60_later}/{len(m60_both)} ({100.0*m60_later/len(m60_both):.1f}%), earlier = {len(m60_both)-m60_later}")
    print(
        f"   Past-only hour-mate T2 (st2 < st, n={len(m10_past)}, G={t2_past['G']}, df_eff={t2_past['df_eff']:.2f}): "
        f"est={t2_past['est']:+.5f} (bA={t2_past['b1']:+.5f}, bH={t2_past['b2']:+.5f}), SE={t2_past['se']:.5f}, "
        f"p2={t2_past['p2']:.4f}, 98.75% [{t2_past['ci_bonf_lo']:+.5f}, {t2_past['ci_bonf_hi']:+.5f}]"
    )
    for label, d in (("stored-error JK", t4_past["stored_error"]), ("refit-CV JK", t4_past["refit_cv"])):
        print(
            f"   Past-only hour-mate T4 ({label:15s}, n={len(m60_past)}, G={d['G']}, df_eff={d['df_eff']:.2f}): "
            f"est={100*d['est']:+.3f}%, SE={100*d['se']:.3f}%, t={d['t']:+.3f}, p1={d['p1']:.4f}, "
            f"98.75% [{100*d['ci_bonf_lo']:+.3f}%, {100*d['ci_bonf_hi']:+.3f}%]"
        )

    print("\n2. T4 jackknife sensitivity (frozen stored-error JK vs full refit-CV JK):")
    for label, d in (("Frozen stored-error JK", t4_both["stored_error"]), ("Refit-CV JK (drop+refit)", t4_both["refit_cv"])):
        print(
            f"   {label:24s}: est={100*d['est']:+.3f}%, SE={100*d['se']:.3f}%, t={d['t']:+.3f}, "
            f"df_eff={d['df_eff']:.2f}, p1={d['p1']:.4f} (p2={d['p2']:.4f}), "
            f"95% [{100*d['ci95_lo']:+.3f}%, {100*d['ci95_hi']:+.3f}%], "
            f"98.75% [{100*d['ci_bonf_lo']:+.3f}%, {100*d['ci_bonf_hi']:+.3f}%]"
        )
    print("   Secondary 60s Own+A vs Own (n=2826):")
    for label, d in (("Frozen stored-error JK", own_add_jk["stored_error"]), ("Refit-CV JK (drop+refit)", own_add_jk["refit_cv"])):
        print(
            f"   {label:24s}: est={100*d['est']:+.3f}%, SE={100*d['se']:.3f}%, "
            f"95% [{100*d['ci95_lo']:+.3f}%, {100*d['ci95_hi']:+.3f}%]"
        )

    print(f"\n3. 60s causal prefix-echo exclusions (n={len(echo60_rows)}):")
    for pl, st, m, tb, ta, sep in echo60_rows:
        print(f"   {pl} {st} m={m} (t_s={m*60}s) B={tb} A={ta} sep={sep:.2f}deg")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
