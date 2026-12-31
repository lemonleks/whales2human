"""Independent from-scratch verifier for T-5205 (S-ONC-BOX causal click-pace test).

Written strictly from experiments/pacific-pace-follow/plan.md and inputs.sha256 using
Python standard library ONLY (no NumPy, no SciPy, no imports from score.py or power.py).

Usage (from repository root):
    python3 -I experiments/pacific-pace-follow/check.py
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
import random
import statistics

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MANIFEST = HERE / "inputs.sha256"
RESULTS_JSON = HERE / "results.json"

# Frozen constants copied from plan.md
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
MIN_RUNS = 16
MIN_DF_EFF = 6.0
MIN_MOMENTS_10S = 500
MIN_MOMENTS_60S = 200
CONTEXT_MIN_REG = 20


# --- Pure-stdlib math helpers (Student-t CDF/PPF and Gaussian elimination) ---
def _betacf(a: float, b: float, x: float) -> float:
    max_iter = 200
    eps = 3.0e-15
    fpmin = 1.0e-300
    qab = a + b
    qap = a + 1.0
    qam = a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < fpmin:
        d = fpmin
    d = 1.0 / d
    h = d
    for m in range(1, max_iter + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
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
    """Upper tail P(T > t_val) for Student's t with df degrees of freedom."""
    x = df / (df + t_val * t_val)
    ib = 0.5 * _betainc(0.5 * df, 0.5, x)
    return ib if t_val >= 0.0 else (1.0 - ib)


def student_t_ppf(q: float, df: float) -> float:
    """Inverse CDF for q in (0.5, 1.0) via bisection."""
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
    """Gaussian elimination with partial pivoting."""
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
        s = M[r][n] - sum(M[r][c] * x[c] for c in range(r + 1, n))
        x[r] = s / M[r][r]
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
        actual = hashlib.sha256(p.read_bytes()).hexdigest()
        if actual != expected.lower():
            raise SystemExit(f"SHA-256 mismatch: {rel}")
        paths.append(p)
    assert len(paths) == 31
    return paths


def bin_pace(ms: list[int], a_s: int, b_s: int, min_n: int) -> float:
    i0 = bisect.bisect_left(ms, a_s * 1000)
    i1 = bisect.bisect_left(ms, b_s * 1000)
    if i1 - i0 < min_n + 1:
        return float("nan")
    dts = []
    for k in range(i0 + 1, i1):
        dt = (ms[k] - ms[k - 1]) * 1e-3
        if ICI_MIN_S <= dt <= ICI_MAX_S:
            dts.append(dt)
    if len(dts) < min_n:
        return float("nan")
    m0 = statistics.median(dts)
    lo, hi = (1.0 - REG_BAND) * m0, (1.0 + REG_BAND) * m0
    reg = [dt for dt in dts if lo <= dt <= hi]
    if len(reg) < min_n:
        return float("nan")
    return math.log(statistics.median(reg))


def causal_az(ms: list[int], az: list[float], a_s: int, b_s: int) -> float:
    i0 = bisect.bisect_left(ms, max(0, a_s) * 1000)
    i1 = bisect.bisect_left(ms, b_s * 1000)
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


SLOPES = [k * 3e-4 for k in range(-5, 6)]


def make_prefix_echo_checker(tracks: list[dict]):
    slice_cache: dict[tuple[int, int, int, int, int], bool | None] = {}

    def check_slice(a_id: int, b_id: int, s0: int, s1: int, q_hi: int) -> bool | None:
        key = (a_id, b_id, s0, s1, q_hi)
        if key in slice_cache:
            return slice_cache[key]
        ma, mb = tracks[a_id]["ms"], tracks[b_id]["ms"]
        p = ma[bisect.bisect_left(ma, s0):bisect.bisect_left(ma, s1)]
        q_in_len = bisect.bisect_left(mb, s1) - bisect.bisect_left(mb, s0)
        m_min = min(len(p), q_in_len)
        if m_min < ECHO_MIN_CLICKS:
            slice_cache[key] = None
            return None
        q = mb[bisect.bisect_left(mb, s0 - ECHO_LAG_MS):bisect.bisect_left(mb, q_hi)]
        # Collect near (d, late) pairs once via two-pointer window over sorted p, q
        pairs = []
        j0 = 0
        nq = len(q)
        for pv in p:
            lo = pv - ECHO_LAG_MS
            hi = pv + ECHO_LAG_MS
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
                ne = len(e)
                hi_i = 0
                best = 0
                for lo_i in range(ne):
                    lim = e[lo_i] + ECHO_WIN_MS
                    while hi_i < ne and e[hi_i] <= lim:
                        hi_i += 1
                    cnt = hi_i - lo_i
                    if cnt > best:
                        best = cnt
                if best >= thresh:
                    hit = True
                    break
        slice_cache[key] = hit
        return hit

    def is_echo(a_id: int, b_id: int, t_s: int) -> bool:
        t_ms = t_s * 1000
        ma, mb = tracks[a_id]["ms"], tracks[b_id]["ms"]
        na = bisect.bisect_left(ma, t_ms)
        nb = bisect.bisect_left(mb, t_ms)
        if na < ECHO_MIN_CLICKS or nb < ECHO_MIN_CLICKS:
            return False
        start = max(ma[0], mb[0])
        if t_ms - start <= 0:
            return False
        if t_ms - start >= 60000:
            slices = [(s, s + 60000) for s in range(start, t_ms - 59999, 60000)]
        else:
            slices = [(start, t_ms)]
        yes = 0
        n = 0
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
    G = len(uniq)
    p = len(X[0])
    A = [[[0.0] * p for _ in range(p)] for _ in range(G)]
    B = [[0.0] * p for _ in range(G)]
    W = [0.0] * G
    for r, row, yv, wv in zip(runs, X, y, w):
        g = rmap[r]
        W[g] += wv
        Ag = A[g]
        Bg = B[g]
        for i in range(p):
            wi = wv * row[i]
            Bg[i] += wi * yv
            for j in range(p):
                Ag[i][j] += wi * row[j]
    return uniq, rmap, G, p, A, B, W


