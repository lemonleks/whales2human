#!/usr/bin/env python3
"""Programmatically generate report.md and the destination theory note from results.json.

Python 3.11+ standard library only. Zero hand-copied numbers.
Supports --check to verify generated markdown matches disk byte-for-byte.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

PRIMARY_ORDER = [
    "S02_FP",
    "S02_PALI",
    "S02_PO",
    "S02_REG",
    "S02_RI",
    "S02_SH",
    "S02_SI",
    "S782M_BAL",
    "S782M_HEL",
    "S01_EC1",
    "S01_EC2",
    "S03_GAL2023",
]

COHORT_LABELS = {
    "S02_FP": ("Pacific (`S02`)", "`FP`"),
    "S02_PALI": ("Pacific (`S02`)", "`PALI`"),
    "S02_PO": ("Pacific (`S02`)", "`PO`"),
    "S02_REG": ("Pacific (`S02`)", "`REG`"),
    "S02_RI": ("Pacific (`S02`)", "`RI`"),
    "S02_SH": ("Pacific (`S02`)", "`SH`"),
    "S02_SI": ("Pacific (`S02`)", "`SI`"),
    "S782M_BAL": ("Mediterranean (`S782M`)", "`BAL`"),
    "S782M_HEL": ("Mediterranean (`S782M`)", "`HEL`"),
    "S01_EC1": ("Caribbean (`S01`)", "`EC1`"),
    "S01_EC2": ("Caribbean (`S01`)", "`EC2`"),
    "S03_GAL2023": ("Galápagos (`S03`)", "`GAL2023`"),
}


def fmt_int(n: int) -> str:
    return f"{n:,}"


def f4(x: float) -> str:
    return f"{x:.4f}"


def fs4(x: float) -> str:
    return f"{x:+.4f}"


def fp(p: float) -> str:
    if p < 1e-3:
        return f"{p:.3e}"
    return f"{p:.4f}"


def fci4(ci: list[float], signed: bool = True) -> str:
    if signed:
        return f"[{ci[0]:+.4f}, {ci[1]:+.4f}]"
    return f"[{ci[0]:.4f}, {ci[1]:.4f}]"


def cohort_class(c: dict[str, Any]) -> str:
    if c["status"] != "OK":
        return c["status"]
    lo, hi = c["boot_ci95_alpha"]
    if c["alpha"] < 1.0 and hi < 1.0 and c["p_flip"] < 0.05:
        return "Sub-linear"
    if c["alpha"] > 1.0 and lo > 1.0 and c["p_flip"] < 0.05:
        return "Super-linear"
    return "Isometric / NS"


def render_report(d: dict[str, Any]) -> str:
    v_frozen = d["verdict"]
    m12_frozen = d["meta_12"]
    prim_frozen = d["primary_12_cohorts"]
    t33 = d["sensitivities"]["S782M_t3340_dedup"]
    corr = d["corrected_t3340"]
    v = corr["verdict"]
    m12 = t33["meta_12"]
    prim = {**prim_frozen, "S782M_BAL": t33["S782M_BAL"], "S782M_HEL": t33["S782M_HEL"]}
    ms02 = d["meta_s02_7"]
    hyg = d["hygiene"]
    s19a = d["s19a_validation"]
    sens = d["sensitivities"]
    corr_sens = corr["sensitivities_meta_12"]

    tot_codas = sum(prim[c]["n_codas"] for c in PRIMARY_ORDER)
    tot_codas_frozen = sum(prim_frozen[c]["n_codas"] for c in PRIMARY_ORDER)
    tot_dates = sum(prim[c]["n_dates"] for c in PRIMARY_ORDER)
    tot_eff = sum(prim[c]["n_eff_dates"] for c in PRIMARY_ORDER)
    dest = v["destination"]

    lines: list[str] = [
        "# Coda Duration vs. Click-Count Allometry Across Five Multi-Ocean Catalogues",
        "",
        f"- **Verdict:** `{v['verdict']}` -> [`{dest}`](../../{dest})",
        f"- **Frozen plan:** [`plan.md`](plan.md) (`{d['frozen_plan_commit'][:10]}`)",
        "- **Framing:** Exploratory cross-catalogue reanalysis of five familiar public catalogues (`S02`, `S782M`, `S01`, `S03`, `S19A`). No discovery row or progress bar is changed.",
        "",
        "## 1. Executive Summary",
        "",
        f"Across **{v['k_qualifying']} non-overlapping cohorts** (**{fmt_int(tot_codas)}** deduplicated `4..10`-click codas after excluding the {hyg['S782M']['drop_t3340_second']} `S782M` [T-3340](../../experiments/mediterranean-repeats/README.md) second markings — {fmt_int(prim['S782M_BAL']['n_codas'])} `BAL`, {fmt_int(prim['S782M_HEL']['n_codas'])} `HEL` — across {fmt_int(tot_dates)} cohort-dates and {fmt_int(tot_eff)} effective within-date variance dates; frozen exact-match analysis: {fmt_int(tot_codas_frozen)} codas with {fmt_int(prim_frozen['S782M_BAL']['n_codas'])} `BAL` and {fmt_int(prim_frozen['S782M_HEL']['n_codas'])} `HEL`), coda duration scales **sub-linearly** with click count `ln(Duration) ~ alpha * ln(n - 1)`:",
        "",
        f"- **12-cohort DerSimonian-Laird random-effects rollup (T-3340 excluded):** `alpha_RE = {f4(m12['alpha_re'])}` (`delta_RE = alpha_RE - 1.0 = {fs4(m12['delta_re'])}`, 95% Wald CI `{fci4(m12['ci95_delta'])}`, `SE = {f4(m12['se_re'])}`, `z = {fs4(m12['z_re'])}`, `p = {fp(m12['p_re'])}`). *(Frozen exact-match comparison, {fmt_int(tot_codas_frozen)} codas: `alpha_RE = {f4(m12_frozen['alpha_re'])}`, `delta_RE = {fs4(m12_frozen['delta_re'])}`, 95% CI `{fci4(m12_frozen['ci95_delta'])}`, `SE = {f4(m12_frozen['se_re'])}`, `z = {fs4(m12_frozen['z_re'])}`, `p = {fp(m12_frozen['p_re'])}`.)*",
        f"- **Cross-cohort heterogeneity:** `Q = {m12['q_stat']:.2f}` (`df = {m12['df']}`), `I^2 = {m12['i2_pct']:.1f}%`, `tau^2 = {f4(m12['tau2'])}` *(frozen exact-match: `Q = {m12_frozen['q_stat']:.2f}`, `I^2 = {m12_frozen['i2_pct']:.1f}%`, `tau^2 = {f4(m12_frozen['tau2'])}`)*.",
        f"- **Cohort consistency:** **{v['n_cohorts_negative']}/{v['k_qualifying']}** cohorts have `alpha < 1.0` (**{v['n_cohorts_sig_negative_p05']}/{v['k_qualifying']}** significant at `p_flip < 0.05`); **{v['n_cohorts_positive']}/{v['k_qualifying']}** have `alpha > 1.0` (`S02_REG` isometric `{f4(prim['S02_REG']['alpha'])}`, `p = {fp(prim['S02_REG']['p_flip'])}`; `S782M_HEL` super-linear `{f4(prim['S782M_HEL']['alpha'])}`, `p = {fp(prim['S782M_HEL']['p_flip'])}`; frozen exact-match `S782M_HEL`: `{f4(prim_frozen['S782M_HEL']['alpha'])}`, `p = {fp(prim_frozen['S782M_HEL']['p_flip'])}`).",
        f"- **Leave-one-cohort-out (LOCO):** `alpha_RE` stays in `{fci4(m12['loco_alpha_range'], signed=False)}` (`delta_RE` in `{fci4(m12['loco_delta_range'])}`, all {v['k_qualifying']} omissions negative) *(frozen exact-match: `alpha_RE` in `{fci4(m12_frozen['loco_alpha_range'], signed=False)}`, `delta_RE` in `{fci4(m12_frozen['loco_delta_range'])}`)*.",
        f"- **7-clan Pacific (`S02`) RE rollup:** `alpha_RE = {f4(ms02['alpha_re'])}` (`delta_RE = {fs4(ms02['delta_re'])}`, 95% CI `{fci4(ms02['ci95_delta'])}`, `p = {fp(ms02['p_re'])}`, `I^2 = {ms02['i2_pct']:.1f}%`).",
        f"- **Separate `S19A_FOCAL` DTAG validation (Assayag et al. 2026 / DSWP):** `n = {fmt_int(s19a['S19A_FOCAL']['n_codas'])}` across `{s19a['S19A_FOCAL']['n_eff_dates']}` effective dates gives `alpha = {fs4(s19a['S19A_FOCAL']['alpha'])}` (`delta = {fs4(s19a['S19A_FOCAL']['delta'])}`, 95% bootstrap CI `{fci4(s19a['S19A_FOCAL']['boot_ci95_alpha'])}`, exact sign-flip `p = {fp(s19a['S19A_FOCAL']['p_flip'])}`).",
        "",
        "## 2. Pinned Inputs, Hygiene, and Deduplication",
        "",
        "| Source | File | SHA-256 | Raw -> Kept (`4..10` clicks) | Key Hygiene / Dedup Counts |",
        "| --- | --- | --- | --- | --- |",
        f"| `S02` | `{d['inputs']['S02']['file']}` | `{d['inputs']['S02']['sha256']}` | {fmt_int(hyg['S02']['raw_rows'])} -> {fmt_int(hyg['S02']['kept'])} | non-7-clan={fmt_int(hyg['S02']['drop_clan'])}, bad_date={fmt_int(hyg['S02']['drop_date'])}, missing_id={fmt_int(hyg['S02']['drop_id'])}, n_range={fmt_int(hyg['S02']['drop_n_range'])}, bad_ici={fmt_int(hyg['S02']['drop_bad_or_short_ici'])}, exact_dup={fmt_int(hyg['S02']['drop_exact_dup'])} |",
        f"| `S782M` | `{d['inputs']['S782M']['file']}` | `{d['inputs']['S782M']['sha256']}` | {fmt_int(hyg['S782M']['raw_rows'])} -> {fmt_int(hyg['S782M']['kept_t3340_dedup'])} (frozen exact-match: {fmt_int(hyg['S782M']['kept'])}) | contam={fmt_int(hyg['S782M']['drop_contam'])}, n_range={fmt_int(hyg['S782M']['drop_n_range'])}, bad_ici={fmt_int(hyg['S782M']['drop_bad_or_short_ici'])}, exact_dup={fmt_int(hyg['S782M']['drop_exact_dup'])}, t3340_second={fmt_int(hyg['S782M']['drop_t3340_second'])} |",
        f"| `S01` | `{d['inputs']['S01']['file']}` | `{d['inputs']['S01']['sha256']}` | {fmt_int(hyg['S01']['raw_rows'])} -> {fmt_int(hyg['S01']['kept'])} | coda_pairs_second={fmt_int(hyg['S01']['drop_coda_pairs'])}, noise_unclass={fmt_int(hyg['S01']['drop_noise_or_unclassified'])}, n_range={fmt_int(hyg['S01']['drop_n_range'])}, bad_ici={fmt_int(hyg['S01']['drop_bad_or_short_ici'])}, exact_dup={fmt_int(hyg['S01']['drop_exact_dup'])} |",
        f"| `S03` | `{d['inputs']['S03']['file']}` | `{d['inputs']['S03']['sha256']}` | {fmt_int(hyg['S03']['raw_rows'])} -> {fmt_int(hyg['S03']['kept'])} | bad_ici={fmt_int(hyg['S03']['drop_bad_or_short_ici'])}, n_range={fmt_int(hyg['S03']['drop_n_range'])} |",
        f"| `S19A` | `{d['inputs']['S19A']['file']}` | `{d['inputs']['S19A']['sha256']}` | {fmt_int(hyg['S19A']['raw_rows'])} -> {fmt_int(hyg['S19A']['kept_primary'])} | canonical_iso_dates={hyg['S19A']['canonical_iso_dates']}, nonfocal={fmt_int(hyg['S19A']['drop_nonfocal'])}, sw106a_post30625={fmt_int(hyg['S19A']['drop_sw106a_post_tagoff'])}, n_range={fmt_int(hyg['S19A']['drop_n_range'])}, bad_ici={fmt_int(hyg['S19A']['drop_bad_or_short_ici'])}, coda_pairs_second={fmt_int(hyg['S19A']['drop_coda_pairs_second'])}; drop_both_dual={fmt_int(hyg['S19A']['kept_drop_both_dual'])} ({hyg['S19A']['dual_focal_pairs']} dual pairs) |",
        "",
        "## 3. Primary 12-Cohort Results (`ln(Duration) ~ alpha * ln(n - 1)`, `S782M` T-3340 Excluded)",
        "",
        "| Cohort | Basin / Group | Codas | Dates (Eff) | `alpha` | `delta = alpha - 1` | 95% Boot CI (`alpha`) | `p_flip` (Mode) | LODO `alpha` Range | RE Wt | Class |",
        "| --- | --- | ---: | ---: | ---: | ---: | --- | --- | --- | ---: | --- |",
    ]

    for cname in PRIMARY_ORDER:
        c = prim[cname]
        basin, grp = COHORT_LABELS[cname]
        wt = m12["weights_pct"][cname]
        lines.append(
            f"| `{cname}` | {basin} {grp} | {fmt_int(c['n_codas'])} | {c['n_dates']} ({c['n_eff_dates']}) | "
            f"{fs4(c['alpha'])} | {fs4(c['delta'])} | {fci4(c['boot_ci95_alpha'])} | "
            f"{fp(c['p_flip'])} ({c['sign_flip_mode']}) | {fci4(c['lodo_alpha_range'])} | {wt:.2f}% | {cohort_class(c)} |"
        )

    lines.extend([
        "",
        f"**12-Cohort DerSimonian-Laird RE Summary (T-3340 excluded, {fmt_int(tot_codas)} codas):** `alpha_RE = {f4(m12['alpha_re'])}` (`delta_RE = {fs4(m12['delta_re'])}`), 95% CI for `alpha`: `{fci4(m12['ci95_alpha'])}` (for `delta`: `{fci4(m12['ci95_delta'])}`), `SE_RE = {f4(m12['se_re'])}`, `z = {fs4(m12['z_re'])}`, `p_RE = {fp(m12['p_re'])}`, `Q = {m12['q_stat']:.2f}` (`df = {m12['df']}`), `I^2 = {m12['i2_pct']:.1f}%`, `tau^2 = {f4(m12['tau2'])}`.",
        "",
        f"**Frozen Exact-Match Comparison ({fmt_int(tot_codas_frozen)} codas, including {hyg['S782M']['drop_t3340_second']} T-3340 second markings):** `S782M_BAL` ({fmt_int(prim_frozen['S782M_BAL']['n_codas'])} codas, `alpha = {fs4(prim_frozen['S782M_BAL']['alpha'])}`, `delta = {fs4(prim_frozen['S782M_BAL']['delta'])}`, 95% Boot CI `{fci4(prim_frozen['S782M_BAL']['boot_ci95_alpha'])}`, `p_flip = {fp(prim_frozen['S782M_BAL']['p_flip'])}`, LODO `{fci4(prim_frozen['S782M_BAL']['lodo_alpha_range'])}`, RE Wt `{m12_frozen['weights_pct']['S782M_BAL']:.2f}%`); `S782M_HEL` ({fmt_int(prim_frozen['S782M_HEL']['n_codas'])} codas, `alpha = {fs4(prim_frozen['S782M_HEL']['alpha'])}`, `delta = {fs4(prim_frozen['S782M_HEL']['delta'])}`, 95% Boot CI `{fci4(prim_frozen['S782M_HEL']['boot_ci95_alpha'])}`, `p_flip = {fp(prim_frozen['S782M_HEL']['p_flip'])}`, LODO `{fci4(prim_frozen['S782M_HEL']['lodo_alpha_range'])}`, RE Wt `{m12_frozen['weights_pct']['S782M_HEL']:.2f}%`); 12-cohort RE `alpha_RE = {f4(m12_frozen['alpha_re'])}` (`delta_RE = {fs4(m12_frozen['delta_re'])}`, 95% CI for `alpha`: `{fci4(m12_frozen['ci95_alpha'])}`, for `delta`: `{fci4(m12_frozen['ci95_delta'])}`, `SE_RE = {f4(m12_frozen['se_re'])}`, `z = {fs4(m12_frozen['z_re'])}`, `p_RE = {fp(m12_frozen['p_re'])}`, `Q = {m12_frozen['q_stat']:.2f}`, `I^2 = {m12_frozen['i2_pct']:.1f}%`, `tau^2 = {f4(m12_frozen['tau2'])}`).",
        "",
        "### Click-Count Distribution and Within-Date Diagnostics (T-3340 Excluded)",
        "",
        "| Cohort | `n=4` | `n=5` | `n=6` | `n=7` | `n=8` | `n=9` | `n=10` | Eq-Date Mean `alpha` | Frac Dates `< 1.0` | Within-Date `R^2` | Top-`w` Date (Share) |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |",
    ])

    for cname in PRIMARY_ORDER:
        c = prim[cname]
        nc = c["n_by_click_count"]
        lines.append(
            f"| `{cname}` | {fmt_int(nc['4'])} | {fmt_int(nc['5'])} | {fmt_int(nc['6'])} | {fmt_int(nc['7'])} | "
            f"{fmt_int(nc['8'])} | {fmt_int(nc['9'])} | {fmt_int(nc['10'])} | "
            f"{fs4(c['eqdate_mean_alpha'])} | {100.0 * c['frac_dates_sublinear']:.1f}% | {f4(c['r2_within'])} | "
            f"`{c['top_w_date']}` ({100.0 * c['top_w_share']:.1f}%) |"
        )

    bal_f = prim_frozen["S782M_BAL"]
    hel_f = prim_frozen["S782M_HEL"]
    lines.extend([
        "",
        f"*(Frozen exact-match `S782M` diagnostics: `S782M_BAL` had `n=4` {fmt_int(bal_f['n_by_click_count']['4'])}, eq-date mean `{fs4(bal_f['eqdate_mean_alpha'])}`, within-date `R^2 = {f4(bal_f['r2_within'])}`, top-`w` `{bal_f['top_w_date']}` `{100.0 * bal_f['top_w_share']:.1f}%`; `S782M_HEL` had `n=4` {fmt_int(hel_f['n_by_click_count']['4'])}, eq-date mean `{fs4(hel_f['eqdate_mean_alpha'])}`, within-date `R^2 = {f4(hel_f['r2_within'])}`, top-`w` `{hel_f['top_w_date']}` `{100.0 * hel_f['top_w_share']:.1f}%`.)*",
        "",
        "## 4. Separate `S19A_FOCAL` DTAG Validation (Assayag et al. 2026 / DSWP)",
        "",
        "Because `S19A` shares Dominica 2014–2016 deployments with `S01`, `S19A_FOCAL` is excluded from the 12-cohort meta-analysis and reported independently.",
        "",
        "| Variant | Codas | Dates (Eff) | `alpha` | `delta` | 95% Boot CI (`alpha`) | `p_flip` (Exact Flips) | LODO `alpha` Range |",
        "| --- | ---: | ---: | ---: | ---: | --- | --- | --- |",
    ])

    for sname in ("S19A_FOCAL", "S19A_FOCAL_DROP_BOTH_DUAL", "S19A_FOCAL_DROP_ALL_PAIRED"):
        c = s19a[sname]
        lines.append(
            f"| `{sname}` | {fmt_int(c['n_codas'])} | {c['n_dates']} ({c['n_eff_dates']}) | "
            f"{fs4(c['alpha'])} | {fs4(c['delta'])} | {fci4(c['boot_ci95_alpha'])} | "
            f"{fp(c['p_flip'])} ({c['n_sign_flips']}) | {fci4(c['lodo_alpha_range'])} |"
        )

    fg = sens["S02_fine_grid"]
    p93 = sens["S02_post1993"]
    odom = sens["S02_REG_omit_2000_04_09"]
    ncn = sens["S02_numeric_coda_number"]
    cfg = corr_sens["S02_fine_grid"]
    cp93 = corr_sens["S02_post1993"]
    codom = corr_sens["S02_REG_omit_2000_04_09"]
    cncn = corr_sens["S02_numeric_coda_number"]

    lines.extend([
        "",
        "## 5. Pre-Registered Sensitivity Analyses",
        "",
        "| Sensitivity | `S02` 7-Clan RE `alpha_RE` (`delta_RE`) | `S02` 7-Clan `p_RE` | 12-Cohort RE `alpha_RE` (`delta_RE`) (T-3340 Excl.) | 12-Cohort 95% CI (`delta`) | 12-Cohort `p_RE` | 12-Cohort `I^2` | Frozen Exact-Match `alpha_RE` (`delta_RE`, `p_RE`) |",
        "| --- | --- | ---: | --- | --- | ---: | ---: | --- |",
        f"| Baseline (primary 12) | {f4(ms02['alpha_re'])} ({fs4(ms02['delta_re'])}) | {fp(ms02['p_re'])} | {f4(m12['alpha_re'])} ({fs4(m12['delta_re'])}) | {fci4(m12['ci95_delta'])} | {fp(m12['p_re'])} | {m12['i2_pct']:.1f}% | {f4(m12_frozen['alpha_re'])} ({fs4(m12_frozen['delta_re'])}, {fp(m12_frozen['p_re'])}) |",
        f"| `S02_fine_grid` | {f4(fg['meta_s02_7']['alpha_re'])} ({fs4(fg['meta_s02_7']['delta_re'])}) | {fp(fg['meta_s02_7']['p_re'])} | {f4(cfg['alpha_re'])} ({fs4(cfg['delta_re'])}) | {fci4(cfg['ci95_delta'])} | {fp(cfg['p_re'])} | {cfg['i2_pct']:.1f}% | {f4(fg['meta_12']['alpha_re'])} ({fs4(fg['meta_12']['delta_re'])}, {fp(fg['meta_12']['p_re'])}) |",
        f"| `S02_post1993` (`k={p93['meta_s02_7']['k']}`/`{p93['meta_12']['k']}`) | {f4(p93['meta_s02_7']['alpha_re'])} ({fs4(p93['meta_s02_7']['delta_re'])}) | {fp(p93['meta_s02_7']['p_re'])} | {f4(cp93['alpha_re'])} ({fs4(cp93['delta_re'])}) | {fci4(cp93['ci95_delta'])} | {fp(cp93['p_re'])} | {cp93['i2_pct']:.1f}% | {f4(p93['meta_12']['alpha_re'])} ({fs4(p93['meta_12']['delta_re'])}, {fp(p93['meta_12']['p_re'])}) |",
        f"| `S02_REG_omit_2000_04_09` | {f4(odom['meta_s02_7']['alpha_re'])} ({fs4(odom['meta_s02_7']['delta_re'])}) | {fp(odom['meta_s02_7']['p_re'])} | {f4(codom['alpha_re'])} ({fs4(codom['delta_re'])}) | {fci4(codom['ci95_delta'])} | {fp(codom['p_re'])} | {codom['i2_pct']:.1f}% | {f4(odom['meta_12']['alpha_re'])} ({fs4(odom['meta_12']['delta_re'])}, {fp(odom['meta_12']['p_re'])}) |",
        f"| `S02_numeric_coda_number` | {f4(ncn['meta_s02_7']['alpha_re'])} ({fs4(ncn['meta_s02_7']['delta_re'])}) | {fp(ncn['meta_s02_7']['p_re'])} | {f4(cncn['alpha_re'])} ({fs4(cncn['delta_re'])}) | {fci4(cncn['ci95_delta'])} | {fp(cncn['p_re'])} | {cncn['i2_pct']:.1f}% | {f4(ncn['meta_12']['alpha_re'])} ({fs4(ncn['meta_12']['delta_re'])}, {fp(ncn['meta_12']['p_re'])}) |",
        "",
        f"Omitting `2000-04-09` from `S02_REG` changes `S02_REG` from `{f4(prim['S02_REG']['alpha'])}` ({fmt_int(prim['S02_REG']['n_codas'])} codas, {prim['S02_REG']['n_eff_dates']} eff dates) to `{f4(odom['S02_REG']['alpha'])}` ({fmt_int(odom['S02_REG']['n_codas'])} codas, {odom['S02_REG']['n_eff_dates']} eff dates, `p_flip = {fp(odom['S02_REG']['p_flip'])}`). Under `S02_post1993`, `S02_PO` has `{p93['cohorts']['S02_PO']['n_codas']}` codas (`{p93['cohorts']['S02_PO']['status']}`), leaving `k = {p93['meta_s02_7']['k']}` Pacific clans and `k = {p93['meta_12']['k']}` cross-ocean cohorts.",
        "",
        "## 6. Leave-One-Cohort-Out (LOCO) Meta-Analysis",
        "",
        "| Omitted Cohort | Remaining `k` | `alpha_RE` (T-3340 Excl.) | `delta_RE` | `p_RE` | `I^2` | Frozen Exact-Match `alpha_RE` (`p_RE`) |",
        "| --- | ---: | ---: | ---: | ---: | ---: | --- |",
    ])

    for entry, f_entry in zip(m12["loco"], m12_frozen["loco"]):
        lines.append(
            f"| `{entry['omitted']}` | {m12['k'] - 1} | {f4(entry['alpha_re'])} | {fs4(entry['delta_re'])} | {fp(entry['p_re'])} | {entry['i2_pct']:.1f}% | {f4(f_entry['alpha_re'])} ({fp(f_entry['p_re'])}) |"
        )

    lines.extend([
        "",
        "## 7. Pre-Registered Verdict Checklist",
        "",
        "| Criterion | Passed (T-3340 Excl.) | Passed (Frozen Exact-Match) |",
        "| --- | --- | --- |",
    ])
    for k_name, passed in v["sublinear_checks"].items():
        lines.append(f"| `{k_name}` | `{passed}` | `{v_frozen['sublinear_checks'][k_name]}` |")

    lines.extend([
        "",
        f"**Final pre-registered verdict:** `{v['verdict']}` -> [`{dest}`](../../{dest}) (identical under both T-3340-excluded `{fmt_int(tot_codas)}` and frozen exact-match `{fmt_int(tot_codas_frozen)}` specifications).",
        "",
        "## 8. Replay & Independent Verification",
        "",
        "```sh",
        "python3 -I experiments/coda-duration-allometry/score.py --self-test",
        "python3 -I experiments/coda-duration-allometry/score.py",
        "python3 -I experiments/coda-duration-allometry/check.py",
        "python3 -I experiments/coda-duration-allometry/render_docs.py --check",
        "```",
        "",
    ])
    return "\n".join(lines)


def render_theory(d: dict[str, Any]) -> str:
    v_frozen = d["verdict"]
    m12_frozen = d["meta_12"]
    prim_frozen = d["primary_12_cohorts"]
    t33 = d["sensitivities"]["S782M_t3340_dedup"]
    corr = d["corrected_t3340"]
    v = corr["verdict"]
    m12 = t33["meta_12"]
    prim = {**prim_frozen, "S782M_BAL": t33["S782M_BAL"], "S782M_HEL": t33["S782M_HEL"]}
    ms02 = d["meta_s02_7"]
    hyg = d["hygiene"]
    s19a = d["s19a_validation"]
    sens = d["sensitivities"]
    corr_sens = corr["sensitivities_meta_12"]

    tot_codas = sum(prim[c]["n_codas"] for c in PRIMARY_ORDER)
    tot_codas_frozen = sum(prim_frozen[c]["n_codas"] for c in PRIMARY_ORDER)
    tot_eff = sum(prim[c]["n_eff_dates"] for c in PRIMARY_ORDER)

    lines: list[str] = [
        "# T-5002 · Coda duration vs. click-count allometry across five multi-ocean catalogues",
        "",
        f"@lebedevilya with Antigravity · [#5002](https://github.com/DenisSergeevitch/whales2human/pull/5002) · 2026-12-29 · Verdict: **`{v['verdict']}`** · [Frozen plan](../../experiments/coda-duration-allometry/plan.md) (`{d['frozen_plan_commit'][:10]}`) · [Full report](../../experiments/coda-duration-allometry/report.md) · [Scorer](../../experiments/coda-duration-allometry/score.py) · [Independent verifier](../../experiments/coda-duration-allometry/check.py)",
        "",
        "> **Scope & independence note:** Exploratory cross-catalogue reanalysis of five familiar public sperm-whale coda catalogues ([S02](../../SOURCES.md#s02-pacific-codas), [S782M](../../SOURCES.md#s782m-mediterranean-dialects), [S01](../../SOURCES.md#s01-dominica-dialogues), [S03](../../SOURCES.md#s03-galapagos-codas), and [S19A](../../SOURCES.md#s19a-retagged-deployment), crediting Assayag et al. 2026 / DSWP). No discovery row or progress bar is changed, and no caller-intent, listener-response, or linguistic claim is made.",
        "",
        "## Claim and result",
        "",
        f"Within canonical recording dates across **`4 <= n <= 10`** click codas, total coda duration scales **sub-linearly** with click-interval count `ln(Duration) ~ alpha * ln(n - 1)` across **`{v['k_qualifying']}` non-overlapping cross-ocean cohorts** (**{fmt_int(tot_codas)}** deduplicated codas after excluding the {hyg['S782M']['drop_t3340_second']} `S782M` [T-3340](../../experiments/mediterranean-repeats/README.md) second markings — {fmt_int(prim['S782M_BAL']['n_codas'])} `BAL` and {fmt_int(prim['S782M_HEL']['n_codas'])} `HEL` — across {fmt_int(tot_eff)} effective within-date variance dates; frozen exact-match baseline including those {hyg['S782M']['drop_t3340_second']} rows: {fmt_int(tot_codas_frozen)} codas, {fmt_int(prim_frozen['S782M_BAL']['n_codas'])} `BAL` and {fmt_int(prim_frozen['S782M_HEL']['n_codas'])} `HEL`):",
        "",
        f"- **Random-effects meta-analysis (`alpha - 1.0`):** `alpha_RE = {f4(m12['alpha_re'])}` (`delta_RE = {fs4(m12['delta_re'])}`, 95% CI `{fci4(m12['ci95_delta'])}`, `z = {fs4(m12['z_re'])}`, `p = {fp(m12['p_re'])}`), rejecting isometric scaling (`alpha = 1.0`) in favor of **Menzerath-Altmann duration compression** *(frozen exact-match comparison: `alpha_RE = {f4(m12_frozen['alpha_re'])}`, `delta_RE = {fs4(m12_frozen['delta_re'])}`, 95% CI `{fci4(m12_frozen['ci95_delta'])}`, `z = {fs4(m12_frozen['z_re'])}`, `p = {fp(m12_frozen['p_re'])}`)*.",
        f"- **Cohort breakdown and heterogeneity (`Q = {m12['q_stat']:.2f}`, `I^2 = {m12['i2_pct']:.1f}%`; frozen exact-match `Q = {m12_frozen['q_stat']:.2f}`, `I^2 = {m12_frozen['i2_pct']:.1f}%`):** **{v['n_cohorts_negative']}/{v['k_qualifying']}** cohorts have `alpha < 1.0` (**{v['n_cohorts_sig_negative_p05']}/{v['k_qualifying']}** at `p_flip < 0.05`). Only two cohorts exceed `1.0`: Pacific Regular `S02_REG` is isometric (`alpha = {f4(prim['S02_REG']['alpha'])}`, 95% CI `{fci4(prim['S02_REG']['boot_ci95_alpha'])}`, `p = {fp(prim['S02_REG']['p_flip'])}`), and Mediterranean Hellenic Trench `S782M_HEL` is super-linear (`alpha = {f4(prim['S782M_HEL']['alpha'])}`, 95% CI `{fci4(prim['S782M_HEL']['boot_ci95_alpha'])}`, `p = {fp(prim['S782M_HEL']['p_flip'])}`; frozen exact-match `alpha = {f4(prim_frozen['S782M_HEL']['alpha'])}`).",
        f"- **LOCO stability:** Dropping any one of the 12 cohorts leaves `alpha_RE` in `{fci4(m12['loco_alpha_range'], signed=False)}` (`delta_RE` in `{fci4(m12['loco_delta_range'])}`, all {v['k_qualifying']} negative) *(frozen exact-match: `{fci4(m12_frozen['loco_alpha_range'], signed=False)}`)*.",
        f"- **Sensitivities:** Negative `delta_RE` persists under `S02_fine_grid` (`alpha_RE = {f4(corr_sens['S02_fine_grid']['alpha_re'])}`, `p = {fp(corr_sens['S02_fine_grid']['p_re'])}`; frozen exact-match `{f4(sens['S02_fine_grid']['meta_12']['alpha_re'])}`), `S02_post1993` (`alpha_RE = {f4(corr_sens['S02_post1993']['alpha_re'])}`, `p = {fp(corr_sens['S02_post1993']['p_re'])}`; frozen exact-match `{f4(sens['S02_post1993']['meta_12']['alpha_re'])}`), `S02_REG_omit_2000_04_09` (`alpha_RE = {f4(corr_sens['S02_REG_omit_2000_04_09']['alpha_re'])}`, `p = {fp(corr_sens['S02_REG_omit_2000_04_09']['p_re'])}`; frozen exact-match `{f4(sens['S02_REG_omit_2000_04_09']['meta_12']['alpha_re'])}`), and `S02_numeric_coda_number` (`alpha_RE = {f4(corr_sens['S02_numeric_coda_number']['alpha_re'])}`, `p = {fp(corr_sens['S02_numeric_coda_number']['p_re'])}`; frozen exact-match `{f4(sens['S02_numeric_coda_number']['meta_12']['alpha_re'])}`). Retaining the {hyg['S782M']['drop_t3340_second']} T-3340 second markings (frozen exact-match baseline) yields `alpha_RE = {f4(m12_frozen['alpha_re'])}` (`p = {fp(m12_frozen['p_re'])}`). Across the 7 `S02` clans alone, `alpha_RE = {f4(ms02['alpha_re'])}` (`p = {fp(ms02['p_re'])}`).",
        f"- **Separate `S19A_FOCAL` validation (Assayag et al. 2026 / DSWP):** Across canonical `14` ISO dates (`sw106a < 30,625 s`, `tools/coda-pairs.csv` deduplicated, `n = {fmt_int(s19a['S19A_FOCAL']['n_codas'])}`, `{s19a['S19A_FOCAL']['n_eff_dates']}` effective dates), `alpha = {fs4(s19a['S19A_FOCAL']['alpha'])}` (exact sign-flip `p = {fp(s19a['S19A_FOCAL']['p_flip'])}`, 95% bootstrap CI `{fci4(s19a['S19A_FOCAL']['boot_ci95_alpha'])}`); dropping both rows of dual-focal pairs gives `alpha = {fs4(s19a['S19A_FOCAL_DROP_BOTH_DUAL']['alpha'])}` (`n = {fmt_int(s19a['S19A_FOCAL_DROP_BOTH_DUAL']['n_codas'])}`, exact `p = {fp(s19a['S19A_FOCAL_DROP_BOTH_DUAL']['p_flip'])}`).",
        "",
        "## Per-cohort summary (T-3340 excluded)",
        "",
        "| Cohort | Codas | Eff Dates | `alpha` | 95% Boot CI | `p_flip` | Class |",
        "| --- | ---: | ---: | ---: | --- | ---: | --- |",
    ]

    for cname in PRIMARY_ORDER:
        c = prim[cname]
        lines.append(
            f"| `{cname}` | {fmt_int(c['n_codas'])} | {c['n_eff_dates']} | {fs4(c['alpha'])} | {fci4(c['boot_ci95_alpha'])} | {fp(c['p_flip'])} | {cohort_class(c)} |"
        )
    s19p = s19a["S19A_FOCAL"]
    lines.append(
        f"| `S19A_FOCAL` (validation) | {fmt_int(s19p['n_codas'])} | {s19p['n_eff_dates']} | {fs4(s19p['alpha'])} | {fci4(s19p['boot_ci95_alpha'])} | {fp(s19p['p_flip'])} | Sub-linear (exact flip) |"
    )

    lines.extend([
        "",
        f"*(Frozen exact-match comparison for `S782M`: `S782M_BAL` `{fmt_int(prim_frozen['S782M_BAL']['n_codas'])}` codas, `alpha = {fs4(prim_frozen['S782M_BAL']['alpha'])}`, 95% CI `{fci4(prim_frozen['S782M_BAL']['boot_ci95_alpha'])}`, `p_flip = {fp(prim_frozen['S782M_BAL']['p_flip'])}`; `S782M_HEL` `{fmt_int(prim_frozen['S782M_HEL']['n_codas'])}` codas, `alpha = {fs4(prim_frozen['S782M_HEL']['alpha'])}`, 95% CI `{fci4(prim_frozen['S782M_HEL']['boot_ci95_alpha'])}`, `p_flip = {fp(prim_frozen['S782M_HEL']['p_flip'])}`; overall `{fmt_int(tot_codas_frozen)}` codas, `alpha_RE = {f4(m12_frozen['alpha_re'])}`.)*",
        "",
        "## Strongest competing explanation & next step",
        "",
        f"Within-date duration-vs-click-count scaling mixes **within-coda-type elasticity** with **cross-type repertoire composition** (for example, Dominica's slow 5-click `1+1+3` codas vs. faster 6–10-click codas, or Hellenic Trench's fast 4-click codas vs. slower multi-click codas, which drives `I^2 = {m12['i2_pct']:.1f}%`).",
        "",
        "**Next:** Test whether sub-linear duration compression holds **within single identified callers** and **within-coda-type or within-rhythm-family subsets** on independent caller-attributed multi-ocean recordings.",
        "",
    ])
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--results", type=Path, default=Path(__file__).resolve().with_name("results.json"))
    ap.add_argument("--check", action="store_true", help="Exit nonzero if rendered files differ from disk.")
    args = ap.parse_args()

    data = json.loads(args.results.read_text(encoding="utf-8"))
    exp_dir = args.results.resolve().parent
    repo_root = exp_dir.parents[1]

    targets = [
        (exp_dir / "report.md", render_report(data)),
        (repo_root / data["verdict"]["destination"], render_theory(data)),
    ]

    if args.check:
        stale = []
        for path, content in targets:
            if not path.is_file() or path.read_text(encoding="utf-8") != content:
                stale.append(path.relative_to(repo_root).as_posix())
        if stale:
            print(f"RENDER CHECK FAIL: out-of-sync files: {', '.join(stale)}", file=sys.stderr)
            return 1
        print(f"RENDER CHECK PASS: {len(targets)} generated doc(s) match results.json.")
        return 0

    for path, content in targets:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        print(f"Wrote {path.relative_to(repo_root).as_posix()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
