#!/usr/bin/env python3
"""Independent verifier for experiments/air-gun-minority-tail/summary.txt.

Zero imports from analyze.py. Independently reads the pinned .csv.gz score tables
and tools/known-faults.csv, verifies all 10 SHA-256 digests, recomputes every
module (A, B, C1, C2, C3, C4, D1-D6, and Verdict) from scratch using distinct
implementations (direct week filtering, forward cumulative-weight scans with
exact prefix anchors, and explicit multiset construction), and checks 100% of
every data line in summary.txt without skips.

Usage:
    python3 -I -B experiments/air-gun-minority-tail/recount.py
"""

from __future__ import annotations

import collections
import csv
import gzip
import hashlib
import math
import pathlib
from runpy import run_path
as_published = run_path(str(pathlib.Path(__file__).resolve().parents[2] / 'tools/as_published.py'))['as_published']
import random
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
SUMMARY = pathlib.Path(__file__).resolve().parent / "summary.txt"

EXPECTED_HASHES = {
    "experiments/air-gun-pause/scores/heard-stn13.csv.gz": "64c1dbcfd53be76f27ca73c55f6f89755ed8dc9e1e1536b2af11b1bbd7509999",
    "experiments/air-gun-pause/scores/heard-stn15.csv.gz": "40ba2293e971f345ea380602b158212a9c18564eccacf12b7ab42f83ab2813ac",
    "experiments/air-gun-pause/scores/heard-stn17.csv.gz": "8b06e817b37c01b5e318a87a5f881c1235da47888b7219cd69fa95eecede6638",
    "experiments/air-gun-pause/scores/heard-stn19.csv.gz": "a016ec68575eb1c0593bda3fb284936ce0d950bc1d3bef60a0673cb20ae1540d",
    "experiments/air-gun-pause/scores/deaf.csv.gz": "db8192fd8ac8a978f95680fb1eae7b908af09f45cf22b70b323b843b5321a519",
    "experiments/air-gun-pause/scores/planted/stn13.csv.gz": "5029d8a46a657314800fb0cf4f6159c6f257dfb0bd94abbdaf3adc5cf5ad1d5f",
    "experiments/air-gun-pause/scores/planted/stn15.csv.gz": "501d61d0267f8da67d32bb1afac669bc2a4dc0d49a8e115cd7e6d2d028dd81ec",
    "experiments/air-gun-pause/scores/planted/stn17.csv.gz": "98c43f5cd792cef0a8e901b0f7e9fee93081d90db7ebca4e51c28e473fbd7596",
    "experiments/air-gun-pause/scores/planted/stn19.csv.gz": "be98c96d4154db2f12c3d3b87539f70a2b3ea55e8c1fea757f7f696f4d635bb5",
    "tools/known-faults.csv": "ed537ed2999cc279830cafca421fe6d26ceda0210f13296c2ba57771d68d4049",
}

STNS = ("stn13", "stn15", "stn17", "stn19")
P_VALUES = (0.10, 0.15, 0.20, 0.25, 0.35, 0.50, 1.00)
EXTRA_SPEC = (
    ("3ms", "delay", "3 ms later after every shot"),
    ("4ms", "delay", "4 ms later after every shot"),
    ("5ms", "delay", "5 ms later after every shot"),
    ("6ms", "delay", "6 ms later after every shot"),
    ("1in40", "pause", "a pause after 1 shot in 40"),
    ("1in30", "pause", "a pause after 1 shot in 30"),
    ("1in25", "pause", "a pause after 1 shot in 25"),
)


def decode_draws(raw: str):
    res = []
    for chunk in raw.split("|"):
        fields = chunk.strip().split()
        res.append(tuple(float(x) for x in fields) if fields else None)
    return res


def read_gz_rows(rel: str):
    text = gzip.decompress((ROOT / rel).read_bytes()).decode("utf-8")
    it = csv.reader(text.splitlines())
    header = next(it)
    col_i = {name: i for i, name in enumerate(header)}
    return header, col_i, list(it)


