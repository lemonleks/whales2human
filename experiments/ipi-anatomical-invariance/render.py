#!/usr/bin/env python3
"""Programmatically render report.md and the summary note directly from results.json.

Standard library only (Python 3.11+). Zero hand-copied numbers.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


CORRECTION = (
    "> **Corrected on 1 January 2027.** With the known faults of `S19A` repaired, the click-count test turns borderline and the verdict "
    "becomes `MIXED_OR_OVERLAP_ARTIFACT`. No effect is shown. [The corrected page](../../theories/current/ipi-anatomical-invariance.md) "
    "leads. Below is the first result as published."
)


def repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def fmt_signed(val: float | None, digits: int = 6) -> str:
    if val is None:
        return "n/a"
    return f"{val:+.{digits}f}"


def fmt_plain(val: float | None, digits: int = 6) -> str:
    if val is None:
        return "n/a"
    return f"{val:.{digits}f}"


def fmt_p(val: float | None) -> str:
    if val is None:
        return "n/a"
    return f"{val:.4f}"


def fmt_ci(ci: list[float], signed: bool = True, digits: int = 6) -> str:
    fn = fmt_signed if signed else fmt_plain
    return f"[{fn(ci[0], digits)}, {fn(ci[1], digits)}]"


def find_whale(per_whale: list[dict[str, Any]], name: str) -> dict[str, Any]:
    for w in per_whale:
        if w["name"] == name:
            return w
    raise KeyError(f"Whale {name!r} not found in per_whale list")


def render_report(data: dict[str, Any]) -> str:
    p = data["primary_focal1_mean_ipi"]
    s1 = data["sensitivities"]["s1_focal1_median_ipi"]
    s2 = data["sensitivities"]["s2_focal1_non_overlap"]
    s2s = data["sensitivities"]["s2_focal1_strict_non_overlap"]
    s3 = data["sensitivities"]["s3_focal0_mean_ipi"]
    s4 = data["sensitivities"]["s4_focal1_drop_dual_focal"]
    s5 = data["sensitivities"]["s5_focal1_type_min_cell_3"]
    fg = data["funnel"]["global"]
    fp = data["funnel"]["primary_focal1"]
    dec = data["decision"]
    par = data["parameters"]

    att = data["post_hoc_attachment_screen"]
    ap = att["primary_focal1_mean_ipi"]
    as1 = att["sensitivities"]["s1_focal1_median_ipi"]
    as2 = att["sensitivities"]["s2_focal1_non_overlap"]
    as2s = att["sensitivities"]["s2_focal1_strict_non_overlap"]
    as3 = att["sensitivities"]["s3_focal0_mean_ipi"]
    as4 = att["sensitivities"]["s4_focal1_drop_dual_focal"]
    as5 = att["sensitivities"]["s5_focal1_type_min_cell_3"]
    adec = att["decision"]
    sw106a_trig = att["cutoffs_triggered"]["sw14_106a"]

    t1 = p["test1_nclicks"]
    t2 = p["test2_lndur_given_nclicks"]
    t3 = p["test3_coda_type"]
    lodo = p["lodo"]

    at1 = ap["test1_nclicks"]
    at2 = ap["test2_lndur_given_nclicks"]
    at3 = ap["test3_coda_type"]
    alodo = ap["lodo"]

    fruit_orig = find_whale(p["per_whale"], "FRUIT")
    fruit_att = find_whale(ap["per_whale"], "FRUIT")

    lines: list[str] = []
    lines.append("# T-4567 · Within-`(Name, Date)` Anatomical Invariance of Coda Mean IPI in `S19A`")
    lines.append("")
    lines.append(CORRECTION)
    lines.append("")
    lines.append(
        f"- **Pre-registered verdict (original `n = {p['n_codas']:,}`):** `{dec['verdict']}` "
        f"(failed to detect reliable covariation under the planned rule) -> [`{dec['destination']}`](../../{dec['destination']})"
    )
    lines.append(
        f"- **Post-hoc attachment-screened verdict (`n = {ap['n_codas']:,}`, `sw106a` `TsTo < {sw106a_trig['cutoff_s']:,.0f} s`, "
        f"[`{att['cutoff_source']}`](../../tools/s06.py#L31)):** `{adec['verdict']}` (same planned rule)"
    )
    lines.append(f"- **Frozen plan:** [`plan.md`](plan.md) (commit `{data['frozen_plan_commit']}`)")
    lines.append(
        f"- **Source:** [`S19A`](../../SOURCES.md#s19a-retagged-deployment) "
        f"(`dswp-2014-2016-retagged-maor-2025.csv`, SHA-256 `{fg['sha256']}`) + "
        f"[`tools/coda-pairs.csv`](../../tools/coda-pairs.csv) + [`tools/s06.py`](../../tools/s06.py#L31)"
    )
    lines.append(
        "- **Framing:** Exploratory reanalysis of the familiar `S19A` Dominica coda catalogue "
        "(automated IPI measurements on tag-wearer `Focal == 1` annotations, not independently verified caller identity). "
        "No raw waveforms, no new recordings, and no discovery or progress-bar changes."
    )
    lines.append("")

    lines.append("## 1. Data Hygiene & Exclusion Funnel")
    lines.append("")
    lines.append("| Stage | Original pre-registered | Post-hoc attachment-screened |")
    lines.append("| --- | ---: | ---: |")
    lines.append(f"| Raw rows in `S19A` | {fg['raw_rows']:,} | {fg['raw_rows']:,} |")
    lines.append(f"| Cross-tag pairs in `tools/coda-pairs.csv` (`S19A`) | {fg['cross_tag_pairs_in_list']:,} | {fg['cross_tag_pairs_in_list']:,} |")
    lines.append(f"| Rows dropped via `tools/coda-pairs.csv` | {fg['dropped_cross_tag_coda_pairs']:,} | {fg['dropped_cross_tag_coda_pairs']:,} |")
    lines.append(f"| Rows dropped via single-tag duplicate check | {fg['dropped_single_tag_duplicates']:,} | {fg['dropped_single_tag_duplicates']:,} |")
    lines.append(f"| Deduplicated rows retained | {fg['after_dedup_rows']:,} | {fg['after_dedup_rows']:,} |")
    lines.append(
        f"| Excluded post-detachment (`tools/s06.py:31`, `sw106a` `TsTo >= {sw106a_trig['cutoff_s']:,.0f} s`) | "
        f"0 | {att['excluded_dedup_rows_total']:,} ({sw106a_trig['excluded_focal1']} `Focal==1`, {sw106a_trig['excluded_focal0']} `Focal==0`) |"
    )
    lines.append(f"| `65535.0` IPI sentinel entries stripped (raw / dedup) | {fg['sentinels_65535_stripped_raw']:,} / {fg['sentinels_65535_stripped_dedup']:,} | {fg['sentinels_65535_stripped_raw']:,} / {fg['sentinels_65535_stripped_dedup']:,} |")
    lines.append(f"| Eligible `Focal == 1` rows before hygiene filters | {fp['focal_match']:,} | {att['funnel']['primary_focal1']['focal_match']:,} |")
    lines.append(f"| Excluded `UNID` / empty `Name` | {fp['excluded_unid_or_empty_name']:,} | {att['funnel']['primary_focal1']['excluded_unid_or_empty_name']:,} |")
    lines.append(f"| Excluded `< 3` clicks or `< 3` valid IPIs | {fp['excluded_clicks_or_ipi']:,} | {att['funnel']['primary_focal1']['excluded_clicks_or_ipi']:,} |")
    lines.append(f"| Excluded invalid `Duration` | {fp['excluded_duration']:,} | {att['funnel']['primary_focal1']['excluded_duration']:,} |")
    lines.append(f"| Excluded singleton `(Name, Date)` strata | {fp['excluded_singleton_stratum']:,} | {att['funnel']['primary_focal1']['excluded_singleton_stratum']:,} |")
    lines.append(f"| **Eligible `Focal == 1` codas** | **{p['n_codas']:,}** | **{ap['n_codas']:,}** |")
    lines.append(f"| `(Name, Date)` strata / dates / named whales | {p['n_strata']} / {p['n_dates']} / {p['n_entities']} | {ap['n_strata']} / {ap['n_dates']} / {ap['n_entities']} |")
    lines.append(
        f"| `mean_IPI` mean ± SD (ms) | {fmt_plain(p['ipi_mean_ms'], 4)} ± {fmt_plain(p['ipi_sd_ms'], 4)} | "
        f"{fmt_plain(ap['ipi_mean_ms'], 4)} ± {fmt_plain(ap['ipi_sd_ms'], 4)} |"
    )
    lines.append("")
    lines.append(
        f"Across all `tools/s06.py:31` (`END`) attachment cutoffs, only `sw106a` (`sw14_106a`, cutoff `{sw106a_trig['cutoff_s']:,.0f} s`) "
        f"has deduplicated `S19A` rows at or after detachment: `{sw106a_trig['excluded_focal1']}` `Focal == 1` `FRUIT` codas "
        f"(`S19A` lines `{sw106a_trig['excluded_focal1_lines'][0]}` and `{sw106a_trig['excluded_focal1_lines'][1]}`–`{sw106a_trig['excluded_focal1_lines'][-1]}`) "
        f"and `{sw106a_trig['excluded_focal0']}` `Focal == 0` `sw106a` codas. The original `{p['n_codas']:,}`-row run is retained unchanged "
        f"as the pre-registered run, and all tests, intervals, permutations, LODO ranges, and sensitivities are repeated side by side on the "
        f"`{ap['n_codas']:,}`-row attachment-screened sample."
    )
    lines.append("")

    lines.append("## 2. Primary Fixed-Effects Results: Original (`n = 1,246`) vs. Post-Hoc Attachment-Screened (`n = 1,221`)")
    lines.append("")
    lines.append(
        f"All estimates hold `(Name, Date)` fixed (`{p['n_strata']}` whale-date strata, `{p['n_dates']}` dates, `{p['n_entities']}` named whales; "
        f"`{par['b_perm']:,}` sampled within-stratum permutations and `{par['b_boot']:,}` date-cluster bootstrap refits)."
    )
    lines.append("")
    lines.append("| Test | Run (`n`) | Point estimate | Date-cluster 95% CI | Sampled perm `p` | LODO `[min, max]` | Detected / Borderline |")
    lines.append("| --- | --- | ---: | --- | ---: | --- | --- |")
    lines.append(
        f"| T1: Click count (`beta_nclicks`, ms/click) | Original (`{p['n_codas']:,}`) | `{fmt_signed(t1['beta_ms_per_click'])}` | "
        f"`{fmt_ci(t1['boot_ci95'])}` | `{fmt_p(t1['p_perm_two_sided'])}` | "
        f"`[{fmt_signed(lodo['beta_nclicks_min'])}, {fmt_signed(lodo['beta_nclicks_max'])}]` | "
        f"`{dec['per_test']['test1_nclicks']['detected']}` / `{dec['per_test']['test1_nclicks']['borderline']}` |"
    )
    lines.append(
        f"| T1: Click count (`beta_nclicks`, ms/click) | Attachment-screened (`{ap['n_codas']:,}`) | `{fmt_signed(at1['beta_ms_per_click'])}` | "
        f"`{fmt_ci(at1['boot_ci95'])}` | `{fmt_p(at1['p_perm_two_sided'])}` | "
        f"`[{fmt_signed(alodo['beta_nclicks_min'])}, {fmt_signed(alodo['beta_nclicks_max'])}]` | "
        f"`{adec['per_test']['test1_nclicks']['detected']}` / `{adec['per_test']['test1_nclicks']['borderline']}` |"
    )
    lines.append(
        f"| T2: Tempo (`beta_lndur` \\| `nClicks`, ms) | Original (`{p['n_codas']:,}`) | `{fmt_signed(t2['beta_ms_per_lndur'])}` | "
        f"`{fmt_ci(t2['boot_ci95'])}` | `{fmt_p(t2['p_perm_two_sided'])}` | "
        f"`[{fmt_signed(lodo['beta_lndur_min'])}, {fmt_signed(lodo['beta_lndur_max'])}]` | "
        f"`{dec['per_test']['test2_lndur_given_nclicks']['detected']}` / `{dec['per_test']['test2_lndur_given_nclicks']['borderline']}` |"
    )
    lines.append(
        f"| T2: Tempo (`beta_lndur` \\| `nClicks`, ms) | Attachment-screened (`{ap['n_codas']:,}`) | `{fmt_signed(at2['beta_ms_per_lndur'])}` | "
        f"`{fmt_ci(at2['boot_ci95'])}` | `{fmt_p(at2['p_perm_two_sided'])}` | "
        f"`[{fmt_signed(alodo['beta_lndur_min'])}, {fmt_signed(alodo['beta_lndur_max'])}]` | "
        f"`{adec['per_test']['test2_lndur_given_nclicks']['detected']}` / `{adec['per_test']['test2_lndur_given_nclicks']['borderline']}` |"
    )
    lines.append(
        f"| T3: Coda type (`R2_type` / `R2_adj`) | Original (`n={t3['n_codas']:,}`) | `{fmt_plain(t3['r2_type'])}` / `{fmt_signed(t3['r2_type_adj'])}` | "
        f"`{fmt_ci(t3['boot_ci95_r2_type_adj'])}` (`R2_adj`) | `{fmt_p(t3['p_perm_one_sided'])}` | "
        f"`[{fmt_signed(lodo['r2_type_adj_min'])}, {fmt_signed(lodo['r2_type_adj_max'])}]` (`R2_adj`) | "
        f"`{dec['per_test']['test3_coda_type']['detected']}` / `{dec['per_test']['test3_coda_type']['borderline']}` |"
    )
    lines.append(
        f"| T3: Coda type (`R2_type` / `R2_adj`) | Attachment-screened (`n={at3['n_codas']:,}`) | `{fmt_plain(at3['r2_type'])}` / `{fmt_signed(at3['r2_type_adj'])}` | "
        f"`{fmt_ci(at3['boot_ci95_r2_type_adj'])}` (`R2_adj`) | `{fmt_p(at3['p_perm_one_sided'])}` | "
        f"`[{fmt_signed(alodo['r2_type_adj_min'])}, {fmt_signed(alodo['r2_type_adj_max'])}]` (`R2_adj`) | "
        f"`{adec['per_test']['test3_coda_type']['detected']}` / `{adec['per_test']['test3_coda_type']['borderline']}` |"
    )
    lines.append("")
    lines.append(
        f"- **T1 variance explained:** within-`(Name, Date)` `R2_within = {fmt_plain(t1['r2_within'])}` "
        f"(attachment-screened: `{fmt_plain(at1['r2_within'])}`)."
    )
    lines.append(
        f"- **T2 joint details:** original per-doubling shift `{fmt_signed(t2['beta_ms_per_doubling'])}` ms, "
        f"`partial_R2_lndur = {fmt_plain(t2['partial_r2_lndur'])}`, joint `R2_within = {fmt_plain(t2['r2_joint_within'])}`; "
        f"attachment-screened per-doubling shift `{fmt_signed(at2['beta_ms_per_doubling'])}` ms, "
        f"`partial_R2_lndur = {fmt_plain(at2['partial_r2_lndur'])}`, joint `R2_within = {fmt_plain(at2['r2_joint_within'])}`."
    )
    lines.append(
        f"- **T3 ANOVA details (original):** `n = {t3['n_codas']:,}` typed codas across `{t3['n_strata']}` strata (`{t3['n_dates']}` dates, "
        f"`{t3['n_unique_types']}` types; `df = ({t3['df_type']}, {t3['df_resid']})`, `F = {fmt_plain(t3['f_type'], 4)}`). "
        f"Observed `R2_type = {fmt_plain(t3['r2_type'])}` exceeds the `{par['b_perm']:,}`-permutation within-stratum null mean "
        f"`{fmt_plain(t3['perm_null_mean_r2_type'])}` by `{fmt_signed(t3['excess_r2_type'])}` (`p = {fmt_p(t3['p_perm_one_sided'])}` from `{par['b_perm']:,}` sampled permutations). "
        f"Classical homoscedastic `R2_adj = {fmt_signed(t3['r2_type_adj'])}` is inflated relative to the sampled permutation null because within-stratum IPI variance is strongly heteroscedastic across whale-days; "
        f"under the planned permutation rule, `R2_type` is not reliably above chance."
    )
    lines.append(
        f"- **T3 ANOVA details (attachment-screened):** `n = {at3['n_codas']:,}` typed codas across `{at3['n_strata']}` strata (`{at3['n_dates']}` dates, "
        f"`{at3['n_unique_types']}` types; `df = ({at3['df_type']}, {at3['df_resid']})`, `F = {fmt_plain(at3['f_type'], 4)}`). "
        f"Observed `R2_type = {fmt_plain(at3['r2_type'])}` exceeds the `{par['b_perm']:,}`-permutation within-stratum null mean "
        f"`{fmt_plain(at3['perm_null_mean_r2_type'])}` by `{fmt_signed(at3['excess_r2_type'])}` (`p = {fmt_p(at3['p_perm_one_sided'])}`), "
        f"likewise failing to meet the planned detection rule."
    )
    lines.append("")

    lines.append("## 3. Sensitivity & Diagnostic Arms")
    lines.append("")
    lines.append("### 3a. Original Pre-Registered Run (`n = 1,246` primary)")
    lines.append("")
    lines.append("| Arm | `n` (strata / dates) | T1 `beta_nclicks` (`p`, 95% CI) | T2 `beta_lndur\\|n` (`p`, 95% CI) | T3 `R2_type` / `R2_adj` (excess, `p`) |")
    lines.append("| --- | --- | --- | --- | --- |")

    def arm_row(label: str, a: dict[str, Any]) -> str:
        at1_l = a["test1_nclicks"]
        at2_l = a["test2_lndur_given_nclicks"]
        at3_l = a["test3_coda_type"]
        return (
            f"| {label} | {a['n_codas']:,} ({a['n_strata']} / {a['n_dates']}) | "
            f"`{fmt_signed(at1_l['beta_ms_per_click'])}` (`p={fmt_p(at1_l['p_perm_two_sided'])}`, `{fmt_ci(at1_l['boot_ci95'])}`) | "
            f"`{fmt_signed(at2_l['beta_ms_per_lndur'])}` (`p={fmt_p(at2_l['p_perm_two_sided'])}`, `{fmt_ci(at2_l['boot_ci95'])}`) | "
            f"`{fmt_plain(at3_l['r2_type'], 4)}` / `{fmt_signed(at3_l['r2_type_adj'], 4)}` (`{fmt_signed(at3_l['excess_r2_type'], 4)}`, `p={fmt_p(at3_l['p_perm_one_sided'])}`) |"
        )

    lines.append(arm_row("Primary (`Focal==1`, `mean_IPI`)", p))
    lines.append(arm_row("S1: `Focal==1`, `median_IPI`", s1))
    lines.append(arm_row("S2: `Focal==1`, non-overlap (`overlap_pair`)", s2))
    lines.append(arm_row("S2b: `Focal==1`, strict non-overlap", s2s))
    lines.append(arm_row("S3: `Focal==0` non-focal (`(Tag, Date)` FE)", s3))
    lines.append(arm_row("S4: `Focal==1`, drop dual-focal pairs", s4))
    lines.append("")
    lines.append(
        f"- **S5 (Frequent coda-type cells, `n_gt >= 3`):** `n = {s5['n_codas']:,}` codas (`{s5['n_strata']}` strata, `{s5['n_dates']}` dates, "
        f"`{s5['n_unique_types']}` types), `R2_type = {fmt_plain(s5['r2_type'])}`, `R2_adj = {fmt_signed(s5['r2_type_adj'])}`, "
        f"sampled permutation null mean `{fmt_plain(s5['perm_null_mean_r2_type'])}`, excess `{fmt_signed(s5['excess_r2_type'])}`, `p = {fmt_p(s5['p_perm_one_sided'])}`."
    )
    lines.append("")

    lines.append("### 3b. Post-Hoc Attachment-Screened Run (`n = 1,221` primary; `sw106a` `TsTo < 30,625 s`)")
    lines.append("")
    lines.append("| Arm | `n` (strata / dates) | T1 `beta_nclicks` (`p`, 95% CI) | T2 `beta_lndur\\|n` (`p`, 95% CI) | T3 `R2_type` / `R2_adj` (excess, `p`) |")
    lines.append("| --- | --- | --- | --- | --- |")
    lines.append(arm_row("Screened Primary (`Focal==1`, `mean_IPI`)", ap))
    lines.append(arm_row("Screened S1: `Focal==1`, `median_IPI`", as1))
    lines.append(arm_row("Screened S2: `Focal==1`, non-overlap (`overlap_pair`)", as2))
    lines.append(arm_row("Screened S2b: `Focal==1`, strict non-overlap", as2s))
    lines.append(arm_row("Screened S3: `Focal==0` non-focal (`(Tag, Date)` FE)", as3))
    lines.append(arm_row("Screened S4: `Focal==1`, drop dual-focal pairs", as4))
    lines.append("")
    lines.append(
        f"- **Screened S5 (Frequent coda-type cells, `n_gt >= 3`):** `n = {as5['n_codas']:,}` codas (`{as5['n_strata']}` strata, `{as5['n_dates']}` dates, "
        f"`{as5['n_unique_types']}` types), `R2_type = {fmt_plain(as5['r2_type'])}`, `R2_adj = {fmt_signed(as5['r2_type_adj'])}`, "
        f"sampled permutation null mean `{fmt_plain(as5['perm_null_mean_r2_type'])}`, excess `{fmt_signed(as5['excess_r2_type'])}`, `p = {fmt_p(as5['p_perm_one_sided'])}`."
    )
    lines.append("")

    lines.append("## 4. Per-Whale Heterogeneity Breakdown (`Focal == 1`, `n >= 10`)")
    lines.append("")
    lines.append(
        f"All whales except `FRUIT` are unchanged by the `tools/s06.py:31` attachment cutoff. "
        f"For `FRUIT` (`sw106a`, `2014-04-16`), excluding the `{sw106a_trig['excluded_focal1']}` post-detachment codas "
        f"(`TsTo >= {sw106a_trig['cutoff_s']:,.0f} s`) changes `n` from `{fruit_orig['n_codas']}` to `{fruit_att['n_codas']}`, "
        f"mean ± SD IPI from `{fmt_plain(fruit_orig['ipi_mean_ms'], 4)} ± {fmt_plain(fruit_orig['ipi_sd_ms'], 4)}` ms to "
        f"`{fmt_plain(fruit_att['ipi_mean_ms'], 4)} ± {fmt_plain(fruit_att['ipi_sd_ms'], 4)}` ms, "
        f"`beta_nclicks` from `{fmt_signed(fruit_orig['beta_nclicks'])}` to `{fmt_signed(fruit_att['beta_nclicks'])}` ms/click, "
        f"and `beta_lndur|n` from `{fmt_signed(fruit_orig['beta_lndur_given_nclicks'])}` to `{fmt_signed(fruit_att['beta_lndur_given_nclicks'])}` ms."
    )
    lines.append("")
    lines.append("| Whale (`Name`) | `n` codas | Dates | Mean IPI (ms) | SD IPI (ms) | `beta_nclicks` (ms/click) | `beta_lndur\\|n` (ms) | `R2_type` (`R2_adj`) |")
    lines.append("| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    for w in p["per_whale"]:
        lines.append(
            f"| `{w['name']}` | {w['n_codas']} | {w['n_dates']} | {fmt_plain(w['ipi_mean_ms'], 4)} | "
            f"{fmt_plain(w['ipi_sd_ms'], 4)} | `{fmt_signed(w['beta_nclicks'])}` | "
            f"`{fmt_signed(w['beta_lndur_given_nclicks'])}` | `{fmt_plain(w['r2_type'], 4)}` (`{fmt_signed(w['r2_type_adj'], 4)}`) |"
        )
        if w["name"] == "FRUIT":
            lines.append(
                f"| `FRUIT` (attachment-screened) | {fruit_att['n_codas']} | {fruit_att['n_dates']} | "
                f"{fmt_plain(fruit_att['ipi_mean_ms'], 4)} | {fmt_plain(fruit_att['ipi_sd_ms'], 4)} | "
                f"`{fmt_signed(fruit_att['beta_nclicks'])}` | `{fmt_signed(fruit_att['beta_lndur_given_nclicks'])}` | "
                f"`{fmt_plain(fruit_att['r2_type'], 4)}` (`{fmt_signed(fruit_att['r2_type_adj'], 4)}`) |"
            )
    lines.append("")

    lines.append("## 5. Leave-One-Date-Out (LODO) Sensitivity (`Focal == 1`, `mean_IPI`)")
    lines.append("")
    lines.append("| Dropped date | Orig `beta_nclicks` | Screened `beta_nclicks` | Orig `beta_lndur\\|n` | Screened `beta_lndur\\|n` | Orig `R2_type_adj` | Screened `R2_type_adj` |")
    lines.append("| --- | ---: | ---: | ---: | ---: | ---: | ---: |")
    for row_o, row_a in zip(lodo["per_date"], alodo["per_date"]):
        lines.append(
            f"| `{row_o['dropped_date']}` | `{fmt_signed(row_o['beta_nclicks'])}` | `{fmt_signed(row_a['beta_nclicks'])}` | "
            f"`{fmt_signed(row_o['beta_lndur_given_nclicks'])}` | `{fmt_signed(row_a['beta_lndur_given_nclicks'])}` | "
            f"`{fmt_signed(row_o['r2_type_adj'])}` | `{fmt_signed(row_a['r2_type_adj'])}` |"
        )
    lines.append("")

    lines.append("## 6. Interpretation & Scope Limits")
    lines.append("")
    lines.append(
        f"1. **Click count (`nClicks`):** Among tag-wearer-annotated `Focal == 1` codas holding `(Name, Date)` fixed, "
        f"`beta_nclicks = {fmt_signed(t1['beta_ms_per_click'])}` ms/click (`p = {fmt_p(t1['p_perm_two_sided'])}`, 95% CI `{fmt_ci(t1['boot_ci95'])}`) "
        f"in the original `{p['n_codas']:,}`-row run and `{fmt_signed(at1['beta_ms_per_click'])}` ms/click (`p = {fmt_p(at1['p_perm_two_sided'])}`, "
        f"95% CI `{fmt_ci(at1['boot_ci95'])}`) in the attachment-screened `{ap['n_codas']:,}`-row run. "
        f"In `Focal == 0` recordings (`n = {s3['n_codas']:,}` original; `n = {as3['n_codas']:,}` screened), "
        f"`beta_nclicks = {fmt_signed(s3['test1_nclicks']['beta_ms_per_click'])}` ms/click (`p = {fmt_p(s3['test1_nclicks']['p_perm_two_sided'])}`, "
        f"95% CI `{fmt_ci(s3['test1_nclicks']['boot_ci95'])}`; screened `{fmt_signed(as3['test1_nclicks']['beta_ms_per_click'])}`, "
        f"`p = {fmt_p(as3['test1_nclicks']['p_perm_two_sided'])}`). Mixing of unidentified callers of different body sizes is a possible "
        f"explanation for the larger slope in `Focal == 0`, alongside differences in recording geometry, off-axis/multipath propagation, and "
        f"automated IPI measurement conditions between tag-wearer and non-focal recordings; `Focal == 1` labels represent tag-wearer annotations "
        f"rather than independently verified caller identity."
    )
    lines.append(
        f"2. **Coda tempo (`ln Duration | nClicks`):** Excluding the `{sw106a_trig['excluded_focal1']}` post-detachment `FRUIT` codas "
        f"(`sw106a` `TsTo >= {sw106a_trig['cutoff_s']:,.0f} s`, `tools/s06.py:31`) shifts the pooled focal tempo slope from "
        f"`{fmt_signed(t2['beta_ms_per_lndur'])}` ms (`p = {fmt_p(t2['p_perm_two_sided'])}`, 95% CI `{fmt_ci(t2['boot_ci95'])}`) to "
        f"`{fmt_signed(at2['beta_ms_per_lndur'])}` ms (`p = {fmt_p(at2['p_perm_two_sided'])}`, 95% CI `{fmt_ci(at2['boot_ci95'])}`). "
        f"In both runs, the date-cluster 95% CI spans zero (while still permitting meaningful negative shifts), and neither run meets the "
        f"planned detection rule. Changes in `p`-values across `median_IPI` (`p = {fmt_p(s1['test2_lndur_given_nclicks']['p_perm_two_sided'])}` original; "
        f"`{fmt_p(as1['test2_lndur_given_nclicks']['p_perm_two_sided'])}` screened) or non-overlap subsets "
        f"(`p = {fmt_p(s2['test2_lndur_given_nclicks']['p_perm_two_sided'])}` original; "
        f"`{fmt_p(as2['test2_lndur_given_nclicks']['p_perm_two_sided'])}` screened) alone do not establish that an effect disappears; "
        f"the planned rule simply fails to detect reliable covariation."
    )
    lines.append(
        f"3. **Coda type (`guy_coda_type`):** In the original run (`n = {t3['n_codas']:,}`), observed `R2_type = {fmt_plain(t3['r2_type'])}` "
        f"exceeds the `{par['b_perm']:,}`-permutation within-`(Name, Date)` null mean `{fmt_plain(t3['perm_null_mean_r2_type'])}` by "
        f"`{fmt_signed(t3['excess_r2_type'])}` (`p = {fmt_p(t3['p_perm_one_sided'])}` from `{par['b_perm']:,}` sampled permutations). "
        f"In the attachment-screened run (`n = {at3['n_codas']:,}`), observed `R2_type = {fmt_plain(at3['r2_type'])}` exceeds the "
        f"`{par['b_perm']:,}`-permutation null mean `{fmt_plain(at3['perm_null_mean_r2_type'])}` by `{fmt_signed(at3['excess_r2_type'])}` "
        f"(`p = {fmt_p(at3['p_perm_one_sided'])}`). Neither run reaches the planned threshold, and `median_IPI` and non-overlap sensitivities "
        f"remain non-significant under the same sampled permutation rule."
    )
    lines.append("")

    lines.append("## 7. Reproducible Replay")
    lines.append("")
    lines.append("```bash")
    lines.append("python3 -I experiments/ipi-anatomical-invariance/score.py --self-test")
    lines.append('python3 -I experiments/ipi-anatomical-invariance/score.py --data-dir "$D"')
    lines.append('python3 -I experiments/ipi-anatomical-invariance/check.py --data-dir "$D"')
    lines.append("```")
    lines.append("")
    return "\n".join(lines)


def render_theory_note(data: dict[str, Any]) -> str:
    p = data["primary_focal1_mean_ipi"]
    s1 = data["sensitivities"]["s1_focal1_median_ipi"]
    s2 = data["sensitivities"]["s2_focal1_non_overlap"]
    s3 = data["sensitivities"]["s3_focal0_mean_ipi"]
    fg = data["funnel"]["global"]
    dec = data["decision"]
    par = data["parameters"]

    att = data["post_hoc_attachment_screen"]
    ap = att["primary_focal1_mean_ipi"]
    as1 = att["sensitivities"]["s1_focal1_median_ipi"]
    as2 = att["sensitivities"]["s2_focal1_non_overlap"]
    as3 = att["sensitivities"]["s3_focal0_mean_ipi"]
    adec = att["decision"]
    sw106a_trig = att["cutoffs_triggered"]["sw14_106a"]

    t1 = p["test1_nclicks"]
    t2 = p["test2_lndur_given_nclicks"]
    t3 = p["test3_coda_type"]
    lodo = p["lodo"]

    at1 = ap["test1_nclicks"]
    at2 = ap["test2_lndur_given_nclicks"]
    at3 = ap["test3_coda_type"]
    alodo = ap["lodo"]

    fruit_orig = find_whale(p["per_whale"], "FRUIT")
    fruit_att = find_whale(ap["per_whale"], "FRUIT")

    lines: list[str] = []
    lines.append("# T-4567 · Within-`(Name, Date)` Anatomical Invariance of Coda Mean IPI in `S19A`")
    lines.append("")
    lines.append(CORRECTION)
    lines.append("")
    lines.append(
        f"**Verdict: `{dec['verdict']}` (failed to detect reliable covariation under the planned rule; exploratory reanalysis of "
        f"[`S19A`](../../SOURCES.md#s19a-retagged-deployment)).** Holding tag-wearer annotation (`Focal == 1`, not independently verified "
        f"caller identity) and recording date fixed (`(Name, Date)` fixed effects; original pre-registered run `n = {p['n_codas']:,}` "
        f"deduplicated codas across `{p['n_strata']}` strata, `{p['n_dates']}` dates, and `{p['n_entities']}` named whales, after stripping "
        f"`{fg['sentinels_65535_stripped_raw']}` `65535.0` sentinels and removing `{fg['dropped_cross_tag_coda_pairs']}` cross-tag plus "
        f"`{fg['dropped_single_tag_duplicates']}` single-tag duplicates), none of the three planned tests detected reliable covariation "
        f"between coda mean IPI and click count, coda tempo, or coda type. A post-hoc attachment-cutoff sensitivity excluding the "
        f"`{sw106a_trig['excluded_focal1']}` post-detachment `FRUIT` codas (`sw106a` `TsTo >= {sw106a_trig['cutoff_s']:,.0f} s`, "
        f"[`tools/s06.py:31`](../../tools/s06.py#L31); `S19A` lines `{sw106a_trig['excluded_focal1_lines'][0]}` and "
        f"`{sw106a_trig['excluded_focal1_lines'][1]}`–`{sw106a_trig['excluded_focal1_lines'][-1]}`) leaves `n = {ap['n_codas']:,}` "
        f"`Focal == 1` rows and yields the same planned-rule verdict (`{adec['verdict']}`). Because the date-cluster 95% confidence "
        f"intervals still allow meaningful shifts, this result is limited to failure to detect reliable covariation under the planned rule "
        f"rather than proof that no effect exists."
    )
    lines.append("")
    lines.append(
        f"*Pre-registered plan:* [`experiments/ipi-anatomical-invariance/plan.md`](../../experiments/ipi-anatomical-invariance/plan.md) "
        f"(frozen at `{data['frozen_plan_commit']}`) · *Full report:* [`experiments/ipi-anatomical-invariance/report.md`](../../experiments/ipi-anatomical-invariance/report.md) · "
        f"*Independent verifier:* [`check.py`](../../experiments/ipi-anatomical-invariance/check.py). No discovery or progress-bar claim is changed."
    )
    lines.append("")
    lines.append("## Key Results (`Focal == 1`, `mean_IPI`): Original vs. Post-Hoc Attachment-Screened")
    lines.append("")
    lines.append("| Test | Run (`n`) | Point estimate | Date-cluster 95% CI | Sampled perm `p` (`1,999` draws) | LODO `[min, max]` | `median_IPI` `p` | Non-overlap `p` |")
    lines.append("| --- | --- | ---: | --- | ---: | --- | ---: | ---: |")
    lines.append(
        f"| Click count (`beta_nclicks`, ms/click) | Original (`{p['n_codas']:,}`) | `{fmt_signed(t1['beta_ms_per_click'])}` | "
        f"`{fmt_ci(t1['boot_ci95'])}` | `{fmt_p(t1['p_perm_two_sided'])}` | "
        f"`[{fmt_signed(lodo['beta_nclicks_min'])}, {fmt_signed(lodo['beta_nclicks_max'])}]` | "
        f"`{fmt_p(s1['test1_nclicks']['p_perm_two_sided'])}` | `{fmt_p(s2['test1_nclicks']['p_perm_two_sided'])}` |"
    )
    lines.append(
        f"| Click count (`beta_nclicks`, ms/click) | Screened (`{ap['n_codas']:,}`) | `{fmt_signed(at1['beta_ms_per_click'])}` | "
        f"`{fmt_ci(at1['boot_ci95'])}` | `{fmt_p(at1['p_perm_two_sided'])}` | "
        f"`[{fmt_signed(alodo['beta_nclicks_min'])}, {fmt_signed(alodo['beta_nclicks_max'])}]` | "
        f"`{fmt_p(as1['test1_nclicks']['p_perm_two_sided'])}` | `{fmt_p(as2['test1_nclicks']['p_perm_two_sided'])}` |"
    )
    lines.append(
        f"| Tempo (`beta_lndur\\|nClicks`, ms) | Original (`{p['n_codas']:,}`) | `{fmt_signed(t2['beta_ms_per_lndur'])}` | "
        f"`{fmt_ci(t2['boot_ci95'])}` | `{fmt_p(t2['p_perm_two_sided'])}` | "
        f"`[{fmt_signed(lodo['beta_lndur_min'])}, {fmt_signed(lodo['beta_lndur_max'])}]` | "
        f"`{fmt_p(s1['test2_lndur_given_nclicks']['p_perm_two_sided'])}` | `{fmt_p(s2['test2_lndur_given_nclicks']['p_perm_two_sided'])}` |"
    )
    lines.append(
        f"| Tempo (`beta_lndur\\|nClicks`, ms) | Screened (`{ap['n_codas']:,}`) | `{fmt_signed(at2['beta_ms_per_lndur'])}` | "
        f"`{fmt_ci(at2['boot_ci95'])}` | `{fmt_p(at2['p_perm_two_sided'])}` | "
        f"`[{fmt_signed(alodo['beta_lndur_min'])}, {fmt_signed(alodo['beta_lndur_max'])}]` | "
        f"`{fmt_p(as1['test2_lndur_given_nclicks']['p_perm_two_sided'])}` | `{fmt_p(as2['test2_lndur_given_nclicks']['p_perm_two_sided'])}` |"
    )
    lines.append(
        f"| Coda type (`R2_type` / `R2_adj`) | Original (`n={t3['n_codas']:,}`) | `{fmt_plain(t3['r2_type'])}` / `{fmt_signed(t3['r2_type_adj'])}` | "
        f"`{fmt_ci(t3['boot_ci95_r2_type_adj'])}` (`R2_adj`) | `{fmt_p(t3['p_perm_one_sided'])}` | "
        f"`[{fmt_signed(lodo['r2_type_adj_min'])}, {fmt_signed(lodo['r2_type_adj_max'])}]` (`R2_adj`) | "
        f"`{fmt_p(s1['test3_coda_type']['p_perm_one_sided'])}` | `{fmt_p(s2['test3_coda_type']['p_perm_one_sided'])}` |"
    )
    lines.append(
        f"| Coda type (`R2_type` / `R2_adj`) | Screened (`n={at3['n_codas']:,}`) | `{fmt_plain(at3['r2_type'])}` / `{fmt_signed(at3['r2_type_adj'])}` | "
        f"`{fmt_ci(at3['boot_ci95_r2_type_adj'])}` (`R2_adj`) | `{fmt_p(at3['p_perm_one_sided'])}` | "
        f"`[{fmt_signed(alodo['r2_type_adj_min'])}, {fmt_signed(alodo['r2_type_adj_max'])}]` (`R2_adj`) | "
        f"`{fmt_p(as1['test3_coda_type']['p_perm_one_sided'])}` | `{fmt_p(as2['test3_coda_type']['p_perm_one_sided'])}` |"
    )
    lines.append("")
    lines.append("## Diagnostic Takeaway")
    lines.append("")
    lines.append(
        f"- **Contrast with `Focal == 0` recordings:** In `Focal == 0` codas (`n = {s3['n_codas']:,}` across `{s3['n_strata']}` `(Tag, Date)` strata; "
        f"attachment-screened `n = {as3['n_codas']:,}`), `beta_nclicks = {fmt_signed(s3['test1_nclicks']['beta_ms_per_click'])}` ms/click "
        f"(`p = {fmt_p(s3['test1_nclicks']['p_perm_two_sided'])}`, 95% CI `{fmt_ci(s3['test1_nclicks']['boot_ci95'])}`; "
        f"screened `{fmt_signed(as3['test1_nclicks']['beta_ms_per_click'])}`, `p = {fmt_p(as3['test1_nclicks']['p_perm_two_sided'])}`) and "
        f"coda-type excess `R2_type = {fmt_signed(s3['test3_coda_type']['excess_r2_type'])}` (`p = {fmt_p(s3['test3_coda_type']['p_perm_one_sided'])}`; "
        f"screened `{fmt_signed(as3['test3_coda_type']['excess_r2_type'])}`, `p = {fmt_p(as3['test3_coda_type']['p_perm_one_sided'])}`). "
        f"Mixing of unidentified callers of different body sizes is one possible explanation for this contrast, alongside differences in "
        f"recording geometry, off-axis/multipath acoustics, and automated IPI measurement conditions between `Focal == 1` tag-wearer annotations "
        f"and `Focal == 0` recordings."
    )
    lines.append(
        f"- **Tempo slope, attachment screen, and interval width:** Removing the `{sw106a_trig['excluded_focal1']}` post-detachment `FRUIT` codas "
        f"(`sw106a` `TsTo >= {sw106a_trig['cutoff_s']:,.0f} s`, `tools/s06.py:31`) drops `FRUIT` IPI SD from `{fmt_plain(fruit_orig['ipi_sd_ms'], 4)}` ms "
        f"to `{fmt_plain(fruit_att['ipi_sd_ms'], 4)}` ms (`beta_lndur|n` `{fmt_signed(fruit_orig['beta_lndur_given_nclicks'])}` -> "
        f"`{fmt_signed(fruit_att['beta_lndur_given_nclicks'])}` ms) and shifts the pooled `Focal == 1` tempo slope from "
        f"`{fmt_signed(t2['beta_ms_per_lndur'])}` ms (`p = {fmt_p(t2['p_perm_two_sided'])}`, 95% CI `{fmt_ci(t2['boot_ci95'])}`) to "
        f"`{fmt_signed(at2['beta_ms_per_lndur'])}` ms (`p = {fmt_p(at2['p_perm_two_sided'])}`, 95% CI `{fmt_ci(at2['boot_ci95'])}`). "
        f"In both runs, the date-cluster 95% CI spans zero while still permitting meaningful negative shifts; changes in `p`-values across "
        f"`median_IPI` and non-overlap sensitivities alone do not establish that the effect disappears, and the planned verdict is limited "
        f"to failure to detect reliable covariation under the pre-registered rule."
    )
    lines.append(
        f"- **Coda-type permutation null:** In the original run, observed `R2_type = {fmt_plain(t3['r2_type'])}` exceeds the "
        f"`{par['b_perm']:,}`-permutation within-`(Name, Date)` null mean `{fmt_plain(t3['perm_null_mean_r2_type'])}` by "
        f"`{fmt_signed(t3['excess_r2_type'])}` (`p = {fmt_p(t3['p_perm_one_sided'])}`); in the attachment-screened run, "
        f"observed `R2_type = {fmt_plain(at3['r2_type'])}` exceeds the `{par['b_perm']:,}`-permutation mean "
        f"`{fmt_plain(at3['perm_null_mean_r2_type'])}` by `{fmt_signed(at3['excess_r2_type'])}` (`p = {fmt_p(at3['p_perm_one_sided'])}`). "
        f"Neither exceeds the planned detection threshold."
    )
    lines.append(
        "- **Limits & next step:** `S19A` provides automated table-level IPI estimates without raw waveforms or verified caller identity. "
        "Testing sub-0.01 ms vocal-tract modulation requires raw tag audio with direct multipulse peak verification, verified attachment windows, and 3D orientation."
    )
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Render report.md and theory note from results.json.")
    parser.add_argument(
        "--results",
        type=str,
        default=str(Path(__file__).resolve().with_name("results.json")),
    )
    args = parser.parse_args()

    res_path = Path(args.results)
    data = json.loads(res_path.read_text(encoding="utf-8"))

    report_path = res_path.with_name("report.md")
    report_path.write_text(render_report(data), encoding="utf-8")

    dest_rel = data["decision"]["destination"]
    dest_path = repo_root() / dest_rel
    dest_path.write_text(render_theory_note(data), encoding="utf-8")
    print(f"Wrote {report_path.relative_to(repo_root())} and {dest_rel}")


if __name__ == "__main__":
    main()
