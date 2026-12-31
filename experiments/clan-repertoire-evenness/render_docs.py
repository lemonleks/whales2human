#!/usr/bin/env python3
"""Programmatically render experiments/clan-repertoire-evenness/report.md and the
verdict-appropriate theory note directly from results.json.

Stdlib-only (Python 3.11+). Supports `--check` to verify rendered files on disk
match the exact output generated from results.json.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

OCEAN_MAP = {
    "S02": "Pacific",
    "S782M": "Mediterranean",
    "S01": "Caribbean",
}

COHORT_ORDER = [
    "S02:FP",
    "S02:PALI",
    "S02:PO",
    "S02:REG",
    "S02:RI",
    "S02:SH",
    "S02:SI",
    "S782M:BAL",
    "S782M:HEL",
    "S01:EC1",
    "S01:EC2",
]


def f2(x: float) -> str:
    return f"{x:.2f}"


def f3(x: float) -> str:
    return f"{x:.3f}"


def f4(x: float) -> str:
    return f"{x:.4f}"


def fs4(x: float) -> str:
    return f"{x:+.4f}"


def fpct(x: float, nd: int = 1) -> str:
    return f"{100.0 * x:.{nd}f}%"


def fmt_p(p: float) -> str:
    if p < 1e-4:
        return f"{p:.2e}"
    return f"{p:.4f}"


def fmt_ci(s: dict[str, Any], nd: int = 4) -> str:
    return f"[{s['ci_lo']:.{nd}f}, {s['ci_hi']:.{nd}f}]"


def fmt_pct_ci(s: dict[str, Any], nd: int = 1) -> str:
    return f"[{100.0 * s['ci_lo']:.{nd}f}%, {100.0 * s['ci_hi']:.{nd}f}%]"


def _gate_badge(ok: bool) -> str:
    return "PASS" if ok else "FAIL"


def _het_row(label: str, h: dict[str, Any], metric: str, has_boot: bool = True, nd: int = 4) -> str:
    m = h[metric]
    if has_boot:
        return (
            f"| {label} | {m['n_cohorts']} | `{m['mean']:.{nd}f}` | `{m['sd_between']:.{nd}f}` | "
            f"`{m['min']:.{nd}f}` to `{m['max']:.{nd}f}` (`{m['range']:.{nd}f}`) | `{m['iqr']:.{nd}f}` | "
            f"`{m['rms_sd_raref']:.{nd}f}` (`{m['ratio_vs_raref']:.3f}x`) | "
            f"`{m['rms_sd_boot']:.{nd}f}` (`{m['ratio_vs_boot']:.3f}x`) | "
            f"`{m['cochran_q_boot']:.2f}` (df={m['df']}) | `{fpct(m['i2_boot'], 1)}` | "
            f"`{fmt_p(m['p_q_boot'])}` | {m['disjoint_ci_pairs']}/{m['total_pairs']} ({fpct(m['disjoint_ci_frac'], 1)}) |"
        )
    return (
        f"| {label} | {m['n_cohorts']} | `{m['mean']:.{nd}f}` | `{m['sd_between']:.{nd}f}` | "
        f"`{m['min']:.{nd}f}` to `{m['max']:.{nd}f}` (`{m['range']:.{nd}f}`) | `{m['iqr']:.{nd}f}` | "
        f"`{m['rms_sd_raref']:.{nd}f}` (`{m['ratio_vs_raref']:.3f}x`) | "
        f"— | — | — | — | — |"
    )


def lead_with_correction(res: dict[str, Any]) -> dict[str, Any]:
    """The run without the T-3340 second copies leads. The frozen run stays under "frozen"."""
    return {**res, **res["corrected_t3340"], "frozen": res}


def correction_section(data: dict[str, Any]) -> list[str]:
    old = data["frozen"]

    def row(label: str, pick: Any) -> str:
        return f"| {label} | {pick(data)} | {pick(old)} |"

    def het(r: dict[str, Any]) -> dict[str, Any]:
        return r["primary_500"]

    def date_balanced(r: dict[str, Any]) -> dict[str, Any]:
        return r["sensitivities"]["date_balanced"]["full_dates_per_cohort"]["heterogeneity_all"]["J"]

    left = old["hygiene_stats"]["S782M"]["kept_t3340_second_rows"]
    return [
        "## Correction in review: repeated Mediterranean codas",
        "",
        "[T-3340](../../experiments/mediterranean-repeats/README.md) lists 33 codas that stand twice in `S782M`. "
        f"The frozen filter removed exact duplicates only, so {left} of the listed second copies stayed in. "
        "All numbers on this page leave out every listed second copy. This change was made in review, after the outcomes were seen. "
        "The frozen run is kept here for comparison and in full in `results.json`.",
        "",
        "| | Corrected (leads) | Frozen plan |",
        "| --- | ---: | ---: |",
        row("Kept codas", lambda r: f"{sum(r['hygiene_stats'][s]['kept_rows'] for s in ('S02', 'S782M', 'S01')):,}"),
        row("`S782M:BAL` codas", lambda r: f"{het(r)['cohorts']['S782M:BAL']['n_calls']:,}"),
        row("`S782M:HEL` codas", lambda r: f"{het(r)['cohorts']['S782M:HEL']['n_calls']:,}"),
        row("All 11, `ratio_vs_boot(J)`", lambda r: f"`{f3(het(r)['heterogeneity_all']['J']['ratio_vs_boot'])}`"),
        row("All 11, one call per date, `ratio_vs_raref(J)` (needs 2.0)", lambda r: f"`{f3(date_balanced(r)['ratio_vs_raref'])}`"),
        row("Within `S02`, `ratio_vs_boot(J)` (needs 2.0)", lambda r: f"`{f3(het(r)['heterogeneity_s02']['J']['ratio_vs_boot'])}`"),
        row("Verdict", lambda r: f"`{r['verdict']}`"),
        "",
    ]


def render_report(data: dict[str, Any]) -> str:
    h = data["hygiene_stats"]
    p500 = data["primary_500"]
    sens = data["sensitivities"]
    s300 = sens["raref_300"]
    db = sens["date_balanced"]
    db_full = db["full_dates_per_cohort"]
    db_min = db["equal_dates_d_min"]
    lldo = sens["lldo"]
    num_id = sens["s02_numeric_id"]
    no_coarse = sens["s02_no_coarse_1992_93"]
    s782m_c80 = sens["s782m_conf80"]
    s01_np = sens["s01_no_pairs_dedup"]

    gd = data["gate_details"]
    uc = gd["universal_checks"]
    dc = gd["divergent_checks"]

    total_raw = h["S02"]["raw_rows"] + h["S782M"]["raw_rows"] + h["S01"]["raw_rows"]
    total_kept = h["S02"]["kept_rows"] + h["S782M"]["kept_rows"] + h["S01"]["kept_rows"]

    het_all = p500["heterogeneity_all"]
    het_s02 = p500["heterogeneity_s02"]
    corrs = p500["correlations"]
    j_all = het_all["J"]
    s_all = het_all["zipf_s"]
    t1_all = het_all["top1_share"]
    t3_all = het_all["top3_share"]
    k_all = het_all["K"]

    j_s02 = het_s02["J"]
    db_j = db_full["heterogeneity_all"]["J"]
    db_s02_j = db_full["heterogeneity_s02"]["J"]
    reg_orig = p500["cohorts"]["S02:REG"]
    reg_nodom = lldo["reg_without_2000_04_09"]

    dest = data["destination"]
    verdict = data["verdict"]

    lines: list[str] = [
        f"# Repertoire Concentration, Pielou Evenness & Zipf Slope Across Three Oceans (`S02`, `S782M`, `S01`): `{verdict}`",
        "",
        "- **Status:** Exploratory cross-ocean reanalysis of three familiar public coda catalogues "
        "([S02](../../SOURCES.md#s02-pacific-codas), [S782M](../../SOURCES.md#s782m-mediterranean-dialects), "
        "[S01](../../SOURCES.md#s01-dominica-dialogues)). **Does not change any discovery row or the translation progress bar; makes no listener, individual-learning, or communicative-efficiency claim.**",
        f"- **Frozen pre-registered plan:** [plan.md](plan.md) (committed at `{data['plan_commit']}` before scoring).",
        f"- **Summary note:** [{dest}](../../{dest}).",
        "- **Owner:** `@lebedevilya` with Antigravity · 2026-12-29.",
        f"- **Verdict:** **`{verdict}`** (filed under `{dest}`).",
        "",
        *correction_section(data),
        "## 1. Question & Headline Result",
        "",
        "Across the **11 named sperm whale coda-type cohorts** spanning three oceans — Pacific (`S02`: `FP`, `PALI`, `PO`, `REG`, `RI`, `SH`, `SI`), "
        "Mediterranean (`S782M`: `BAL`, `HEL`), and Eastern Caribbean / Dominica (`S01`: `EC1`, `EC2`) — under equal-sample rarefaction "
        f"(`N = {data['parameters']['raref_primary_n']}`, `B = {data['parameters']['raref_draws']}` draws; `B_boot = {data['parameters']['date_boot_draws']}` date-cluster bootstrap draws), "
        "we measured Pielou's evenness $J = H / \\ln(K)$, Top-1 and Top-3 coda-type concentration shares, and the Zipf rank-frequency log-log slope $s$.",
        "",
        f"Across `{total_kept:,}` kept codas (`{total_raw:,}` raw rows), **all 11/11 cohorts** met the `N = 500` eligibility threshold:",
        "",
        f"1. **Large raw `RAREF_500` cross-cohort dispersion:** Pielou's evenness spans `{f4(j_all['min'])}` (`S01:EC2`) and `{f4(j_all['mean'])}` mean up to `{f4(j_all['max'])}` (`S02:SH`), "
        f"with `SD_between(J) = {f4(j_all['sd_between'])}` (`{f3(j_all['ratio_vs_raref'])}x` rarefaction RMS SD, `{f3(j_all['ratio_vs_boot'])}x` date-cluster bootstrap RMS SD, "
        f"`Q_boot = {f2(j_all['cochran_q_boot'])}`, `I^2 = {fpct(j_all['i2_boot'], 1)}`, `p_Q = {fmt_p(j_all['p_q_boot'])}`, "
        f"`{j_all['disjoint_ci_pairs']}/{j_all['total_pairs']}` disjoint 95% bootstrap CI pairs). Zipf slope spans `{f3(s_all['min'])}` to `{f3(s_all['max'])}` "
        f"(`SD_between = {f4(s_all['sd_between'])}`, `{f3(s_all['ratio_vs_boot'])}x` bootstrap RMS SD, `I^2 = {fpct(s_all['i2_boot'], 1)}`, `p_Q = {fmt_p(s_all['p_q_boot'])}`). "
        f"Top-1 share spans `{fpct(t1_all['min'], 2)}` (`S02:SH`) to `{fpct(t1_all['max'], 2)}` (`S01:EC2`).",
        f"2. **Why `COHORT_DIVERGENT` fails (`{verdict}`):** Two pre-registered robustness gates of `COHORT_DIVERGENT` failed: "
        f"(a) under **1-call-per-date balancing (`DATE_BALANCED_1PER_DATE`)**, `SD_between(J) / RMS_SD_raref(J) = {f3(db_j['ratio_vs_raref'])}` (`< 2.0` required; `SD_between = {f4(db_j['sd_between'])}`, `mean J = {f4(db_j['mean'])}`), "
        f"and within `S02` alone date-balanced `ratio_vs_raref(J)` collapses to `{f3(db_s02_j['ratio_vs_raref'])}` (`SD_between = {f4(db_s02_j['sd_between'])}`, `mean J = {f4(db_s02_j['mean'])}`); "
        f"and (b) **within `S02` alone** under `RAREF_500`, `ratio_vs_boot(J) = {f3(j_s02['ratio_vs_boot'])}` (`< 2.0` required, though `p_Q = {fmt_p(j_s02['p_q_boot'])}` and `I^2 = {fpct(j_s02['i2_boot'], 1)}`). "
        f"Omitting `REG`'s dominant burst date `2000-04-09` (`{reg_orig['dominant_date_calls']:,}` calls, `{fpct(reg_orig['dominant_date_share'], 1)}` of `S02:REG`) raises `S02:REG` rarefied `J` from `{f4(reg_orig['rarefaction']['summary']['J']['mean'])}` to `{f4(reg_nodom['rarefaction']['summary']['J']['mean'])}`.",
        f"3. **Richness–evenness correlation collapses when dates are balanced:** Under `RAREF_500`, cohorts with more rarefied coda types have markedly higher evenness and flatter Zipf slopes "
        f"(`rho(K, J) = {fs4(corrs['K_vs_J']['spearman_rho'])}`, `p_perm = {fmt_p(corrs['K_vs_J']['spearman_p_perm'])}`; "
        f"`rho(K, s) = {fs4(corrs['K_vs_zipf_s']['spearman_rho'])}`, `p_perm = {fmt_p(corrs['K_vs_zipf_s']['spearman_p_perm'])}`; "
        f"`rho(K, Top-1) = {fs4(corrs['K_vs_top1_share']['spearman_rho'])}`, `p_perm = {fmt_p(corrs['K_vs_top1_share']['spearman_p_perm'])}`). "
        f"Under `DATE_BALANCED_1PER_DATE`, `rho(K, J)` disappears (`{fs4(db_full['corr_K_vs_J']['spearman_rho'])}`, `p_perm = {fmt_p(db_full['corr_K_vs_J']['spearman_p_perm'])}`).",
        "",
        "## 2. Pinned Inputs & Hygiene Counts",
        "",
        "All inputs are read locally outside the repository and SHA-256 verified ([inputs.sha256](inputs.sha256)); zero raw rows are redistributed.",
        "",
        "| Source | Local File (not in repo) | Verified SHA-256 | Raw rows | Dropped | Exact / pair dups dropped | Kept rows | Notes |",
        "| --- | --- | --- | ---: | ---: | ---: | ---: | --- |",
        f"| [S02](../../SOURCES.md#s02-pacific-codas) | `pacific_coda_data.csv` | `{data['inputs_sha256']['S02']}` | {h['S02']['raw_rows']:,} | "
        f"{h['S02']['dropped_bad_clan'] + h['S02']['dropped_bad_type'] + h['S02']['dropped_bad_date_or_year'] + h['S02']['dropped_bad_nclicks_or_ici']:,} "
        f"(clan {h['S02']['dropped_bad_clan']:,}, type {h['S02']['dropped_bad_type']:,}, date/year {h['S02']['dropped_bad_date_or_year']:,}, ICI/nclicks {h['S02']['dropped_bad_nclicks_or_ici']:,}) | "
        f"{h['S02']['exact_dups_dropped']:,} | {h['S02']['kept_rows']:,} | "
        f"{h['S02']['kept_numeric_id']:,} numeric IDs, {h['S02']['kept_prefixed_id']:,} prefixed IDs ([`known-faults.csv`](../../tools/known-faults.csv) `#1599`); {h['S02']['kept_coarse_1992_93']:,} in 1992-06..1993-04 coarse window ([T-3399](../../experiments/pacific-steps/README.md)) |",
        f"| [S782M](../../SOURCES.md#s782m-mediterranean-dialects) | `data_MedSpermWhales_AnalysedCodas.csv` | `{data['inputs_sha256']['S782M']}` | {h['S782M']['raw_rows']:,} | "
        f"{h['S782M']['dropped_bad_loc'] + h['S782M']['contam_dropped'] + h['S782M']['dropped_bad_type'] + h['S782M']['dropped_bad_date'] + h['S782M']['dropped_bad_nclicks_or_ici']:,} "
        f"(contam {h['S782M']['contam_dropped']:,}, ICI/nclicks {h['S782M']['dropped_bad_nclicks_or_ici']:,}) | "
        f"{h['S782M']['exact_dups_dropped'] + h['S782M']['dropped_t3340_second']:,} ({h['S782M']['dropped_t3340_second']} listed second copies, {h['S782M']['exact_dups_dropped']} further exact) | {h['S782M']['kept_rows']:,} | "
        f"{h['S782M']['kept_conf80']:,} with `codamax >= 0.80`; {h['S782M']['dropped_t3340_second']} clean second copies left out ([T-3340](../../experiments/mediterranean-repeats/README.md)) |",
        f"| [S01](../../SOURCES.md#s01-dominica-dialogues) | `DominicaCodas.csv` + [`tools/coda-pairs.csv`](../../tools/coda-pairs.csv) | `{data['inputs_sha256']['S01']}` | {h['S01']['raw_rows']:,} | "
        f"{h['S01']['dropped_bad_clan'] + h['S01']['dropped_bad_type'] + h['S01']['dropped_bad_date'] + h['S01']['dropped_bad_nclicks_or_ici']:,} "
        f"(type/noise {h['S01']['dropped_bad_type']:,}, ICI/nclicks {h['S01']['dropped_bad_nclicks_or_ici']:,}) | "
        f"{h['S01']['dropped_coda_pairs_after_hygiene'] + h['S01']['exact_dups_dropped_after_pairs']:,} "
        f"({h['S01']['dropped_coda_pairs_after_hygiene']:,} `coda-pairs` + {h['S01']['exact_dups_dropped_after_pairs']} exact) | {h['S01']['kept_rows']:,} | "
        f"{h['S01']['kept_rows_nopairs']:,} without `coda-pairs` ([T-3074](../../tools/coda-pairs.md), [T-2793](../../experiments/one-day-two-names/README.md)); `coda-pairs.csv` SHA-256 `{data['inputs_sha256']['CODA_PAIRS'][:16]}...` |",
        f"| **Total** | 3 catalogues | Verified | **{total_raw:,}** | **{total_raw - total_kept - h['S02']['exact_dups_dropped'] - h['S782M']['exact_dups_dropped'] - h['S782M']['dropped_t3340_second'] - h['S01']['dropped_coda_pairs_after_hygiene'] - h['S01']['exact_dups_dropped_after_pairs']:,}** | **{h['S02']['exact_dups_dropped'] + h['S782M']['exact_dups_dropped'] + h['S782M']['dropped_t3340_second'] + h['S01']['dropped_coda_pairs_after_hygiene'] + h['S01']['exact_dups_dropped_after_pairs']:,}** | **{total_kept:,}** | 11 cohorts across 3 oceans |",
        "",
        "## 3. Primary `RAREF_500` Results (All 11 Cohorts)",
        "",
        "Each cohort is rarefied at `N = 500` codas (`B = 200` draws without replacement) with `B_boot = 1,000` date-cluster bootstrap replicates (`ci_lo, ci_hi` = 2.5%–97.5% quantiles).",
        "",
        "| Cohort | Ocean | `N` calls | `D` dates | `K_full` | Dominant date (calls, share) | Rarefied `K` (mean ± SD) | Rarefied `J` (mean ± raref SD) | Date-boot `J` 95% CI (SD) | Rarefied `Top-1` | Rarefied `Top-3` | Zipf `s` (mean; boot 95% CI) | Zipf `R^2` | Boot fallbacks |",
        "| --- | --- | ---: | ---: | ---: | --- | ---: | ---: | --- | ---: | ---: | --- | ---: | ---: |",
    ]

    for key in COHORT_ORDER:
        c = p500["cohorts"][key]
        rs = c["rarefaction"]["summary"]
        bs = c["date_bootstrap"]["summary"]
        fb = c["date_bootstrap"]["fallback_with_replacement"]
        lines.append(
            f"| `{key}` | {OCEAN_MAP[c['catalogue']]} | {c['n_calls']:,} | {c['n_dates']} | {c['n_types_full']} | "
            f"`{c['dominant_date']}` ({c['dominant_date_calls']:,}, {fpct(c['dominant_date_share'], 1)}) | "
            f"`{f2(rs['K']['mean'])}` ± `{f2(rs['K']['sd'])}` | "
            f"`{f4(rs['J']['mean'])}` ± `{f4(rs['J']['sd'])}` | "
            f"`{fmt_ci(bs['J'], 4)}` (`{f4(bs['J']['sd'])}`) | "
            f"`{fpct(rs['top1_share']['mean'], 2)}` | `{fpct(rs['top3_share']['mean'], 2)}` | "
            f"`{f3(rs['zipf_s']['mean'])}`; `{fmt_ci(bs['zipf_s'], 3)}` | "
            f"`{f3(rs['zipf_r2']['mean'])}` | {fb}/1,000 |"
        )

    lines.extend(
        [
            "",
            "## 4. Cross-Cohort & Within-`S02` Heterogeneity (`RAREF_500`)",
            "",
            "| Scope & Metric | `C` | Mean | `SD_between` | Min to Max (Range) | IQR | `RMS_SD_raref` (Ratio) | `RMS_SD_boot` (Ratio) | Cochran `Q_boot` | `I^2` | `p_Q` | Disjoint CI pairs |",
            "| --- | ---: | ---: | ---: | --- | ---: | --- | --- | --- | ---: | ---: | --- |",
            _het_row("All 11 cohorts · `K` (richness)", het_all, "K", True, 2),
            _het_row("All 11 cohorts · `J` (evenness)", het_all, "J", True, 4),
            _het_row("All 11 cohorts · `Top-1` share", het_all, "top1_share", True, 4),
            _het_row("All 11 cohorts · `Top-3` share", het_all, "top3_share", True, 4),
            _het_row("All 11 cohorts · Zipf `s`", het_all, "zipf_s", True, 4),
            _het_row("Within `S02` (7 clans) · `K`", het_s02, "K", True, 2),
            _het_row("Within `S02` (7 clans) · `J`", het_s02, "J", True, 4),
            _het_row("Within `S02` (7 clans) · `Top-1`", het_s02, "top1_share", True, 4),
            _het_row("Within `S02` (7 clans) · `Top-3`", het_s02, "top3_share", True, 4),
            _het_row("Within `S02` (7 clans) · Zipf `s`", het_s02, "zipf_s", True, 4),
            "",
            "## 5. Richness–Evenness & Concentration Correlations",
            "",
            "| Regime & Pair | `C` | Spearman `rho` | Perm `p` (20,000 draws) | `t`-test `p` | Pearson `r` | Perm `p` | `t`-test `p` |",
            "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
    )

    for label, cobj in (
        ("`RAREF_500` · `K` vs `J` (primary)", corrs["K_vs_J"]),
        ("`RAREF_500` · `K` vs Zipf `s`", corrs["K_vs_zipf_s"]),
        ("`RAREF_500` · `K` vs `Top-1` share", corrs["K_vs_top1_share"]),
        ("`DATE_BALANCED_1PER_DATE` · `K` vs `J`", db_full["corr_K_vs_J"]),
    ):
        lines.append(
            f"| {label} | {cobj['n']} | `{fs4(cobj['spearman_rho'])}` | `{fmt_p(cobj['spearman_p_perm'])}` | `{fmt_p(cobj['spearman_p_t'])}` | "
            f"`{fs4(cobj['pearson_r'])}` | `{fmt_p(cobj['pearson_p_perm'])}` | `{fmt_p(cobj['pearson_p_t'])}` |"
        )

    lines.extend(
        [
            "",
            "## 6. Pre-Registered Verdict Gates",
            "",
            "### `UNIVERSAL_CONCENTRATION` Gate Check",
            "",
            "| Gate | Condition | Observed | Result |",
            "| --- | --- | --- | --- |",
            f"| `ratio_vs_boot(J)` | `<= 1.5` | `{f3(j_all['ratio_vs_boot'])}` | **{_gate_badge(uc['ratio_boot_J_le_1p5'])}** |",
            f"| `ratio_vs_boot(s)` | `<= 1.5` | `{f3(s_all['ratio_vs_boot'])}` | **{_gate_badge(uc['ratio_boot_s_le_1p5'])}** |",
            f"| `SD_between(J)` | `< 0.05` | `{f4(j_all['sd_between'])}` | **{_gate_badge(uc['sd_J_lt_0p05'])}** |",
            f"| `SD_between(s)` | `< 0.15` | `{f4(s_all['sd_between'])}` | **{_gate_badge(uc['sd_s_lt_0p15'])}** |",
            f"| `I^2(J)` | `< 50%` | `{fpct(j_all['i2_boot'], 1)}` | **{_gate_badge(uc['i2_J_lt_0p50'])}** |",
            f"| `I^2(s)` | `< 50%` | `{fpct(s_all['i2_boot'], 1)}` | **{_gate_badge(uc['i2_s_lt_0p50'])}** |",
            f"| `DATE_BALANCED_1PER_DATE` narrow | `SD_between(J) < 0.05` or `ratio_vs_raref <= 1.5` | `SD = {f4(db_j['sd_between'])}`, `ratio = {f3(db_j['ratio_vs_raref'])}` | **{_gate_badge(uc['datebal_narrow'])}** |",
            f"| `LLDO` narrow | `SD_between(J) < 0.05` or `ratio_vs_boot <= 1.5` | `SD = {f4(lldo['heterogeneity_all']['J']['sd_between'])}`, `ratio = {f3(lldo['heterogeneity_all']['J']['ratio_vs_boot'])}` | **{_gate_badge(uc['lldo_narrow'])}** |",
            f"| `S02_NUMERIC_ID` narrow | `SD_between(J) < 0.05` or `ratio_vs_boot <= 1.5` | `SD = {f4(num_id['heterogeneity_all']['J']['sd_between'])}`, `ratio = {f3(num_id['heterogeneity_all']['J']['ratio_vs_boot'])}` | **{_gate_badge(uc['num_id_narrow'])}** |",
            "",
            "### `COHORT_DIVERGENT` Gate Check",
            "",
            "| Gate | Condition | Observed | Result |",
            "| --- | --- | --- | --- |",
            f"| Primary `ratio_vs_boot(J)` | `>= 2.0` | `{f3(j_all['ratio_vs_boot'])}` | **{_gate_badge(dc['primary_J_ratio_ge_2'])}** |",
            f"| Primary `I^2(J)` | `>= 75%` | `{fpct(j_all['i2_boot'], 1)}` | **{_gate_badge(dc['primary_J_i2_ge_0p75'])}** |",
            f"| Primary `p_Q(J)` | `< 0.001` | `{fmt_p(j_all['p_q_boot'])}` | **{_gate_badge(dc['primary_J_p_lt_0p001'])}** |",
            f"| Primary concentration metric (`s`, `Top-1`, `Top-3`) | `>= 1` passes all 3 gates | `{', '.join(dc['primary_conc_metrics_passing'])}` (`{f3(s_all['ratio_vs_boot'])}x`, `{f3(t1_all['ratio_vs_boot'])}x`, `{f3(t3_all['ratio_vs_boot'])}x`) | **{_gate_badge(dc['primary_conc_metric_passes'])}** |",
            f"| `RAREF_300` `ratio_vs_boot(J)` | `>= 2.0` | `{f3(s300['heterogeneity_all']['J']['ratio_vs_boot'])}` | **{_gate_badge(dc['raref300_J_ratio_ge_2'])}** |",
            f"| `DATE_BALANCED_1PER_DATE` `ratio_vs_raref(J)` | `>= 2.0` | `{f3(db_j['ratio_vs_raref'])}` | **{_gate_badge(dc['datebal_J_ratio_raref_ge_2'])}** |",
            f"| `DATE_BALANCED_1PER_DATE` `SD_between(J)` | `>= 0.04` | `{f4(db_j['sd_between'])}` | **{_gate_badge(dc['datebal_J_sd_ge_0p04'])}** |",
            f"| `LLDO` `ratio_vs_boot(J)` | `>= 2.0` | `{f3(lldo['heterogeneity_all']['J']['ratio_vs_boot'])}` | **{_gate_badge(dc['lldo_J_ratio_ge_2'])}** |",
            f"| `S02_NUMERIC_ID` `ratio_vs_boot(J)` | `>= 2.0` | `{f3(num_id['heterogeneity_all']['J']['ratio_vs_boot'])}` | **{_gate_badge(dc['num_id_J_ratio_ge_2'])}** |",
            f"| Within-`S02` `ratio_vs_boot(J)` | `>= 2.0` | `{f3(j_s02['ratio_vs_boot'])}` | **{_gate_badge(dc['within_s02_J_ratio_ge_2'])}** |",
            f"| Within-`S02` `p_Q(J)` | `< 0.001` | `{fmt_p(j_s02['p_q_boot'])}` | **{_gate_badge(dc['within_s02_J_p_lt_0p001'])}** |",
            "",
            f"Because `UNIVERSAL_CONCENTRATION` is rejected and two `COHORT_DIVERGENT` gates fail (`DATE_BALANCED_1PER_DATE` `ratio_vs_raref(J) = {f3(db_j['ratio_vs_raref'])} < 2.0` and within-`S02` `ratio_vs_boot(J) = {f3(j_s02['ratio_vs_boot'])} < 2.0`), the pre-registered verdict is **`{verdict}`** (`{dest}`).",
            "",
            "## 7. Sensitivity Analyses",
            "",
            "### 7.1 Sensitivity Overview (`J` Heterogeneity Across Regimes)",
            "",
            "| Regime | Scope | `C` | Mean `J` | `SD_between(J)` | `RMS_SD_raref` (`Ratio`) | `RMS_SD_boot` (`Ratio`) | `I^2(J)` | `p_Q(J)` |",
            "| --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: |",
            f"| `RAREF_500` (primary) | All 11 | {j_all['n_cohorts']} | `{f4(j_all['mean'])}` | `{f4(j_all['sd_between'])}` | `{f4(j_all['rms_sd_raref'])}` (`{f3(j_all['ratio_vs_raref'])}x`) | `{f4(j_all['rms_sd_boot'])}` (`{f3(j_all['ratio_vs_boot'])}x`) | `{fpct(j_all['i2_boot'], 1)}` | `{fmt_p(j_all['p_q_boot'])}` |",
            f"| `RAREF_500` (primary) | `S02` only | {j_s02['n_cohorts']} | `{f4(j_s02['mean'])}` | `{f4(j_s02['sd_between'])}` | `{f4(j_s02['rms_sd_raref'])}` (`{f3(j_s02['ratio_vs_raref'])}x`) | `{f4(j_s02['rms_sd_boot'])}` (`{f3(j_s02['ratio_vs_boot'])}x`) | `{fpct(j_s02['i2_boot'], 1)}` | `{fmt_p(j_s02['p_q_boot'])}` |",
            f"| `RAREF_300` | All 11 | {s300['heterogeneity_all']['J']['n_cohorts']} | `{f4(s300['heterogeneity_all']['J']['mean'])}` | `{f4(s300['heterogeneity_all']['J']['sd_between'])}` | `{f4(s300['heterogeneity_all']['J']['rms_sd_raref'])}` (`{f3(s300['heterogeneity_all']['J']['ratio_vs_raref'])}x`) | `{f4(s300['heterogeneity_all']['J']['rms_sd_boot'])}` (`{f3(s300['heterogeneity_all']['J']['ratio_vs_boot'])}x`) | `{fpct(s300['heterogeneity_all']['J']['i2_boot'], 1)}` | `{fmt_p(s300['heterogeneity_all']['J']['p_q_boot'])}` |",
            f"| `RAREF_300` | `S02` only | {s300['heterogeneity_s02']['J']['n_cohorts']} | `{f4(s300['heterogeneity_s02']['J']['mean'])}` | `{f4(s300['heterogeneity_s02']['J']['sd_between'])}` | `{f4(s300['heterogeneity_s02']['J']['rms_sd_raref'])}` (`{f3(s300['heterogeneity_s02']['J']['ratio_vs_raref'])}x`) | `{f4(s300['heterogeneity_s02']['J']['rms_sd_boot'])}` (`{f3(s300['heterogeneity_s02']['J']['ratio_vs_boot'])}x`) | `{fpct(s300['heterogeneity_s02']['J']['i2_boot'], 1)}` | `{fmt_p(s300['heterogeneity_s02']['J']['p_q_boot'])}` |",
            f"| `DATE_BALANCED_1PER_DATE` | All 11 | {db_j['n_cohorts']} | `{f4(db_j['mean'])}` | `{f4(db_j['sd_between'])}` | `{f4(db_j['rms_sd_raref'])}` (`{f3(db_j['ratio_vs_raref'])}x`) | — | — | — |",
            f"| `DATE_BALANCED_1PER_DATE` | `S02` only | {db_s02_j['n_cohorts']} | `{f4(db_s02_j['mean'])}` | `{f4(db_s02_j['sd_between'])}` | `{f4(db_s02_j['rms_sd_raref'])}` (`{f3(db_s02_j['ratio_vs_raref'])}x`) | — | — | — |",
            f"| `LLDO` (omit top date) | All 11 | {lldo['heterogeneity_all']['J']['n_cohorts']} | `{f4(lldo['heterogeneity_all']['J']['mean'])}` | `{f4(lldo['heterogeneity_all']['J']['sd_between'])}` | `{f4(lldo['heterogeneity_all']['J']['rms_sd_raref'])}` (`{f3(lldo['heterogeneity_all']['J']['ratio_vs_raref'])}x`) | `{f4(lldo['heterogeneity_all']['J']['rms_sd_boot'])}` (`{f3(lldo['heterogeneity_all']['J']['ratio_vs_boot'])}x`) | `{fpct(lldo['heterogeneity_all']['J']['i2_boot'], 1)}` | `{fmt_p(lldo['heterogeneity_all']['J']['p_q_boot'])}` |",
            f"| `LLDO` (omit top date) | `S02` only | {lldo['heterogeneity_s02']['J']['n_cohorts']} | `{f4(lldo['heterogeneity_s02']['J']['mean'])}` | `{f4(lldo['heterogeneity_s02']['J']['sd_between'])}` | `{f4(lldo['heterogeneity_s02']['J']['rms_sd_raref'])}` (`{f3(lldo['heterogeneity_s02']['J']['ratio_vs_raref'])}x`) | `{f4(lldo['heterogeneity_s02']['J']['rms_sd_boot'])}` (`{f3(lldo['heterogeneity_s02']['J']['ratio_vs_boot'])}x`) | `{fpct(lldo['heterogeneity_s02']['J']['i2_boot'], 1)}` | `{fmt_p(lldo['heterogeneity_s02']['J']['p_q_boot'])}` |",
            f"| `S02_NUMERIC_ID` | All 11 | {num_id['heterogeneity_all']['J']['n_cohorts']} | `{f4(num_id['heterogeneity_all']['J']['mean'])}` | `{f4(num_id['heterogeneity_all']['J']['sd_between'])}` | `{f4(num_id['heterogeneity_all']['J']['rms_sd_raref'])}` (`{f3(num_id['heterogeneity_all']['J']['ratio_vs_raref'])}x`) | `{f4(num_id['heterogeneity_all']['J']['rms_sd_boot'])}` (`{f3(num_id['heterogeneity_all']['J']['ratio_vs_boot'])}x`) | `{fpct(num_id['heterogeneity_all']['J']['i2_boot'], 1)}` | `{fmt_p(num_id['heterogeneity_all']['J']['p_q_boot'])}` |",
            f"| `S02_NUMERIC_ID` | `S02` only | {num_id['heterogeneity_s02']['J']['n_cohorts']} | `{f4(num_id['heterogeneity_s02']['J']['mean'])}` | `{f4(num_id['heterogeneity_s02']['J']['sd_between'])}` | `{f4(num_id['heterogeneity_s02']['J']['rms_sd_raref'])}` (`{f3(num_id['heterogeneity_s02']['J']['ratio_vs_raref'])}x`) | `{f4(num_id['heterogeneity_s02']['J']['rms_sd_boot'])}` (`{f3(num_id['heterogeneity_s02']['J']['ratio_vs_boot'])}x`) | `{fpct(num_id['heterogeneity_s02']['J']['i2_boot'], 1)}` | `{fmt_p(num_id['heterogeneity_s02']['J']['p_q_boot'])}` |",
            f"| `S02_NO_COARSE_1992_93` | All 11 | {no_coarse['heterogeneity_all']['J']['n_cohorts']} | `{f4(no_coarse['heterogeneity_all']['J']['mean'])}` | `{f4(no_coarse['heterogeneity_all']['J']['sd_between'])}` | `{f4(no_coarse['heterogeneity_all']['J']['rms_sd_raref'])}` (`{f3(no_coarse['heterogeneity_all']['J']['ratio_vs_raref'])}x`) | `{f4(no_coarse['heterogeneity_all']['J']['rms_sd_boot'])}` (`{f3(no_coarse['heterogeneity_all']['J']['ratio_vs_boot'])}x`) | `{fpct(no_coarse['heterogeneity_all']['J']['i2_boot'], 1)}` | `{fmt_p(no_coarse['heterogeneity_all']['J']['p_q_boot'])}` |",
            f"| `S782M_CONF80` | `BAL`/`HEL` | {s782m_c80['heterogeneity_all']['J']['n_cohorts']} | `{f4(s782m_c80['heterogeneity_all']['J']['mean'])}` | `{f4(s782m_c80['heterogeneity_all']['J']['sd_between'])}` | `{f4(s782m_c80['heterogeneity_all']['J']['rms_sd_raref'])}` (`{f3(s782m_c80['heterogeneity_all']['J']['ratio_vs_raref'])}x`) | `{f4(s782m_c80['heterogeneity_all']['J']['rms_sd_boot'])}` (`{f3(s782m_c80['heterogeneity_all']['J']['ratio_vs_boot'])}x`) | `{fpct(s782m_c80['heterogeneity_all']['J']['i2_boot'], 1)}` | `{fmt_p(s782m_c80['heterogeneity_all']['J']['p_q_boot'])}` |",
            f"| `S01_NO_PAIRS_DEDUP` | `EC1`/`EC2` | {s01_np['heterogeneity_all']['J']['n_cohorts']} | `{f4(s01_np['heterogeneity_all']['J']['mean'])}` | `{f4(s01_np['heterogeneity_all']['J']['sd_between'])}` | `{f4(s01_np['heterogeneity_all']['J']['rms_sd_raref'])}` (`{f3(s01_np['heterogeneity_all']['J']['ratio_vs_raref'])}x`) | `{f4(s01_np['heterogeneity_all']['J']['rms_sd_boot'])}` (`{f3(s01_np['heterogeneity_all']['J']['ratio_vs_boot'])}x`) | `{fpct(s01_np['heterogeneity_all']['J']['i2_boot'], 1)}` | `{fmt_p(s01_np['heterogeneity_all']['J']['p_q_boot'])}` |",
            "",
            f"Note on `DATE_BALANCED_MIN_D`: because `S01:EC2` has only `D_min = {db_min['d_min']}` distinct recording dates (`< 20` pre-registered floor), `DATE_BALANCED_MIN_D` is flagged ineligible (`eligible = {str(db_min['eligible']).lower()}`).",
            "",
            "### 7.2 `DATE_BALANCED_1PER_DATE` & `LLDO` Per-Cohort Detail",
            "",
            "| Cohort | `1/date` `D` | `1/date` `K` | `1/date` `J` (± SD) | `1/date` `Top-1` | `1/date` Zipf `s` | `LLDO` omitted date (calls) | `LLDO` rem. (`D`) | `LLDO` `J` (boot 95% CI) | `LLDO` Zipf `s` |",
            "| --- | ---: | ---: | ---: | ---: | ---: | --- | ---: | --- | ---: |",
        ]
    )

    for key in COHORT_ORDER:
        dbc = db_full["cohorts"][key]["summary"]
        d_tot = db_full["cohorts"][key]["n_dates_total"]
        lc = lldo["cohorts"][key]
        lrs = lc["rarefaction"]["summary"]
        lbs = lc["date_bootstrap"]["summary"]
        lines.append(
            f"| `{key}` | {d_tot} | `{f2(dbc['K']['mean'])}` | `{f4(dbc['J']['mean'])}` (± `{f4(dbc['J']['sd'])}`) | "
            f"`{fpct(dbc['top1_share']['mean'], 2)}` | `{f3(dbc['zipf_s']['mean'])}` | "
            f"`{lc['omitted_date']}` ({lc['omitted_calls']:,}) | {lc['n_calls_remaining']:,} ({lc['n_dates_remaining']}) | "
            f"`{f4(lrs['J']['mean'])}` `{fmt_ci(lbs['J'], 4)}` | `{f3(lrs['zipf_s']['mean'])}` |"
        )

    lines.extend(
        [
            "",
            "### 7.3 Catalogue-Hygiene Sensitivities (Cohort Level)",
            "",
            f"- **`S02:REG` without `2000-04-09`:** Omitting `1,961` calls leaves `{reg_nodom['n_calls']:,}` calls across `{reg_nodom['n_dates']}` dates; "
            f"rarefied `J` increases from `{f4(reg_orig['rarefaction']['summary']['J']['mean'])}` (boot `{fmt_ci(reg_orig['date_bootstrap']['summary']['J'], 4)}`) "
            f"to `{f4(reg_nodom['rarefaction']['summary']['J']['mean'])}` (boot `{fmt_ci(reg_nodom['date_bootstrap']['summary']['J'], 4)}`), "
            f"while `Top-1` drops from `{fpct(reg_orig['rarefaction']['summary']['top1_share']['mean'], 2)}` to `{fpct(reg_nodom['rarefaction']['summary']['top1_share']['mean'], 2)}`.",
            f"- **`S02_NUMERIC_ID` (excluding `2,779` prefixed IDs):** All 7 `S02` clans remain `>= 1,098` calls (`SI` `{num_id['cohorts']['S02:SI']['n_calls']:,}`, `RI` `{num_id['cohorts']['S02:RI']['n_calls']:,}`, `FP` `{num_id['cohorts']['S02:FP']['n_calls']:,}`); "
            f"`S02:RI` drops in `K` (`63.15` -> `{f2(num_id['cohorts']['S02:RI']['rarefaction']['summary']['K']['mean'])}`) and `J` (`0.8234` -> `{f4(num_id['cohorts']['S02:RI']['rarefaction']['summary']['J']['mean'])}`), "
            f"and within-`S02` `ratio_vs_boot(J)` shifts from `{f3(j_s02['ratio_vs_boot'])}` to `{f3(num_id['heterogeneity_s02']['J']['ratio_vs_boot'])}` (`p_Q = {fmt_p(num_id['heterogeneity_s02']['J']['p_q_boot'])}`).",
            f"- **`S02_NO_COARSE_1992_93` (excluding `1,940` calls in 1992-06..1993-04):** Nearly identical (`all-11` `J` `SD = {f4(no_coarse['heterogeneity_all']['J']['sd_between'])}`, `ratio_vs_boot = {f3(no_coarse['heterogeneity_all']['J']['ratio_vs_boot'])}`; within-`S02` `ratio_vs_boot = {f3(no_coarse['heterogeneity_s02']['J']['ratio_vs_boot'])}`).",
            f"- **`S782M` with the frozen filter (`{data['frozen']['hygiene_stats']['S782M']['kept_t3340_second_rows']}` second copies kept) & `S782M_CONF80` (`codamax >= 0.80`):** "
            f"`BAL` `J` is `{f4(p500['cohorts']['S782M:BAL']['rarefaction']['summary']['J']['mean'])}` corrected vs `{f4(data['frozen']['primary_500']['cohorts']['S782M:BAL']['rarefaction']['summary']['J']['mean'])}` (frozen filter) vs `{f4(s782m_c80['cohorts']['S782M:BAL']['rarefaction']['summary']['J']['mean'])}` (`conf80`); "
            f"`HEL` `J` is `{f4(p500['cohorts']['S782M:HEL']['rarefaction']['summary']['J']['mean'])}` vs `{f4(data['frozen']['primary_500']['cohorts']['S782M:HEL']['rarefaction']['summary']['J']['mean'])}` vs `{f4(s782m_c80['cohorts']['S782M:HEL']['rarefaction']['summary']['J']['mean'])}`.",
            f"- **`S01_NO_PAIRS_DEDUP` (without `tools/coda-pairs.csv` removal):** `S01:EC1` keeps `{s01_np['cohorts']['S01:EC1']['n_calls']:,}` vs `{p500['cohorts']['S01:EC1']['n_calls']:,}` calls, shifting rarefied `J` minimally (`{f4(s01_np['cohorts']['S01:EC1']['rarefaction']['summary']['J']['mean'])}` vs `{f4(p500['cohorts']['S01:EC1']['rarefaction']['summary']['J']['mean'])}`); `S01:EC2` is unchanged (`849` calls).",
            "",
            "## 8. Competing Explanations & Limitations",
            "",
            f"1. **Recording-date bursts & sampling-day dominance:** When each recording date receives equal weight (`DATE_BALANCED_1PER_DATE`), within-`S02` between-clan dispersion vanishes relative to sampling uncertainty (`ratio_vs_raref(J) = {f3(db_s02_j['ratio_vs_raref'])}x`, `mean J = {f4(db_s02_j['mean'])}`), and the cross-cohort `K`–`J` correlation drops from `{fs4(corrs['K_vs_J']['spearman_rho'])}` (`p = {fmt_p(corrs['K_vs_J']['spearman_p_perm'])}`) to `{fs4(db_full['corr_K_vs_J']['spearman_rho'])}` (`p = {fmt_p(db_full['corr_K_vs_J']['spearman_p_perm'])}`). Much of the apparent evenness gradient inside `S02` and across cohorts reflects unequal burst-day sampling rather than a stable caller-independent repertoire law.",
            "2. **Cross-catalogue taxonomy granularity:** `S02` (OPTICS/hierarchical clustering yielding `54–85` types per clan), `S782M` (GMM clustering yielding `22–37` types), and `S01` (DSWP rhythm taxonomy yielding `15–24` types, dominated by `1+1+3`) define coda types with incompatible splitting granularities. Pielou's `J = H / ln(K)` does not remove taxonomy-induced concentration differences when one scheme lumps a dominant rhythm (`S01:EC2` `Top-1 = 73.29%`) while another splits sub-variants.",
            "3. **Non-independence & sparse date coverage:** All 7 Pacific cohorts share the `S02` pipeline and were originally delineated using coda repertoires; `S01:EC2` spans only `6` recording dates (`9/1000` date-cluster bootstrap draws required with-replacement fallback).",
            "",
            "## 9. Replay Commands",
            "",
            "```sh",
            "python3 -I experiments/clan-repertoire-evenness/score.py --self-test",
            "python3 -I experiments/clan-repertoire-evenness/score.py --s02 \"$D/S02/pacific_coda_data.csv\" --s782m \"$D/S782M/data_MedSpermWhales_AnalysedCodas.csv\" --s01 \"$D/S01/DominicaCodas.csv\"",
            "python3 -I experiments/clan-repertoire-evenness/check.py --s02 \"$D/S02/pacific_coda_data.csv\" --s782m \"$D/S782M/data_MedSpermWhales_AnalysedCodas.csv\" --s01 \"$D/S01/DominicaCodas.csv\"",
            "python3 -I experiments/clan-repertoire-evenness/render_docs.py --check",
            "```",
            "",
        ]
    )
    return "\n".join(lines)


def render_theory(data: dict[str, Any]) -> str:
    h = data["hygiene_stats"]
    p500 = data["primary_500"]
    sens = data["sensitivities"]
    s300 = sens["raref_300"]
    db_full = sens["date_balanced"]["full_dates_per_cohort"]
    lldo = sens["lldo"]
    num_id = sens["s02_numeric_id"]
    no_coarse = sens["s02_no_coarse_1992_93"]

    het_all = p500["heterogeneity_all"]
    het_s02 = p500["heterogeneity_s02"]
    corrs = p500["correlations"]
    j_all = het_all["J"]
    s_all = het_all["zipf_s"]
    t1_all = het_all["top1_share"]
    t3_all = het_all["top3_share"]
    j_s02 = het_s02["J"]
    db_j = db_full["heterogeneity_all"]["J"]
    db_s02_j = db_full["heterogeneity_s02"]["J"]
    reg_orig = p500["cohorts"]["S02:REG"]
    reg_nodom = lldo["reg_without_2000_04_09"]

    total_raw = h["S02"]["raw_rows"] + h["S782M"]["raw_rows"] + h["S01"]["raw_rows"]
    total_kept = h["S02"]["kept_rows"] + h["S782M"]["kept_rows"] + h["S01"]["kept_rows"]
    verdict = data["verdict"]
    dest = data["destination"]

    lines: list[str] = [
        f"# Repertoire concentration, Pielou evenness & Zipf slope across three oceans (`S02`, `S782M`, `S01`): `{verdict}`",
        "",
        "- **Status:** Pre-registered exploratory reanalysis of three familiar public coda catalogues "
        "([S02](../../SOURCES.md#s02-pacific-codas), [S782M](../../SOURCES.md#s782m-mediterranean-dialects), "
        "[S01](../../SOURCES.md#s01-dominica-dialogues)) — **does not alter any discovery or the translation progress bar**.",
        f"- **Plan & full report:** [plan.md](../../experiments/clan-repertoire-evenness/plan.md) (frozen at `{data['plan_commit']}`) · "
        "[report.md](../../experiments/clan-repertoire-evenness/report.md) · "
        "[score.py](../../experiments/clan-repertoire-evenness/score.py) · "
        "[check.py](../../experiments/clan-repertoire-evenness/check.py) · "
        "[render_docs.py](../../experiments/clan-repertoire-evenness/render_docs.py) · "
        "[inputs.sha256](../../experiments/clan-repertoire-evenness/inputs.sha256) · "
        "[results.json](../../experiments/clan-repertoire-evenness/results.json).",
        "- **Owner:** `@lebedevilya` with Antigravity · 2026-12-29.",
        f"- **Verdict:** **`{verdict}`** (`{dest}`).",
        "",
        *correction_section(data),
        "## Concise Summary",
        "",
        f"Across `{total_kept:,}` cleaned, deduplicated codas (`{total_raw:,}` raw rows) covering **11/11** qualifying cohorts (`N >= 500`) across three oceans "
        "(7 Pacific clans in `S02`, 2 Mediterranean cohorts in `S782M`, 2 Caribbean clans in `S01`), the hypothesis of a narrow universal repertoire-evenness / Zipf concentration regime (`UNIVERSAL_CONCENTRATION`) was **rejected**, "
        f"while the clean cross-cohort divergence hypothesis (`COHORT_DIVERGENT`) also failed two pre-registered robustness gates, yielding **`{verdict}`**:",
        "",
        "| Regime / Scope | `C` | Mean `J` | `SD_between(J)` | `ratio_vs_raref(J)` | `ratio_vs_boot(J)` | `I^2(J)` | `p_Q(J)` | Key conclusion |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |",
        f"| `RAREF_500` · All 11 cohorts | {j_all['n_cohorts']} | `{f4(j_all['mean'])}` | `{f4(j_all['sd_between'])}` | `{f3(j_all['ratio_vs_raref'])}x` | `{f3(j_all['ratio_vs_boot'])}x` | `{fpct(j_all['i2_boot'], 1)}` | `{fmt_p(j_all['p_q_boot'])}` | `J` spans `{f4(j_all['min'])}` (`S01:EC2`) to `{f4(j_all['max'])}` (`S02:SH`) |",
        f"| `RAREF_500` · Within `S02` (7 clans) | {j_s02['n_cohorts']} | `{f4(j_s02['mean'])}` | `{f4(j_s02['sd_between'])}` | `{f3(j_s02['ratio_vs_raref'])}x` | `{f3(j_s02['ratio_vs_boot'])}x` | `{fpct(j_s02['i2_boot'], 1)}` | `{fmt_p(j_s02['p_q_boot'])}` | **Fails `COHORT_DIVERGENT` gate** (`ratio_vs_boot < 2.0`) |",
        f"| `RAREF_300` · All 11 cohorts | {s300['heterogeneity_all']['J']['n_cohorts']} | `{f4(s300['heterogeneity_all']['J']['mean'])}` | `{f4(s300['heterogeneity_all']['J']['sd_between'])}` | `{f3(s300['heterogeneity_all']['J']['ratio_vs_raref'])}x` | `{f3(s300['heterogeneity_all']['J']['ratio_vs_boot'])}x` | `{fpct(s300['heterogeneity_all']['J']['i2_boot'], 1)}` | `{fmt_p(s300['heterogeneity_all']['J']['p_q_boot'])}` | Similar to `N = 500` |",
        f"| `DATE_BALANCED_1PER_DATE` · All 11 | {db_j['n_cohorts']} | `{f4(db_j['mean'])}` | `{f4(db_j['sd_between'])}` | `{f3(db_j['ratio_vs_raref'])}x` | — | — | — | **Fails `COHORT_DIVERGENT` gate** (`ratio_vs_raref < 2.0`) |",
        f"| `DATE_BALANCED_1PER_DATE` · `S02` | {db_s02_j['n_cohorts']} | `{f4(db_s02_j['mean'])}` | `{f4(db_s02_j['sd_between'])}` | `{f3(db_s02_j['ratio_vs_raref'])}x` | — | — | — | Within-`S02` dispersion disappears under 1/date sampling |",
        f"| `LLDO` (omit top date) · All 11 | {lldo['heterogeneity_all']['J']['n_cohorts']} | `{f4(lldo['heterogeneity_all']['J']['mean'])}` | `{f4(lldo['heterogeneity_all']['J']['sd_between'])}` | `{f3(lldo['heterogeneity_all']['J']['ratio_vs_raref'])}x` | `{f3(lldo['heterogeneity_all']['J']['ratio_vs_boot'])}x` | `{fpct(lldo['heterogeneity_all']['J']['i2_boot'], 1)}` | `{fmt_p(lldo['heterogeneity_all']['J']['p_q_boot'])}` | `S02:REG` rises `{f4(reg_orig['rarefaction']['summary']['J']['mean'])}` -> `{f4(reg_nodom['rarefaction']['summary']['J']['mean'])}` without `2000-04-09` |",
        f"| `S02_NUMERIC_ID` · All 11 | {num_id['heterogeneity_all']['J']['n_cohorts']} | `{f4(num_id['heterogeneity_all']['J']['mean'])}` | `{f4(num_id['heterogeneity_all']['J']['sd_between'])}` | `{f3(num_id['heterogeneity_all']['J']['ratio_vs_raref'])}x` | `{f3(num_id['heterogeneity_all']['J']['ratio_vs_boot'])}x` | `{fpct(num_id['heterogeneity_all']['J']['i2_boot'], 1)}` | `{fmt_p(num_id['heterogeneity_all']['J']['p_q_boot'])}` | Within-`S02` `ratio_vs_boot = {f3(num_id['heterogeneity_s02']['J']['ratio_vs_boot'])}x` |",
        f"| `S02_NO_COARSE_1992_93` · All 11 | {no_coarse['heterogeneity_all']['J']['n_cohorts']} | `{f4(no_coarse['heterogeneity_all']['J']['mean'])}` | `{f4(no_coarse['heterogeneity_all']['J']['sd_between'])}` | `{f3(no_coarse['heterogeneity_all']['J']['ratio_vs_raref'])}x` | `{f3(no_coarse['heterogeneity_all']['J']['ratio_vs_boot'])}x` | `{fpct(no_coarse['heterogeneity_all']['J']['i2_boot'], 1)}` | `{fmt_p(no_coarse['heterogeneity_all']['J']['p_q_boot'])}` | Coarse-step window exclusion leaves pattern intact |",
        "",
        "## Per-Cohort `RAREF_500` Estimates",
        "",
        "| Cohort | Ocean | Calls (`D` dates) | Rarefied `K` | Rarefied `J` (boot 95% CI) | `Top-1` | `Top-3` | Zipf `s` (boot 95% CI) | Date-bal. `J` |",
        "| --- | --- | ---: | ---: | --- | ---: | ---: | --- | ---: |",
    ]

    for key in COHORT_ORDER:
        c = p500["cohorts"][key]
        rs = c["rarefaction"]["summary"]
        bs = c["date_bootstrap"]["summary"]
        dbc = db_full["cohorts"][key]["summary"]
        lines.append(
            f"| `{key}` | {OCEAN_MAP[c['catalogue']]} | {c['n_calls']:,} ({c['n_dates']}) | `{f2(rs['K']['mean'])}` | "
            f"`{f4(rs['J']['mean'])}` `{fmt_ci(bs['J'], 4)}` | `{fpct(rs['top1_share']['mean'], 2)}` | `{fpct(rs['top3_share']['mean'], 2)}` | "
            f"`{f3(rs['zipf_s']['mean'])}` `{fmt_ci(bs['zipf_s'], 3)}` | `{f4(dbc['J']['mean'])}` |"
        )

    lines.extend(
        [
            "",
            "## Why It Failed & Key Caveats",
            "",
            f"- **Both universal concentration and clean cohort divergence fail:** `UNIVERSAL_CONCENTRATION` fails decisively on `RAREF_500` (`SD_between(J) = {f4(j_all['sd_between'])}`, `ratio_vs_boot(J) = {f3(j_all['ratio_vs_boot'])}x`, `I^2 = {fpct(j_all['i2_boot'], 1)}`, `p_Q = {fmt_p(j_all['p_q_boot'])}`; Zipf `s` `ratio_vs_boot = {f3(s_all['ratio_vs_boot'])}x`; `Top-1` `{f3(t1_all['ratio_vs_boot'])}x`; `Top-3` `{f3(t3_all['ratio_vs_boot'])}x`). Yet `COHORT_DIVERGENT` also fails two pre-registered gates: date-balanced sampling reduces all-11 `ratio_vs_raref(J)` to `{f3(db_j['ratio_vs_raref'])}x` (`< 2.0`), and within-`S02` alone gives `ratio_vs_boot(J) = {f3(j_s02['ratio_vs_boot'])}x` (`< 2.0`).",
            f"- **Richness–evenness correlation is date-burst dependent:** Under `RAREF_500`, rarefied richness `K` correlates strongly with evenness (`rho(K, J) = {fs4(corrs['K_vs_J']['spearman_rho'])}`, `p_perm = {fmt_p(corrs['K_vs_J']['spearman_p_perm'])}`) and inversely with Zipf slope (`rho(K, s) = {fs4(corrs['K_vs_zipf_s']['spearman_rho'])}`, `p_perm = {fmt_p(corrs['K_vs_zipf_s']['spearman_p_perm'])}`) and `Top-1` share (`rho(K, Top-1) = {fs4(corrs['K_vs_top1_share']['spearman_rho'])}`, `p_perm = {fmt_p(corrs['K_vs_top1_share']['spearman_p_perm'])}`). Under `DATE_BALANCED_1PER_DATE`, `rho(K, J)` collapses to `{fs4(db_full['corr_K_vs_J']['spearman_rho'])}` (`p_perm = {fmt_p(db_full['corr_K_vs_J']['spearman_p_perm'])}`).",
            f"- **Dominant-date leverage:** Omitting `REG`'s burst day `2000-04-09` (`{reg_orig['dominant_date_calls']:,}` calls, `{fpct(reg_orig['dominant_date_share'], 1)}`) raises `S02:REG` rarefied `J` from `{f4(reg_orig['rarefaction']['summary']['J']['mean'])}` to `{f4(reg_nodom['rarefaction']['summary']['J']['mean'])}`. `S01:EC2` spans only `{p500['cohorts']['S01:EC2']['n_dates']}` dates (`{p500['cohorts']['S01:EC2']['date_bootstrap']['fallback_with_replacement']}/1000` bootstrap fallbacks).",
            "- **Taxonomy-pipeline confound:** `S02` (OPTICS/hierarchical clustering), `S782M` (GMM clustering), and `S01` (DSWP rhythm labels) split codas at different granularities, preventing cross-ocean attribution of concentration differences to vocal ecology rather than clustering definitions.",
            "- **Next:** Measure repertoire concentration in a **taxonomy-free / unified acoustic representation** (e.g., density-equalized relative-ICI kernel entropy or matched-bandwidth embedding dispersion) within single localized callers across `>= 20` independent recording dates per cohort on unseen deployments.",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="Render report.md and theory note from results.json.")
    ap.add_argument("--results", type=Path, default=Path("experiments/clan-repertoire-evenness/results.json"))
    ap.add_argument("--report", type=Path, default=Path("experiments/clan-repertoire-evenness/report.md"))
    ap.add_argument("--check", action="store_true", help="Verify rendered files match disk without writing.")
    args = ap.parse_args()

    data = lead_with_correction(json.loads(args.results.read_text(encoding="utf-8")))
    theory_path = Path(data["destination"])

    report_text = render_report(data)
    theory_text = render_theory(data)

    if args.check:
        mismatches: list[str] = []
        for path, expected in ((args.report, report_text), (theory_path, theory_text)):
            if not path.exists():
                mismatches.append(f"Missing rendered file: {path}")
            elif path.read_text(encoding="utf-8") != expected:
                mismatches.append(f"Out-of-date rendered file: {path}")
        if mismatches:
            for msg in mismatches:
                print(f"RENDER CHECK FAIL: {msg}", file=sys.stderr)
            return 1
        print(f"RENDER CHECK PASS: {args.report} and {theory_path} match results.json exactly.")
        return 0

    args.report.parent.mkdir(parents=True, exist_ok=True)
    theory_path.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(report_text, encoding="utf-8")
    theory_path.write_text(theory_text, encoding="utf-8")
    print(f"Wrote {args.report} and {theory_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