def kish_from_W(W: list[float]) -> tuple[float, float]:
    s1 = sum(W)
    s2 = sum(v * v for v in W)
    ge = (s1 * s1) / s2
    return ge, max(2.0, ge - 1.0)


def jk_beta(runs: list[int], X: list[list[float]], y: list[float], w: list[float]) -> dict[str, float]:
    _, _, G, p, A, B, W = gram_by_run(runs, X, y, w)
    ge, dfe = kish_from_W(W)
    tA = [[sum(A[g][i][j] for g in range(G)) for j in range(p)] for i in range(p)]
    tB = [sum(B[g][i] for g in range(G)) for i in range(p)]
    b_all = solve_linear(tA, tB)[-1]
    b_loo = []
    for g in range(G):
        mA = [[tA[i][j] - A[g][i][j] for j in range(p)] for i in range(p)]
        mB = [tB[i] - B[g][i] for i in range(p)]
        b_loo.append(solve_linear(mA, mB)[-1])
    mu = sum(b_loo) / G
    se = math.sqrt(((G - 1.0) / G) * sum((v - mu) ** 2 for v in b_loo))
    t_stat = b_all / max(se, 1e-12)
    p2 = 2.0 * student_t_sf(abs(t_stat), dfe)
    tc95 = student_t_ppf(0.975, dfe)
    tc_b = student_t_ppf(1.0 - ALPHA_EACH / 2.0, dfe)
    return {
        "est": b_all, "se": se, "t": t_stat, "p_two_sided": p2,
        "ci95_lo": b_all - tc95 * se, "ci95_hi": b_all + tc95 * se,
        "ci_bonf_lo": b_all - tc_b * se, "ci_bonf_hi": b_all + tc_b * se,
        "G": G, "g_eff": ge, "df_eff": dfe,
    }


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
    tc95 = student_t_ppf(0.975, dfe)
    tc_b = student_t_ppf(1.0 - ALPHA_EACH / 2.0, dfe)
    return {
        "est": d_all, "b1": b1_all, "b2": b2_all, "se": se, "t": t_stat, "p_two_sided": p2v,
        "ci95_lo": d_all - tc95 * se, "ci95_hi": d_all + tc95 * se,
        "ci_bonf_lo": d_all - tc_b * se, "ci_bonf_hi": d_all + tc_b * se,
        "G": G, "g_eff": ge, "df_eff": dfe,
    }


def cv_err_by_run(runs: list[int], X: list[list[float]], y: list[float], w: list[float]) -> tuple[list[float], list[float]]:
    _, rmap, G, p, A, B, W = gram_by_run(runs, X, y, w)
    tA = [[sum(A[g][i][j] for g in range(G)) for j in range(p)] for i in range(p)]
    tB = [sum(B[g][i] for g in range(G)) for i in range(p)]
    betas = []
    for g in range(G):
        mA = [[tA[i][j] - A[g][i][j] for j in range(p)] for i in range(p)]
        mB = [tB[i] - B[g][i] for i in range(p)]
        betas.append(solve_linear(mA, mB))
    err = [0.0] * G
    for r, row, yv, wv in zip(runs, X, y, w):
        g = rmap[r]
        bg = betas[g]
        pred = sum(row[j] * bg[j] for j in range(p))
        err[g] += wv * (yv - pred) ** 2
    return err, W


def jk_skill(e_base: list[float], e_new: list[float], e_den: list[float], W: list[float]) -> dict[str, float]:
    G = len(e_base)
    ge, dfe = kish_from_W(W)
    num = [eb - en for eb, en in zip(e_base, e_new)]
    tn, td = sum(num), sum(e_den)
    s_all = tn / td
    s_loo = [(tn - num[g]) / (td - e_den[g]) for g in range(G)]
    mu = sum(s_loo) / G
    se = math.sqrt(((G - 1.0) / G) * sum((v - mu) ** 2 for v in s_loo))
    t_stat = s_all / max(se, 1e-12)
    p1 = student_t_sf(t_stat, dfe)
    p2 = 2.0 * student_t_sf(abs(t_stat), dfe)
    tc95 = student_t_ppf(0.975, dfe)
    tc_b = student_t_ppf(1.0 - ALPHA_EACH / 2.0, dfe)
    return {
        "est": s_all, "se": se, "t": t_stat, "p_one_sided_pos": p1, "p_two_sided": p2,
        "ci95_lo": s_all - tc95 * se, "ci95_hi": s_all + tc95 * se,
        "ci_bonf_lo": s_all - tc_b * se, "ci_bonf_hi": s_all + tc_b * se,
        "G": G, "g_eff": ge, "df_eff": dfe,
    }


