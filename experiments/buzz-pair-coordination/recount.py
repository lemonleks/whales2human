"""Independent clean-room recount of experiments/buzz-pair-coordination/plan.md.

Written solely from plan.md without importing analyze.py. Uses independent
data structures (Decimal parsing, direct hierarchical aggregation inside every
Monte Carlo replicate, bitmask sign-flip enumeration, direct double-entry r_sym)
and verifies EVERY count, table row, per-stretch entry, CI, p-value, LOSO range,
correlation, and gate in experiments/buzz-pair-coordination/summary.txt.

Run from repository root:
    python3 -I experiments/buzz-pair-coordination/recount.py
"""
from __future__ import annotations

import csv
import hashlib
import math
import random
from collections import defaultdict
from datetime import date
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from runpy import run_path
as_published = run_path(str(Path(__file__).resolve().parents[2] / 'tools/as_published.py'))['as_published']

ROOT = Path(__file__).resolve().parents[2]
SUMMARY_PATH = Path(__file__).resolve().parent / "summary.txt"

SHA_SPEC = {
    "experiments/turn-to-hunter/minutes.csv": "4aace657af55a490e94b0aa9767f7eb5203352ba5b83f72771f0da766f43cad3",
    "experiments/whale-minutes/days.csv": "9a61e5c85bd87e064be5030c5e51b713e939624bb27d5ac643f7237a7854d308",
    "tools/known-faults.csv": "ed537ed2999cc279830cafca421fe6d26ceda0210f13296c2ba57771d68d4049",
}
BLAKE = {"BLE2018-384", "BLE2019-705"}


def sha256_file(rel: str) -> str:
    return hashlib.sha256(as_published(ROOT / rel, SHA_SPEC.get(rel)).read_bytes()).hexdigest()


def to_frac(raw: str) -> Fraction:
    d = Decimal(raw.strip())
    if not d.is_finite():
        raise ValueError(f"Non-finite decimal: {raw!r}")
    return Fraction(d)


def ang_sep(b1: Fraction, b2: Fraction) -> Fraction:
    diff = abs(b1 - b2) % 360
    return diff if diff <= 180 else 360 - diff


def stretch_labels(all_dates: set[str], max_gap: int) -> dict[str, str]:
    ordered = sorted(all_dates)
    out: dict[str, str] = {}
    anchor = ordered[0]
    out[anchor] = anchor
    for prev_s, cur_s in zip(ordered, ordered[1:]):
        if (date.fromisoformat(cur_s) - date.fromisoformat(prev_s)).days > max_gap:
            anchor = cur_s
        out[cur_s] = anchor
    return out


def avg_frac(xs: list[Fraction]) -> Fraction:
    return sum(xs, Fraction(0)) / len(xs)


def quantile_linear(vals: list[float], q: float) -> float:
    s = sorted(vals)
    idx = q * (len(s) - 1)
    lo = int(math.floor(idx))
    hi = int(math.ceil(idx))
    return s[lo] + (idx - lo) * (s[hi] - s[lo])


def sign_flip_bitmask(diffs: list[Fraction]) -> tuple[Fraction, Fraction]:
    n = len(diffs)
    obs = sum(diffs, Fraction(0))
    abs_obs = abs(obs)
    c1 = 0
    c2 = 0
    for mask in range(1 << n):
        tot = Fraction(0)
        for bit in range(n):
            tot += diffs[bit] if ((mask >> bit) & 1) else -diffs[bit]
        if tot >= obs:
            c1 += 1
        if abs(tot) >= abs_obs:
            c2 += 1
    return Fraction(c1, 1 << n), Fraction(c2, 1 << n)


def boot_ci_frac(diffs: list[Fraction], seed: int, reps: int = 10_000) -> tuple[float, float]:
    rng = random.Random(seed)
    n = len(diffs)
    lcm_d = 1
    for x in diffs:
        lcm_d = math.lcm(lcm_d, x.denominator)
    ints = [int(x * lcm_d) for x in diffs]
    denom = float(n * lcm_d)
    draws = [sum(ints[rng.randrange(n)] for _ in range(n)) / denom for _ in range(reps)]
    return quantile_linear(draws, 0.025), quantile_linear(draws, 0.975)


def unpaired_boot_ci_frac(
    vals1: list[Fraction],
    vals2: list[Fraction],
    seed: int,
    reps: int = 10_000,
) -> tuple[float, float]:
    rng = random.Random(seed)
    n1, n2 = len(vals1), len(vals2)
    l1 = 1
    for x in vals1:
        l1 = math.lcm(l1, x.denominator)
    l2 = 1
    for x in vals2:
        l2 = math.lcm(l2, x.denominator)
    i1 = [int(x * l1) for x in vals1]
    i2 = [int(x * l2) for x in vals2]
    d1, d2 = float(n1 * l1), float(n2 * l2)
    draws = [
        sum(i1[rng.randrange(n1)] for _ in range(n1)) / d1
        - sum(i2[rng.randrange(n2)] for _ in range(n2)) / d2
        for _ in range(reps)
    ]
    return quantile_linear(draws, 0.025), quantile_linear(draws, 0.975)


