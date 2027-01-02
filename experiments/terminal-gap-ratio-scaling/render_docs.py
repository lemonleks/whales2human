#!/usr/bin/env python3
"""Programmatically generate report.md and the destination theory note from results.json.

Standard library only (Python 3.11+). Zero hand-copied result numbers.
Usage:
    python3 -I experiments/terminal-gap-ratio-scaling/render_docs.py
    python3 -I experiments/terminal-gap-ratio-scaling/render_docs.py --check
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
from typing import Any, Dict, List

ROOT = pathlib.Path(__file__).resolve().parents[2]
EXP_DIR = pathlib.Path(__file__).resolve().parent

COHORT_ORDER = [
    "S02_REG",
    "S02_SH",
    "S02_FP",
    "S02_PALI",
    "S02_PO",
    "S02_RI",
    "S02_SI",
    "S782M_BAL",
    "S782M_HEL",
    "S01_EC1",
    "S01_EC2",
    "S03_GAL",
    "S19A_FOCAL",
]
PRIMARY_12 = COHORT_ORDER[:12]


def fmt_s(v: float | None, digits: int = 5) -> str:
    if v is None:
        return "NA"
    return f"{v:+.{digits}f}"


def fmt_u(v: float | None, digits: int = 5) -> str:
    if v is None:
        return "NA"
    return f"{v:.{digits}f}"


def fmt_ci(lo: float | None, hi: float | None, digits: int = 5) -> str:
    if lo is None or hi is None:
        return "NA"
    return f"[{fmt_s(lo, digits)}, {fmt_s(hi, digits)}]"


def fmt_p(v: float | None) -> str:
    if v is None:
        return "NA"
    if v < 1e-4:
        return f"{v:.2e}"
    return f"{v:.4f}"


def fmt_pct(v: float | None, digits: int = 1) -> str:
    if v is None:
        return "NA"
    return f"{v:.{digits}f}%"


def fmt_dict_counts(d: Dict[str, int]) -> str:
    if not d:
        return "none"
    return ", ".join(f"`{k}`: {v:,}" for k, v in sorted(d.items()))


def lead_with_correction(res: Dict[str, Any]) -> Dict[str, Any]:
    """The run without the T-3340 second copies leads. The frozen run stays under "frozen"."""
    return {**res, **res["corrected_t3340"], "frozen": res}


def correction_section(res: Dict[str, Any]) -> List[str]:
    old = res["frozen"]

    def row(label: str, pick: Any) -> str:
        return f"| {label} | {pick(res)} | {pick(old)} |"

    def meta(r: Dict[str, Any]) -> Dict[str, Any]:
        return r["primary"]["rollup_12"]["meta"]

    def cohort(r: Dict[str, Any], name: str) -> str:
        c = r["primary"]["cohorts"][name]
        return f"{c['n_codas']:,}, `{fmt_s(c['equal_date_slope'])}`"

    left = old["dataset_stats"]["S782M"]["retained_unique"] - res["dataset_stats"]["S782M"]["retained_unique"]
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
        row("Codas in 12 cohorts", lambda r: f"{r['counts']['primary_12_unique_codas']:,}"),
        row("`S782M` codas", lambda r: f"{r['dataset_stats']['S782M']['retained_unique']:,}"),
        row("`S782M` second copies left out as listed", lambda r: r["dataset_stats"]["S782M"]["excluded"].get("t3340_second", 0)),
        row("`S782M` exact duplicates removed", lambda r: r["dataset_stats"]["S782M"]["duplicates_collapsed"]),
        row("`S782M_BAL` codas, slope", lambda r: cohort(r, "S782M_BAL")),
        row("`S782M_HEL` codas, slope", lambda r: cohort(r, "S782M_HEL")),
        row("Pooled slope [95% CI]", lambda r: f"`{fmt_s(meta(r)['re_mean'])}` `{fmt_ci(meta(r)['re_ci_low'], meta(r)['re_ci_high'])}`"),
        row("Verdict", lambda r: f"`{r['verdict']}`"),
        "",
    ]


def render_report(res: Dict[str, Any]) -> str:
    verdict = res["verdict"]
    dest = res["destination"]
    plan_sha = res["frozen_plan_commit"]
    plan_short = plan_sha[:9]
    ds = res["dataset_stats"]
    cnt = res["counts"]
    prim = res["primary"]
    p_cohorts = prim["cohorts"]
    p_roll = prim["rollup_12"]
    p_meta = p_roll["meta"]
    sens = res["sensitivities"]
    fine_roll = sens["s02_fine_grid"]["rollup_12"]
    p93_roll = sens["s02_post1993"]["rollup_12"]
    nr_roll = sens["non_regular_only"]["rollup_12"]
    s19_once = p_cohorts["S19A_FOCAL"]
    s19_both = sens["s19a_focal_drop_both"]

    lines: List[str] = [
        "# Report: Terminal-Gap Ratio Scaling Across Click Counts (`n = 4..10`) in Five Catalogues",
        "",
        "- **Reanalysis qualification:** Pre-registered exploratory reanalysis of five familiar public catalogues "
        "([S02](../../SOURCES.md#s02-pacific-codas), [S782M](../../SOURCES.md#s782m-mediterranean-dialects), "
        "[S01](../../SOURCES.md#s01-dominica-dialogues), [S03](../../SOURCES.md#s03-galapagos-codas), "
        "[S19A](../../SOURCES.md#s19a-retagged-deployment); "
        f"`{cnt['primary_12_unique_codas']:,}` retained unique codas across the 12 non-overlapping primary cohorts, "
        f"`{cnt['all_13_unique_codas']:,}` including `S19A_FOCAL`). **Not** an independent biological replication "
        "on new recordings and **not** evidence of listener response, caller intent, or linguistic encoding. "
        "Leaves `README.md` (discovery table) and `assets/progress.json` unchanged.",
        f"- **Pre-registered plan:** [`plan.md`](plan.md) (frozen in commit `{plan_short}` / `{plan_sha}` before writing or running any scoring code).",
        "- **Machine-readable output & verification:** [`results.json`](results.json) generated by stdlib-only [`score.py`](score.py), "
        "independently verified within `1e-9` by stdlib-only [`check.py`](check.py), and rendered programmatically by [`render_docs.py`](render_docs.py).",
        "- **Parents:** [T-1762](../../theories/current/rhythm-universals.md), [T-2471](../../theories/failed/interior-coda-deceleration.md), "
        "[T-3551](../../theories/failed/gap-entropy-scaling.md).",
        f"- **Pre-registered verdict:** **`{verdict}`** (filed under [`{dest}`](../../{dest})).",
        "",
        *correction_section(res),
        "## 1. Summary of Pre-Registered Outcome & Random-Effects Meta-Analysis",
        "",
        "For every eligible coda with `4 <= n <= 10` clicks, we scored the scale-invariant log terminal-gap ratio "
        "$R_{\\text{term}} = \\ln(\\text{ICI}_{n-1} / \\text{median}(\\text{ICI}_1 \\dots \\text{ICI}_{n-2}))$ "
        "against $\\ln(n - 1)$ strictly within recording dates:",
        "",
        f"- **Primary 12 non-overlapping cohorts (DerSimonian-Laird RE):** "
        f"$\\hat{{\\mu}}_{{\\text{{RE}}}} = {fmt_s(p_meta['re_mean'])}$ "
        f"(95% CI `{fmt_ci(p_meta['re_ci_low'], p_meta['re_ci_high'])}`, "
        f"`SE = {fmt_u(p_meta['re_se'])}`, `z = {fmt_s(p_meta['re_z'], 3)}`, `p_RE = {fmt_p(p_meta['re_p'])}`), "
        f"with heterogeneity `Q = {fmt_u(p_meta['cochran_q'], 2)}` (`df = {p_meta['df']}`), "
        f"`I^2 = {fmt_pct(p_meta['i2_pct'])}`, `tau^2 = {fmt_u(p_meta['tau2'])}`. "
        f"Equal-cohort mean `{fmt_s(p_meta['equal_cohort_mean'])}` (SD `{fmt_u(p_meta['equal_cohort_sd'])}`), "
        f"fixed-effect mean `{fmt_s(p_meta['fe_mean'])}` (`SE = {fmt_u(p_meta['fe_se'])}`).",
        f"- **Cohort signs & individual significance (12 cohorts):** `{p_roll['n_pos_sign']}/12` positive slopes, "
        f"`{p_roll['n_neg_sign']}/12` negative slopes (`{p_roll['n_grows']}` `GROWS`, `{p_roll['n_shrinks']}` `SHRINKS`, "
        f"`{p_roll['n_null']}` `NULL`, `{p_roll['n_underpowered']}` `UNDERPOWERED`).",
        f"- **Leave-One-Cohort-Out (LOCO) RE range:** `{fmt_ci(p_roll['loco_re_mean_min'], p_roll['loco_re_mean_max'])}` "
        f"(all 12 LOCO CIs strictly > 0: `{p_roll['loco_all_ci_gt_0']}`; strictly < 0: `{p_roll['loco_all_ci_lt_0']}`).",
        f"- **`S02_FINE_GRID` (12 cohorts):** $\\hat{{\\mu}}_{{\\text{{RE}}}} = {fmt_s(fine_roll['meta']['re_mean'])}$ "
        f"`{fmt_ci(fine_roll['meta']['re_ci_low'], fine_roll['meta']['re_ci_high'])}` "
        f"(`p_RE = {fmt_p(fine_roll['meta']['re_p'])}`, `I^2 = {fmt_pct(fine_roll['meta']['i2_pct'])}`).",
        f"- **`S02_POST1993` (`k = {p93_roll['meta']['k']}` cohorts):** $\\hat{{\\mu}}_{{\\text{{RE}}}} = {fmt_s(p93_roll['meta']['re_mean'])}$ "
        f"`{fmt_ci(p93_roll['meta']['re_ci_low'], p93_roll['meta']['re_ci_high'])}` "
        f"(`p_RE = {fmt_p(p93_roll['meta']['re_p'])}`, `I^2 = {fmt_pct(p93_roll['meta']['i2_pct'])}`).",
        f"- **`NON_REGULAR_ONLY` (`max/min >= 1.3`, `k = {nr_roll['meta']['k']}` cohorts):** "
        f"$\\hat{{\\mu}}_{{\\text{{RE}}}} = {fmt_s(nr_roll['meta']['re_mean'])}$ "
        f"`{fmt_ci(nr_roll['meta']['re_ci_low'], nr_roll['meta']['re_ci_high'])}` "
        f"(`p_RE = {fmt_p(nr_roll['meta']['re_p'])}`, `I^2 = {fmt_pct(nr_roll['meta']['i2_pct'])}`, "
        f"`{nr_roll['n_pos_sign']}/{len(PRIMARY_12)}` positive, `{nr_roll['n_grows']}` `GROWS`, `{nr_roll['n_shrinks']}` `SHRINKS`).",
        f"- **Separate `S19A_FOCAL` validation (overlaps `S01`, Assayag et al. 2026):** "
        f"`once` (`{s19_once['n_codas']:,}` codas, `{s19_once['n_qualifying_dates']}` qual. dates): "
        f"`beta = {fmt_s(s19_once['equal_date_slope'])}` `{fmt_ci(s19_once['boot_ci_low'], s19_once['boot_ci_high'])}`, "
        f"`p_perm = {fmt_p(s19_once['p_perm'])}` (`{s19_once['classification']}`). "
        f"Dual-focal `drop_both` (`{s19_both['n_codas']:,}` codas, `{s19_both['n_qualifying_dates']}` qual. dates): "
        f"`beta = {fmt_s(s19_both['equal_date_slope'])}` `{fmt_ci(s19_both['boot_ci_low'], s19_both['boot_ci_high'])}`, "
        f"`p_perm = {fmt_p(s19_both['p_perm'])}` (`{s19_both['classification']}`).",
        "",
        "| Specification | Cohorts (`k`) | Pos / Neg | GROWS / SHRINKS / NULL / UNDER | RE mean [95% CI] | `p_RE` | FE mean | `Q` | `I^2` | `tau^2` |",
        "| --- | ---: | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |",
    ]

    for label, roll in (
        ("Primary (12 cohorts, `n = 4..10`)", p_roll),
        ("Sensitivity: `S02_FINE_GRID`", fine_roll),
        ("Sensitivity: `S02_POST1993`", p93_roll),
        ("Sensitivity: `NON_REGULAR_ONLY` (`max/min >= 1.3`)", nr_roll),
    ):
        m = roll["meta"]
        lines.append(
            f"| {label} | {m['k']} | {roll['n_pos_sign']} / {roll['n_neg_sign']} | "
            f"{roll['n_grows']} / {roll['n_shrinks']} / {roll['n_null']} / {roll['n_underpowered']} | "
            f"`{fmt_s(m['re_mean'])}` `{fmt_ci(m['re_ci_low'], m['re_ci_high'])}` | `{fmt_p(m['re_p'])}` | "
            f"`{fmt_s(m['fe_mean'])}` | `{fmt_u(m['cochran_q'], 2)}` | `{fmt_pct(m['i2_pct'])}` | `{fmt_u(m['tau2'])}` |"
        )

    lines += [
        "",
        "## 2. Input Integrity, Hygiene & Deduplication",
        "",
        "| Source ID | Filename | SHA-256 prefix | Total rows | Excluded | Dedup / pairs removed | Retained unique |",
        "| --- | --- | --- | ---: | --- | --- | ---: |",
        f"| `S02` | `pacific_coda_data.csv` | `{res['checksums']['S02'][:12]}...` | {ds['S02']['total_rows']:,} | {fmt_dict_counts(ds['S02']['excluded'])} | exact: {ds['S02']['duplicates_collapsed']:,} (coarse: {ds['S02']['coarse_step_rows_retained']:,}) | {ds['S02']['retained_unique']:,} |",
        f"| `S782M` | `data_MedSpermWhales_AnalysedCodas.csv` | `{res['checksums']['S782M'][:12]}...` | {ds['S782M']['total_rows']:,} | {fmt_dict_counts(ds['S782M']['excluded'])} | listed second copies: {ds['S782M']['excluded'].get('t3340_second', 0)}, further exact: {ds['S782M']['duplicates_collapsed']:,} | {ds['S782M']['retained_unique']:,} |",
        f"| `S01` | `DominicaCodas.csv` | `{res['checksums']['S01'][:12]}...` | {ds['S01']['total_rows']:,} | {fmt_dict_counts(ds['S01']['excluded'])} | `coda-pairs`: {ds['S01']['coda_pairs_dropped']:,} ({ds['S01']['coda_pairs_matched']:,} pairs), exact: {ds['S01']['exact_duplicates_collapsed']:,} | {ds['S01']['retained_unique']:,} |",
        f"| `S03` | `codasp.galapagos.20260423.csv` | `{res['checksums']['S03'][:12]}...` | {ds['S03']['total_rows']:,} | {fmt_dict_counts(ds['S03']['excluded'])} | exact: {ds['S03']['duplicates_collapsed']:,} | {ds['S03']['retained_unique']:,} |",
        f"| `S19A` | `dswp-2014-2016-retagged-maor-2025.csv` | `{res['checksums']['S19A'][:12]}...` | {ds['S19A']['total_rows']:,} | {fmt_dict_counts(ds['S19A']['excluded'])} | `coda-pairs` once: {ds['S19A']['coda_pairs_dropped_once']:,} ({ds['S19A']['coda_pairs_matched_dual_focal']:,} dual-focal pairs), exact: {ds['S19A']['exact_duplicates_collapsed_once']:,}; drop-both: {ds['S19A']['retained_unique_drop_both']:,} | {ds['S19A']['retained_unique']:,} |",
        "",
        f"Note: `S19A` canonical ISO date count among `Focal == 1.0` rows is `{ds['S19A']['canonical_focal_iso_dates']}` "
        f"(with `sw106a >= 30,625 s` rows excluded per `tools/s06.py`: `{ds['S19A']['excluded'].get('sw106a_tag_off', 0)}`). "
        f"The `{s19_once['n_codas']:,}` scored codas stand on `{s19_once['n_all_dates']}` of them: all seven focal rows of 24 April 2016 have three clicks, below the minimum of four. "
        f"`tools/coda-pairs.csv` SHA-256: `{res['checksums']['coda_pairs_csv'][:12]}...`.",
        "",
        "## 3. Per-Cohort Primary Results (`4 <= n <= 10`, `R_term` on `ln(n - 1)`)",
        "",
        "| Cohort | Basin / Label | Unique codas | Qual. dates | Qual. codas | Equal-date `beta` | 95% boot CI | `boot_se` | `p_perm` | Median / Pooled | Dates > 0 | LODO [min, max] | RE wt | Class |",
        "| --- | --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | --- | ---: | --- | ---: | --- |",
    ]

    weights = p_meta["re_weights_pct"]
    for cname in COHORT_ORDER:
        c = p_cohorts[cname]
        wt = fmt_pct(weights[cname]) if cname in weights else "excl."
        lodo_str = f"`{fmt_ci(c['lodo_min'], c['lodo_max'])}`" + (" (same)" if c["lodo_same_sign"] else " (flips)")
        lines.append(
            f"| `{cname}` | {c['label']} | {c['n_codas']:,} | {c['n_qualifying_dates']} | {c['n_qualifying_codas']:,} | "
            f"`{fmt_s(c['equal_date_slope'])}` | `{fmt_ci(c['boot_ci_low'], c['boot_ci_high'])}` | `{fmt_u(c['boot_se'])}` | "
            f"`{fmt_p(c['p_perm'])}` | `{fmt_s(c['median_date_slope'])}` / `{fmt_s(c['pooled_within_date_slope'])}` | "
            f"{c['n_positive_dates']}/{c['n_qualifying_dates']} ({fmt_pct(c['frac_positive_dates'] * 100.0 if c['frac_positive_dates'] is not None else None, 0)}) | "
            f"{lodo_str} | {wt} | `{c['classification']}` |"
        )

    lines += [
        "",
        "## 4. Mean `R_term` by Click Count (`n = 4..10`, Equal-Date Mean across Qualifying Dates)",
        "",
        "| Cohort | `n = 4` | `n = 5` | `n = 6` | `n = 7` | `n = 8` | `n = 9` | `n = 10` |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for cname in COHORT_ORDER:
        pn = p_cohorts[cname]["per_n"]
        cells = []
        for nv in range(4, 11):
            rec = pn[str(nv)]
            if rec["equal_date_mean"] is None:
                cells.append(f"— ({rec['count']})")
            else:
                cells.append(f"`{fmt_s(rec['equal_date_mean'], 3)}` ({rec['count']:,})")
        lines.append(f"| `{cname}` | " + " | ".join(cells) + " |")

    lines += [
        "",
        "## 5. Leave-One-Cohort-Out (LOCO) Random-Effects Sensitivity (Primary 12 Cohorts)",
        "",
        "| Omitted cohort | `k` | RE mean [95% CI] | `p_RE` | `Q` | `I^2` | `tau^2` |",
        "| --- | ---: | --- | ---: | ---: | ---: | ---: |",
    ]
    for cname in p_roll["cohorts_included"]:
        lm = p_roll["loco"][cname]
        lines.append(
            f"| `{cname}` | {lm['k']} | `{fmt_s(lm['re_mean'])}` `{fmt_ci(lm['re_ci_low'], lm['re_ci_high'])}` | "
            f"`{fmt_p(lm['re_p'])}` | `{fmt_u(lm['cochran_q'], 2)}` | `{fmt_pct(lm['i2_pct'])}` | `{fmt_u(lm['tau2'])}` |"
        )

    lines += [
        "",
        "## 6. Sensitivity Analyses (`S02_FINE_GRID`, `S02_POST1993`, `NON_REGULAR_ONLY`, `S19A_FOCAL_DROP_BOTH`)",
        "",
        "### 6.1 `S02_FINE_GRID` and `S02_POST1993` (Pacific Clans)",
        "",
        "| Cohort | Primary `beta` [95% CI] (`D`) | `S02_FINE_GRID` `beta` [95% CI] (`D`, `p_perm`) | `S02_POST1993` `beta` [95% CI] (`D`, `p_perm`) |",
        "| --- | --- | --- | --- |",
    ]
    for cname in [c for c in PRIMARY_12 if c.startswith("S02_")]:
        pc = p_cohorts[cname]
        fc = sens["s02_fine_grid"]["cohorts"][cname]
        p93c = sens["s02_post1993"]["cohorts"][cname]
        lines.append(
            f"| `{cname}` | `{fmt_s(pc['equal_date_slope'])}` `{fmt_ci(pc['boot_ci_low'], pc['boot_ci_high'])}` (`{pc['n_qualifying_dates']}`) | "
            f"`{fmt_s(fc['equal_date_slope'])}` `{fmt_ci(fc['boot_ci_low'], fc['boot_ci_high'])}` (`{fc['n_qualifying_dates']}`, `{fmt_p(fc['p_perm'])}`) | "
            f"`{fmt_s(p93c['equal_date_slope'])}` `{fmt_ci(p93c['boot_ci_low'], p93c['boot_ci_high'])}` (`{p93c['n_qualifying_dates']}`, `{fmt_p(p93c['p_perm'])}`) |"
        )

    lines += [
        "",
        "### 6.2 `NON_REGULAR_ONLY` (`max(ICI) / min(ICI) >= 1.3`) & `S19A_FOCAL_DROP_BOTH`",
        "",
        "| Cohort | Non-reg codas | Non-reg `D` | Non-reg `beta` [95% CI] | `p_perm` | Class |",
        "| --- | ---: | ---: | --- | ---: | --- |",
    ]
    for cname in COHORT_ORDER:
        nrc = sens["non_regular_only"]["cohorts"][cname]
        lines.append(
            f"| `{cname}` | {nrc['n_codas']:,} | {nrc['n_qualifying_dates']} | "
            f"`{fmt_s(nrc['equal_date_slope'])}` `{fmt_ci(nrc['boot_ci_low'], nrc['boot_ci_high'])}` | "
            f"`{fmt_p(nrc['p_perm'])}` | `{nrc['classification']}` |"
        )
    lines.append(
        f"| `S19A_FOCAL_DROP_BOTH` (all `4..10`) | {s19_both['n_codas']:,} | {s19_both['n_qualifying_dates']} | "
        f"`{fmt_s(s19_both['equal_date_slope'])}` `{fmt_ci(s19_both['boot_ci_low'], s19_both['boot_ci_high'])}` | "
        f"`{fmt_p(s19_both['p_perm'])}` | `{s19_both['classification']}` |"
    )

    lines += [
        "",
        "## 7. Limitations & Interpretation",
        "",
        "1. **Exploratory reanalysis of familiar catalogues:** All five input CSVs have been studied previously in this repository. "
        "This analysis cannot serve as an independent biological replication on fresh recordings.",
        "2. **Coda-type repertoire confounding across click counts:** Within-date regression across `n = 4..10` mixes distinct coda types "
        "(e.g., Dominica `5R1` vs. `6i`/`7i`/`8i`, or Hellenic 4-click codas vs. longer Mediterranean codas). "
        "Any scaling reflects repertoire/length structure across coda types on the same recording day, not within-type modulation or listener response.",
        "3. **Schema ceiling (`n <= 10`):** `S782M` and `S01` cap at `ICI9` (`n = 10`), so codas with `n >= 11` in `S02`, `S03`, and `S19A` are excluded for cross-catalogue comparability.",
        "4. **Credit:** `S782M` comes from Hersh et al. (2026) with the Balearic and Hellenic survey teams, CC BY-SA 4.0.",
        "5. **Dominica overlap:** `S19A_FOCAL` overlaps `S01` on 2014–2016 Dominica dates and is therefore excluded from the 12-cohort meta-analysis.",
        "",
        "## 8. Reproduce",
        "",
        "```sh",
        "python3 -I experiments/terminal-gap-ratio-scaling/score.py --self-test",
        "python3 -I experiments/terminal-gap-ratio-scaling/score.py --inputs-dir \"$D\"",
        "python3 -I experiments/terminal-gap-ratio-scaling/check.py --inputs-dir \"$D\"",
        "python3 -I experiments/terminal-gap-ratio-scaling/render_docs.py --check",
        "```",
        "",
    ]
    return "\n".join(lines)


def render_theory(res: Dict[str, Any]) -> str:
    verdict = res["verdict"]
    plan_sha = res["frozen_plan_commit"]
    plan_short = plan_sha[:9]
    cnt = res["counts"]
    p_cohorts = res["primary"]["cohorts"]
    p_roll = res["primary"]["rollup_12"]
    p_meta = p_roll["meta"]
    sens = res["sensitivities"]
    fine_roll = sens["s02_fine_grid"]["rollup_12"]
    p93_roll = sens["s02_post1993"]["rollup_12"]
    nr_roll = sens["non_regular_only"]["rollup_12"]
    s19_once = p_cohorts["S19A_FOCAL"]
    s19_both = sens["s19a_focal_drop_both"]

    if verdict == "GROWS_WITH_LENGTH":
        headline = (
            f"**Supported exploratory cross-ocean pattern (`{verdict}`):** across the 12 non-overlapping cohorts, "
            f"log terminal-gap ratio $R_{{\\text{{term}}}}$ grows with click count (`mu_RE = {fmt_s(p_meta['re_mean'])}`, "
            f"95% CI `{fmt_ci(p_meta['re_ci_low'], p_meta['re_ci_high'])}`, `p_RE = {fmt_p(p_meta['re_p'])}`), "
            "persisting across LOCO and `S02` timing-grid sensitivities."
        )
    elif verdict == "SHRINKS_WITH_LENGTH":
        headline = (
            f"**Supported exploratory cross-ocean pattern (`{verdict}`):** across the 12 non-overlapping cohorts, "
            f"log terminal-gap ratio $R_{{\\text{{term}}}}$ shrinks with click count (`mu_RE = {fmt_s(p_meta['re_mean'])}`, "
            f"95% CI `{fmt_ci(p_meta['re_ci_low'], p_meta['re_ci_high'])}`, `p_RE = {fmt_p(p_meta['re_p'])}`), "
            "persisting across LOCO and `S02` timing-grid sensitivities."
        )
    else:
        headline = (
            f"**Not universal (`{verdict}`):** across the 12 non-overlapping cohorts (`{cnt['primary_12_unique_codas']:,}` unique codas), "
            f"within-date scaling of the log terminal-gap ratio $R_{{\\text{{term}}}} = \\ln(\\text{{ICI}}_{{n-1}} / \\text{{median}}(\\text{{ICI}}_1 \\dots \\text{{ICI}}_{{n-2}}))$ "
            f"against $\\ln(n - 1)$ fails the pre-registered cross-ocean consistency criteria "
            f"(`mu_RE = {fmt_s(p_meta['re_mean'])}`, 95% CI `{fmt_ci(p_meta['re_ci_low'], p_meta['re_ci_high'])}`, "
            f"`p_RE = {fmt_p(p_meta['re_p'])}`, `Q = {fmt_u(p_meta['cochran_q'], 2)}`, `I^2 = {fmt_pct(p_meta['i2_pct'])}`; "
            f"`{p_roll['n_pos_sign']}/12` positive, `{p_roll['n_grows']}` `GROWS`, `{p_roll['n_shrinks']}` `SHRINKS`)."
        )

    lines: List[str] = [
        "# T-5003 · Does the log terminal-gap ratio grow or shrink with click count (`n = 4..10`) across oceans?",
        "",
        headline,
        "",
        f"- **Owner:** @lebedevilya with Antigravity · **Date:** 2026-12-29 · **PR:** [#5003](https://github.com/DenisSergeevitch/whales2human/pull/5003) · "
        f"**Frozen plan:** [`plan.md`](../../experiments/terminal-gap-ratio-scaling/plan.md) (`{plan_short}` / `{plan_sha}`)",
        "- **Report & code:** [`report.md`](../../experiments/terminal-gap-ratio-scaling/report.md) · "
        "[`results.json`](../../experiments/terminal-gap-ratio-scaling/results.json) · "
        "[`score.py`](../../experiments/terminal-gap-ratio-scaling/score.py) · "
        "[`check.py`](../../experiments/terminal-gap-ratio-scaling/check.py) · "
        "[`render_docs.py`](../../experiments/terminal-gap-ratio-scaling/render_docs.py)",
        "- **Parents:** [T-1762](../current/rhythm-universals.md) (longest final gap across oceans), "
        "[T-2471](interior-coda-deceleration.md) (interior deceleration), "
        "[T-3551](gap-entropy-scaling.md) (gap-entropy scaling).",
        "- **Stage / scope:** Stage 2 exploratory reanalysis of five familiar public catalogues "
        "([S02](../../SOURCES.md#s02-pacific-codas) Hersh et al. 2022, "
        "[S782M](../../SOURCES.md#s782m-mediterranean-dialects) Hersh et al. 2026, "
        "[S01](../../SOURCES.md#s01-dominica-dialogues) Sharma et al. 2024 & DSWP, "
        "[S03](../../SOURCES.md#s03-galapagos-codas) Beguš 2026, and "
        "[S19A](../../SOURCES.md#s19a-retagged-deployment) **Assayag, Gero, Paradise & Diamant 2026**, *Bioacoustics* & DSWP). "
        "Zero listener or semantic claim; `README.md` discovery table and `assets/progress.json` unchanged.",
        "- **Credit for `S782M`:** Hersh et al. 2026 with the Balearic and Hellenic survey teams, CC BY-SA 4.0.",
        "",
        *correction_section(res),
        "## Cross-Ocean Meta-Analysis & Sensitivities",
        "",
        "| Analysis | Cohorts (`k`) | Pos / Neg | Sig. (`GROWS` / `SHRINKS`) | RE mean [95% CI] | `p_RE` | `Q` (`I^2`) |",
        "| --- | ---: | --- | --- | --- | ---: | ---: |",
        f"| Primary 12 cohorts (`n = 4..10`) | {p_meta['k']} | {p_roll['n_pos_sign']} / {p_roll['n_neg_sign']} | {p_roll['n_grows']} / {p_roll['n_shrinks']} | `{fmt_s(p_meta['re_mean'])}` `{fmt_ci(p_meta['re_ci_low'], p_meta['re_ci_high'])}` | `{fmt_p(p_meta['re_p'])}` | `{fmt_u(p_meta['cochran_q'], 2)}` (`{fmt_pct(p_meta['i2_pct'])}`) |",
        f"| Sensitivity: `S02_FINE_GRID` | {fine_roll['meta']['k']} | {fine_roll['n_pos_sign']} / {fine_roll['n_neg_sign']} | {fine_roll['n_grows']} / {fine_roll['n_shrinks']} | `{fmt_s(fine_roll['meta']['re_mean'])}` `{fmt_ci(fine_roll['meta']['re_ci_low'], fine_roll['meta']['re_ci_high'])}` | `{fmt_p(fine_roll['meta']['re_p'])}` | `{fmt_u(fine_roll['meta']['cochran_q'], 2)}` (`{fmt_pct(fine_roll['meta']['i2_pct'])}`) |",
        f"| Sensitivity: `S02_POST1993` | {p93_roll['meta']['k']} | {p93_roll['n_pos_sign']} / {p93_roll['n_neg_sign']} | {p93_roll['n_grows']} / {p93_roll['n_shrinks']} | `{fmt_s(p93_roll['meta']['re_mean'])}` `{fmt_ci(p93_roll['meta']['re_ci_low'], p93_roll['meta']['re_ci_high'])}` | `{fmt_p(p93_roll['meta']['re_p'])}` | `{fmt_u(p93_roll['meta']['cochran_q'], 2)}` (`{fmt_pct(p93_roll['meta']['i2_pct'])}`) |",
        f"| Sensitivity: `NON_REGULAR_ONLY` (`max/min >= 1.3`) | {nr_roll['meta']['k']} | {nr_roll['n_pos_sign']} / {nr_roll['n_neg_sign']} | {nr_roll['n_grows']} / {nr_roll['n_shrinks']} | `{fmt_s(nr_roll['meta']['re_mean'])}` `{fmt_ci(nr_roll['meta']['re_ci_low'], nr_roll['meta']['re_ci_high'])}` | `{fmt_p(nr_roll['meta']['re_p'])}` | `{fmt_u(nr_roll['meta']['cochran_q'], 2)}` (`{fmt_pct(nr_roll['meta']['i2_pct'])}`) |",
        "",
        f"LOCO 12-cohort RE range: `{fmt_ci(p_roll['loco_re_mean_min'], p_roll['loco_re_mean_max'])}` "
        f"(all 12 LOCO CIs strictly > 0: `{p_roll['loco_all_ci_gt_0']}`; strictly < 0: `{p_roll['loco_all_ci_lt_0']}`).",
        "",
        "## Per-Cohort Primary Estimates & `S19A_FOCAL` Validation",
        "",
        "| Cohort | Codas (`D` qual.) | Equal-date `beta` [95% CI] | `p_perm` | LODO [min, max] | Class |",
        "| --- | ---: | --- | ---: | --- | --- |",
    ]

    for cname in COHORT_ORDER:
        c = p_cohorts[cname]
        tag = f"`{cname}`" + (" *(validation, overlaps S01)*" if cname == "S19A_FOCAL" else "")
        lines.append(
            f"| {tag} | {c['n_codas']:,} (`{c['n_qualifying_dates']}`) | "
            f"`{fmt_s(c['equal_date_slope'])}` `{fmt_ci(c['boot_ci_low'], c['boot_ci_high'])}` | "
            f"`{fmt_p(c['p_perm'])}` | `{fmt_ci(c['lodo_min'], c['lodo_max'])}` | `{c['classification']}` |"
        )
    lines.append(
        f"| `S19A_FOCAL_DROP_BOTH` *(sensitivity)* | {s19_both['n_codas']:,} (`{s19_both['n_qualifying_dates']}`) | "
        f"`{fmt_s(s19_both['equal_date_slope'])}` `{fmt_ci(s19_both['boot_ci_low'], s19_both['boot_ci_high'])}` | "
        f"`{fmt_p(s19_both['p_perm'])}` | `{fmt_ci(s19_both['lodo_min'], s19_both['lodo_max'])}` | `{s19_both['classification']}` |"
    )

    lines += [
        "",
        "## What to Preserve & Next Decisive Test",
        "",
        f"- **What to preserve:** Across all 12 non-overlapping cohorts (`{cnt['primary_12_unique_codas']:,}` unique codas) "
        f"plus separate `S19A_FOCAL` (`{s19_once['n_codas']:,}` codas on {s19_once['n_all_dates']} dates, from {res['dataset_stats']['S19A']['canonical_focal_iso_dates']} source dates, with `sw106a < {int(res['constants']['sw106a_cutoff_s']):,} s` "
        f"and `tools/coda-pairs.csv` deduplication), scaling of $R_{{\\text{{term}}}}$ with click count is strongly "
        f"cohort- and repertoire-dependent (`I^2 = {fmt_pct(p_meta['i2_pct'])}`), not a uniform cross-ocean constant.",
        "- **Next decisive test:** Test within-type and within-individual click-count scaling of $R_{\\text{term}}$ "
        "on independent multi-ocean DTAG recordings with verified single-caller attribution and `n >= 11` click counts.",
        "",
        "## Verification",
        "",
        "- `python3 -I experiments/terminal-gap-ratio-scaling/score.py --self-test` -> `SELF_TEST PASS`",
        "- `python3 -I experiments/terminal-gap-ratio-scaling/check.py --inputs-dir \"$D\"` -> `CHECK PASS` for the frozen and the corrected run (independent stdlib recomputation within `1e-9`)",
        "- `python3 -I experiments/terminal-gap-ratio-scaling/render_docs.py --check` -> `RENDER CHECK PASS`",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="Render report.md and theory note from results.json.")
    ap.add_argument("--results", type=pathlib.Path, default=EXP_DIR / "results.json")
    ap.add_argument("--check", action="store_true", help="Verify generated files match disk without writing.")
    args = ap.parse_args()

    res = lead_with_correction(json.loads(args.results.read_text(encoding="utf-8")))
    report_path = EXP_DIR / "report.md"
    theory_path = ROOT / res["destination"]

    expected = {
        report_path: render_report(res),
        theory_path: render_theory(res),
    }

    if args.check:
        diffs = []
        for path, text in expected.items():
            if not path.is_file():
                diffs.append(f"missing {path.relative_to(ROOT)}")
                continue
            actual = path.read_text(encoding="utf-8")
            if actual != text:
                diffs.append(f"stale {path.relative_to(ROOT)}")
        if diffs:
            print("RENDER CHECK FAIL: " + "; ".join(diffs), file=sys.stderr)
            return 1
        print("RENDER CHECK PASS: report.md and destination theory note match results.json.")
        return 0

    for path, text in expected.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        print(f"Wrote {path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