def main() -> int:
    paths = verify_manifest()
    ref = json.loads(RESULTS_JSON.read_text(encoding="utf-8"))

    raw: dict[tuple[str, str, int], list[tuple[int, float]]] = {}
    raw_counts = collections.Counter()
    for p in paths:
        pl = p.name.split("-")[1]
        with gzip.open(p, "rt", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                raw_counts[row["what"]] += 1
                if row["what"] != "kept":
                    continue
                k = (pl, row["stretch"], int(row["track"]))
                raw.setdefault(k, []).append((int(round(float(row["second"]) * 1000.0)), float(row["bearing"])))

    tracks = []
    st_tids: dict[tuple[str, str], list[int]] = collections.defaultdict(list)
    all_dates: set[str] = set()
    site_dates: dict[str, set[str]] = collections.defaultdict(set)

    for (pl, st, tr), pairs in sorted(raw.items()):
        pairs.sort(key=lambda x: x[0])  # Timsort is stable
        dedup_ms = [pairs[0][0]]
        dedup_az = [pairs[0][1]]
        for i in range(1, len(pairs)):
            if pairs[i][0] - pairs[i - 1][0] > DEDUP_MS:
                dedup_ms.append(pairs[i][0])
                dedup_az.append(pairs[i][1])
        ss = sum(math.sin(math.radians(a)) for a in dedup_az)
        cc = sum(math.cos(math.radians(a)) for a in dedup_az)
        az_full = math.degrees(math.atan2(ss, cc))
        p10 = [bin_pace(dedup_ms, b * 10, (b + 1) * 10, MIN_N_10S) for b in range(60)]
        p60 = [bin_pace(dedup_ms, m * 60, (m + 1) * 60, MIN_N_60S) for m in range(10)]
        dts = [(dedup_ms[k] - dedup_ms[k - 1]) * 1e-3 for k in range(1, len(dedup_ms))]
        dts = [dt for dt in dts if ICI_MIN_S <= dt <= ICI_MAX_S]
        if len(dts) >= CONTEXT_MIN_REG:
            m0 = statistics.median(dts)
            reg = [dt for dt in dts if (1.0 - REG_BAND) * m0 <= dt <= (1.0 + REG_BAND) * m0]
            tr_pace = math.log(statistics.median(reg)) if len(reg) >= CONTEXT_MIN_REG else float("nan")
        else:
            tr_pace = float("nan")
        tid = len(tracks)
        tracks.append({
            "tid": tid, "place": pl, "stretch": st, "dt": parse_st(st), "date": st[:8], "track": tr,
            "ms": dedup_ms, "az": dedup_az, "az_full": az_full, "p10": p10, "p60": p60,
            "valid10": [b for b in range(60) if math.isfinite(p10[b])],
            "valid60": [m for m in range(10) if math.isfinite(p60[m])],
            "tr_pace": tr_pace,
        })
        st_tids[(pl, st)].append(tid)
        all_dates.add(st[:8])
        site_dates[pl].add(st[:8])

    ds = sorted(datetime.date(int(d[:4]), int(d[4:6]), int(d[6:8])) for d in all_dates)
    run_of_date = {}
    rid = 0
    for i, d in enumerate(ds):
        if i > 0 and (d - ds[i - 1]).days > 1:
            rid += 1
        run_of_date[d.strftime("%Y%m%d")] = rid

    srun_of = {}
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

    stretches_by_site = collections.defaultdict(list)
    for pl, st in sorted(st_tids):
        stretches_by_site[pl].append((parse_st(st), st))
    hour_mates = {}
    for pl, lst in stretches_by_site.items():
        for dt1, st1 in lst:
            mates = sorted(
                (abs((dt2 - dt1).total_seconds()) / 60.0, st2)
                for dt2, st2 in lst
                if st2 != st1 and HOUR_MIN_M <= abs((dt2 - dt1).total_seconds()) / 60.0 <= HOUR_MAX_M
            )
            hour_mates[(pl, st1)] = [st2 for _, st2 in mates]

    def get_hm(pl: str, st: str, az_b: float, bin_idx: int, scale: str) -> float:
        vk = "valid10" if scale == "10s" else "valid60"
        pk = "p10" if scale == "10s" else "p60"
        for st2 in hour_mates[(pl, st)]:
            cands = [t2 for t2 in st_tids[(pl, st2)] if tracks[t2][vk] and abs(turn(tracks[t2]["az_full"] - az_b)) >= SEP_HOUR_DEG]
            if cands:
                ch = max(cands, key=lambda t2: (len(tracks[t2][vk]), -tracks[t2]["track"]))
                vb = tracks[ch][vk]
                return tracks[ch][pk][vb[bin_idx % len(vb)]]
        return float("nan")

    shift_10 = {}
    for tr in tracks:
        vb = tr["valid10"]
        L = len(vb)
        if L >= 2:
            sh = max(3, L // 2) if L >= 6 else (L // 2)
            for pos, bb in enumerate(vb):
                shift_10[(tr["tid"], bb)] = vb[(pos + sh) % L]

    is_echo = make_prefix_echo_checker(tracks)

    # Build 10s and 60s rows independently
    excl10 = collections.Counter()
    rows10 = []
    rows10_unclip = []
    for (pl, st), tids in sorted(st_tids.items()):
        if len(tids) < 2:
            continue
        for b in range(2, 60):
            t_s = b * 10
            azc = {tid: causal_az(tracks[tid]["ms"], tracks[tid]["az"], t_s - 20, t_s) for tid in tids}
            for B in tids:
                pB = tracks[B]["p10"]
                if not (math.isfinite(pB[b - 2]) and math.isfinite(pB[b - 1])):
                    continue
                db_prev = pB[b - 1] - pB[b - 2]
                if not math.isfinite(azc[B]):
                    excl10["B_missing_causal_az"] += 1
                    continue
                cands_clip, cands_all = [], []
                for A in tids:
                    if A == B:
                        continue
                    pA = tracks[A]["p10"]
                    if not (math.isfinite(pA[b - 2]) and math.isfinite(pA[b - 1])):
                        continue
                    if not math.isfinite(azc[A]):
                        excl10["A_missing_causal_az"] += 1
                        continue
                    if abs(turn(azc[A] - azc[B])) < SEP_SIMUL_DEG:
                        excl10["sep_lt_15deg"] += 1
                        continue
                    if shared_click(tracks[A]["ms"], tracks[B]["ms"], t_s - 20, t_s):
                        excl10["shared_click_5ms"] += 1
                        continue
                    if is_echo(A, B, t_s):
                        excl10["causal_prefix_echo"] += 1
                        continue
                    da = pA[b - 1] - pA[b - 2]
                    cands_all.append((A, pA[b - 1], da))
                    if abs(db_prev) <= MAX_STEP_10S and abs(da) <= MAX_STEP_10S:
                        cands_clip.append((A, pA[b - 1], da))
                    else:
                        excl10["pre_step_gt_030"] += 1
                if not cands_all:
                    continue
                if not math.isfinite(pB[b]):
                    excl10["B_missing_target_10s"] += len(cands_clip)
                    continue
                y = pB[b] - pB[b - 1]
                wa = 1.0 / len(cands_all)
                for A, pa1, da in cands_all:
                    rows10_unclip.append((tracks[B]["run"], y, db_prev, pB[b - 1], da, wa))
                if not cands_clip:
                    continue
                if abs(y) > MAX_STEP_10S:
                    excl10["target_step_gt_030"] += len(cands_clip)
                    continue
                pH = get_hm(pl, st, azc[B], b - 1, "10s")
                w = 1.0 / len(cands_clip)
                for A, pa1, da in cands_clip:
                    pA = tracks[A]["p10"]
                    pa_sh = pA[shift_10[(A, b - 1)]] if (A, b - 1) in shift_10 else float("nan")
                    da_same = (pA[b] - pA[b - 1]) if (math.isfinite(pA[b]) and abs(pA[b] - pA[b - 1]) <= MAX_STEP_10S) else float("nan")
                    da_fut = (pA[b + 1] - pA[b]) if (b + 1 < 60 and math.isfinite(pA[b]) and math.isfinite(pA[b + 1]) and abs(pA[b + 1] - pA[b]) <= MAX_STEP_10S) else float("nan")
                    pa_fut = pA[b] if math.isfinite(pA[b]) else float("nan")
                    rows10.append((tracks[B]["run"], tracks[B]["site_run"], pl, B, A, b, w, y, db_prev, pB[b - 1], da, pa1, pa_sh, pH, da_same, da_fut, pa_fut))

    excl60 = collections.Counter()
    rows60 = []
    for (pl, st), tids in sorted(st_tids.items()):
        if len(tids) < 2:
            continue
        for m in range(1, 10):
            t_s = m * 60
            azc = {tid: causal_az(tracks[tid]["ms"], tracks[tid]["az"], t_s - 120, t_s) for tid in tids}
            for B in tids:
                pB = tracks[B]["p60"]
                if not math.isfinite(pB[m - 1]):
                    continue
                if not math.isfinite(azc[B]):
                    excl60["B_missing_causal_az"] += 1
                    continue
                cands = []
                for A in tids:
                    if A == B:
                        continue
                    pA = tracks[A]["p60"]
                    if not math.isfinite(pA[m - 1]):
                        continue
                    if not math.isfinite(azc[A]):
                        excl60["A_missing_causal_az"] += 1
                        continue
                    if abs(turn(azc[A] - azc[B])) < SEP_SIMUL_DEG:
                        excl60["sep_lt_15deg"] += 1
                        continue
                    if shared_click(tracks[A]["ms"], tracks[B]["ms"], t_s - 120, t_s):
                        excl60["shared_click_5ms"] += 1
                        continue
                    if is_echo(A, B, t_s):
                        excl60["causal_prefix_echo"] += 1
                        continue
                    cands.append((A, pA[m - 1]))
                if not cands:
                    continue
                if not math.isfinite(pB[m]):
                    excl60["B_missing_target_60s"] += len(cands)
                    continue
                h2 = 1.0 if (m >= 2 and math.isfinite(pB[m - 2])) else 0.0
                dpb = (pB[m - 1] - pB[m - 2]) if h2 > 0 else 0.0
                pH = get_hm(pl, st, azc[B], m - 1, "60s")
                pa_grp = sum(v for _, v in cands) / len(cands)
                w = 1.0 / len(cands)
                for A, pa1 in cands:
                    rows60.append((tracks[B]["run"], pl, B, A, m, w, pB[m], pB[m - 1], dpb, h2, pa1, pa_grp, pH))

    # Compare counts & exclusions exactly
    assert dict(raw_counts) == ref["raw_counts"], f"raw_counts mismatch: {raw_counts} vs {ref['raw_counts']}"
    assert len(tracks) == ref["n_tracks"]
    assert len(rows10) == ref["n_10s_rows"]
    assert len({(r[3], r[5]) for r in rows10}) == ref["n_10s_moments"]
    assert len(rows60) == ref["n_60s_rows"]
    assert len({(r[2], r[4]) for r in rows60}) == ref["n_60s_moments"]
    assert dict(excl10) == ref["excl_10s"], f"excl10 mismatch: {excl10} vs {ref['excl_10s']}"
    assert dict(excl60) == ref["excl_60s"], f"excl60 mismatch: {excl60} vs {ref['excl_60s']}"

    # Recompute T1..T4, secondary, rivals, context
    r10 = [r[0] for r in rows10]
    sr10 = [r[1] for r in rows10]
    w10 = [r[6] for r in rows10]
    y10 = [r[7] for r in rows10]
    t1 = jk_beta(r10, [[1.0, r[8], r[9], r[10]] for r in rows10], y10, w10)

    r10m = [r for r in rows10 if math.isfinite(r[13])]
    t2 = jk_diff_beta(
        [r[0] for r in r10m],
        [[1.0, r[8], r[9], r[11]] for r in r10m],
        [[1.0, r[8], r[9], r[13]] for r in r10m],
        [r[7] for r in r10m], [r[6] for r in r10m],
    )
    r10s = [r for r in rows10 if math.isfinite(r[12])]
    t3 = jk_diff_beta(
        [r[0] for r in r10s],
        [[1.0, r[8], r[9], r[11]] for r in r10s],
        [[1.0, r[8], r[9], r[12]] for r in r10s],
        [r[7] for r in r10s], [r[6] for r in r10s],
    )
    conv_raw = jk_beta(r10, [[1.0, r[8], r[9], r[11]] for r in rows10], y10, w10)

    r60_all = [r[0] for r in rows60]
    w60_all = [r[5] for r in rows60]
    y60_all = [r[6] for r in rows60]
    Xo_all = [[1.0, r[7], r[8], r[9]] for r in rows60]
    Xa_all = [[1.0, r[7], r[8], r[9], r[10]] for r in rows60]
    Xg_all = [[1.0, r[7], r[8], r[9], r[11]] for r in rows60]
    e_mean, W60 = cv_err_by_run(r60_all, [[1.0] for _ in rows60], y60_all, w60_all)
    e_own, _ = cv_err_by_run(r60_all, Xo_all, y60_all, w60_all)
    e_add, _ = cv_err_by_run(r60_all, Xa_all, y60_all, w60_all)
    e_grp, _ = cv_err_by_run(r60_all, Xg_all, y60_all, w60_all)
    e_onlyA, _ = cv_err_by_run(r60_all, [[1.0, r[10]] for r in rows60], y60_all, w60_all)
    f60_own_vs_mean = jk_skill(e_mean, e_own, e_mean, W60)
    f60_onlyA = jk_skill(e_mean, e_onlyA, e_mean, W60)
    f60_add = jk_skill(e_own, e_add, e_own, W60)
    f60_t2331 = jk_skill(e_own, e_add, e_mean, W60)
    f60_grp = jk_skill(e_own, e_grp, e_own, W60)

    rows60m = [r for r in rows60 if math.isfinite(r[12])]
    r60m = [r[0] for r in rows60m]
    w60m = [r[5] for r in rows60m]
    y60m = [r[6] for r in rows60m]
    eo_m, W60m = cv_err_by_run(r60m, [[1.0, r[7], r[8], r[9]] for r in rows60m], y60m, w60m)
    eh_m, _ = cv_err_by_run(r60m, [[1.0, r[7], r[8], r[9], r[12]] for r in rows60m], y60m, w60m)
    ea_m, _ = cv_err_by_run(r60m, [[1.0, r[7], r[8], r[9], r[10]] for r in rows60m], y60m, w60m)
    t4 = jk_skill(eh_m, ea_m, eo_m, W60m)

    # Rival checks
    r10_fut = [r for r in rows10 if math.isfinite(r[15])]
    fut_fol = jk_diff_beta([r[0] for r in r10_fut], [[1.0, r[8], r[9], r[10]] for r in r10_fut], [[1.0, r[8], r[9], r[15]] for r in r10_fut], [r[7] for r in r10_fut], [r[6] for r in r10_fut])
    r10_same = [r for r in rows10 if math.isfinite(r[14])]
    same_fol = jk_beta([r[0] for r in r10_same], [[1.0, r[8], r[9], r[14]] for r in r10_same], [r[7] for r in r10_same], [r[6] for r in r10_same])
    r10_pfut = [r for r in rows10 if math.isfinite(r[16])]
    fut_conv = jk_diff_beta([r[0] for r in r10_pfut], [[1.0, r[8], r[9], r[11]] for r in r10_pfut], [[1.0, r[8], r[9], r[16]] for r in r10_pfut], [r[7] for r in r10_pfut], [r[6] for r in r10_pfut])

    rw10 = collections.Counter()
    for r in rows10:
        rw10[r[0]] += r[6]
    dom_run = max(rw10, key=rw10.get)
    assert dom_run == ref["dominant_run"]["run"]

    nd10 = [r for r in rows10 if r[0] != dom_run]
    t1_nd = jk_beta([r[0] for r in nd10], [[1.0, r[8], r[9], r[10]] for r in nd10], [r[7] for r in nd10], [r[6] for r in nd10])
    nd10m = [r for r in r10m if r[0] != dom_run]
    t2_nd = jk_diff_beta([r[0] for r in nd10m], [[1.0, r[8], r[9], r[11]] for r in nd10m], [[1.0, r[8], r[9], r[13]] for r in nd10m], [r[7] for r in nd10m], [r[6] for r in nd10m])
    nd10s = [r for r in r10s if r[0] != dom_run]
    t3_nd = jk_diff_beta([r[0] for r in nd10s], [[1.0, r[8], r[9], r[11]] for r in nd10s], [[1.0, r[8], r[9], r[12]] for r in nd10s], [r[7] for r in nd10s], [r[6] for r in nd10s])
    nd60m = [r for r in rows60m if r[0] != dom_run]
    eo_n, W60n = cv_err_by_run([r[0] for r in nd60m], [[1.0, r[7], r[8], r[9]] for r in nd60m], [r[6] for r in nd60m], [r[5] for r in nd60m])
    eh_n, _ = cv_err_by_run([r[0] for r in nd60m], [[1.0, r[7], r[8], r[9], r[12]] for r in nd60m], [r[6] for r in nd60m], [r[5] for r in nd60m])
    ea_n, _ = cv_err_by_run([r[0] for r in nd60m], [[1.0, r[7], r[8], r[9], r[10]] for r in nd60m], [r[6] for r in nd60m], [r[5] for r in nd60m])
    t4_nd = jk_skill(eh_n, ea_n, eo_n, W60n)

    t1_eq = jk_beta(r10, [[1.0, r[8], r[9], r[10]] for r in rows10], y10, [r[6] / rw10[r[0]] for r in rows10])
    t1_sr = jk_beta(sr10, [[1.0, r[8], r[9], r[10]] for r in rows10], y10, w10)
    t1_uc = jk_beta([x[0] for x in rows10_unclip], [[1.0, x[2], x[3], x[4]] for x in rows10_unclip], [x[1] for x in rows10_unclip], [x[5] for x in rows10_unclip])

    # Context shared-pace check
    vtr = [tr for tr in tracks if math.isfinite(tr["tr_pace"])]
    all_p = [tr["tr_pace"] for tr in vtr]
    mu_p = sum(all_p) / len(all_p)
    gvar = sum((v - mu_p) ** 2 for v in all_p) / (len(all_p) - 1)

    def ctx_r(plist: list[tuple[int, float, float]]) -> tuple[int, float, float]:
        by_r = collections.defaultdict(list)
        for rv, p1, p2 in plist:
            by_r[rv].append((p1 - p2) ** 2)
        G = len(by_r)
        s_d2 = [sum(by_r[rv]) for rv in sorted(by_r)]
        s_n = [len(by_r[rv]) for rv in sorted(by_r)]
        td, tn = sum(s_d2), sum(s_n)
        r_all = 1.0 - (td / tn) / (2.0 * gvar)
        r_loo = [1.0 - ((td - s_d2[g]) / (tn - s_n[g])) / (2.0 * gvar) for g in range(G)]
        mu = sum(r_loo) / G
        se = math.sqrt(((G - 1.0) / G) * sum((v - mu) ** 2 for v in r_loo))
        return len(plist), r_all, se

    sim_all, sim_near, sim_far, sim_n2, sim_n3p = [], [], [], [], []
    for (_, _), tids in sorted(st_tids.items()):
        vt = [t for t in tids if math.isfinite(tracks[t]["tr_pace"])]
        for i in range(len(vt)):
            for j in range(i + 1, len(vt)):
                t1t, t2t = tracks[vt[i]], tracks[vt[j]]
                sep = abs(turn(t1t["az_full"] - t2t["az_full"]))
                if sep < SEP_SIMUL_DEG:
                    continue
                it = (t1t["run"], t1t["tr_pace"], t2t["tr_pace"])
                sim_all.append(it)
                (sim_near if sep <= 45.0 else sim_far).append(it)
                (sim_n2 if len(vt) == 2 else sim_n3p).append(it)

    # Independent check of every scalar against results.json
    checks = []

    def cmp_dict(name: str, got: dict, exp: dict, keys: list[str]):
        for k in keys:
            diff = abs(float(got[k]) - float(exp[k]))
            checks.append((f"{name}.{k}", float(got[k]), float(exp[k]), diff))

    k_beta = ["est", "se", "t", "p_two_sided", "ci95_lo", "ci95_hi", "ci_bonf_lo", "ci_bonf_hi", "G", "g_eff", "df_eff"]
    k_sk = ["est", "se", "t", "p_one_sided_pos", "p_two_sided", "ci95_lo", "ci95_hi", "ci_bonf_lo", "ci_bonf_hi", "G", "g_eff", "df_eff"]

    cmp_dict("T1", t1, ref["T1_follow"], k_beta)
    cmp_dict("T2", t2, ref["T2_converge_moment"], k_beta + ["b1", "b2"])
    cmp_dict("T3", t3, ref["T3_converge_dynamic"], k_beta + ["b1", "b2"])
    cmp_dict("T4", t4, ref["T4_forecast_moment"], k_sk)
    cmp_dict("conv_raw", conv_raw, ref["secondary"]["conv_raw_10s"], ["est", "se", "p_two_sided"])
    cmp_dict("f60_own_vs_mean", f60_own_vs_mean, ref["secondary"]["f60_own_vs_mean"], ["est", "ci95_lo", "ci95_hi"])
    cmp_dict("f60_onlyA", f60_onlyA, ref["secondary"]["f60_onlyA_vs_mean"], ["est", "ci95_lo", "ci95_hi"])
    cmp_dict("f60_add", f60_add, ref["secondary"]["f60_add_vs_own"], ["est", "ci95_lo", "ci95_hi"])
    cmp_dict("f60_t2331", f60_t2331, ref["secondary"]["f60_add_t2331scale"], ["est", "ci95_lo", "ci95_hi"])
    cmp_dict("f60_grp", f60_grp, ref["secondary"]["f60_group_vs_own"], ["est", "ci95_lo", "ci95_hi"])
    cmp_dict("fut_follow", fut_fol, ref["rivals"]["future_follow"], ["est", "b1", "b2", "p_two_sided"])
    cmp_dict("same_follow", same_fol, ref["rivals"]["same_bin_follow"], ["est", "se", "p_two_sided"])
    cmp_dict("fut_conv", fut_conv, ref["rivals"]["future_converge"], ["est", "b1", "b2", "p_two_sided"])
    cmp_dict("nodom_T1", t1_nd, ref["rivals"]["nodom"]["T1"], ["est", "p_two_sided"])
    cmp_dict("nodom_T2", t2_nd, ref["rivals"]["nodom"]["T2"], ["est", "p_two_sided"])
    cmp_dict("nodom_T3", t3_nd, ref["rivals"]["nodom"]["T3"], ["est", "p_two_sided"])
    cmp_dict("nodom_T4", t4_nd, ref["rivals"]["nodom"]["T4"], ["est", "p_one_sided_pos"])
    cmp_dict("T1_eq", t1_eq, ref["rivals"]["T1_equal_run_wt"], ["est", "p_two_sided"])
    cmp_dict("T1_srun", t1_sr, ref["rivals"]["T1_site_run_se"], ["se", "p_two_sided"])
    cmp_dict("T1_unclip", t1_uc, ref["rivals"]["T1_unclipped"], ["est", "p_two_sided"])

    for cname, plist in [
        ("simultaneous_all", sim_all), ("simultaneous_15_45deg", sim_near),
        ("simultaneous_gt45deg", sim_far), ("simultaneous_2tracks", sim_n2),
        ("simultaneous_3plus_tracks", sim_n3p),
    ]:
        n_p, rv, sev = ctx_r(plist)
        exp = ref["context_shared_pace"][cname]
        assert n_p == exp["n_pairs"], f"{cname} pair count mismatch"
        checks.append((f"ctx.{cname}.r", rv, float(exp["r"]), abs(rv - float(exp["r"]))))
        checks.append((f"ctx.{cname}.se", sev, float(exp["se"]), abs(sev - float(exp["se"]))))

    # Independent pure-stdlib shift permutation sanity check for T1 (Mersenne Twister RNG)
    rng = random.Random(20261231)
    valid_da = {}
    for tr in tracks:
        p = tr["p10"]
        vbs = [bb for bb in range(2, 60) if math.isfinite(p[bb - 2]) and math.isfinite(p[bb - 1]) and abs(p[bb - 1] - p[bb - 2]) <= MAX_STEP_10S]
        if vbs:
            valid_da[tr["tid"]] = (vbs, [p[bb - 1] - p[bb - 2] for bb in vbs])
    # FWL base matrix [1, db_prev, pb1]
    Xb = [[1.0, r[8], r[9]] for r in rows10]
    G3 = [[sum(w10[k] * Xb[k][i] * Xb[k][j] for k in range(len(rows10))) for j in range(3)] for i in range(3)]
    by3 = [sum(w10[k] * Xb[k][i] * y10[k] for k in range(len(rows10))) for i in range(3)]
    cy = solve_linear(G3, by3)
    y_res = [y10[k] - (cy[0] + cy[1] * Xb[k][1] + cy[2] * Xb[k][2]) for k in range(len(rows10))]
    rows_by_A = collections.defaultdict(list)
    for k, r in enumerate(rows10):
        vbs, _ = valid_da[r[4]]
        rows_by_A[r[4]].append((k, bisect.bisect_left(vbs, r[5])))
    ur_runs = sorted(set(r10))
    sh_vals = []
    for _ in range(500):
        offs = {rv: rng.randrange(3, 58) for rv in ur_runs}
        z = [0.0] * len(rows10)
        for A_id, items in rows_by_A.items():
            _, vals = valid_da[A_id]
            L = len(vals)
            off = offs[tracks[A_id]["run"]]
            sh = (3 + off % (L - 5)) if L >= 6 else ((1 + off % (L - 1)) if L >= 2 else 0)
            for k, pos in items:
                z[k] = vals[(pos + sh) % L]
        bz = [sum(w10[k] * Xb[k][i] * z[k] for k in range(len(rows10))) for i in range(3)]
        cz = solve_linear(G3, bz)
        num = den = 0.0
        for k in range(len(rows10)):
            zr = z[k] - (cz[0] + cz[1] * Xb[k][1] + cz[2] * Xb[k][2])
            num += w10[k] * zr * y_res[k]
            den += w10[k] * zr * zr
        sh_vals.append(num / den)
    sh_mu = sum(sh_vals) / len(sh_vals)
    p_sh_indep = (1 + sum(1 for v in sh_vals if abs(v - sh_mu) >= abs(t1["est"] - sh_mu))) / (len(sh_vals) + 1)

    max_item = max(checks, key=lambda x: x[3])
    max_diff = max_item[3]
    floor_ok = (
        t1["G"] >= MIN_RUNS and t1["df_eff"] >= MIN_DF_EFF and len({(r[3], r[5]) for r in rows10}) >= MIN_MOMENTS_10S
        and t4["G"] >= MIN_RUNS and t4["df_eff"] >= MIN_DF_EFF and len({(r[2], r[4]) for r in rows60}) >= MIN_MOMENTS_60S
    )
    any_pass = (t1["p_two_sided"] <= ALPHA_EACH) or (t2["p_two_sided"] <= ALPHA_EACH) or (t3["p_two_sided"] <= ALPHA_EACH) or (t4["p_one_sided_pos"] <= ALPHA_EACH / 2.0)
    verdict = "INCONCLUSIVE_UNDERPOWERED" if not floor_ok else ("NOT_SUPPORTED" if not any_pass else "CHECK_RIVALS")
    assert verdict == ref["verdict"], f"verdict mismatch: {verdict} vs {ref['verdict']}"

    print(f"INDEPENDENT STDLIB VERIFIER (T-5205): verified {len(paths)} SHA-256 inputs, 0 imports from score.py")
    print(f"Exact count matches: raw_counts={dict(raw_counts)}, tracks={len(tracks)}, 10s={len(rows10)} ({len({(r[3], r[5]) for r in rows10})} moments), 60s={len(rows60)} ({len({(r[2], r[4]) for r in rows60})} moments)")
    print(f"Exact exclusion matches: excl_10s={dict(excl10)}, excl_60s={dict(excl60)}")
    print(f"Primary estimates: T1={t1['est']:+.5f} (p={t1['p_two_sided']:.4f}), T2={t2['est']:+.5f} (p={t2['p_two_sided']:.4f}), T3={t3['est']:+.5f} (p={t3['p_two_sided']:.4f}), T4={100*t4['est']:+.3f}% (p1={t4['p_one_sided_pos']:.4f})")
    print(f"Independent stdlib shift permutation (500 reps, Python MT19937): null={sh_mu:+.5f}, p_shift={p_sh_indep:.4f} (score.py 2000-rep PCG64 p_shift={ref['T1_follow']['p_shift']:.4f})")
    print(f"VERDICT match: {verdict}")
    print(f"CHECK_PASS: {len(checks)} scalar metrics verified against results.json, max_abs_diff={max_diff:.3e} (at {max_item[0]})")
    if max_diff > 1e-10:
        raise SystemExit(f"Tolerance exceeded: {max_item}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