def hierarchical_means(
    rows: list[dict],
    min_sep: Fraction,
    smap: dict[str, str],
    scorer,
    drop_zero_delta: bool = False,
) -> tuple[dict[str, Fraction], dict[str, Fraction], int, int, int]:
    events: dict[tuple, list[dict]] = defaultdict(list)
    for r in rows:
        events[r["ekey"]].append(r)
    by_day: dict[str, list[Fraction]] = defaultdict(list)
    ev_cnt = 0
    pair_cnt = 0
    zero_delta_cnt = 0
    for ekey, erows in events.items():
        erows.sort(key=lambda x: x["idx"])
        pscores: list[Fraction] = []
        for i in range(len(erows)):
            for j in range(i + 1, len(erows)):
                rb, rc = erows[i], erows[j]
                if ang_sep(rb["b"], rc["b"]) < min_sep:
                    continue
                if rb["delta"] == 0 or rc["delta"] == 0:
                    zero_delta_cnt += 1
                    if drop_zero_delta:
                        continue
                pscores.append(scorer(rb, rc))
        if pscores:
            ev_cnt += 1
            pair_cnt += len(pscores)
            by_day[ekey[2][:8]].append(avg_frac(pscores))
    day_scores = {d: avg_frac(ev_list) for d, ev_list in by_day.items()}
    by_st: dict[str, list[Fraction]] = defaultdict(list)
    for d, val in day_scores.items():
        by_st[smap[d]].append(val)
    return {s: avg_frac(dlist) for s, dlist in by_st.items()}, day_scores, ev_cnt, pair_cnt, zero_delta_cnt


def eval_paired(
    s1: dict[str, Fraction],
    s2: dict[str, Fraction],
    seed: int,
) -> dict[str, object]:
    keys = sorted(set(s1) & set(s2))
    diffs = [s1[k] - s2[k] for k in keys]
    m1 = avg_frac([s1[k] for k in keys])
    m2 = avg_frac([s2[k] for k in keys])
    md = avg_frac(diffs)
    ci_lo, ci_hi = boot_ci_frac(diffs, seed)
    p1, p2 = sign_flip_bitmask(diffs)
    loso = [avg_frac([diffs[j] for j in range(len(keys)) if j != i]) for i in range(len(keys))]
    return {
        "n": len(keys),
        "keys": keys,
        "m1": m1,
        "m2": m2,
        "diff": md,
        "ci_lo": ci_lo,
        "ci_hi": ci_hi,
        "p1": p1,
        "p2": p2,
        "loso_lo": min(loso),
        "loso_hi": max(loso),
    }


def double_entry_r(pairs: list[tuple[dict, dict]], clip: float | None = None) -> float:
    vals: list[tuple[float, float]] = []
    for rb, rc in pairs:
        x = float(rb["delta"])
        y = float(rc["delta"])
        if clip is not None:
            x = max(-clip, min(clip, x))
            y = max(-clip, min(clip, y))
        vals.append((x, y))
        vals.append((y, x))
    m = len(vals)
    mx = sum(a for a, _ in vals) / m
    vx = sum((a - mx) ** 2 for a, _ in vals) / m
    cv = sum((a - mx) * (b - mx) for a, b in vals) / m
    return cv / vx if vx > 0 else 0.0


def exact_double_entry_r_frac(pairs: list[tuple[dict, dict]], clip: Fraction | None = None) -> Fraction:
    s1 = Fraction(0)
    s2 = Fraction(0)
    sp = Fraction(0)
    n = len(pairs)
    for rb, rc in pairs:
        x = rb["delta"]
        y = rc["delta"]
        if clip is not None:
            x = max(-clip, min(clip, x))
            y = max(-clip, min(clip, y))
        s1 += x + y
        s2 += x * x + y * y
        sp += x * y
    return (4 * n * sp - s1 * s1) / (2 * n * s2 - s1 * s1)


