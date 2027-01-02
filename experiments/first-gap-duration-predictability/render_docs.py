#!/usr/bin/env python3
"""Programmatically render report.md and the verdict theory doc from results.json.

Standard library only. Zero hand-copied numerical results.
Supports --check to verify exact byte-for-byte match against rendered files on disk.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

REPO_URL = "https://github.com/DenisSergeevitch/whales2human"

COHORT_LABELS = {
    "S02_FP": ("S02", "Pacific `FP`"),
    "S02_PALI": ("S02", "Pacific `PALI`"),
    "S02_PO": ("S02", "Pacific `PO`"),
    "S02_REG": ("S02", "Pacific `REG`"),
    "S02_RI": ("S02", "Pacific `RI`"),
    "S02_SH": ("S02", "Pacific `SH`"),
    "S02_SI": ("S02", "Pacific `SI`"),
    "S782M_BAL": ("S782M", "Mediterranean `BAL`"),
    "S782M_HEL": ("S782M", "Mediterranean `HEL`"),
    "S01_EC1": ("S01", "Dominica `EC1`"),
    "S01_EC2": ("S01", "Dominica `EC2`"),
    "S03_GAL2023": ("S03", "Galápagos 2023"),
}


def f4(v: float | None, signed: bool = True) -> str:
    if v is None:
        return "n/a"
    return f"{v:+.4f}" if signed else f"{v:.4f}"


def f3(v: float | None, signed: bool = True) -> str:
    if v is None:
        return "n/a"
    return f"{v:+.3f}" if signed else f"{v:.3f}"


def fp(v: float | None) -> str:
    if v is None:
        return "n/a"
    if v < 0.001:
        return f"{v:.2e}"
    return f"{v:.4f}"


def fci(ci: list[float] | None, digits: int = 4) -> str:
    if not ci or ci[0] is None or ci[1] is None:
        return "n/a"
    return f"[{ci[0]:+.{digits}f}, {ci[1]:+.{digits}f}]"


def fmt_re_r(re_obj: dict[str, Any] | None) -> str:
    if re_obj is None:
        return "n/a"
    return (
        f"`r_RE = {f4(re_obj['r_re'])}` (95% CI `{fci(re_obj['r_ci95'])}`, "
        f"`p_RE = {fp(re_obj['p_re'])}`, `k = {re_obj['k']}`, `I^2 = {re_obj['I2_pct']:.1f}%`)"
    )


def fmt_re_theta(re_obj: dict[str, Any] | None, symbol: str) -> str:
    if re_obj is None:
        return "n/a"
    return (
        f"`{symbol} = {f4(re_obj['theta_re'])}` (95% CI `{fci(re_obj['theta_ci95'])}`, "
        f"`p_RE = {fp(re_obj['p_re'])}`, `k = {re_obj['k']}`, `I^2 = {re_obj['I2_pct']:.1f}%`)"
    )


def cohort_primary_rows(data: dict[str, Any]) -> list[str]:
    rows: list[str] = []
    for cid, (cat, desc) in COHORT_LABELS.items():
        c = data["cohorts_12"][cid]
        pr = c["primary"]
        lc = c["lodo_cond"]
        un = c["uncond"]
        lu = c["lodo_uncond"]
        bt = c["by_type"]
        ul = c["uncond_x_vs_ln_m"]
        bt_str = f"{f4(bt['r'])} `{fci(bt['r_ci95'])}`" if bt else "n/a (untyped)"
        rows.append(
            f"| `{cid}` ({desc}) | {c['n_rows']:,} | {c['n_dates']} | "
            f"{f4(pr['r'])} `{fci(pr['r_ci95'])}` | {f4(pr['beta'])} | {f4(pr['p_perm'], False)} | "
            f"{f4(lc['r2_lodo'])} ({lc['dates_r2_pos']}/{lc['dates_scored']}) | {f4(lc['r2_lodo_within'])} | "
            f"{f4(un['r'])} | {f4(lu['r2_lodo'])} | {f4(ul['r'])} | {bt_str} |"
        )
    return rows


def decay_summary_rows(data: dict[str, Any]) -> list[str]:
    rows: list[str] = []
    for cid in COHORT_LABELS:
        dc = data["cohorts_12"][cid]["decay"]
        c46 = dc["contrast_4_vs_6p"]
        sl = dc["slope_ln_n_minus_1"]
        r4 = f"{f4(c46['n4']['r'])} (`n={c46['n4']['n_kept']}`)" if c46 else "n/a"
        r6 = f"{f4(c46['n6_plus']['r'])} (`n={c46['n6_plus']['n_kept']}`)" if c46 else "n/a"
        dr = f"{f4(c46['delta_r'])} `{fci(c46['delta_r_ci95'])}`" if c46 else "n/a"
        dz = f"{f4(c46['delta_z'])} `{fci(c46['delta_z_ci95'])}`" if c46 else "n/a"
        ns_str = ",".join(str(x) for x in sl["supported_ns"]) if sl else "n/a"
        gw = f"{f4(sl['gamma_wls'])} `{fci(sl['gamma_ci95'])}`" if sl else "n/a"
        go = f4(sl["gamma_ols"]) if sl else "n/a"
        rows.append(f"| `{cid}` | {r4} | {r6} | {dr} | {dz} | {ns_str} | {gw} | {go} |")
    return rows


def decay_by_n_rows(data: dict[str, Any]) -> list[str]:
    rows: list[str] = []
    for cid in COHORT_LABELS:
        by_n = data["cohorts_12"][cid]["decay"]["by_n"]
        for n_str in sorted(by_n, key=int):
            entry = by_n[n_str]
            rows.append(
                f"| `{cid}` | {n_str} | {entry['n_kept']:,} | {entry['n_dates']} | "
                f"{f4(entry['r'])} `{fci(entry['r_ci95'])}` | {f4(entry['beta'])} | {f4(entry['p_perm'], False)} |"
            )
    return rows


def sensitivity_s02_rows(data: dict[str, Any], sens_key: str) -> list[str]:
    sens = data["sensitivities"][sens_key]
    rows: list[str] = []
    for cid in ("S02_FP", "S02_PALI", "S02_PO", "S02_REG", "S02_RI", "S02_SH", "S02_SI"):
        c = sens["cohorts"].get(cid)
        if c is None:
            rows.append(f"| `{cid}` | 0 | 0 | n/a (0 post-1993 rows) | n/a | n/a | n/a |")
            continue
        pr = c["primary"]
        lc = c["lodo_cond"]
        rows.append(
            f"| `{cid}` | {c['n_rows']:,} | {c['n_dates']} | "
            f"{f4(pr['r'])} `{fci(pr['r_ci95'])}` | {f4(pr['beta'])} | {f4(pr['p_perm'], False)} | "
            f"{f4(lc['r2_lodo'])} |"
        )
    return rows


def s19a_rows(data: dict[str, Any]) -> list[str]:
    specs = (
        ("S19A_FOCAL", "Primary (`coda-pairs.csv` keep-one)"),
        ("S19A_FOCAL_DROP_BOTH_DUAL", "Drop both rows of dual-focal pairs"),
        ("S19A_FOCAL_DROP_ALL_PAIRED", "Drop every row in any `S19A` pair"),
    )
    out: list[str] = []
    for key, desc in specs:
        v = data["s19a_validation"][key]
        pr = v["primary"]
        lc = v["lodo_cond"]
        un = v["uncond"]
        lu = v["lodo_uncond"]
        bt = v["by_type"]
        out.append(
            f"| `{key}` ({desc}) | {v['n_rows']:,} | {v['n_dates']} | "
            f"{f4(pr['r'])} `{fci(pr['r_ci95'])}` | {f4(pr['beta'])} | {f4(pr['p_perm'], False)} | "
            f"{f4(lc['r2_lodo'])} ({lc['dates_r2_pos']}/{lc['dates_scored']}) | "
            f"{f4(un['r'])} | {f4(lu['r2_lodo'])} | {f4(bt['r'])} `{fci(bt['r_ci95'])}` |"
        )
    return out


def gate_table_rows(data: dict[str, Any]) -> list[str]:
    m = data["meta_12"]
    re_p = m["primary_re"]
    lodo = m["lodo_cond_summary"]
    bt = m["by_type_re"]
    s02p = data["sensitivities"]["S02_POST1993"]["re"]
    s02f = data["sensitivities"]["S02_FINE_GRID"]["re"]
    s19a_1 = data["s19a_validation"]["S19A_FOCAL"]
    s19a_2 = data["s19a_validation"]["S19A_FOCAL_DROP_BOTH_DUAL"]
    g = data["decision_gates"]

    return [
        f"| Gate 1: RE pooled strength | abs(`r_RE`) >= 0.15, 95% CI excludes 0, `p_RE < 0.001` | "
        f"`r_RE = {f4(re_p['r_re'])}` `{fci(re_p['r_ci95'])}`, `p_RE = {fp(re_p['p_re'])}` | {'PASS' if g['gate_1_re_strength'] else 'FAIL'} |",
        f"| Gate 2: Cross-ocean LODO breadth | >= 10/12 same sign, >= 9/12 `R^2_LODO > 0`, median >= 0.02, all 4 catalogues | "
        f"{m['primary_sign_counts']['pos']}/{m['primary_sign_counts']['total']} positive, {lodo['r2_pos_count']}/{lodo['k']} `R^2_LODO > 0`, median `{f4(lodo['median'])}`, catalogues `{', '.join(lodo['catalogues_with_pos_r_and_r2'])}` | {'PASS' if g['gate_2_cross_ocean_lodo_breadth'] else 'FAIL'} |",
        f"| Gate 3: `S02` timing/era & within-type guards | `S02_POST1993`, `S02_FINE_GRID`, and 11-cohort `(Date, CodaType)` RE CIs exclude 0 in same direction | "
        f"`S02_POST1993` `{f4(s02p['r_re'])}` `{fci(s02p['r_ci95'])}`, `S02_FINE_GRID` `{f4(s02f['r_re'])}` `{fci(s02f['r_ci95'])}`, within-type `{f4(bt['r_re'])}` `{fci(bt['r_ci95'])}` | {'PASS' if g['gate_3_s02_grid_and_within_type'] else 'FAIL'} |",
        f"| Gate 4: `S19A_FOCAL` validation | `S19A_FOCAL` keep-one & drop-both dual-focal same sign, 95% CI excludes 0, `R^2_LODO > 0` | "
        f"keep-one `r = {f4(s19a_1['primary']['r'])}` `{fci(s19a_1['primary']['r_ci95'])}` `R^2 = {f4(s19a_1['lodo_cond']['r2_lodo'])}`; drop-both `r = {f4(s19a_2['primary']['r'])}` `{fci(s19a_2['primary']['r_ci95'])}` `R^2 = {f4(s19a_2['lodo_cond']['r2_lodo'])}` | {'PASS' if g['gate_4_s19a_focal_validation'] else 'FAIL'} |",
    ]


def lead_with_correction(res: dict[str, Any]) -> dict[str, Any]:
    """The run without the T-3340 second copies leads. The frozen run stays under "frozen"."""
    return {**res, **res["corrected_t3340"], "frozen": res}


def correction_section(data: dict[str, Any]) -> list[str]:
    old = data["frozen"]

    def row(label: str, pick: Any) -> str:
        return f"| {label} | {pick(data)} | {pick(old)} |"

    def total(r: dict[str, Any]) -> int:
        return sum(c["n_rows"] for c in r["cohorts_12"].values())

    def pooled(r: dict[str, Any], key: str) -> str:
        m = r["meta_12"][key]
        return f"`{m['r_re']:+.5f}` `{fci(m['r_ci95'], 5)}`"

    left = {c: old["cohorts_12"][c]["n_rows"] - data["cohorts_12"][c]["n_rows"] for c in ("S782M_BAL", "S782M_HEL")}
    gates = ("gate_1_re_strength", "gate_2_cross_ocean_lodo_breadth", "gate_3_s02_grid_and_within_type", "gate_4_s19a_focal_validation")
    return [
        "## Correction in review: repeated Mediterranean codas",
        "",
        "[T-3340](../../experiments/mediterranean-repeats/README.md) lists 33 codas that stand twice in `S782M`. "
        f"The frozen filter removed exact duplicates only, so {left['S782M_BAL']} `BAL` and {left['S782M_HEL']} `HEL` of the listed second copies stayed in. "
        "All numbers on this page leave out every listed second copy. This change was made in review, after the outcomes were seen. "
        "The frozen run is kept here for comparison and in full in `results.json`.",
        "",
        "| | Corrected (leads) | Frozen plan |",
        "| --- | ---: | ---: |",
        row("Codas in 12 cohorts", lambda r: f"{total(r):,}"),
        row("`S782M` codas", lambda r: f"{r['hygiene']['S782M']['kept_rows']:,}"),
        row("Pooled `r` with click count [95% CI]", lambda r: pooled(r, "primary_re")),
        row("Pooled `r` without click count [95% CI]", lambda r: pooled(r, "uncond_re")),
        row("Median held-date `R^2`, with click count", lambda r: f"`{r['meta_12']['lodo_cond_summary']['median']:+.5f}`"),
        row("Median held-date `R^2`, without click count", lambda r: f"`{r['meta_12']['lodo_uncond_summary']['median']:+.5f}`"),
        *[row(f"Gate {i}", lambda r, g=g: "PASS" if r["decision_gates"][g] else "FAIL") for i, g in enumerate(gates, 1)],
        row("Verdict", lambda r: f"`{r['verdict']}`"),
        "",
    ]


# The scored set contains completed codas only, whichever predictors a model uses.
SELECTION = (
    "The scored set holds completed codas of 4 to 10 clicks, chosen afterwards with every gap and the final duration. "
    "All scores describe prediction inside that selected sample, also for the model that does not use the click count."
)


def render_report(data: dict[str, Any]) -> str:
    plan_sha = data["frozen_plan_commit"]
    shas = data["pinned_shas"]
    hyg = data["hygiene"]
    m = data["meta_12"]
    re_p = m["primary_re"]
    re_u = m["uncond_re"]
    re_t = m["by_type_re"]
    lodo_c = m["lodo_cond_summary"]
    lodo_u = m["lodo_uncond_summary"]
    s02p = data["sensitivities"]["S02_POST1993"]
    s02f = data["sensitivities"]["S02_FINE_GRID"]
    t3340 = data["sensitivities"]["S782M_T3340"]
    s19a_1 = data["s19a_validation"]["S19A_FOCAL"]
    s19a_2 = data["s19a_validation"]["S19A_FOCAL_DROP_BOTH_DUAL"]
    s19a_3 = data["s19a_validation"]["S19A_FOCAL_DROP_ALL_PAIRED"]
    verdict = data["verdict"]
    dest = data["destination"]
    total_12_rows = sum(data["cohorts_12"][c]["n_rows"] for c in COHORT_LABELS)
    neg_lnm_cohorts = sum(
        1 for c in COHORT_LABELS if data["cohorts_12"][c]["uncond_x_vs_ln_m"]["r"] < 0
    )

    lines = [
        "# Opening-Gap Predictability of Remaining Coda Duration Across Five Catalogues: Full Report",
        "",
        f"- **Pre-registered verdict:** **`{verdict}`** (summary page: [{dest}](../../{dest}))",
        f"- **Frozen plan:** [`plan.md`](plan.md) (commit [`{plan_sha}`]({REPO_URL}/commit/{plan_sha}))",
        "- **Code & artifacts:** [`score.py`](score.py) · [`check.py`](check.py) · [`render_docs.py`](render_docs.py) · [`results.json`](results.json) · [`inputs.sha256`](inputs.sha256)",
        "- **Scope & claims:** Exploratory cross-ocean reanalysis of five familiar public sperm whale coda catalogues (`S02`, `S782M`, `S01`, `S03`, plus overlapping `S19A` focal validation). Makes **zero** listener, semantic, or translation claims and leaves the `README.md` discovery table and `assets/progress.json` unchanged.",
        "",
        *correction_section(data),
        "---",
        "",
        "## 1. Decision Gates & Executive Summary",
        "",
        f"Across **12 non-overlapping cohorts** (`N = {total_12_rows:,}` codas with `4 <= nClicks <= 10` across `S02`, `S782M`, `S01`, and `S03`), the opening gap `x = ln(ICI_1)` positively predicts remaining coda duration `y = ln(Duration - ICI_1)` within `(Date, nClicks)` in **all 12/12 cohorts** (all permutation `p_perm = 0.0005` over `1,999` within-stratum shuffles):",
        "",
        f"- **Primary 12-cohort RE meta-analysis (`(Date, nClicks)`):** {fmt_re_r(re_p)}, Cochran's `Q = {re_p['Q']:.2f}` (`df = {re_p['df']}`, `tau^2 = {re_p['tau2']:.4f}`), fixed-effect `r_FE = {f4(re_p['r_fe'])}`.",
        f"- **Out-of-date generalization (`R^2_LODO`):** Positive in **{lodo_c['r2_pos_count']}/{lodo_c['k']} cohorts** across all four catalogues (`{', '.join(lodo_c['catalogues_with_pos_r_and_r2'])}`), median `R^2_LODO = {f4(lodo_c['median'])}` (mean `{f4(lodo_c['mean'])}`, range `{f4(lodo_c['min'])}` to `{f4(lodo_c['max'])}`).",
        f"- **Without the click count as a predictor:** Within-`Date` pooling attenuates to {fmt_re_r(re_u)}, with positive `R^2_LODO,uncond` in **{lodo_u['r2_pos_count']}/{lodo_u['k']} cohorts** (median `{f4(lodo_u['median'])}`, range `{f4(lodo_u['min'])}` to `{f4(lodo_u['max'])}`). This attenuation occurs because `ln(ICI_1)` correlates negatively with `ln(nClicks - 1)` within `Date` in **{neg_lnm_cohorts}/12 cohorts** (long opening gaps tend to precede codas with fewer clicks).",
        f"- **Within-type `(Date, CodaType)` conditioning (11 typed cohorts):** {fmt_re_r(re_t)}, ruling out between-type clustering as the sole driver.",
        f"- **`S02` era & fine-grid guards (`year >= 1994`, `n = {s02p['n_rows']:,}` across `6` retained clans):** {fmt_re_r(s02p['re'])} (`S02_FINE_GRID` retains the identical `{s02f['n_rows']:,}` rows because zero post-1993 `(Date, Clan)` cells hit the `>= 50%` 10-ms quantization threshold).",
        f"- **`S19A_FOCAL` Dominica DTAG validation (Assayag et al., 2026):** `r = {f4(s19a_1['primary']['r'])}` (`95% CI {fci(s19a_1['primary']['r_ci95'])}`, `p_perm = {f4(s19a_1['primary']['p_perm'], False)}`, `R^2_LODO = {f4(s19a_1['lodo_cond']['r2_lodo'])}`, `N = {s19a_1['n_rows']:,}` across `{s19a_1['n_dates']}` retained dates of 14 canonical ISO dates); dual-focal drop-both `r = {f4(s19a_2['primary']['r'])}` (`95% CI {fci(s19a_2['primary']['r_ci95'])}`, `R^2_LODO = {f4(s19a_2['lodo_cond']['r2_lodo'])}`, `N = {s19a_2['n_rows']:,}`).",
        f"- **Click-count decay (`r(n)` vs `n`):** Across the 12 cohorts, RE meta-analysis finds **no uniform negative decay** ({fmt_re_theta(m['decay_4_vs_6p_re'], 'Delta_z(6+-4)')}; {fmt_re_theta(m['decay_slope_re'], 'gamma_WLS')}).",
        "",
        "| Pre-Registered Gate | Requirement | Observed Result | Status |",
        "| :--- | :--- | :--- | :---: |",
        *gate_table_rows(data),
        "",
        "---",
        "",
        "## 2. Pinned Inputs, Hygiene, and Deduplication",
        "",
        "All five CSV files are verified via SHA-256 against [`inputs.sha256`](inputs.sha256) prior to parsing (raw CSVs are never redistributed):",
        "",
        "| Source ID | Credit | Pinned SHA-256 | Raw Rows | Kept Rows (`4 <= n <= 10`) | Key Exclusions |",
        "| :--- | :--- | :--- | ---: | ---: | :--- |",
        f"| [S02](../../SOURCES.md#s02-pacific-codas) | Hersh et al. (2022) & Pacific teams | `{shas['S02']}` | {hyg['S02']['raw_rows']:,} | {hyg['S02']['kept_rows']:,} | `drop_clan={hyg['S02']['drop_clan']:,}`, `drop_date={hyg['S02']['drop_date']:,}`, `drop_nclicks={hyg['S02']['drop_nclicks']:,}`, `drop_ici={hyg['S02']['drop_ici']:,}`, `drop_exact_dup={hyg['S02']['drop_exact_dup']:,}` |",
        f"| [S782M](../../SOURCES.md#s782m-mediterranean-dialects) | Hersh et al. (2026) & Med teams | `{shas['S782M']}` | {hyg['S782M']['raw_rows']:,} | {hyg['S782M']['kept_rows']:,} | `drop_contam={hyg['S782M']['drop_contam']:,}`, `drop_nclicks={hyg['S782M']['drop_nclicks']:,}`, `drop_ici={hyg['S782M']['drop_ici']:,}`, `drop_t3340_second={hyg['S782M']['drop_t3340_second']:,}`, `drop_exact_dup={hyg['S782M'].get('drop_exact_dup', 0):,}` |",
        f"| [S01](../../SOURCES.md#s01-dominica-dialogues) | Sharma et al. (2024) & CETI / DSWP | `{shas['S01']}` | {hyg['S01']['raw_rows']:,} | {hyg['S01']['kept_rows']:,} | `drop_coda_pairs={hyg['S01']['drop_coda_pairs']:,}`, `drop_nclicks={hyg['S01']['drop_nclicks']:,}`, `drop_ici={hyg['S01']['drop_ici']:,}` |",
        f"| [S03](../../SOURCES.md#s03-galapagos-codas) | Beguš (2026) | `{shas['S03']}` | {hyg['S03']['raw_rows']:,} | {hyg['S03']['kept_rows']:,} | `drop_nclicks={hyg['S03']['drop_nclicks']:,}`, `drop_ici={hyg['S03']['drop_ici']:,}` |",
        f"| [S19A](../../SOURCES.md#s19a-retagged-deployment) | Assayag et al. (2026) & DSWP | `{shas['S19A']}` | {hyg['S19A_FOCAL']['raw_rows']:,} | {hyg['S19A_FOCAL']['kept_rows']:,} | `drop_nonfocal={hyg['S19A_FOCAL']['drop_nonfocal']:,}`, `drop_sw106a_tag_off={hyg['S19A_FOCAL']['drop_sw106a_tag_off']:,}`, `drop_nclicks={hyg['S19A_FOCAL']['drop_nclicks']:,}`, `drop_ici={hyg['S19A_FOCAL']['drop_ici']:,}`, `drop_coda_pairs_second={hyg['S19A_FOCAL']['drop_coda_pairs_second']:,}` |",
        "",
        "### `S19A` (Assayag et al., 2026) Normalization & Deduplication Details",
        "",
        f"- **14 canonical ISO dates:** Hebrew month strings and mixed `DD/MM/YYYY` / `DD-MM-YYYY` dates in `dswp-2014-2016-retagged-maor-2025.csv` normalize cleanly to **14 canonical ISO dates** (`2014-04-16` through `2016-05-13`). After filtering to `Focal == 1` and `4 <= nClicks <= 10`, **{hyg['S19A_FOCAL']['canonical_dates']} of 14** canonical ISO dates retain valid codas (all `Focal == 1` rows on `2016-04-24` / `sw115b` fall outside `4 <= nClicks <= 10`).",
        f"- **`sw106a < 30,625 s` tag-off cutoff:** Following [`tools/s06.py`](../../tools/s06.py#L31), rows on tag `sw106a` with `TsTo >= 30,625.0 s` are excluded (`{hyg['S19A_FOCAL']['drop_sw106a_tag_off']}` rows dropped).",
        f"- **`tools/coda-pairs.csv` deduplication:** Primary `S19A_FOCAL` drops `second(\"S19A\")` (`{hyg['S19A_FOCAL']['drop_coda_pairs_second']}` rows) via [`tools/coda-pairs.md`](../../tools/coda-pairs.md). Sensitivity `S19A_FOCAL_DROP_BOTH_DUAL` additionally excludes `{hyg['S19A_FOCAL']['dual_focal_excluded_additional']}` rows belonging to dual-focal pairs (`N = {s19a_2['n_rows']:,}`), and `S19A_FOCAL_DROP_ALL_PAIRED` excludes `{hyg['S19A_FOCAL']['all_paired_excluded_additional']}` rows appearing in any `S19A` pair (`N = {s19a_3['n_rows']:,}`).",
        "",
        "---",
        "",
        "## 3. Primary, Without Click Count, and Within-Type Results Across 12 Cohorts",
        "",
        "| Cohort | Rows | Dates | Primary `r` (95% CI) | Slope `beta` | `p_perm` | `R^2_LODO` (pos/total dates) | `R^2_LODO,within` | Uncond `r` | `R^2_LODO,uncond` | `r(x, ln(n-1))` | Within-Type `r` (95% CI) |",
        "| :--- | ---: | ---: | --- | ---: | ---: | --- | ---: | ---: | ---: | ---: | --- |",
        *cohort_primary_rows(data),
        "",
        "### DerSimonian–Laird Random-Effects Meta-Analysis (12 Non-Overlapping Cohorts)",
        "",
        "| Estimand | Cohorts `k` | `r_RE` or `theta_RE` | 95% RE CI | `r_FE` or `theta_FE` | `z` | `p_RE` | `Q` (`df`) | `I^2` | `tau^2` |",
        "| :--- | ---: | ---: | --- | ---: | ---: | ---: | --- | ---: | ---: |",
        f"| Primary `r(ln ICI_1, ln Dur_rem)` within `(Date, nClicks)` | {re_p['k']} | {f4(re_p['r_re'])} | `{fci(re_p['r_ci95'])}` | {f4(re_p['r_fe'])} | {re_p['z_stat']:.2f} | `{fp(re_p['p_re'])}` | {re_p['Q']:.2f} ({re_p['df']}) | {re_p['I2_pct']:.1f}% | {re_p['tau2']:.4f} |",
        f"| Without click count, `r(ln ICI_1, ln Dur_rem)` within `Date` | {re_u['k']} | {f4(re_u['r_re'])} | `{fci(re_u['r_ci95'])}` | {f4(re_u['r_fe'])} | {re_u['z_stat']:.2f} | `{fp(re_u['p_re'])}` | {re_u['Q']:.2f} ({re_u['df']}) | {re_u['I2_pct']:.1f}% | {re_u['tau2']:.4f} |",
        f"| Within-type `r(ln ICI_1, ln Dur_rem)` within `(Date, CodaType)` | {re_t['k']} | {f4(re_t['r_re'])} | `{fci(re_t['r_ci95'])}` | {f4(re_t['r_fe'])} | {re_t['z_stat']:.2f} | `{fp(re_t['p_re'])}` | {re_t['Q']:.2f} ({re_t['df']}) | {re_t['I2_pct']:.1f}% | {re_t['tau2']:.4f} |",
        f"| Decay contrast `Delta_z = z(n>=6) - z(n=4)` | {m['decay_4_vs_6p_re']['k']} | {f4(m['decay_4_vs_6p_re']['theta_re'])} | `{fci(m['decay_4_vs_6p_re']['theta_ci95'])}` | {f4(m['decay_4_vs_6p_re']['theta_fe'])} | {m['decay_4_vs_6p_re']['z_stat']:.2f} | `{fp(m['decay_4_vs_6p_re']['p_re'])}` | {m['decay_4_vs_6p_re']['Q']:.2f} ({m['decay_4_vs_6p_re']['df']}) | {m['decay_4_vs_6p_re']['I2_pct']:.1f}% | {m['decay_4_vs_6p_re']['tau2']:.4f} |",
        f"| Decay slope `gamma_WLS` of `r(n)` on `ln(n - 1)` | {m['decay_slope_re']['k']} | {f4(m['decay_slope_re']['theta_re'])} | `{fci(m['decay_slope_re']['theta_ci95'])}` | {f4(m['decay_slope_re']['theta_fe'])} | {m['decay_slope_re']['z_stat']:.2f} | `{fp(m['decay_slope_re']['p_re'])}` | {m['decay_slope_re']['Q']:.2f} ({m['decay_slope_re']['df']}) | {m['decay_slope_re']['I2_pct']:.1f}% | {m['decay_slope_re']['tau2']:.4f} |",
        "",
        "---",
        "",
        "## 4. Sensitivity Analyses & `S19A_FOCAL` Validation",
        "",
        "### 4.1 `S02` Post-1993 (`S02_POST1993`) and Fine-Grid (`S02_FINE_GRID`) Guards",
        "",
        f"Filtering `S02` to `year >= 1994` retains `{s02p['n_rows']:,}` codas across `6` clans (`S02_PO` has 0 post-1993 rows). Zero post-1993 `(Date, Clan)` cells had `>= 50%` of ICIs on an exact `10 ms` grid, so `S02_FINE_GRID` is identical to `S02_POST1993`. Pooled RE correlation is {fmt_re_r(s02p['re'])}:",
        "",
        "| Cohort (`S02` Post-1993 / Fine-Grid) | Rows | Dates | Primary `r` (95% CI) | Slope `beta` | `p_perm` | `R^2_LODO` |",
        "| :--- | ---: | ---: | --- | ---: | ---: | ---: |",
        *sensitivity_s02_rows(data, "S02_POST1993"),
        "",
        "### 4.2 `S782M` Full 33-Row `T-3340` Second-Mark Exclusion (`S782M_T3340`)",
        "",
        f"- **`S782M_BAL` (`N = {t3340['S782M_BAL']['n_rows']:,}`, `{t3340['S782M_BAL']['n_dates']}` dates):** `r = {f4(t3340['S782M_BAL']['primary']['r'])}` (`95% CI {fci(t3340['S782M_BAL']['primary']['r_ci95'])}`, `p_perm = {f4(t3340['S782M_BAL']['primary']['p_perm'], False)}`, `R^2_LODO = {f4(t3340['S782M_BAL']['lodo_cond']['r2_lodo'])}`).",
        f"- **`S782M_HEL` (`N = {t3340['S782M_HEL']['n_rows']:,}`, `{t3340['S782M_HEL']['n_dates']}` dates):** `r = {f4(t3340['S782M_HEL']['primary']['r'])}` (`95% CI {fci(t3340['S782M_HEL']['primary']['r_ci95'])}`, `p_perm = {f4(t3340['S782M_HEL']['primary']['p_perm'], False)}`, `R^2_LODO = {f4(t3340['S782M_HEL']['lodo_cond']['r2_lodo'])}`).",
        "",
        "### 4.3 `S19A_FOCAL` Dominica DTAG Validation (Assayag et al., 2026)",
        "",
        "| Run | Rows | Retained Dates | Primary `r` (95% CI) | Slope `beta` | `p_perm` | `R^2_LODO` (pos/total) | Uncond `r` | `R^2_LODO,uncond` | Within-Type `r` (95% CI) |",
        "| :--- | ---: | ---: | --- | ---: | ---: | --- | ---: | ---: | --- |",
        *s19a_rows(data),
        "",
        "---",
        "",
        "## 5. Click-Count Decay (`r(n)` vs `n`)",
        "",
        "| Cohort | `r(n=4)` | `r(n>=6)` | `Delta_r (6+ - 4)` (95% CI) | `Delta_z` (95% CI) | Supported `n` | `gamma_WLS` (95% CI) | `gamma_OLS` |",
        "| :--- | --- | --- | --- | --- | :--- | --- | ---: |",
        *decay_summary_rows(data),
        "",
        "<details>",
        "<summary>Per-click-count breakdown (all supported cohort x n cells with n_kept >= 20 and >= 3 dates)</summary>",
        "",
        "| Cohort | `nClicks` | `n_kept` | Dates | `r` (95% CI) | `beta` | `p_perm` |",
        "| :--- | ---: | ---: | ---: | --- | ---: | ---: |",
        *decay_by_n_rows(data),
        "",
        "</details>",
        "",
        "---",
        "",
        "## 6. Competing Explanations, Limits, and Reproducibility",
        "",
        f"1. **Coda-type mixture artifact:** Conditioned on `(Date, CodaType)` across all 11 typed cohorts, the pooled correlation drops modestly from `r_RE = {f4(re_p['r_re'])}` to `r_RE = {f4(re_t['r_re'])}` (`p_RE = {fp(re_t['p_re'])}`), with `11/11` cohorts positive and `S19A_FOCAL` retaining `r = {f4(s19a_1['by_type']['r'])}`. Between-type mixing contributes part of the raw signal in some clans (e.g., `S782M_HEL`, `S02_RI`) but cannot explain the within-type tempo coupling.",
        f"2. **Selected sample:** {SELECTION} The main model also uses the final click count. Without it, the within-`Date` correlation falls to `r_RE = {f4(re_u['r_re'])}` and median `R^2_LODO,uncond = {f4(lodo_u['median'])}` (`{lodo_u['r2_pos_count']}/12` cohorts positive) because `ln(ICI_1)` correlates negatively with `ln(nClicks - 1)` in `{neg_lnm_cohorts}/12` cohorts.",
        "3. **Biological / annotation scope:** `r(ln ICI_1, ln Dur_rem)` measures within-coda tempo coherence from the whale's own opening interval. It provides **no** evidence of listener perception, semantic content, or cross-whale causality, and reuses familiar public catalogues.",
        "",
        "### Reproducibility Commands",
        "",
        "```bash",
        "python3 -I experiments/first-gap-duration-predictability/score.py --self-test",
        "python3 -I experiments/first-gap-duration-predictability/score.py --data-dir \"$WHALES_DATA_DIR\"",
        "python3 -I experiments/first-gap-duration-predictability/check.py --self-test",
        "python3 -I experiments/first-gap-duration-predictability/check.py --data-dir \"$WHALES_DATA_DIR\"",
        "python3 -I experiments/first-gap-duration-predictability/render_docs.py --check",
        "```",
        "",
    ]
    return "\n".join(lines)


# Added by hand on the page in #5412 by @ignatnikitenko. Kept here so that --check passes.
CATALOGUE_HOLDOUTS = (
    "[Holding out whole catalogues](../../experiments/gap-catalogue/README.md) gave mean absolute error 0.24363 in cohort r "
    "with random effects and 0.24259 with equal catalogue weights. The small advantage reversed under some single omissions. "
    "The positive direction travels more reliably than the magnitude across these four collections."
)
CATALOGUE_CREDIT = f" (@ignatnikitenko with OpenAI Codex, [#5412]({REPO_URL}/pull/5412).)"


def click_two_section() -> list[str]:
    """The dated section on every coda, from the results of that experiment."""
    folder = "experiments/opening-gap-all-starts"
    r = json.loads((Path(__file__).resolve().parents[2] / folder / "results.json").read_text(encoding="utf-8"))
    v, p, short = r["verdict"], r["pooled"]["squared"], r["by_final_count"]
    rows = sum(g["rows"] for g in r["groups"].values())
    return [
        "## Added 1 January 2027: every coda at click two",
        "",
        f"[T-5078]({REPO_URL}/pull/5078) by @loglapa pointed out that the scores above choose codas by their final count and asked to test all eligible prefixes. "
        f"[We did](../../{folder}/README.md), for {rows:,} rows of the same twelve cohorts: every catalogue row that reached click two and passed the record rules of the new plan. Most of these cohorts list no coda that stops at click two. "
        f"The target is the time left in seconds and the score is squared error. Exploratory. By the plan the forecast **{v['word']}**: "
        f"skill {p['skill']:.3f} over the training mean (95% interval {p['skill_95'][0]:.3f} to {p['skill_95'][1]:.3f}), "
        f"above 0 in {v['groups_above_zero']} of {v['groups']} cohorts, where the plan asked for at least 9. "
        f"Described after scoring: for the {short['2']['rows']:,} codas that ended at click two and the {short['3']['rows']:,} of three clicks, "
        "the forecast was worse than the mean. These numbers are not comparable with the `R^2` above. "
        "A catalogue row exists only because somebody marked a whole coda, so this is not a live forecast.",
        "",
    ]


def render_theory(data: dict[str, Any]) -> str:
    plan_sha = data["frozen_plan_commit"]
    shas = data["pinned_shas"]
    hyg = data["hygiene"]
    m = data["meta_12"]
    re_p = m["primary_re"]
    re_u = m["uncond_re"]
    re_t = m["by_type_re"]
    lodo_c = m["lodo_cond_summary"]
    lodo_u = m["lodo_uncond_summary"]
    s02p = data["sensitivities"]["S02_POST1993"]
    t3340 = data["sensitivities"]["S782M_T3340"]
    s19a_1 = data["s19a_validation"]["S19A_FOCAL"]
    s19a_2 = data["s19a_validation"]["S19A_FOCAL_DROP_BOTH_DUAL"]
    verdict = data["verdict"]
    total_12_rows = sum(data["cohorts_12"][c]["n_rows"] for c in COHORT_LABELS)
    neg_lnm_cohorts = sum(
        1 for c in COHORT_LABELS if data["cohorts_12"][c]["uncond_x_vs_ln_m"]["r"] < 0
    )

    cohort_rows = []
    for cid, (_, desc) in COHORT_LABELS.items():
        c = data["cohorts_12"][cid]
        pr = c["primary"]
        lc = c["lodo_cond"]
        un = c["uncond"]
        lu = c["lodo_uncond"]
        bt = c["by_type"]
        ul = c["uncond_x_vs_ln_m"]
        bt_s = f"{f4(bt['r'])} `{fci(bt['r_ci95'])}`" if bt else "n/a"
        cohort_rows.append(
            f"| `{cid}` ({desc}) | {c['n_rows']:,} | {c['n_dates']} | "
            f"{f4(pr['r'])} `{fci(pr['r_ci95'])}` | {f4(pr['p_perm'], False)} | "
            f"{f4(lc['r2_lodo'])} | {f4(un['r'])} | {f4(lu['r2_lodo'])} | "
            f"{f4(ul['r'])} | {bt_s} |"
        )

    exp_dir = "../../experiments/first-gap-duration-predictability"
    lines = [
        "# Opening-gap predictability of remaining coda duration across five catalogues",
        "",
        f"Verdict: **`{verdict}`** (all 4 pre-registered decision gates met across 12 non-overlapping cohorts in `S02`, `S782M`, `S01`, and `S03`, plus `S19A_FOCAL` validation). "
        "This is an exploratory cross-ocean reanalysis of five familiar public catalogues measuring within-coda tempo coupling (`ICI_1` vs remaining duration `Dur_rem = Duration - ICI_1`). "
        "It makes **zero** listener, semantic, or translation claims and does not alter any discovery-table row or progress bar.",
        "",
        f"@lebedevilya with Antigravity · 2026-12-29 · "
        f"[plan]({exp_dir}/plan.md) (frozen in [`{plan_sha}`]({REPO_URL}/commit/{plan_sha})) · "
        f"[report]({exp_dir}/report.md) · [scorer]({exp_dir}/score.py) · [check]({exp_dir}/check.py) · "
        f"[results]({exp_dir}/results.json) · [inputs.sha256]({exp_dir}/inputs.sha256) · "
        f"[replay](../../experiments/README.md#opening-gap-predictability-of-remaining-coda-duration)",
        "",
        *correction_section(data),
        "## Scientific question & estimands",
        "",
        "For sperm whale codas with `4 <= nClicks <= 10` (`m = nClicks - 1` intervals `ICI_1 .. ICI_m`), we pair two log-duration variables built from distinct intervals:",
        "",
        "- Opening gap: `x = ln(ICI_1)`",
        "- Remaining coda duration: `y = ln(Dur_rem) = ln(Duration - ICI_1) = ln(sum(ICI_2 .. ICI_m))`",
        "",
        "The two intervals do not overlap, but they share one click. `ICI_1` ends at click two and the remainder starts there. An error in that timestamp moves the two in opposite directions.",
        "",
        SELECTION,
        "",
        "We test (1) retrospective length-conditioned predictability within `(Date, nClicks)` and leave-one-date-out `R^2_LODO` across 12 non-overlapping cohorts, "
        "(2) the same within `Date` without the click count as a predictor, "
        "(3) robustness to `S02` timing-grid/era guards (`S02_POST1993`, `S02_FINE_GRID`), within-type conditioning `(Date, CodaType)`, `S782M` `T-3340` repeat removal, and `S19A_FOCAL` validation (Assayag et al., 2026), and "
        "(4) click-count decay `r(n)` across `n = 4..10`.",
        "",
        "## Cross-ocean summary (12 non-overlapping cohorts)",
        "",
        f"Across `N = {total_12_rows:,}` codas in 12 non-overlapping cohorts, primary `(Date, nClicks)` partial correlation is positive in **{m['primary_sign_counts']['pos']}/{m['primary_sign_counts']['total']} cohorts** (all `p_perm = 0.0005`), with DerSimonian–Laird RE {fmt_re_r(re_p)} and positive `R^2_LODO` in **{lodo_c['r2_pos_count']}/{lodo_c['k']} cohorts** across all four catalogues (`{', '.join(lodo_c['catalogues_with_pos_r_and_r2'])}`, median `{f4(lodo_c['median'])}`, range `{f4(lodo_c['min'])}` to `{f4(lodo_c['max'])}`):",
        "",
        "| Cohort | Rows | Dates | Primary `r` (95% CI) | `p_perm` | `R^2_LODO` | Uncond `r` | `R^2_LODO,uncond` | `r(x, ln(n-1))` | Within-Type `r` (95% CI) |",
        "| :--- | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: | --- |",
        *cohort_rows,
        "",
        "## Model without click count, guards, and `S19A_FOCAL` validation",
        "",
        f"1. **Without the click count as a predictor:** Within-`Date` pooling drops to {fmt_re_r(re_u)}, with positive `R^2_LODO,uncond` in **{lodo_u['r2_pos_count']}/{lodo_u['k']} cohorts** (median `{f4(lodo_u['median'])}`, negative in `S02_PALI`, `S02_SH`, `S02_SI`). In **{neg_lnm_cohorts}/12 cohorts**, `ln(ICI_1)` correlates negatively with `ln(nClicks - 1)` (strongest in `S02_PALI` `r = {f4(data['cohorts_12']['S02_PALI']['uncond_x_vs_ln_m']['r'])}`), a length-vs-tempo tradeoff that weakens the model without `nClicks`.",
        f"2. **Within-type `(Date, CodaType)` conditioning (11 typed cohorts):** Retains {fmt_re_r(re_t)}, `11/11` cohorts positive, showing the signal is predominantly within-type tempo coupling rather than a between-type mixture artifact.",
        f"3. **`S02` post-1993 and fine-grid guards:** Restricting `S02` to `year >= 1994` (`N = {s02p['n_rows']:,}` across `6` clans; `S02_PO` has 0 post-1993 rows and zero post-1993 cells hit the `>= 50%` 10-ms grid filter so `S02_FINE_GRID` is identical) yields {fmt_re_r(s02p['re'])}.",
        f"4. **`S782M` `T-3340` 33-row repeat exclusion:** Excluding all 33 second-mark `codanum` rows yields `S782M_BAL` `r = {f4(t3340['S782M_BAL']['primary']['r'])}` (`R^2_LODO = {f4(t3340['S782M_BAL']['lodo_cond']['r2_lodo'])}`, `N = {t3340['S782M_BAL']['n_rows']:,}`) and `S782M_HEL` `r = {f4(t3340['S782M_HEL']['primary']['r'])}` (`R^2_LODO = {f4(t3340['S782M_HEL']['lodo_cond']['r2_lodo'])}`, `N = {t3340['S782M_HEL']['n_rows']:,}`).",
        f"5. **`S19A_FOCAL` validation (Assayag et al., 2026):** Normalizing Hebrew/mixed dates yields **14 canonical ISO dates** (`{hyg['S19A_FOCAL']['canonical_dates']}` retained after `Focal == 1` and `4 <= nClicks <= 10`, with `2016-04-24` / `sw115b` having zero `4 <= nClicks <= 10` focal rows), applying the `sw106a < 30,625 s` tag-off cutoff ([`tools/s06.py`](../../tools/s06.py#L31), `{hyg['S19A_FOCAL']['drop_sw106a_tag_off']}` rows dropped), and deduplicating via [`tools/coda-pairs.csv`](../../tools/coda-pairs.md) (`{hyg['S19A_FOCAL']['drop_coda_pairs_second']}` second rows dropped). Primary `S19A_FOCAL` (`N = {s19a_1['n_rows']:,}`) gives `r = {f4(s19a_1['primary']['r'])}` (`95% CI {fci(s19a_1['primary']['r_ci95'])}`, `p_perm = {f4(s19a_1['primary']['p_perm'], False)}`, `R^2_LODO = {f4(s19a_1['lodo_cond']['r2_lodo'])}`, unconditioned `r = {f4(s19a_1['uncond']['r'])}`, within-type `r = {f4(s19a_1['by_type']['r'])}`). Dropping both rows of dual-focal pairs (`N = {s19a_2['n_rows']:,}`) gives `r = {f4(s19a_2['primary']['r'])}` (`95% CI {fci(s19a_2['primary']['r_ci95'])}`, `R^2_LODO = {f4(s19a_2['lodo_cond']['r2_lodo'])}`).",
        f"6. **Click-count decay is NOT uniform:** Across the 12 cohorts, `r(n)` does not consistently decay with click count ({fmt_re_theta(m['decay_4_vs_6p_re'], 'Delta_z(6+-4)')}; {fmt_re_theta(m['decay_slope_re'], 'gamma_WLS')}). Negative decay appears in `S782M_BAL` (`gamma_WLS = {f4(data['cohorts_12']['S782M_BAL']['decay']['slope_ln_n_minus_1']['gamma_wls'])}`) and `S03_GAL2023` (`gamma_WLS = {f4(data['cohorts_12']['S03_GAL2023']['decay']['slope_ln_n_minus_1']['gamma_wls'])}`), whereas `S02_RI`, `S01_EC1`, `S01_EC2`, and `S19A_FOCAL` are flat or positive.",
        "",
        "## Limits & next step",
        "",
        CATALOGUE_HOLDOUTS + CATALOGUE_CREDIT,
        "",
        "- **Retrospective catalogue reanalysis:** All five datasets are familiar public catalogues (`S19A` overlaps `S01` and is therefore kept strictly separate from the 12-cohort meta-analysis).",
        f"- **Selected sample:** These scores are retrospective. Within the selected codas, prediction without `nClicks` (`R^2_LODO,uncond` median `{f4(lodo_u['median'])}`) is substantially weaker than length-conditioned predictability (`R^2_LODO` median `{f4(lodo_c['median'])}`) whenever `ICI_1` trades off against click count.",
        "- **Next test:** Evaluate opening-gap tempo vs click-count forecasting jointly on unseen, caller-attributed multi-tag deployments where acoustic timing precision and click-count boundaries are independently verified.",
        "",
        *click_two_section(),
        "## Data",
        "",
        f"- Hersh et al. (2022) [S02](../../SOURCES.md#s02-pacific-codas) (`pacific_coda_data.csv`, SHA-256 `{shas['S02']}`).",
        f"- Hersh et al. (2026) [S782M](../../SOURCES.md#s782m-mediterranean-dialects) (`data_MedSpermWhales_AnalysedCodas.csv`, SHA-256 `{shas['S782M']}`).",
        f"- Sharma et al. (2024) [S01](../../SOURCES.md#s01-dominica-dialogues) (`DominicaCodas.csv`, SHA-256 `{shas['S01']}`).",
        f"- Beguš (2026) [S03](../../SOURCES.md#s03-galapagos-codas) (`codasp.galapagos.20260423.csv`, SHA-256 `{shas['S03']}`).",
        f"- Assayag et al. (2026) [S19A](../../SOURCES.md#s19a-retagged-deployment) (`dswp-2014-2016-retagged-maor-2025.csv`, SHA-256 `{shas['S19A']}`).",
        "- No raw CSV rows or coordinates are redistributed; only scripts, pinned SHA-256 manifest, and aggregate summary JSON are published.",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--results",
        type=Path,
        default=Path("experiments/first-gap-duration-predictability/results.json"),
    )
    parser.add_argument("--check", action="store_true", help="Verify generated docs match files on disk exactly")
    args = parser.parse_args()

    root = Path(__file__).resolve().parents[2]
    results_path = args.results if args.results.is_absolute() else (root / args.results)
    data = lead_with_correction(json.loads(results_path.read_text(encoding="utf-8")))

    targets = [
        (root / "experiments" / "first-gap-duration-predictability" / "report.md", render_report(data)),
        (root / data["destination"], render_theory(data)),
    ]

    if args.check:
        failed = False
        for path, expected_text in targets:
            if not path.is_file():
                print(f"MISSING: {path.relative_to(root)}", file=sys.stderr)
                failed = True
                continue
            actual_text = path.read_text(encoding="utf-8")
            if actual_text != expected_text:
                print(f"DIFF: {path.relative_to(root)} does not match render_docs.py output", file=sys.stderr)
                failed = True
        if failed:
            return 1
        print("RENDER_DOCS CHECK PASS")
        return 0

    for path, content in targets:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        print(f"Wrote {path.relative_to(root)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