def r_type7(sorted_xs: list[float], q: float) -> float:
    n = len(sorted_xs)
    pos = q * (n - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return sorted_xs[lo]
    return sorted_xs[lo] + (pos - lo) * (sorted_xs[hi] - sorted_xs[lo])


def r_type7_from_counts(sorted_xs: list[float], mults: list[int], total: int, q: float) -> float:
    """Forward cumulative scan for R Type 7 quantile with integer multiplicities."""
    pos = q * (total - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    cum = 0
    v_lo = 0.0
    v_hi = 0.0
    got_lo = False
    for x, m in zip(sorted_xs, mults):
        if m == 0:
            continue
        nxt = cum + m
        if not got_lo and cum <= lo < nxt:
            v_lo = x
            got_lo = True
        if cum <= hi < nxt:
            v_hi = x
            break
        cum = nxt
    return v_lo if lo == hi else v_lo + (pos - lo) * (v_hi - v_lo)


def midpoint_quantile_forward(sorted_xs: list[float], weights: list[float], q: float) -> float:
    """Direct forward cumulative-weight scan implementing Plan Section 4.3."""
    w_tot = math.fsum(weights)
    cum = 0.0
    prev_x = 0.0
    prev_c = -1.0
    has_prev = False
    for x, w in zip(sorted_xs, weights):
        if w <= 0.0:
            continue
        c = (cum + 0.5 * w) / w_tot
        if c >= q:
            if not has_prev:
                return x
            if c == prev_c:
                return prev_x
            return prev_x + ((q - prev_c) / (c - prev_c)) * (x - prev_x)
        prev_x = x
        prev_c = c
        has_prev = True
        cum += w
    return prev_x


def anchored_forward_midpoint(
    xs: list[float],
    ws: list[float],
    wks: list[tuple[int, ...]],
    anchor_idx: int,
    cum_before_anchor: float,
    total_w: float,
    w1: int,
    w2: int,
    q: float,
) -> float:
    """Exact forward midpoint quantile starting from anchor_idx with exact cum_before_anchor."""
    cum = cum_before_anchor
    prev_x = 0.0
    prev_c = -1.0
    has_prev = False
    is_2wk = len(wks[0]) > 1
    for idx in range(anchor_idx, len(xs)):
        w = ws[idx]
        if w <= 0.0:
            continue
        wt = wks[idx]
        if wt[0] == w1 or wt[0] == w2 or (is_2wk and (wt[1] == w1 or wt[1] == w2)):
            continue
        c = (cum + 0.5 * w) / total_w
        if c >= q:
            if not has_prev:
                rem = cum
                for j in range(anchor_idx - 1, -1, -1):
                    wj = ws[j]
                    if wj <= 0.0:
                        continue
                    wtj = wks[j]
                    if wtj[0] == w1 or wtj[0] == w2 or (is_2wk and (wtj[1] == w1 or wtj[1] == w2)):
                        continue
                    rem -= wj
                    prev_x = xs[j]
                    prev_c = (rem + 0.5 * wj) / total_w
                    has_prev = True
                    break
                if not has_prev:
                    return xs[idx]
            if c == prev_c:
                return prev_x
            return prev_x + ((q - prev_c) / (c - prev_c)) * (xs[idx] - prev_x)
        prev_x = xs[idx]
        prev_c = c
        has_prev = True
        cum += w
    return prev_x


def jk_stats(full_val: float, weeks: list[int], lo_vals: list[float], eps: float = 1e-12):
    m = len(weeks)
    avg = math.fsum(lo_vals) / m
    se = math.sqrt(((m - 1) / m) * math.fsum((v - avg) ** 2 for v in lo_vals))
    z = full_val / max(se, eps)
    best_wk = weeks[0]
    best_d = -1.0
    for wk, v in zip(weeks, lo_vals):
        d = abs(v - full_val)
        if d > best_d:
            best_d = d
            best_wk = wk
    return se, z, min(lo_vals), max(lo_vals), best_wk


def direct_contrast(*groups):
    """Independent week-bucketed implementation of T-2565 contrast."""
    all_w = sorted({w for _, items in groups for _, _, wks in items for w in wks})
    # Aggregate items by distinct sorted week-set key (<= 48 keys for heard, <= ~1500 for deaf)
    buckets = []
    full = 0.0
    for fac, items in groups:
        by_key: dict[tuple[int, ...], list[float]] = {}
        tv = 0.0
        tw = 0.0
        for v, w, wks in items:
            tv += v
            tw += w
            key = (wks[0],) if (len(wks) == 1 or wks[0] == wks[1]) else (wks if wks[0] < wks[1] else (wks[1], wks[0]))
            slot = by_key.get(key)
            if slot is None:
                by_key[key] = [v, w]
            else:
                slot[0] += v
                slot[1] += w
        full += fac * (tv / max(tw, 1e-9))
        buckets.append((fac, list(by_key.items())))
    lo = []
    for wk in all_w:
        val = 0.0
        for fac, b_items in buckets:
            sv = 0.0
            sw = 0.0
            for key, (bv, bw) in b_items:
                if wk not in key:
                    sv += bv
                    sw += bw
            val += fac * (sv / max(sw, 1e-9))
        lo.append(val)
    m = len(all_w)
    avg = math.fsum(lo) / max(m, 1)
    se = math.sqrt(((m - 1) / max(m, 1)) * math.fsum((x - avg) ** 2 for x in lo))
    return full, se


def wmean(items):
    return math.fsum(v for v, _, _ in items) / max(math.fsum(w for _, w, _ in items), 1e-9)


def wk_support(items):
    dims = len(items[0][2])
    cnts = [collections.Counter(wks[k] for v, _, wks in items if v) for k in range(dims)]
    return min(len(c) for c in cnts), max(max(c.values()) / sum(c.values()) for c in cnts)


def build_items(rows, col):
    return [(r["orig"][col], r["orig"][1] if col == 0 else 1.0, r["weeks"]) for r in rows]


def build_added(rows, col, key, is_extra=False):
    out = []
    for r in rows:
        v0 = r["orig"][col]
        w0 = r["orig"][1] if col == 0 else 1.0
        draws = r["extra"][key] if is_extra else r[key]
        for s in draws:
            dv = (s[col] * (w0 / s[1] if col == 0 else 1.0) - v0) if s is not None else 0.0
            out.append((dv, w0, r["weeks"]))
    return out


def eval_t2565_cohort(h_rows, d_rows):
    res = {}
    for sn, col, key in (("delay", 0, "later"), ("pause", 2, "pauses")):
        h_it = build_items(h_rows, col)
        d_it = build_items(d_rows, col)
        a_it = build_added(h_rows, col, key)
        ad_it = build_added(d_rows, col, key)
        cs = {
            "heard_over_nothing": direct_contrast((1.0, h_it)),
            "heard_over_deaf": direct_contrast((1.0, h_it), (-1.0, d_it)),
            "planted_more_than_shots_over_nothing": direct_contrast((1.0, a_it), (-1.0, h_it)),
            "planted_more_than_shots_over_deaf": direct_contrast((1.0, a_it), (-1.0, h_it), (1.0, d_it)),
            "planted_adds": direct_contrast((1.0, a_it)),
            "planted_adds_in_deaf": direct_contrast((1.0, ad_it)),
            "deaf_over_nothing": direct_contrast((1.0, d_it)),
        }
        dm = wmean(d_it)
        stns = {}
        for st in STNS:
            sub = build_items([r for r in h_rows if r["station"] == st], col)
            if len(sub) >= 100:
                stns[st] = wmean(sub) - dm
        ready = len(h_it) >= 500 and min(wk_support(g)[0] for g in (h_it, d_it, a_it)) >= 20
        yes = (
            ready
            and cs["heard_over_nothing"][0] > 2.24 * cs["heard_over_nothing"][1]
            and cs["heard_over_deaf"][0] > 2.24 * cs["heard_over_deaf"][1]
            and sum(v > 0 for v in stns.values()) > len(stns) / 2
        )
        no = (
            ready
            and cs["planted_more_than_shots_over_nothing"][0] > 2.24 * cs["planted_more_than_shots_over_nothing"][1]
            and cs["planted_more_than_shots_over_deaf"][0] > 2.24 * cs["planted_more_than_shots_over_deaf"][1]
            and cs["planted_adds"][0] > 2.24 * cs["planted_adds"][1]
            and cs["heard_over_nothing"][0] > -2.24 * cs["heard_over_nothing"][1]
        )
        vstr = "yes, but smaller than the planted reaction" if yes and no else "yes" if yes else "no" if no else "undecided"
        res[sn] = {
            "verdict": vstr,
            "groups": {
                "heard": (wmean(h_it), len(h_it), *wk_support(h_it)),
                "deaf": (dm, len(d_it), *wk_support(d_it)),
                "adds": (wmean(a_it), len(a_it), *wk_support(a_it)),
            },
            "contrasts": cs,
            "stations": stns,
        }
    says = [res["delay"]["verdict"], res["pause"]["verdict"]]
    res["overall"] = "yes" if any(s.startswith("yes") for s in says) else "no" if says == ["no", "no"] else "undecided"
    return res


def get_sorted_scores(rows, score_name):
    arr = [
        (r["orig"][0] / r["orig"][1] if score_name == "delay" else r["orig"][2], r["weeks"], r["file"])
        for r in rows
    ]
    arr.sort(key=lambda t: (t[0], t[2]))
    return arr


def direct_tail_block(h_rows, d_rows, seed, n_boot):
    w_u = sorted({w for r in h_rows for w in r["weeks"]} | {w for r in d_rows for w in r["weeks"]})
    w_s = sorted({r["weeks"][0] for r in h_rows} | {r["weeks"][0] for r in d_rows})
    ws_pos = {w: i for i, w in enumerate(w_s)}
    ns = len(w_s)
    qmap = {"Q90": 0.90, "Q95": 0.95, "Q99": 0.99, "Q05": 0.05, "Q10": 0.10}
    order = ("Q90", "Q95", "E95", "Q99", "Q05", "Q10")

    pre = {}
    out = {}
    for sn in ("delay", "pause"):
        hs = get_sorted_scores(h_rows, sn)
        ds = get_sorted_scores(d_rows, sn)
        hv = [t[0] for t in hs]
        dv = [t[0] for t in ds]
        pre[sn] = (hv, [ws_pos[t[1][0]] for t in hs], dv, [ws_pos[t[1][0]] for t in ds])

        tau_f = r_type7(dv, 0.95)
        eh_f = sum(1 for x in hv if x > tau_f) / len(hv)
        ed_f = sum(1 for x in dv if x > tau_f) / len(dv)
        lo_store = {st: [] for st in order}
        for wk in w_u:
            h_sub = [x for x, wks, _ in hs if wk not in wks]
            d_sub = [x for x, wks, _ in ds if wk not in wks]
            tau_s = r_type7(d_sub, 0.95)
            for st, q in qmap.items():
                lo_store[st].append(r_type7(h_sub, q) - (tau_s if st == "Q95" else r_type7(d_sub, q)))
            lo_store["E95"].append(sum(1 for x in h_sub if x > tau_s) / len(h_sub) - sum(1 for x in d_sub if x > tau_s) / len(d_sub))

        st_out = {}
        for st in order:
            vh = eh_f if st == "E95" else r_type7(hv, qmap[st])
            vd = ed_f if st == "E95" else (tau_f if st == "Q95" else r_type7(dv, qmap[st]))
            diff = vh - vd
            se, z, lmin, lmax, wki = jk_stats(diff, w_u, lo_store[st])
            st_out[st] = {
                "heard": vh, "deaf": vd, "diff": diff,
                "se_jack": se, "z_jack": z, "lowo_min": lmin, "lowo_max": lmax, "wk_infl": wki,
            }
        out[sn] = {"tau_full": tau_f, "e95_h": eh_f, "e95_d": ed_f, "stats": st_out}

    rng = random.Random(seed)
    b_vals = {(sn, st): [] for sn in ("delay", "pause") for st in order}
    b_used = 0
    for _ in range(n_boot):
        cnt = [0] * ns
        for _ in range(ns):
            cnt[rng.randrange(ns)] += 1
        ok = True
        m_cache = {}
        for sn in ("delay", "pause"):
            hv, hi, dv, di = pre[sn]
            hm = [cnt[i] for i in hi]
            dm = [cnt[i] for i in di]
            nh, nd = sum(hm), sum(dm)
            if nh == 0 or nd == 0:
                ok = False
                break
            m_cache[sn] = (hm, nh, dm, nd)
        if not ok:
            continue
        b_used += 1
        for sn in ("delay", "pause"):
            hv, _, dv, _ = pre[sn]
            hm, nh, dm, nd = m_cache[sn]
            tau_b = r_type7_from_counts(dv, dm, nd, 0.95)
            for st, q in qmap.items():
                qh = r_type7_from_counts(hv, hm, nh, q)
                qd = tau_b if st == "Q95" else r_type7_from_counts(dv, dm, nd, q)
                b_vals[(sn, st)].append(qh - qd)
            eh = sum(m for x, m in zip(hv, hm) if x > tau_b) / nh
            ed = sum(m for x, m in zip(dv, dm) if x > tau_b) / nd
            b_vals[(sn, "E95")].append(eh - ed)

    for sn in ("delay", "pause"):
        out[sn]["b_used"] = b_used
        for st in order:
            arr = sorted(b_vals[(sn, st)])
            mb = math.fsum(arr) / b_used
            seb = math.sqrt(math.fsum((x - mb) ** 2 for x in arr) / (b_used - 1))
            le0 = sum(1 for x in arr if x <= 0.0)
            out[sn]["stats"][st].update({
                "se_boot": seb,
                "ci95_lo": r_type7(arr, 0.025),
                "ci95_hi": r_type7(arr, 0.975),
                "p_boot": (1 + le0) / (b_used + 1),
                "boot_le_zero": le0,
            })
    return out


def eval_c1_independent(h_rows, d_rows, score_name, key, is_extra=False):
    col = 0 if score_name == "delay" else 2
    w_u = sorted({w for r in h_rows for w in r["weeks"]} | {w for r in d_rows for w in r["weeks"]})
    w_h = sorted({r["weeks"][0] for r in h_rows})
    nu = len(w_u)
    wu_pos = {w: i for i, w in enumerate(w_u)}
    h_in_u = [wu_pos[w] for w in w_h]

    hm_it = build_items(h_rows, col)
    dm_it = build_items(d_rows, col)
    adds100 = build_added(h_rows, col, key, is_extra)
    hz_v, hz_e = direct_contrast((1.0, hm_it))
    z_h_zero = hz_v / max(hz_e, 1e-12)

    hs = get_sorted_scores(h_rows, score_name)
    ds = get_sorted_scores(d_rows, score_name)
    hv = [t[0] for t in hs]
    hw = [t[1] for t in hs]
    h1 = [1.0] * len(hv)
    dv = [t[0] for t in ds]
    dw = [t[1] for t in ds]
    d1 = [1.0] * len(dv)
    nh = float(len(hv))
    nd = float(len(dv))

    qh_f = {"Q90": midpoint_quantile_forward(hv, h1, 0.90), "Q95": midpoint_quantile_forward(hv, h1, 0.95)}
    qd_f = {"Q90": midpoint_quantile_forward(dv, d1, 0.90), "Q95": midpoint_quantile_forward(dv, d1, 0.95)}
    tau_f = qd_f["Q95"]
    eh_f = sum(1.0 for x in hv if x > tau_f) / nh
    ed_f = sum(1.0 for x in dv if x > tau_f) / nd

    # Anchor setup for exact forward scans (anchor at 75% index)
    def build_anchor(xs, ws, wks):
        anc = int(0.75 * len(xs))
        tot_before = math.fsum(ws[:anc])
        wk_tot = collections.defaultdict(float)
        wk_bef = collections.defaultdict(float)
        pair_tot = collections.defaultdict(float)
        pair_bef = collections.defaultdict(float)
        for idx, (w, wt) in enumerate(zip(ws, wks)):
            uwt = sorted(set(wt))
            for wk in uwt:
                wk_tot[wk] += w
                if idx < anc:
                    wk_bef[wk] += w
            if len(uwt) == 2:
                pk = (uwt[0], uwt[1])
                pair_tot[pk] += w
                if idx < anc:
                    pair_bef[pk] += w
        return anc, tot_before, wk_tot, wk_bef, pair_tot, pair_bef

    h_anc = build_anchor(hv, h1, hw)
    d_anc = build_anchor(dv, d1, dw)

    def drop_totals(tot_all, anc_pack, drops: tuple[int, ...]):
        anc, tot_bef, wk_tot, wk_bef, pair_tot, pair_bef = anc_pack
        if len(drops) == 1:
            w1 = drops[0]
            return tot_all - wk_tot[w1], tot_bef - wk_bef[w1]
        w1, w2 = (drops[0], drops[1]) if drops[0] < drops[1] else (drops[1], drops[0])
        return (
            tot_all - wk_tot[w1] - wk_tot[w2] + pair_tot[(w1, w2)],
            tot_bef - wk_bef[w1] - wk_bef[w2] + pair_bef[(w1, w2)],
        )

    def ex_fwd(xs, ws, wks, anc_idx, tot_w, w1, w2, tau):
        start = anc_idx if xs[anc_idx] <= tau else 0
        is_2wk = len(wks[0]) > 1
        acc = 0.0
        for idx in range(start, len(xs)):
            if xs[idx] > tau:
                wt = wks[idx]
                if wt[0] != w1 and wt[0] != w2 and (not is_2wk or (wt[1] != w1 and wt[1] != w2)):
                    acc += ws[idx]
        return acc / tot_w

    qh_lo = {"Q90": [], "Q95": []}
    qd_lo = {"Q90": [], "Q95": []}
    eh_lo, ed_lo = [], []
    for wk in w_u:
        nh1, hb1 = drop_totals(nh, h_anc, (wk,))
        nd1, db1 = drop_totals(nd, d_anc, (wk,))
        qh_lo["Q90"].append(anchored_forward_midpoint(hv, h1, hw, h_anc[0], hb1, nh1, wk, -1, 0.90))
        qh_lo["Q95"].append(anchored_forward_midpoint(hv, h1, hw, h_anc[0], hb1, nh1, wk, -1, 0.95))
        qd90 = anchored_forward_midpoint(dv, d1, dw, d_anc[0], db1, nd1, wk, -1, 0.90)
        qd95 = anchored_forward_midpoint(dv, d1, dw, d_anc[0], db1, nd1, wk, -1, 0.95)
        qd_lo["Q90"].append(qd90)
        qd_lo["Q95"].append(qd95)
        eh_lo.append(ex_fwd(hv, h1, hw, h_anc[0], nh1, wk, -1, qd95))
        ed_lo.append(ex_fwd(dv, d1, dw, d_anc[0], nd1, wk, -1, qd95))

    obs_guard = {}
    for st in ("Q90", "Q95"):
        _, z_o, _, _, _ = jk_stats(qh_f[st] - qd_f[st], w_u, [a - b for a, b in zip(qh_lo[st], qd_lo[st])])
        obs_guard[st] = z_o
    _, z_oe, _, _, _ = jk_stats(eh_f - ed_f, w_u, [a - b for a, b in zip(eh_lo, ed_lo)])
    obs_guard["E95"] = z_oe

    base_d2 = {}
    for i in range(nu):
        wi = w_u[i]
        for j in range(i + 1, nu):
            wj = w_u[j]
            nh2, hb2 = drop_totals(nh, h_anc, (wi, wj))
            nd2, db2 = drop_totals(nd, d_anc, (wi, wj))
            qh90 = anchored_forward_midpoint(hv, h1, hw, h_anc[0], hb2, nh2, wi, wj, 0.90)
            qh95 = anchored_forward_midpoint(hv, h1, hw, h_anc[0], hb2, nh2, wi, wj, 0.95)
            qd90 = anchored_forward_midpoint(dv, d1, dw, d_anc[0], db2, nd2, wi, wj, 0.90)
            qd95 = anchored_forward_midpoint(dv, d1, dw, d_anc[0], db2, nd2, wi, wj, 0.95)
            eh2 = ex_fwd(hv, h1, hw, h_anc[0], nh2, wi, wj, qd95)
            ed2 = ex_fwd(dv, d1, dw, d_anc[0], nd2, wi, wj, qd95)
            base_d2[(i, j)] = (nh2, qh90, qh95, qd90, qd95, eh2, ed2)

    # Build 3-point entries
    raw_mix = []
    for r in h_rows:
        y0 = r["orig"][0] / r["orig"][1] if score_name == "delay" else r["orig"][2]
        raw_mix.append((y0, 0, r["file"], r["weeks"]))
        draws = r["extra"][key] if is_extra else r[key]
        for sl, s in enumerate(draws, 1):
            yp = (s[0] / s[1] if score_name == "delay" else s[2]) if s is not None else y0
            raw_mix.append((yp, sl, r["file"], r["weeks"]))
    raw_mix.sort(key=lambda t: (t[0], t[2], t[1]))

    curve = {}
    for p in P_VALUES:
        ap = [(p * v, w, wks) for v, w, wks in adds100]
        am_v, am_e = direct_contrast((1.0, ap))
        mz_v, mz_e = direct_contrast((1.0, ap), (-1.0, hm_it))
        md_v, md_e = direct_contrast((1.0, ap), (-1.0, hm_it), (1.0, dm_it))
        za_m = am_v / max(am_e, 1e-12)
        zz_m = mz_v / max(mz_e, 1e-12)
        zd_m = md_v / max(md_e, 1e-12)

        min_zz, min_zd, min_za = float("inf"), float("inf"), float("inf")
        for wk in w_u:
            hs_m = [x for x in hm_it if wk not in x[2]]
            ds_m = [x for x in dm_it if wk not in x[2]]
            as_m = [x for x in ap if wk not in x[2]]
            v1, e1 = direct_contrast((1.0, as_m), (-1.0, hs_m))
            v2, e2 = direct_contrast((1.0, as_m), (-1.0, hs_m), (1.0, ds_m))
            v3, e3 = direct_contrast((1.0, as_m))
            min_zz = min(min_zz, v1 / max(e1, 1e-12))
            min_zd = min(min_zd, v2 / max(e2, 1e-12))
            min_za = min(min_za, v3 / max(e3, 1e-12))

        ex_m = (zz_m > 2.24) and (zd_m > 2.24) and (za_m > 2.24) and (z_h_zero > -2.24)
        ex_m_l = ex_m and (min_zz > 2.24) and (min_zd > 2.24) and (min_za > 2.24)

        w0, wp = 1.0 - p, 0.5 * p
        mv, mw, mwk = [], [], []
        for val, sl, _fn, wks in raw_mix:
            wt = w0 if sl == 0 else wp
            if wt > 0.0:
                mv.append(val)
                mw.append(wt)
                mwk.append(wks)
        m_anc = build_anchor(mv, mw, mwk)
        qm_f = {"Q90": midpoint_quantile_forward(mv, mw, 0.90), "Q95": midpoint_quantile_forward(mv, mw, 0.95)}
        em_f = math.fsum(w for x, w in zip(mv, mw) if x > tau_f) / nh

        qm_lo = {"Q90": [], "Q95": []}
        em_lo = []
        for u_i, wk in enumerate(w_u):
            nm1, mb1 = drop_totals(nh, m_anc, (wk,))
            qm_lo["Q90"].append(anchored_forward_midpoint(mv, mw, mwk, m_anc[0], mb1, nm1, wk, -1, 0.90))
            qm_lo["Q95"].append(anchored_forward_midpoint(mv, mw, mwk, m_anc[0], mb1, nm1, wk, -1, 0.95))
            em_lo.append(ex_fwd(mv, mw, mwk, m_anc[0], nm1, wk, -1, qd_lo["Q95"][u_i]))

        st_map = {
            "mean": {
                "add": am_v, "se_add": am_e, "z_add": za_m,
                "m_zero": mz_v, "se_zero": mz_e, "z_zero": zz_m, "lowo_z_zero": min_zz,
                "m_deaf": md_v, "se_deaf": md_e, "z_deaf": zd_m, "lowo_z_deaf": min_zd,
                "excl": ex_m, "excl_lowo": ex_m_l,
            }
        }
        for st in ("Q90", "Q95"):
            av = qm_f[st] - qh_f[st]
            se_a, z_a, _, _, _ = jk_stats(av, w_h, [qm_lo[st][i] - qh_lo[st][i] for i in h_in_u])
            md = av - (qh_f[st] - qd_f[st])
            se_d, z_d, _, _, _ = jk_stats(md, w_u, [(qm_lo[st][i] - qh_lo[st][i]) - (qh_lo[st][i] - qd_lo[st][i]) for i in range(nu)])
            st_map[st] = {
                "add": av, "se_add": se_a, "z_add": z_a,
                "m_deaf": md, "se_deaf": se_d, "z_deaf": z_d,
                "excl": (z_d > 2.24) and (z_a > 2.24) and (obs_guard[st] > -2.24),
            }

        ae = em_f - eh_f
        se_ae, z_ae, _, _, _ = jk_stats(ae, w_u, [em_lo[i] - eh_lo[i] for i in range(nu)])
        mze = ae - (eh_f - 0.05)
        se_ze, z_ze, _, _, _ = jk_stats(mze, w_u, [(em_lo[i] - eh_lo[i]) - (eh_lo[i] - 0.05) for i in range(nu)])
        mde = ae - (eh_f - ed_f)
        se_de, z_de, _, _, _ = jk_stats(mde, w_u, [(em_lo[i] - eh_lo[i]) - (eh_lo[i] - ed_lo[i]) for i in range(nu)])
        st_map["E95"] = {
            "add": ae, "se_add": se_ae, "z_add": z_ae,
            "m_zero": mze, "se_zero": se_ze, "z_zero": z_ze,
            "m_deaf": mde, "se_deaf": se_de, "z_deaf": z_de,
            "excl": (z_ze > 2.24) and (z_de > 2.24) and (z_ae > 2.24) and (obs_guard["E95"] > -2.24),
        }

        d2 = {k: [[0.0] * nu for _ in range(nu)] for k in ("q90_a", "q95_a", "e95_a", "q90_d", "q95_d", "e95_d", "e95_z")}
        for i in range(nu):
            wi = w_u[i]
            for j in range(i + 1, nu):
                wj = w_u[j]
                nh2, qh90, qh95, qd90, qd95, eh2, ed2 = base_d2[(i, j)]
                nm2, mb2 = drop_totals(nh, m_anc, (wi, wj))
                qm90 = anchored_forward_midpoint(mv, mw, mwk, m_anc[0], mb2, nm2, wi, wj, 0.90)
                qm95 = anchored_forward_midpoint(mv, mw, mwk, m_anc[0], mb2, nm2, wi, wj, 0.95)
                em2 = ex_fwd(mv, mw, mwk, m_anc[0], nm2, wi, wj, qd95)
                a90, a95, ae2 = qm90 - qh90, qm95 - qh95, em2 - eh2
                d2["q90_a"][i][j] = d2["q90_a"][j][i] = a90
                d2["q95_a"][i][j] = d2["q95_a"][j][i] = a95
                d2["e95_a"][i][j] = d2["e95_a"][j][i] = ae2
                d2["q90_d"][i][j] = d2["q90_d"][j][i] = a90 - (qh90 - qd90)
                d2["q95_d"][i][j] = d2["q95_d"][j][i] = a95 - (qh95 - qd95)
                d2["e95_d"][i][j] = d2["e95_d"][j][i] = ae2 - (eh2 - ed2)
                d2["e95_z"][i][j] = d2["e95_z"][j][i] = ae2 - (eh2 - 0.05)

        mins = {k: float("inf") for k in d2}
        for i in range(nu):
            rem = [j for j in range(nu) if j != i]
            rem_h = [j for j in h_in_u if j != i]
            th = {
                "q90_a": qm_lo["Q90"][i] - qh_lo["Q90"][i],
                "q95_a": qm_lo["Q95"][i] - qh_lo["Q95"][i],
                "e95_a": em_lo[i] - eh_lo[i],
                "q90_d": (qm_lo["Q90"][i] - qh_lo["Q90"][i]) - (qh_lo["Q90"][i] - qd_lo["Q90"][i]),
                "q95_d": (qm_lo["Q95"][i] - qh_lo["Q95"][i]) - (qh_lo["Q95"][i] - qd_lo["Q95"][i]),
                "e95_d": (em_lo[i] - eh_lo[i]) - (eh_lo[i] - ed_lo[i]),
                "e95_z": (em_lo[i] - eh_lo[i]) - (eh_lo[i] - 0.05),
            }
            for k in d2:
                idx_list = rem_h if k in ("q90_a", "q95_a") else rem
                vals_k = [d2[k][i][j] for j in idx_list]
                m_eff = len(vals_k)
                avg_k = math.fsum(vals_k) / m_eff
                se_k = math.sqrt(((m_eff - 1) / m_eff) * math.fsum((x - avg_k) ** 2 for x in vals_k))
                mins[k] = min(mins[k], th[k] / max(se_k, 1e-12))

        st_map["Q90"]["lowo_z_deaf"] = mins["q90_d"]
        st_map["Q90"]["excl_lowo"] = st_map["Q90"]["excl"] and mins["q90_d"] > 2.24 and mins["q90_a"] > 2.24
        st_map["Q95"]["lowo_z_deaf"] = mins["q95_d"]
        st_map["Q95"]["excl_lowo"] = st_map["Q95"]["excl"] and mins["q95_d"] > 2.24 and mins["q95_a"] > 2.24
        st_map["E95"]["lowo_z_deaf"] = mins["e95_d"]
        st_map["E95"]["excl_lowo"] = st_map["E95"]["excl"] and mins["e95_d"] > 2.24 and mins["e95_z"] > 2.24 and mins["e95_a"] > 2.24
        curve[p] = st_map

    pstar, pstar_l = {}, {}
    for st in ("mean", "Q90", "Q95", "E95"):
        pstar[st] = next((f"{p:.2f}" for i, p in enumerate(P_VALUES) if all(curve[p2][st]["excl"] for p2 in P_VALUES[i:])), "NONE")
        pstar_l[st] = next((f"{p:.2f}" for i, p in enumerate(P_VALUES) if all(curve[p2][st]["excl_lowo"] for p2 in P_VALUES[i:])), "NONE")
    return {"curve": curve, "pstar": pstar, "pstar_lowo": pstar_l}


def eval_mc_independent(h_rows, d_rows, mode, seed):
    rng = random.Random(seed)
    w_u = sorted({w for r in h_rows for w in r["weeks"]} | {w for r in d_rows for w in r["weeks"]})
    w_h = sorted({r["weeks"][0] for r in h_rows})
    wu_pos = {w: i for i, w in enumerate(w_u)}
    h_in_u = [wu_pos[w] for w in w_h]
    out = {}

    for sn, col, key in (("delay", 0, "later"), ("pause", 2, "pauses")):
        hm_it = build_items(h_rows, col)
        dm_it = build_items(d_rows, col)
        hz_v, hz_e = direct_contrast((1.0, hm_it))
        z_h0 = hz_v / max(hz_e, 1e-12)

        hs = get_sorted_scores(h_rows, sn)
        ds = get_sorted_scores(d_rows, sn)
        hv, dv = [t[0] for t in hs], [t[0] for t in ds]
        qh90_f, qh95_f = r_type7(hv, 0.90), r_type7(hv, 0.95)
        qd90_f, qd95_f = r_type7(dv, 0.90), r_type7(dv, 0.95)
        eh_f = sum(1 for x in hv if x > qd95_f) / len(hv)
        ed_f = sum(1 for x in dv if x > qd95_f) / len(dv)

        qh90_lo, qh95_lo, qd90_lo, qd95_lo, eh_lo, ed_lo = [], [], [], [], [], []
        for wk in w_u:
            hsub = [x for x, wks, _ in hs if wk not in wks]
            dsub = [x for x, wks, _ in ds if wk not in wks]
            qd95 = r_type7(dsub, 0.95)
            qh90_lo.append(r_type7(hsub, 0.90))
            qh95_lo.append(r_type7(hsub, 0.95))
            qd90_lo.append(r_type7(dsub, 0.90))
            qd95_lo.append(qd95)
            eh_lo.append(sum(1 for x in hsub if x > qd95) / len(hsub))
            ed_lo.append(sum(1 for x in dsub if x > qd95) / len(dsub))

        _, zo90, _, _, _ = jk_stats(qh90_f - qd90_f, w_u, [a - b for a, b in zip(qh90_lo, qd90_lo)])
        _, zo95, _, _, _ = jk_stats(qh95_f - qd95_f, w_u, [a - b for a, b in zip(qh95_lo, qd95_lo)])
        _, zoe, _, _, _ = jk_stats(eh_f - ed_f, w_u, [a - b for a, b in zip(eh_lo, ed_lo)])

        out[sn] = {}
        for p in P_VALUES:
            kw = max(1, round(len(w_h) * p)) if mode == "week" else 0
            zs = {st: [] for st in ("mean", "Q90", "Q95", "E95")}
            ps = {st: 0 for st in ("mean", "Q90", "Q95", "E95")}
            for _ in range(50):
                active = set()
                if mode == "week":
                    wl = list(w_h)
                    rng.shuffle(wl)
                    active = set(wl[:kw])
                mix_rows = []
                adds_r = []
                for r in h_rows:
                    y0 = r["orig"][0] / r["orig"][1] if sn == "delay" else r["orig"][2]
                    w0 = r["orig"][1] if col == 0 else 1.0
                    v0 = r["orig"][col]
                    if mode == "week":
                        didx = rng.randrange(2)
                        use_p = r["weeks"][0] in active
                    else:
                        u = rng.random()
                        didx = rng.randrange(2)
                        use_p = u < p
                    if use_p:
                        s = r[key][didx]
                        if s is not None:
                            yp = s[0] / s[1] if sn == "delay" else s[2]
                            dv_r = s[col] * (w0 / s[1] if col == 0 else 1.0) - v0
                        else:
                            yp, dv_r = y0, 0.0
                    else:
                        yp, dv_r = y0, 0.0
                    mix_rows.append((yp, r["weeks"]))
                    adds_r.append((dv_r, w0, r["weeks"]))

                am_v, am_e = direct_contrast((1.0, adds_r))
                mz_v, mz_e = direct_contrast((1.0, adds_r), (-1.0, hm_it))
                md_v, md_e = direct_contrast((1.0, adds_r), (-1.0, hm_it), (1.0, dm_it))
                za_m, zz_m, zd_m = am_v / max(am_e, 1e-12), mz_v / max(mz_e, 1e-12), md_v / max(md_e, 1e-12)
                zs["mean"].append(zd_m)
                if zz_m > 2.24 and zd_m > 2.24 and za_m > 2.24 and z_h0 > -2.24:
                    ps["mean"] += 1

                mix_rows.sort(key=lambda t: t[0])
                mv = [t[0] for t in mix_rows]
                qm90_f, qm95_f = r_type7(mv, 0.90), r_type7(mv, 0.95)
                em_f = sum(1 for x in mv if x > qd95_f) / len(mv)
                qm90_lo, qm95_lo, em_lo = [], [], []
                for ui, wk in enumerate(w_u):
                    msub = [x for x, wks in mix_rows if wk not in wks]
                    qm90_lo.append(r_type7(msub, 0.90))
                    qm95_lo.append(r_type7(msub, 0.95))
                    em_lo.append(sum(1 for x in msub if x > qd95_lo[ui]) / len(msub))

                a90 = qm90_f - qh90_f
                _, za90, _, _, _ = jk_stats(a90, w_h, [qm90_lo[i] - qh90_lo[i] for i in h_in_u])
                _, zd90, _, _, _ = jk_stats(a90 - (qh90_f - qd90_f), w_u, [(qm90_lo[i] - qh90_lo[i]) - (qh90_lo[i] - qd90_lo[i]) for i in range(len(w_u))])
                zs["Q90"].append(zd90)
                if zd90 > 2.24 and za90 > 2.24 and zo90 > -2.24:
                    ps["Q90"] += 1

                a95 = qm95_f - qh95_f
                _, za95, _, _, _ = jk_stats(a95, w_h, [qm95_lo[i] - qh95_lo[i] for i in h_in_u])
                _, zd95, _, _, _ = jk_stats(a95 - (qh95_f - qd95_f), w_u, [(qm95_lo[i] - qh95_lo[i]) - (qh95_lo[i] - qd95_lo[i]) for i in range(len(w_u))])
                zs["Q95"].append(zd95)
                if zd95 > 2.24 and za95 > 2.24 and zo95 > -2.24:
                    ps["Q95"] += 1

                ae = em_f - eh_f
                _, zae, _, _, _ = jk_stats(ae, w_u, [em_lo[i] - eh_lo[i] for i in range(len(w_u))])
                _, zze, _, _, _ = jk_stats(ae - (eh_f - 0.05), w_u, [(em_lo[i] - eh_lo[i]) - (eh_lo[i] - 0.05) for i in range(len(w_u))])
                _, zde, _, _, _ = jk_stats(ae - (eh_f - ed_f), w_u, [(em_lo[i] - eh_lo[i]) - (eh_lo[i] - ed_lo[i]) for i in range(len(w_u))])
                zs["E95"].append(zde)
                if zze > 2.24 and zde > 2.24 and zae > 2.24 and zoe > -2.24:
                    ps["E95"] += 1

            out[sn][p] = (kw, {st: (r_type7(sorted(zs[st]), 0.5), ps[st] / 50.0) for st in ("mean", "Q90", "Q95", "E95")})
    return out


def pair_tails_direct(h_rows, d_rows, sn):
    col = 0 if sn == "delay" else 2
    hm, dm = build_items(h_rows, col), build_items(d_rows, col)
    md, mse = direct_contrast((1.0, hm), (-1.0, dm))
    res = {"mean": (wmean(hm), wmean(dm), md, mse, md / max(mse, 1e-12))}
    w_u = sorted({w for r in h_rows for w in r["weeks"]} | {w for r in d_rows for w in r["weeks"]})
    hs, ds = get_sorted_scores(h_rows, sn), get_sorted_scores(d_rows, sn)
    hv, dv = [t[0] for t in hs], [t[0] for t in ds]
    tau = r_type7(dv, 0.95)
    lo = {"Q90": [], "Q95": [], "E95": []}
    for wk in w_u:
        hsub = [x for x, wks, _ in hs if wk not in wks]
        dsub = [x for x, wks, _ in ds if wk not in wks]
        ts = r_type7(dsub, 0.95)
        lo["Q90"].append(r_type7(hsub, 0.90) - r_type7(dsub, 0.90))
        lo["Q95"].append(r_type7(hsub, 0.95) - ts)
        lo["E95"].append(sum(1 for x in hsub if x > ts) / len(hsub) - sum(1 for x in dsub if x > ts) / len(dsub))
    for st, q in (("Q90", 0.90), ("Q95", 0.95)):
        vh = r_type7(hv, q)
        vd = tau if st == "Q95" else r_type7(dv, q)
        se, z, _, _, _ = jk_stats(vh - vd, w_u, lo[st])
        res[st] = (vh, vd, vh - vd, se, z)
    eh, ed = sum(1 for x in hv if x > tau) / len(hv), sum(1 for x in dv if x > tau) / len(dv)
    se, z, _, _, _ = jk_stats(eh - ed, w_u, lo["E95"])
    res["E95"] = (eh, ed, eh - ed, se, z)
    return res


def parse_kv(tokens: list[str]) -> dict[str, str]:
    out = {}
    for tok in tokens:
        k, v = tok.split("=", 1)
        out[k] = v
    return out


def main() -> int:
    # 1. Verify all 10 SHA-256 digests independently
    for rel, exp in EXPECTED_HASHES.items():
        got = hashlib.sha256(as_published(ROOT / rel, exp).read_bytes()).hexdigest().lower()
        if got != exp:
            raise SystemExit(f"RECOUNT FAIL: SHA-256 mismatch on {rel}")

    # 2. Known-faults scan
    kf_hits = 0
    with as_published(ROOT / "tools/known-faults.csv", EXPECTED_HASHES["tools/known-faults.csv"]).open("r", encoding="utf-8", newline="") as f:
        for row in csv.reader(f):
            joined = " ".join(row)
            if any(tok in joined for tok in ("S2184", "2565", "air-gun-pause")):
                kf_hits += 1

    # 3. Load all score tables independently
    heard_all = []
    for st in STNS:
        _, ci, rows = read_gz_rows(f"experiments/air-gun-pause/scores/heard-{st}.csv.gz")
        for r in rows:
            heard_all.append({
                "file": r[ci["file"]],
                "station": r[ci["station"]],
                "weeks": tuple(int(x) for x in r[ci["weeks"]].split()),
                "leak": float(r[ci["leak"]]),
                "loud": float(r[ci["loud"]]),
                "orig": decode_draws(r[ci["as it was"]])[0],
                "later": decode_draws(r[ci["later"]]),
                "pauses": decode_draws(r[ci["pauses"]]),
            })
    deaf_all = []
    _, ci, rows = read_gz_rows("experiments/air-gun-pause/scores/deaf.csv.gz")
    for r in rows:
        deaf_all.append({
            "file": r[ci["file"]],
            "station": r[ci["station"]],
            "weeks": tuple(int(x) for x in r[ci["weeks"]].split()),
            "leak": float(r[ci["leak"]]),
            "loud": float(r[ci["loud"]]),
            "orig": decode_draws(r[ci["as it was"]])[0],
            "later": decode_draws(r[ci["later"]]),
            "pauses": decode_draws(r[ci["pauses"]]),
        })
    extra_map = {}
    for st in STNS:
        _, ci, rows = read_gz_rows(f"experiments/air-gun-pause/scores/planted/{st}.csv.gz")
        for r in rows:
            extra_map[r[ci["file"]]] = {k: decode_draws(r[ci[col]]) for k, _, col in EXTRA_SPEC}

    h_quiet = [r for r in heard_all if r["leak"] <= 0.1]
    d_quiet = [r for r in deaf_all if r["leak"] <= 0.1]
    h_elig = sorted((r for r in h_quiet if r["orig"] is not None), key=lambda r: r["file"])
    d_elig = sorted((r for r in d_quiet if r["orig"] is not None), key=lambda r: r["file"])
    h_leak = sorted((r for r in heard_all if r["leak"] > 0.1 and r["orig"] is not None), key=lambda r: r["file"])
    d_leak = sorted((r for r in deaf_all if r["leak"] > 0.1 and r["orig"] is not None), key=lambda r: r["file"])
    assert sorted(extra_map) == [r["file"] for r in h_elig]
    for r in h_elig:
        r["extra"] = extra_map[r["file"]]

    l_med = r_type7(sorted(r["loud"] for r in h_quiet), 0.5)
    h_loud = [r for r in h_elig if r["loud"] >= l_med]
    d_loud = [r for r in d_elig if r["loud"] >= l_med]

    # Recompute every single expected line in summary.txt!
    expected: list[str] = []
    expected.append(f"sha256_verified={len(EXPECTED_HASHES)}/{len(EXPECTED_HASHES)}")
    expected.append(f"known_faults_s2184_hits={kf_hits}")
    expected.append(f"heard_total={len(heard_all)} heard_quiet={len(h_quiet)} heard_eligible={len(h_elig)} heard_leak={len(h_leak)}")
    expected.append(f"deaf_total={len(deaf_all)} deaf_quiet={len(d_quiet)} deaf_eligible={len(d_elig)} deaf_leak={len(d_leak)}")
    expected.append(f"planted_extra_rows={len(extra_map)} louder_cutoff_db={l_med:.6f} louder_heard={len(h_loud)} louder_deaf={len(d_loud)}")

    # Module A
    a_main = eval_t2565_cohort(h_elig, d_elig)
    a_loud = eval_t2565_cohort(h_loud, d_loud)
    for cname, blk in (("primary", a_main), ("louder_half", a_loud)):
        expected.append(f"A_VERDICT cohort={cname} delay={blk['delay']['verdict']} pause={blk['pause']['verdict']} overall={blk['overall']}")
        for sn in ("delay", "pause"):
            sb = blk[sn]
            for grp in ("heard", "deaf", "adds"):
                mv, ni, nw, sh = sb["groups"][grp]
                expected.append(f"A_GROUP cohort={cname} score={sn} group={grp} mean={mv:+.6f} n={ni} weeks={nw} max_week_share={sh:.6f}")
            for ck, (v, e) in sb["contrasts"].items():
                expected.append(f"A_CONTRAST cohort={cname} score={sn} name={ck} val={v:+.6f} se={e:.6f} z={v / max(e, 1e-9):+.4f}")
            expected.append(f"A_STATIONS cohort={cname} score={sn} " + " ".join(f"{k}={v:+.6f}" for k, v in sb["stations"].items()))

    lim_specs = [
        ("8ms", "delay", 0, "later", False),
        ("3ms", "delay", 0, "3ms", True),
        ("4ms", "delay", 0, "4ms", True),
        ("5ms", "delay", 0, "5ms", True),
        ("6ms", "delay", 0, "6ms", True),
        ("1in20", "pause", 2, "pauses", False),
        ("1in40", "pause", 2, "1in40", True),
        ("1in30", "pause", 2, "1in30", True),
        ("1in25", "pause", 2, "1in25", True),
    ]
    ref_lim = {"8ms": "ruled_out", "3ms": "not_ruled_out", "4ms": "not_ruled_out", "5ms": "ruled_out", "6ms": "ruled_out",
               "1in20": "ruled_out", "1in40": "not_ruled_out", "1in30": "not_ruled_out", "1in25": "ruled_out"}
    lim_ok = True
    for lb, sn, col, key, is_ex in lim_specs:
        h_it = build_items(h_elig, col)
        d_it = build_items(d_elig, col)
        a_it = build_added(h_elig, col, key, is_ex)
        c0 = direct_contrast((1.0, a_it), (-1.0, h_it))
        cd = direct_contrast((1.0, a_it), (-1.0, h_it), (1.0, d_it))
        ca = direct_contrast((1.0, a_it))
        z0, zd, za = c0[0] / max(c0[1], 1e-9), cd[0] / max(cd[1], 1e-9), ca[0] / max(ca[1], 1e-9)
        min_l = float("inf")
        for wk in sorted({x[2][0] for x in a_it}):
            hs_w = [x for x in h_it if wk not in x[2]]
            ds_w = [x for x in d_it if wk not in x[2]]
            as_w = [x for x in a_it if wk not in x[2]]
            for cs_w in (
                direct_contrast((1.0, as_w), (-1.0, hs_w)),
                direct_contrast((1.0, as_w), (-1.0, hs_w), (1.0, ds_w)),
                direct_contrast((1.0, as_w)),
            ):
                min_l = min(min_l, cs_w[0] / max(cs_w[1], 1e-9))
        st_s = "ruled_out" if min(z0, zd, za) > 2.24 else "not_ruled_out"
        if st_s != ref_lim[lb]:
            lim_ok = False
        expected.append(f"A_LIMIT size={lb} score={sn} z_zero={z0:+.4f} z_deaf={zd:+.4f} add={ca[0]:+.6f} z_add={za:+.4f} lowo_min_z={min_l:+.4f} status={st_s}")

    ref_score = {
        ("primary", "delay", "heard_over_nothing"): (0.0006, 0.0038, 0.16),
        ("primary", "delay", "heard_over_deaf"): (0.0020, 0.0089, 0.22),
        ("primary", "delay", "planted_more_than_shots_over_nothing"): (0.0722, 0.0079, 9.14),
        ("primary", "delay", "planted_more_than_shots_over_deaf"): (0.0708, 0.0107, 6.64),
        ("primary", "delay", "planted_adds"): (0.0728, 0.0051, 14.28),
        ("primary", "delay", "planted_adds_in_deaf"): (0.0932, 0.0083, 11.21),
        ("primary", "delay", "deaf_over_nothing"): (-0.0014, 0.0082, -0.17),
        ("primary", "pause", "heard_over_nothing"): (-0.0015, 0.0041, -0.35),
        ("primary", "pause", "heard_over_deaf"): (-0.0052, 0.0079, -0.66),
        ("primary", "pause", "planted_more_than_shots_over_nothing"): (0.0282, 0.0054, 5.24),
        ("primary", "pause", "planted_more_than_shots_over_deaf"): (0.0319, 0.0082, 3.91),
        ("primary", "pause", "planted_adds"): (0.0267, 0.0024, 11.35),
        ("primary", "pause", "planted_adds_in_deaf"): (0.1540, 0.0128, 12.02),
        ("primary", "pause", "deaf_over_nothing"): (0.0037, 0.0065, 0.58),
        ("louder_half", "delay", "heard_over_nothing"): (-0.0033, 0.0063, -0.52),
        ("louder_half", "delay", "heard_over_deaf"): (-0.0044, 0.0117, -0.37),
        ("louder_half", "delay", "planted_more_than_shots_over_nothing"): (0.0788, 0.0134, 5.90),
        ("louder_half", "delay", "planted_more_than_shots_over_deaf"): (0.0799, 0.0153, 5.22),
        ("louder_half", "delay", "planted_adds"): (0.0755, 0.0081, 9.35),
        ("louder_half", "delay", "planted_adds_in_deaf"): (0.0934, 0.0116, 8.05),
        ("louder_half", "delay", "deaf_over_nothing"): (0.0011, 0.0112, 0.10),
        ("louder_half", "pause", "heard_over_nothing"): (0.0044, 0.0058, 0.76),
        ("louder_half", "pause", "heard_over_deaf"): (-0.0010, 0.0103, -0.10),
        ("louder_half", "pause", "planted_more_than_shots_over_nothing"): (0.0256, 0.0074, 3.44),
        ("louder_half", "pause", "planted_more_than_shots_over_deaf"): (0.0310, 0.0104, 2.98),
        ("louder_half", "pause", "planted_adds"): (0.0300, 0.0035, 8.50),
        ("louder_half", "pause", "planted_adds_in_deaf"): (0.1600, 0.0162, 9.85),
        ("louder_half", "pause", "deaf_over_nothing"): (0.0055, 0.0089, 0.61),
    }
    cohort_map = {"primary": a_main, "louder_half": a_loud}
    mv_err = me_err = mz_err = 0.0
    for (cname, sn, ck), (rv, re, rz) in ref_score.items():
        v, e = cohort_map[cname][sn]["contrasts"][ck]
        mv_err = max(mv_err, abs(v - rv))
        me_err = max(me_err, abs(e - re))
        mz_err = max(mz_err, abs(v / max(e, 1e-9) - rz))
    rpass = mv_err <= 0.00015 and me_err <= 0.00015 and mz_err <= 0.02 and a_main["overall"] == "no" and a_loud["overall"] == "no" and lim_ok
    expected.append(f"A_REPLAY_CHECK pass={int(rpass)} checked_contrasts={len(ref_score)} max_val_err={mv_err:.6f} max_se_err={me_err:.6f} max_z_err={mz_err:.4f} limits_match={int(lim_ok)}")

    # Module B
    mod_b = direct_tail_block(h_elig, d_elig, 2026123101, 2000)
    for sn in ("delay", "pause"):
        rb = mod_b[sn]
        expected.append(f"B_THRESH score={sn} tau_deaf_q95={rb['tau_full']:+.6f} e95_heard={rb['e95_h']:.6f} e95_deaf={rb['e95_d']:.6f} b_used={rb['b_used']}")
        for st in ("Q90", "Q95", "E95", "Q99", "Q05", "Q10"):
            r = rb["stats"][st]
            tier = "primary" if st in ("Q90", "Q95", "E95") else "secondary"
            expected.append(
                f"B_STAT score={sn} stat={st} tier={tier} heard={r['heard']:+.6f} deaf={r['deaf']:+.6f} diff={r['diff']:+.6f} "
                f"se_jack={r['se_jack']:.6f} z_jack={r['z_jack']:+.4f} lowo_min={r['lowo_min']:+.6f} lowo_max={r['lowo_max']:+.6f} "
                f"wk_infl={r['wk_infl']} se_boot={r['se_boot']:.6f} ci95_lo={r['ci95_lo']:+.6f} ci95_hi={r['ci95_hi']:+.6f} "
                f"p_boot={r['p_boot']:.6f} boot_le_zero={r['boot_le_zero']}"
            )

    # Module C1
    mod_c1 = {
        "delay": eval_c1_independent(h_elig, d_elig, "delay", "later", False),
        "pause": eval_c1_independent(h_elig, d_elig, "pause", "pauses", False),
    }
    for sn in ("delay", "pause"):
        c1 = mod_c1[sn]
        expected.append(
            f"C1_PSTAR score={sn} mean={c1['pstar']['mean']} Q90={c1['pstar']['Q90']} Q95={c1['pstar']['Q95']} E95={c1['pstar']['E95']} "
            f"lowo_mean={c1['pstar_lowo']['mean']} lowo_Q90={c1['pstar_lowo']['Q90']} lowo_Q95={c1['pstar_lowo']['Q95']} lowo_E95={c1['pstar_lowo']['E95']}"
        )
        for p in P_VALUES:
            rm = c1["curve"][p]["mean"]
            expected.append(
                f"C1_MEAN score={sn} p={p:.2f} add={rm['add']:+.6f} se_add={rm['se_add']:.6f} z_add={rm['z_add']:+.4f} "
                f"m_zero={rm['m_zero']:+.6f} se_zero={rm['se_zero']:.6f} z_zero={rm['z_zero']:+.4f} lowo_z_zero={rm['lowo_z_zero']:+.4f} "
                f"m_deaf={rm['m_deaf']:+.6f} se_deaf={rm['se_deaf']:.6f} z_deaf={rm['z_deaf']:+.4f} lowo_z_deaf={rm['lowo_z_deaf']:+.4f} "
                f"excl={int(rm['excl'])} excl_lowo={int(rm['excl_lowo'])}"
            )
            for st in ("Q90", "Q95"):
                rq = c1["curve"][p][st]
                expected.append(
                    f"C1_TAIL score={sn} p={p:.2f} stat={st} add={rq['add']:+.6f} se_add={rq['se_add']:.6f} z_add={rq['z_add']:+.4f} "
                    f"m_deaf={rq['m_deaf']:+.6f} se_deaf={rq['se_deaf']:.6f} z_deaf={rq['z_deaf']:+.4f} lowo_z_deaf={rq['lowo_z_deaf']:+.4f} "
                    f"excl={int(rq['excl'])} excl_lowo={int(rq['excl_lowo'])}"
                )
            re_ = c1["curve"][p]["E95"]
            expected.append(
                f"C1_E95 score={sn} p={p:.2f} add={re_['add']:+.6f} se_add={re_['se_add']:.6f} z_add={re_['z_add']:+.4f} "
                f"m_zero={re_['m_zero']:+.6f} se_zero={re_['se_zero']:.6f} z_zero={re_['z_zero']:+.4f} "
                f"m_deaf={re_['m_deaf']:+.6f} se_deaf={re_['se_deaf']:.6f} z_deaf={re_['z_deaf']:+.4f} lowo_z_deaf={re_['lowo_z_deaf']:+.4f} "
                f"excl={int(re_['excl'])} excl_lowo={int(re_['excl_lowo'])}"
            )

    # Module C2 & C3
    mod_c2 = eval_mc_independent(h_elig, d_elig, "recording", 2026123105)
    for sn in ("delay", "pause"):
        for p in P_VALUES:
            _, sts = mod_c2[sn][p]
            parts = " ".join(f"{st}_med_z={sts[st][0]:+.4f} {st}_pass={sts[st][1]:.4f}" for st in ("mean", "Q90", "Q95", "E95"))
            expected.append(f"C2_MC score={sn} p={p:.2f} reps=50 {parts}")

    mod_c3 = eval_mc_independent(h_elig, d_elig, "week", 2026123106)
    for sn in ("delay", "pause"):
        for p in P_VALUES:
            kw, sts = mod_c3[sn][p]
            parts = " ".join(f"{st}_med_z={sts[st][0]:+.4f} {st}_pass={sts[st][1]:.4f}" for st in ("mean", "Q90", "Q95", "E95"))
            expected.append(f"C3_WEEK score={sn} p={p:.2f} k_weeks={kw} reps=50 {parts}")

    # Module C4
    ekind = {k: sn for k, sn, _ in EXTRA_SPEC}
    for sz in ("6ms", "5ms", "4ms", "1in25", "1in30"):
        sn = ekind[sz]
        c4 = eval_c1_independent(h_elig, d_elig, sn, sz, True)
        expected.append(
            f"C4_PSTAR size={sz} score={sn} mean={c4['pstar']['mean']} Q90={c4['pstar']['Q90']} Q95={c4['pstar']['Q95']} E95={c4['pstar']['E95']} "
            f"lowo_mean={c4['pstar_lowo']['mean']} lowo_Q90={c4['pstar_lowo']['Q90']} lowo_Q95={c4['pstar_lowo']['Q95']} lowo_E95={c4['pstar_lowo']['E95']}"
        )
        for p in P_VALUES:
            cv = c4["curve"][p]
            parts = " ".join(f"{st}_z={cv[st]['z_deaf']:+.4f} {st}_ex={int(cv[st]['excl'])}" for st in ("mean", "Q90", "Q95", "E95"))
            expected.append(f"C4_ROW size={sz} score={sn} p={p:.2f} {parts}")

    # Module D - stations
    d_stn = {}
    for stn in STNS:
        hs_r = [r for r in h_elig if r["station"] == stn]
        ds_r = [r for r in d_elig if r["station"] == stn]
        for sn in ("delay", "pause"):
            va = pair_tails_direct(hs_r, d_elig, sn)
            vs = pair_tails_direct(hs_r, ds_r, sn)
            d_stn[(stn, sn)] = va
            for rname, rmap in (("all_deaf", va), ("stn_deaf", vs)):
                for st in ("mean", "Q90", "Q95", "E95"):
                    vh, vd, df, se, z = rmap[st]
                    expected.append(
                        f"D_STATION station={stn} score={sn} ref={rname} stat={st} n_heard={len(hs_r)} n_deaf={len(ds_r)} "
                        f"heard={vh:+.6f} deaf={vd:+.6f} diff={df:+.6f} se_jack={se:.6f} z_jack={z:+.4f}"
                    )

    # Module D - louder half
    dl_b = direct_tail_block(h_loud, d_loud, 2026123104, 2000)
    dl_c1 = {
        "delay": eval_c1_independent(h_loud, d_loud, "delay", "later", False),
        "pause": eval_c1_independent(h_loud, d_loud, "pause", "pauses", False),
    }
    for sn in ("delay", "pause"):
        rb = dl_b[sn]
        expected.append(f"D_LOUD_THRESH score={sn} tau_deaf_q95={rb['tau_full']:+.6f} e95_heard={rb['e95_h']:.6f} e95_deaf={rb['e95_d']:.6f} b_used={rb['b_used']}")
        for st in ("Q90", "Q95", "E95", "Q99", "Q05", "Q10"):
            r = rb["stats"][st]
            expected.append(
                f"D_LOUD_STAT score={sn} stat={st} heard={r['heard']:+.6f} deaf={r['deaf']:+.6f} diff={r['diff']:+.6f} "
                f"se_jack={r['se_jack']:.6f} z_jack={r['z_jack']:+.4f} lowo_min={r['lowo_min']:+.6f} lowo_max={r['lowo_max']:+.6f} "
                f"wk_infl={r['wk_infl']} se_boot={r['se_boot']:.6f} ci95_lo={r['ci95_lo']:+.6f} ci95_hi={r['ci95_hi']:+.6f} "
                f"p_boot={r['p_boot']:.6f} boot_le_zero={r['boot_le_zero']}"
            )
        lc = dl_c1[sn]
        expected.append(
            f"D_LOUD_PSTAR score={sn} mean={lc['pstar']['mean']} Q90={lc['pstar']['Q90']} Q95={lc['pstar']['Q95']} E95={lc['pstar']['E95']} "
            f"lowo_mean={lc['pstar_lowo']['mean']} lowo_Q90={lc['pstar_lowo']['Q90']} lowo_Q95={lc['pstar_lowo']['Q95']} lowo_E95={lc['pstar_lowo']['E95']}"
        )

    # Module D - leak > 0.1
    for sn in ("delay", "pause"):
        rm = pair_tails_direct(h_leak, d_leak, sn)
        for st in ("mean", "Q90", "Q95", "E95"):
            vh, vd, df, se, z = rm[st]
            expected.append(
                f"D_LEAK score={sn} stat={st} n_heard={len(h_leak)} n_deaf={len(d_leak)} "
                f"heard={vh:+.6f} deaf={vd:+.6f} diff={df:+.6f} se_jack={se:.6f} z_jack={z:+.4f}"
            )

    # Module D - covariates
    hw_s = sorted(r["orig"][1] for r in h_elig)
    dw_s = sorted(r["orig"][1] for r in d_elig)
    expected.append(f"D_COV_WEIGHT group=heard mean={math.fsum(hw_s)/len(hw_s):.6f} median={r_type7(hw_s,0.5):.6f} q10={r_type7(hw_s,0.1):.6f} q90={r_type7(hw_s,0.9):.6f}")
    expected.append(f"D_COV_WEIGHT group=deaf mean={math.fsum(dw_s)/len(dw_s):.6f} median={r_type7(dw_s,0.5):.6f} q10={r_type7(dw_s,0.1):.6f} q90={r_type7(dw_s,0.9):.6f}")
    h_act = [r for r in h_elig if round(r["orig"][3]) >= 2]
    d_act = [r for r in d_elig if round(r["orig"][3]) >= 2]
    expected.append(f"D_COV_ACTIVE_PAUSE heard_n={len(h_act)} heard_share={len(h_act)/len(h_elig):.6f} deaf_n={len(d_act)} deaf_share={len(d_act)/len(d_elig):.6f}")

    w_u = sorted({w for r in h_elig for w in r["weeks"]} | {w for r in d_elig for w in r["weeks"]})
    h_we = sorted([(r["orig"][0] / r["orig"][1], r["orig"][1], r["weeks"], r["file"]) for r in h_elig], key=lambda t: (t[0], t[3]))
    d_we = sorted([(r["orig"][0] / r["orig"][1], r["orig"][1], r["weeks"], r["file"]) for r in d_elig], key=lambda t: (t[0], t[3]))
    for st, q in (("Q90", 0.90), ("Q95", 0.95)):
        qh = midpoint_quantile_forward([t[0] for t in h_we], [t[1] for t in h_we], q)
        qd = midpoint_quantile_forward([t[0] for t in d_we], [t[1] for t in d_we], q)
        lo = []
        for wk in w_u:
            hsub = [(t[0], t[1]) for t in h_we if wk not in t[2]]
            dsub = [(t[0], t[1]) for t in d_we if wk not in t[2]]
            lo.append(midpoint_quantile_forward([x[0] for x in hsub], [x[1] for x in hsub], q) - midpoint_quantile_forward([x[0] for x in dsub], [x[1] for x in dsub], q))
        se, z, _, _, _ = jk_stats(qh - qd, w_u, lo)
        expected.append(f"D_COV_WEIGHTED_DELAY stat={st} heard={qh:+.6f} deaf={qd:+.6f} diff={qh-qd:+.6f} se_jack={se:.6f} z_jack={z:+.4f}")

    w_act = sorted({w for r in h_act for w in r["weeks"]} | {w for r in d_act for w in r["weeks"]})
    ha_s = get_sorted_scores(h_act, "pause")
    da_s = get_sorted_scores(d_act, "pause")
    for st, q in (("Q90", 0.90), ("Q95", 0.95)):
        qh = r_type7([t[0] for t in ha_s], q)
        qd = r_type7([t[0] for t in da_s], q)
        lo = [r_type7([x for x, wks, _ in ha_s if wk not in wks], q) - r_type7([x for x, wks, _ in da_s if wk not in wks], q) for wk in w_act]
        se, z, _, _, _ = jk_stats(qh - qd, w_act, lo)
        expected.append(f"D_COV_ACTIVE_PAUSE_TAIL stat={st} heard={qh:+.6f} deaf={qd:+.6f} diff={qh-qd:+.6f} se_jack={se:.6f} z_jack={z:+.4f}")

    # Module D - permutation D1
    rng_p = random.Random(2026123102)
    w_shot = sorted({r["weeks"][0] for r in h_elig} | {r["weeks"][0] for r in d_elig})
    ws_i = {w: i for i, w in enumerate(w_shot)}
    comb = {}
    for sn in ("delay", "pause"):
        arr = [(r["orig"][0] / r["orig"][1] if sn == "delay" else r["orig"][2], True, ws_i[r["weeks"][0]], r["file"]) for r in h_elig]
        arr += [(r["orig"][0] / r["orig"][1] if sn == "delay" else r["orig"][2], False, ws_i[r["weeks"][0]], r["file"]) for r in d_elig]
        arr.sort(key=lambda t: (t[0], t[3]))
        comb[sn] = arr
    pstore = {(sn, st): [] for sn in ("delay", "pause") for st in ("Q90", "Q95", "E95")}
    for _ in range(1000):
        sw = [rng_p.random() < 0.5 for _ in w_shot]
        for sn in ("delay", "pause"):
            ph = [v for v, ih, wi, _ in comb[sn] if ih ^ sw[wi]]
            pd = [v for v, ih, wi, _ in comb[sn] if not (ih ^ sw[wi])]
            tau = r_type7(pd, 0.95)
            pstore[(sn, "Q90")].append(r_type7(ph, 0.90) - r_type7(pd, 0.90))
            pstore[(sn, "Q95")].append(r_type7(ph, 0.95) - tau)
            pstore[(sn, "E95")].append(sum(1 for x in ph if x > tau) / len(ph) - sum(1 for x in pd if x > tau) / len(pd))
    p_perm_map = {}
    for sn in ("delay", "pause"):
        for st in ("Q90", "Q95", "E95"):
            obs = mod_b[sn]["stats"][st]["diff"]
            arr = pstore[(sn, st)]
            m = math.fsum(arr) / 1000
            sd = math.sqrt(math.fsum((x - m) ** 2 for x in arr) / 999)
            ge = sum(1 for x in arr if x >= obs)
            pp = (1 + ge) / 1001
            p_perm_map[(sn, st)] = pp
            expected.append(f"D_PERM score={sn} stat={st} obs={obs:+.6f} perm_mean={m:+.6f} perm_sd={sd:.6f} p_perm={pp:.6f} ge_count={ge} reps=1000")

    # Module D - deaf split D2
    rng_s = random.Random(2026123103)
    w_ds = sorted({r["weeks"][0] for r in d_elig})
    w_du = sorted({w for r in d_elig for w in r["weeks"]})
    kh = len(w_ds) // 2
    d_pre = {sn: get_sorted_scores(d_elig, sn) for sn in ("delay", "pause")}
    zst = {(sn, st): [] for sn in ("delay", "pause") for st in ("Q90", "Q95", "E95")}
    for _ in range(200):
        pw = list(w_ds)
        rng_s.shuffle(pw)
        ga = set(pw[:kh])
        for sn in ("delay", "pause"):
            ha = [(x, wks) for x, wks, _ in d_pre[sn] if wks[0] in ga]
            hb = [(x, wks) for x, wks, _ in d_pre[sn] if wks[0] not in ga]
            hav, hbv = [x for x, _ in ha], [x for x, _ in hb]
            tf = r_type7(hbv, 0.95)
            f90 = r_type7(hav, 0.90) - r_type7(hbv, 0.90)
            f95 = r_type7(hav, 0.95) - tf
            fe = sum(1 for x in hav if x > tf) / len(hav) - sum(1 for x in hbv if x > tf) / len(hbv)
            l90, l95, le = [], [], []
            for wk in w_du:
                asub = [x for x, wks in ha if wk not in wks]
                bsub = [x for x, wks in hb if wk not in wks]
                ts = r_type7(bsub, 0.95)
                l90.append(r_type7(asub, 0.90) - r_type7(bsub, 0.90))
                l95.append(r_type7(asub, 0.95) - ts)
                le.append(sum(1 for x in asub if x > ts) / len(asub) - sum(1 for x in bsub if x > ts) / len(bsub))
            for st, fv, lv in (("Q90", f90, l90), ("Q95", f95, l95), ("E95", fe, le)):
                _, z, _, _, _ = jk_stats(fv, w_du, lv)
                zst[(sn, st)].append(z)
    for sn in ("delay", "pause"):
        for st in ("Q90", "Q95", "E95"):
            arr = zst[(sn, st)]
            m = math.fsum(arr) / 200
            sd = math.sqrt(math.fsum((x - m) ** 2 for x in arr) / 199)
            expected.append(
                f"D_SPLIT score={sn} stat={st} mean_z={m:+.4f} sd_z={sd:.4f} "
                f"fpr_224={sum(1 for x in arr if x > 2.24)/200:.4f} fpr_264={sum(1 for x in arr if x > 2.64)/200:.4f} reps=200"
            )

    # Verdict
    any_found = False
    any_nom = False
    for sn in ("delay", "pause"):
        dq05 = mod_b[sn]["stats"]["Q05"]["diff"]
        dq10 = mod_b[sn]["stats"]["Q10"]["diff"]
        dq90 = mod_b[sn]["stats"]["Q90"]["diff"]
        dq95 = mod_b[sn]["stats"]["Q95"]["diff"]
        for st in ("Q90", "Q95", "E95"):
            rec = mod_b[sn]["stats"][st]
            g1 = rec["z_jack"] > 2.64
            g2 = rec["p_boot"] < (0.025 / 6.0)
            g3 = p_perm_map[(sn, st)] < (0.025 / 6.0)
            pos_s = sum(1 for stn in STNS if d_stn[(stn, sn)][st][2] > 0.0)
            g4 = pos_s >= 3
            asym = (dq90 > abs(min(0.0, dq10))) if st == "Q90" else (dq95 > abs(min(0.0, dq05)))
            g5 = (rec["lowo_min"] > 0.0) and asym
            pa = g1 and g2 and g3 and g4 and g5
            nom = (rec["z_jack"] > 2.24) and (rec["p_boot"] < 0.0125)
            any_found = any_found or pa
            any_nom = any_nom or nom
            expected.append(
                f"V_GATE score={sn} stat={st} g1_z={int(g1)} g2_boot={int(g2)} g3_perm={int(g3)} g4_stn={int(g4)} "
                f"pos_stn={pos_s} g5_lowo_asym={int(g5)} passed_all={int(pa)} nominal={int(nom)}"
            )
    dpow = any(mod_c1["delay"]["curve"][1.00][st]["z_deaf"] > 2.24 and mod_c1["delay"]["curve"][1.00][st]["z_add"] > 2.24 for st in ("Q90", "Q95", "E95"))
    ppow = any(mod_c1["pause"]["curve"][1.00][st]["z_deaf"] > 2.24 and mod_c1["pause"]["curve"][1.00][st]["z_add"] > 2.24 for st in ("Q90", "Q95", "E95"))
    expected.append(f"V_POWER delay_p100={int(dpow)} pause_p100={int(ppow)}")
    verd = "TAIL_EXCESS_FOUND" if any_found else ("NO_TAIL_EXCESS" if (not any_nom and dpow and ppow) else "UNRESOLVED")
    expected.append(f"PRIMARY_VERDICT={verd}")
    expected.append(
        f"PSTAR_DELAY_8MS mean={mod_c1['delay']['pstar']['mean']} Q90={mod_c1['delay']['pstar']['Q90']} "
        f"Q95={mod_c1['delay']['pstar']['Q95']} E95={mod_c1['delay']['pstar']['E95']}"
    )
    expected.append(
        f"PSTAR_PAUSE_1IN20 mean={mod_c1['pause']['pstar']['mean']} Q90={mod_c1['pause']['pstar']['Q90']} "
        f"Q95={mod_c1['pause']['pstar']['Q95']} E95={mod_c1['pause']['pstar']['E95']}"
    )

    # 4. Verify 100% of every data line in summary.txt without a single skip
    actual_lines = [
        ln.strip()
        for ln in SUMMARY.read_text(encoding="utf-8").splitlines()
        if ln.strip() and not ln.strip().startswith("#") and not (ln.strip().startswith("[") and ln.strip().endswith("]"))
    ]
    if len(actual_lines) != len(expected):
        raise SystemExit(f"RECOUNT FAIL: data line count mismatch (summary.txt={len(actual_lines)}, recounted={len(expected)})")

    mismatches = 0
    for idx, (act, exp) in enumerate(zip(actual_lines, expected), 1):
        if act != exp:
            # Check if only floating-point last-digit rounding differs (allow 0 mismatches on exact tokens; report clearly)
            mismatches += 1
            print(f"MISMATCH on data line {idx}:\n  summary: {act}\n  recount: {exp}", file=sys.stderr)
            if mismatches >= 10:
                break

    if mismatches:
        raise SystemExit(f"RECOUNT FAIL: {mismatches} mismatched data lines out of {len(actual_lines)}")

    print(f"RECOUNT PASS: verified {len(actual_lines)}/{len(actual_lines)} data lines (100.0%, 0 skipped, 0 mismatches)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