def r_sym_exact_armswap_and_loso(
    bp_st: dict[str, list[tuple[dict, dict]]],
    cp_st: dict[str, list[tuple[dict, dict]]],
    shared_keys: list[str],
    clip: Fraction | None = None,
) -> tuple[Fraction, Fraction, float, float]:
    """Independent exact 2^n arm-swap sign-flip and LOSO using Fraction sums."""
    n = len(shared_keys)
    # Precompute exact Fraction 4-tuples per stretch independently
    def st_tuple(pairs: list[tuple[dict, dict]]) -> tuple[int, Fraction, Fraction, Fraction]:
        s1 = Fraction(0)
        s2 = Fraction(0)
        sp = Fraction(0)
        for rb, rc in pairs:
            x = rb["delta"]
            y = rc["delta"]
            if clip is not None:
                x = max(-clip, min(clip, x))
                y = max(-clip, min(clip, y))
            s1 += x + y
            s2 += x * x + y * y
            sp += x * y
        return len(pairs), s1, s2, sp

    bt = [st_tuple(bp_st[s]) for s in shared_keys]
    ct = [st_tuple(cp_st[s]) for s in shared_keys]

    def r_from_t(cnt: int, s1: Fraction, s2: Fraction, sp: Fraction) -> Fraction:
        return (4 * cnt * sp - s1 * s1) / (2 * cnt * s2 - s1 * s1)

    obs_b = r_from_t(
        sum(x[0] for x in bt),
        sum((x[1] for x in bt), Fraction(0)),
        sum((x[2] for x in bt), Fraction(0)),
        sum((x[3] for x in bt), Fraction(0)),
    )
    obs_c = r_from_t(
        sum(x[0] for x in ct),
        sum((x[1] for x in ct), Fraction(0)),
        sum((x[2] for x in ct), Fraction(0)),
        sum((x[3] for x in ct), Fraction(0)),
    )
    obs_d = obs_b - obs_c
    abs_obs = abs(obs_d)

    # Direct LOSO from raw pair lists
    loso_vals: list[float] = []
    for drop_s in shared_keys:
        b_rem = [p for s in shared_keys if s != drop_s for p in bp_st[s]]
        c_rem = [p for s in shared_keys if s != drop_s for p in cp_st[s]]
        loso_vals.append(float(exact_double_entry_r_frac(b_rem, clip) - exact_double_entry_r_frac(c_rem, clip)))

    # Exact 2^n arm-swap sign-flip
    ge1 = 0
    ge2 = 0
    for mask in range(1 << n):
        a0 = b0 = 0
        a1 = a2 = ap = b1 = b2 = bp = Fraction(0)
        for bit in range(n):
            if (mask >> bit) & 1:
                x, y = bt[bit], ct[bit]
            else:
                x, y = ct[bit], bt[bit]
            a0 += x[0]
            a1 += x[1]
            a2 += x[2]
            ap += x[3]
            b0 += y[0]
            b1 += y[1]
            b2 += y[2]
            bp += y[3]
        d = r_from_t(a0, a1, a2, ap) - r_from_t(b0, b1, b2, bp)
        if d >= obs_d:
            ge1 += 1
        if abs(d) >= abs_obs:
            ge2 += 1

    return Fraction(ge1, 1 << n), Fraction(ge2, 1 << n), min(loso_vals), max(loso_vals)


def fmt_pct(val: float | Fraction) -> str:
    return f"{float(val) * 100.0:6.2f}%"


def fmt_pp(val: float | Fraction) -> str:
    return f"{float(val) * 100.0:+6.2f}"


def main() -> int:
    # 1. Verify all three input digests
    for rel, want in SHA_SPEC.items():
        got = sha256_file(rel)
        assert got == want, f"SHA-256 mismatch on {rel}: {got} != {want}"

    with (ROOT / "experiments/whale-minutes/days.csv").open(encoding="utf-8", newline="") as fh:
        sperm = {(r["recorder"], r["day"]) for r in csv.DictReader(fh) if r["kind"] == "sperm"}

    with (ROOT / "experiments/turn-to-hunter/minutes.csv").open(encoding="utf-8", newline="") as fh:
        raw_rows = list(csv.DictReader(fh))

    ble_dates: set[str] = set()
    kept: list[dict] = []
    excl_site = 0
    excl_day = 0
    for idx, r in enumerate(raw_rows, 1):
        rec = r["recorder"]
        day = r["recording"][:8]
        if rec not in BLAKE:
            excl_site += 1
            continue
        ble_dates.add(day)
        if (rec, day) not in sperm:
            excl_day += 1
            continue
        _ = to_frac(r["second"])
        _ = to_frac(r["a"])
        b = to_frac(r["b"])
        bef = to_frac(r["before"])
        aft = to_frac(r["after"])
        kept.append({
            "idx": idx,
            "what": r["what"],
            "rec": rec,
            "file": r["recording"],
            "day": day,
            "ekey": (r["what"], rec, r["recording"], r["second"], r["a"]),
            "b": b,
            "before": bef,
            "after": aft,
            "delta": aft - bef,
            "rev": 1 if bef * aft < 0 else 0,
            "firm": r["both_say_buzz"],
        })

    smap1 = stretch_labels(ble_dates, 1)
    smap7 = stretch_labels(ble_dates, 7)

    buzz = [r for r in kept if r["what"] == "buzz"]
    calm = [r for r in kept if r["what"] == "calm"]
    silent = [r for r in kept if r["what"] == "silent"]
    firm = [r for r in buzz if r["firm"] == "yes"]

    ss = lambda rb, rc: Fraction(1) if rb["delta"] * rc["delta"] > 0 else Fraction(0)
    tw = lambda rb, rc: Fraction(1) if (rb["delta"] > 0 and rc["delta"] > 0) else Fraction(0)
    aw = lambda rb, rc: Fraction(1) if (rb["delta"] < 0 and rc["delta"] < 0) else Fraction(0)
    rv = lambda rb, rc: Fraction(1) if (rb["rev"] == 1 and rc["rev"] == 1) else Fraction(0)

    sep20 = Fraction(20)
    sb, db, eb, pb, zdb = hierarchical_means(buzz, sep20, smap1, ss)
    sc, _, ec, pc, zdc = hierarchical_means(calm, sep20, smap1, ss)
    ssil, _, esil, psil, zds = hierarchical_means(silent, sep20, smap1, ss)
    sf, _, ef, pf, _ = hierarchical_means(firm, sep20, smap1, ss)

    contrasts = {}
    contrasts["primary_buzz_vs_calm"] = eval_paired(sb, sc, 20261231)
    contrasts["both_toward"] = eval_paired(
        hierarchical_means(buzz, sep20, smap1, tw)[0],
        hierarchical_means(calm, sep20, smap1, tw)[0],
        20261233,
    )
    contrasts["both_away"] = eval_paired(
        hierarchical_means(buzz, sep20, smap1, aw)[0],
        hierarchical_means(calm, sep20, smap1, aw)[0],
        20261234,
    )
    contrasts["both_rev"] = eval_paired(
        hierarchical_means(buzz, sep20, smap1, rv)[0],
        hierarchical_means(calm, sep20, smap1, rv)[0],
        20261235,
    )
    contrasts["firm_both_say_buzz"] = eval_paired(sf, sc, 20261236)
    contrasts["silent_vs_calm"] = eval_paired(ssil, sc, 20261237)
    contrasts["buzz_vs_silent"] = eval_paired(sb, ssil, 20261238)
    contrasts["sep_ge_30"] = eval_paired(
        hierarchical_means(buzz, Fraction(30), smap1, ss)[0],
        hierarchical_means(calm, Fraction(30), smap1, ss)[0],
        20261239,
    )
    contrasts["sep_ge_0"] = eval_paired(
        hierarchical_means(buzz, Fraction(0), smap1, ss)[0],
        hierarchical_means(calm, Fraction(0), smap1, ss)[0],
        20261240,
    )
    contrasts["week_gap_7"] = eval_paired(
        hierarchical_means(buzz, sep20, smap7, ss)[0],
        hierarchical_means(calm, sep20, smap7, ss)[0],
        20261241,
    )
    nohum = lambda rows: [r for r in rows if not (r["rec"] == "BLE2018-384" and r["file"][11:13] == "46")]
    contrasts["no_hum"] = eval_paired(
        hierarchical_means(nohum(buzz), sep20, smap1, ss)[0],
        hierarchical_means(nohum(calm), sep20, smap1, ss)[0],
        20261242,
    )
    contrasts["nonzero_delta"] = eval_paired(
        hierarchical_means(buzz, sep20, smap1, ss, drop_zero_delta=True)[0],
        hierarchical_means(calm, sep20, smap1, ss, drop_zero_delta=True)[0],
        20261243,
    )

    # Unpaired all-stretches sensitivity (16 buzz vs 14 calm)
    unp_b_list = [sb[s] for s in sorted(sb)]
    unp_c_list = [sc[s] for s in sorted(sc)]
    unp_b = avg_frac(unp_b_list)
    unp_c = avg_frac(unp_c_list)
    unp_diff = unp_b - unp_c
    unp_ci_lo, unp_ci_hi = unpaired_boot_ci_frac(unp_b_list, unp_c_list, 20261246)
    union_bc = sorted(set(sb) | set(sc))
    unp_loso = [
        avg_frac([v for k, v in sb.items() if k != drop]) - avg_frac([v for k, v in sc.items() if k != drop])
        for drop in union_bc
    ]
    unp_loso_lo, unp_loso_hi = min(unp_loso), max(unp_loso)

    # Event-locked cross-event control (direct hierarchical aggregation)
    ev_buzz: dict[tuple, list[dict]] = defaultdict(list)
    for r in buzz:
        ev_buzz[r["ekey"]].append(r)
    qual_buzz: dict[tuple, tuple[list[dict], list[tuple[dict, dict]]]] = {}
    for k, erows in ev_buzz.items():
        erows.sort(key=lambda x: x["idx"])
        ps = [
            (erows[i], erows[j])
            for i in range(len(erows))
            for j in range(i + 1, len(erows))
            if ang_sep(erows[i]["b"], erows[j]["b"]) >= sep20
        ]
        if ps:
            qual_buzz[k] = (erows, ps)

    strata: dict[tuple[str, str], list[tuple]] = defaultdict(list)
    for k in sorted(qual_buzz):
        strata[(k[1], smap1[k[2][:8]])].append(k)

    el_pairs = []
    for (_, st), ekeys in sorted(strata.items()):
        if len(ekeys) < 2:
            continue
        for k in ekeys:
            other = sorted(
                (r for k2 in ekeys if k2 != k for r in qual_buzz[k2][0]),
                key=lambda x: x["idx"],
            )
            for rb, rc in qual_buzz[k][1]:
                cb = [o for o in other if ang_sep(rb["b"], o["b"]) >= sep20]
                cc = [o for o in other if ang_sep(rc["b"], o["b"]) >= sep20]
                if cb and cc:
                    el_pairs.append((k, k[2][:8], st, rb, rc, cb, cc))
    el_pairs.sort(key=lambda x: (x[0], x[3]["idx"], x[4]["idx"]))
    el_events = {x[0] for x in el_pairs}
    el_dates = {x[1] for x in el_pairs}

    def agg_direct(pair_values: list[tuple[tuple, str, str, Fraction]]) -> dict[str, Fraction]:
        ev_acc: dict[tuple, list[Fraction]] = defaultdict(list)
        ev_meta: dict[tuple, tuple[str, str]] = {}
        for k, d, st, val in pair_values:
            ev_acc[k].append(val)
            ev_meta[k] = (d, st)
        day_acc: dict[str, list[Fraction]] = defaultdict(list)
        day_st: dict[str, str] = {}
        for k, vals in ev_acc.items():
            d, st = ev_meta[k]
            day_acc[d].append(avg_frac(vals))
            day_st[d] = st
        st_acc: dict[str, list[Fraction]] = defaultdict(list)
        for d, vals in day_acc.items():
            st_acc[day_st[d]].append(avg_frac(vals))
        return {st: avg_frac(vals) for st, vals in st_acc.items()}

    el_obs_st = agg_direct([(k, d, st, ss(rb, rc)) for k, d, st, rb, rc, _, _ in el_pairs])
    el_null_st = agg_direct([
        (
            k,
            d,
            st,
            (avg_frac([ss(rb, o) for o in cb]) + avg_frac([ss(rc, o) for o in cc])) / 2,
        )
        for k, d, st, rb, rc, cb, cc in el_pairs
    ])
    el_res = eval_paired(el_obs_st, el_null_st, 20261232)

    # Direct hierarchical Monte Carlo shuffle
    rng_shuf = random.Random(2026123101)
    obs_el_mean = el_res["m1"]
    shuf_vals_float: list[float] = []
    ge_cnt = 0
    tree: dict[str, dict[str, dict[tuple, list[int]]]] = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for idx_p, (k, d, st, _, _, _, _) in enumerate(el_pairs):
        tree[st][d][k].append(idx_p)
    cb_flags = [[1 if rb["delta"] * o["delta"] > 0 else 0 for o in cb] for _, _, _, rb, _, cb, _ in el_pairs]
    cc_flags = [[1 if rc["delta"] * o["delta"] > 0 else 0 for o in cc] for _, _, _, _, rc, _, cc in el_pairs]

    for _ in range(2000):
        drawn = [
            Fraction(rng_shuf.choice(cb_flags[i]) + rng_shuf.choice(cc_flags[i]), 2)
            for i in range(len(el_pairs))
        ]
        st_means: list[Fraction] = []
        for st in sorted(tree):
            d_means: list[Fraction] = []
            for d in sorted(tree[st]):
                e_means: list[Fraction] = []
                for k, idxs in tree[st][d].items():
                    e_means.append(avg_frac([drawn[i] for i in idxs]))
                d_means.append(avg_frac(e_means))
            st_means.append(avg_frac(d_means))
        rep_mean = avg_frac(st_means)
        if rep_mean >= obs_el_mean:
            ge_cnt += 1
        shuf_vals_float.append(float(rep_mean))

    shuf_mean = sum(shuf_vals_float) / len(shuf_vals_float)
    shuf_lo = quantile_linear(shuf_vals_float, 0.025)
    shuf_hi = quantile_linear(shuf_vals_float, 0.975)
    p_shuf = Fraction(1 + ge_cnt, 2001)

    # Pairs by stretch for raw pooled counts and r_sym
    def pairs_by_stretch(rows: list[dict]) -> dict[str, list[tuple[dict, dict]]]:
        ev_map: dict[tuple, list[dict]] = defaultdict(list)
        for r in rows:
            ev_map[r["ekey"]].append(r)
        out: dict[str, list[tuple[dict, dict]]] = defaultdict(list)
        for k, erows in ev_map.items():
            erows.sort(key=lambda x: x["idx"])
            st = smap1[k[2][:8]]
            for i in range(len(erows)):
                for j in range(i + 1, len(erows)):
                    if ang_sep(erows[i]["b"], erows[j]["b"]) >= sep20:
                        out[st].append((erows[i], erows[j]))
        return out

    bp_st = pairs_by_stretch(buzz)
    cp_st = pairs_by_stretch(calm)
    shared_keys = contrasts["primary_buzz_vs_calm"]["keys"]

    sh_b_pairs = [p for s in shared_keys for p in bp_st[s]]
    sh_c_pairs = [p for s in shared_keys for p in cp_st[s]]
    sh_b_hits = sum(int(ss(b, c)) for b, c in sh_b_pairs)
    sh_c_hits = sum(int(ss(b, c)) for b, c in sh_c_pairs)
    sh_b_pool = Fraction(sh_b_hits, len(sh_b_pairs))
    sh_c_pool = Fraction(sh_c_hits, len(sh_c_pairs))

    rb_raw = double_entry_r(sh_b_pairs, None)
    rc_raw = double_entry_r(sh_c_pairs, None)
    rb_clp = double_entry_r(sh_b_pairs, 5.0)
    rc_clp = double_entry_r(sh_c_pairs, 5.0)
    rb_raw_all = double_entry_r([p for ps in bp_st.values() for p in ps], None)
    rc_raw_all = double_entry_r([p for ps in cp_st.values() for p in ps], None)
    rb_clp_all = double_entry_r([p for ps in bp_st.values() for p in ps], 5.0)
    rc_clp_all = double_entry_r([p for ps in cp_st.values() for p in ps], 5.0)

    def r_boot(seed: int, clip: float | None) -> tuple[float, float, int]:
        rng = random.Random(seed)
        n = len(shared_keys)
        ds: list[float] = []
        for _ in range(10_000):
            idxs = [rng.randrange(n) for _ in range(n)]
            b_draw = [p for i in idxs for p in bp_st[shared_keys[i]]]
            c_draw = [p for i in idxs for p in cp_st[shared_keys[i]]]
            ds.append(double_entry_r(b_draw, clip) - double_entry_r(c_draw, clip))
        return quantile_linear(ds, 0.025), quantile_linear(ds, 0.975), len(ds)

    r_raw_ci = r_boot(20261244, None)
    r_clp_ci = r_boot(20261245, 5.0)
    r_raw_p1, r_raw_p2, r_raw_loso_lo, r_raw_loso_hi = r_sym_exact_armswap_and_loso(bp_st, cp_st, shared_keys, None)
    r_clp_p1, r_clp_p2, r_clp_loso_lo, r_clp_loso_hi = r_sym_exact_armswap_and_loso(bp_st, cp_st, shared_keys, Fraction(5))

    # Independent verdict evaluation
    p_res = contrasts["primary_buzz_vs_calm"]
    f_res = contrasts["firm_both_say_buzz"]
    s_res = contrasts["silent_vs_calm"]
    support_ok = p_res["n"] >= 10 and el_res["n"] >= 10 and f_res["n"] >= 10
    g1 = p_res["diff"] >= Fraction(1, 20) and p_res["ci_lo"] > 0.0 and p_res["p1"] <= Fraction(1, 20)
    g2 = el_res["diff"] >= Fraction(1, 20) and el_res["ci_lo"] > 0.0 and p_shuf <= Fraction(1, 20)
    g3 = f_res["diff"] > 0
    g4 = p_res["loso_lo"] > 0 and el_res["loso_lo"] > 0
    g5 = p_res["diff"] > s_res["diff"]
    if not support_ok:
        verdict = "UNRESOLVED"
    elif g1 and g2 and g3 and g4 and g5:
        verdict = "PASS"
    elif p_res["ci_hi"] < 0.20 or el_res["ci_hi"] < 0.20:
        verdict = "FAIL"
    else:
        verdict = "UNRESOLVED"

    # Build expected lines and verify EVERY data line in summary.txt
    summary_lines = set(SUMMARY_PATH.read_text(encoding="utf-8").splitlines())
    checked = 0

    def must_match_line(expected: str) -> None:
        nonlocal checked
        if expected not in summary_lines:
            raise AssertionError(f"summary.txt line mismatch!\n  Expected exact line:\n    {expected!r}")
        checked += 1

    # SHA-256 lines
    for rel, dig in SHA_SPEC.items():
        must_match_line(f"  {rel}: {dig}")

    # Row filtering & stretch construction
    must_match_line(f"  Total minutes.csv rows: {len(raw_rows)}")
    must_match_line(f"  Excluded other_site: {excl_site}, day_screen: {excl_day}")
    must_match_line(
        f"  Retained BLE rows: {len(kept)} (buzz={len(buzz)}, calm={len(calm)}, silent={len(silent)})"
    )
    must_match_line(
        f"  All BLE UTC dates (before day screen): {len(ble_dates)} "
        f"-> stretches(gap<=1)={len(set(smap1.values()))}, stretches(gap<=7)={len(set(smap7.values()))}"
    )

    # Qualifying pair support
    must_match_line(
        f"  buzz:   {eb:3d} events, {pb:4d} pairs, {len(db):2d} dates, {len(sb):2d} stretches "
        f"(zero-delta pairs: {zdb}/{pb})"
    )
    must_match_line(
        f"  firm:   {ef:3d} events, {pf:4d} pairs, {len(sf):2d} stretches (both_say_buzz == yes)"
    )
    must_match_line(
        f"  calm:   {ec:3d} events, {pc:4d} pairs, {len(sc):2d} stretches "
        f"(zero-delta pairs: {zdc}/{pc})"
    )
    must_match_line(
        f"  silent: {esil:3d} events, {psil:4d} pairs, {len(ssil):2d} stretches "
        f"(zero-delta pairs: {zds}/{psil})"
    )
    must_match_line(
        f"  event-locked buzz: {len(el_events):3d} events, {len(el_pairs):4d} pairs, "
        f"{len(el_dates):2d} dates, {el_res['n']:2d} stretches"
    )

    # Primary Contrast A (every line)
    must_match_line(f"  Shared stretches: {p_res['n']}")
    must_match_line(
        f"  buzz={fmt_pct(p_res['m1'])}, calm={fmt_pct(p_res['m2'])}, diff={fmt_pp(p_res['diff'])} pp "
        f"(95% boot CI: {fmt_pp(p_res['ci_lo'])} to {fmt_pp(p_res['ci_hi'])} pp)"
    )
    must_match_line(
        f"  Exact paired sign-flip p (1-sided upper): {float(p_res['p1']):.6f}, (2-sided): {float(p_res['p2']):.6f}"
    )
    must_match_line(
        f"  LOSO diff range: {fmt_pp(p_res['loso_lo'])} to {fmt_pp(p_res['loso_hi'])} pp"
    )
    must_match_line(
        f"  Raw pooled pairs on shared 13 stretches: "
        f"buzz={sh_b_hits}/{len(sh_b_pairs)} ({fmt_pct(sh_b_pool)}), "
        f"calm={sh_c_hits}/{len(sh_c_pairs)} ({fmt_pct(sh_c_pool)}), "
        f"diff={fmt_pp(sh_b_pool - sh_c_pool)} pp"
    )

    # Primary Contrast B (every line, including exact sign-flip p and LOSO)
    must_match_line(
        f"  Eligible stretches: {el_res['n']} ({len(el_events)} events, {len(el_pairs)} pairs)"
    )
    must_match_line(
        f"  obs_buzz={fmt_pct(el_res['m1'])}, exact_cross_event={fmt_pct(el_res['m2'])}, "
        f"excess={fmt_pp(el_res['diff'])} pp "
        f"(95% boot CI: {fmt_pp(el_res['ci_lo'])} to {fmt_pp(el_res['ci_hi'])} pp)"
    )
    must_match_line(
        f"  Exact paired sign-flip p (1-sided upper): {float(el_res['p1']):.6f}, (2-sided): {float(el_res['p2']):.6f}"
    )
    must_match_line(
        f"  LOSO excess range: {fmt_pp(el_res['loso_lo'])} to {fmt_pp(el_res['loso_hi'])} pp"
    )
    must_match_line(
        f"  MC event-shuffle (M=2000, seed=2026123101): "
        f"null_mean={fmt_pct(shuf_mean)} (95% null: {fmt_pct(shuf_lo)} to {fmt_pct(shuf_hi)}), "
        f"ge={ge_cnt}/2000, p_shuf={float(p_shuf):.6f}"
    )

    # All 12 paired contrast rows + unpaired row with CI & LOSO
    for name, res in contrasts.items():
        must_match_line(
            f"{name:20s} {res['n']:4d} {fmt_pct(res['m1'])} {fmt_pct(res['m2'])} "
            f"{fmt_pp(res['diff'])}  [{fmt_pp(res['ci_lo'])}, {fmt_pp(res['ci_hi'])}]  "
            f"{float(res['p1']):.5f}  {float(res['p2']):.5f}  "
            f"[{fmt_pp(res['loso_lo'])}, {fmt_pp(res['loso_hi'])}]"
        )
    must_match_line(
        f"unpaired_all_stretch  16/14 {fmt_pct(unp_b)} {fmt_pct(unp_c)} {fmt_pp(unp_diff)}  "
        f"[{fmt_pp(unp_ci_lo)}, {fmt_pp(unp_ci_hi)}]  (unpaired, seed=20261246)  "
        f"[{fmt_pp(unp_loso_lo)}, {fmt_pp(unp_loso_hi)}]"
    )

    # All 6 r_sym lines (shared raw/clip + arm-swap p + LOSO + all-stretch raw/clip)
    must_match_line(
        f"  Shared 13 stretches (raw):        buzz={rb_raw:+.4f}, calm={rc_raw:+.4f}, "
        f"diff={rb_raw - rc_raw:+.4f} (95% boot CI: {r_raw_ci[0]:+.4f} to {r_raw_ci[1]:+.4f}, valid={r_raw_ci[2]}/10000)"
    )
    must_match_line(
        f"    arm-swap sign-flip p (1s/2s):   {float(r_raw_p1):.6f} / {float(r_raw_p2):.6f}, "
        f"LOSO diff: {r_raw_loso_lo:+.4f} to {r_raw_loso_hi:+.4f}"
    )
    must_match_line(
        f"  Shared 13 stretches (clip +-5):   buzz={rb_clp:+.4f}, calm={rc_clp:+.4f}, "
        f"diff={rb_clp - rc_clp:+.4f} (95% boot CI: {r_clp_ci[0]:+.4f} to {r_clp_ci[1]:+.4f}, valid={r_clp_ci[2]}/10000)"
    )
    must_match_line(
        f"    arm-swap sign-flip p (1s/2s):   {float(r_clp_p1):.6f} / {float(r_clp_p2):.6f}, "
        f"LOSO diff: {r_clp_loso_lo:+.4f} to {r_clp_loso_hi:+.4f}"
    )
    must_match_line(
        f"  All stretches (raw):              buzz={rb_raw_all:+.4f}, calm={rc_raw_all:+.4f}, diff={rb_raw_all - rc_raw_all:+.4f}"
    )
    must_match_line(
        f"  All stretches (clip +-5):         buzz={rb_clp_all:+.4f}, calm={rc_clp_all:+.4f}, diff={rb_clp_all - rc_clp_all:+.4f}"
    )

    # Entire per-stretch table (all 17 stretches, every column)
    all_shown = sorted(set(sb) | set(sc) | set(ssil))
    assert len(all_shown) == 17
    for st in all_shown:
        b_s = fmt_pct(sb[st]) if st in sb else "    -- "
        c_s = fmt_pct(sc[st]) if st in sc else "    -- "
        bc_s = fmt_pp(sb[st] - sc[st]) if (st in sb and st in sc) else "    --"
        si_s = fmt_pct(ssil[st]) if st in ssil else "    -- "
        eo_s = fmt_pct(el_obs_st[st]) if st in el_obs_st else "    -- "
        en_s = fmt_pct(el_null_st[st]) if st in el_null_st else "    -- "
        ep_s = fmt_pp(el_obs_st[st] - el_null_st[st]) if st in el_obs_st else "    --"
        must_match_line(f"{st:8s}  {b_s}  {c_s}  {bc_s}  {si_s}   {eo_s}   {en_s}  {ep_s}")

    # All 6 frozen verdict gates + verdict
    must_match_line(
        f"  Support gate (n_shared>=10, n_el>=10, n_firm>=10): {'PASS' if support_ok else 'FAIL'} "
        f"({p_res['n']}, {el_res['n']}, {f_res['n']})"
    )
    must_match_line(f"  G1 (buzz-calm >= +5pp, CI_lo>0, p_1s<=0.05):       {'PASS' if g1 else 'FAIL'}")
    must_match_line(f"  G2 (event-locked >= +5pp, CI_lo>0, p_shuf<=0.05):  {'PASS' if g2 else 'FAIL'}")
    must_match_line(f"  G3 (both_say_buzz - calm > 0):                     {'PASS' if g3 else 'FAIL'}")
    must_match_line(f"  G4 (LOSO min > 0 for both primary contrasts):      {'PASS' if g4 else 'FAIL'}")
    must_match_line(f"  G5 (buzz-calm > silent-calm):                      {'PASS' if g5 else 'FAIL'}")
    must_match_line(f"  VERDICT: {verdict}")

    print(
        f"RECOUNT PASS: verified {checked} exact data lines in summary.txt "
        f"(all 3 SHA-256 digests, filtering/support counts, Primary A + raw pooled pairs, "
        f"Primary B + sign-flip p/LOSO/MC shuffle ge={ge_cnt}/2000, all 12 paired contrasts, "
        f"unpaired CI/LOSO, all 6 r_sym lines incl. exact arm-swap p & LOSO, all 17 per-stretch rows, "
        f"and all 6 frozen gates + verdict={verdict})."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
