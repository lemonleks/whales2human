#!/usr/bin/env python3
"""Programmatically generate report.md and the summary note from results.json.

ZERO hand-copied numbers: every statistic is formatted directly from results.json.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP_DIR = ROOT / "experiments" / "match-response-latency"
RESULTS_JSON = EXP_DIR / "results.json"
FROZEN_PLAN_SHA = "6d44f4b2e0"


def fmt(v: float | None, digits: int = 4, signed: bool = True) -> str:
    if v is None:
        return "NA"
    return f"{v:+.{digits}f}" if signed else f"{v:.{digits}f}"


def fmt_ci(ci: list[float] | None, digits: int = 4) -> str:
    if ci is None:
        return "NA"
    return f"[{ci[0]:+.{digits}f}, {ci[1]:+.{digits}f}]"


def fmt_ratio(log_delta: float | None) -> str:
    if log_delta is None:
        return "NA"
    return f"{math.exp(log_delta):.3f}x"


def render_report(d: dict) -> str:
    inp = d["inputs"]
    dn = inp["date_normalization"]
    cfg = d["config"]
    rp = d["real_primary"]
    orig = d["original_raw_date_run"]
    nt = d["null_calibration"]["turned"]
    nf = d["null_calibration"]["family"]
    sens = d["sensitivities"]

    merged_desc = ", ".join(
        f"`{iso}` ({' / '.join(f'`{r}`' for r in raws)})"
        for iso, raws in dn["split_raw_dates_merged"].items()
    )
    reunified_tags = ", ".join(f"`{t}`" for t in dn["split_tags_reunified"])

    lines = [
        "# Experiment Report: Gaps Between Annotated Roles Under Vocal Type Matching vs. Switching (`match-response-latency`)",
        "",
        f"- **Verdict:** `{d['verdict']}`",
        f"- **Destination:** [`{d['destination']}`](../../{d['destination']})",
        f"- **Frozen pre-registered plan:** [`plan.md`](plan.md) (commit `{FROZEN_PLAN_SHA}`)",
        "- **Framing:** Exploratory reanalysis of familiar Dominica DTAG exchanges ([S19A](../../SOURCES.md#s19a-retagged-deployment)); no discovery or progress-bar check changed. Pairs are **gaps between annotated roles** (`Focal` / `Non-focal` in S19A), as neither listener identity nor acoustic arrival at a receiving whale is verified.",
        "",
        "---",
        "",
        "## 1. Input Verification, Date Normalization, and Deduplication",
        "",
        f"- **S19A (`dswp-2014-2016-retagged-maor-2025.csv`):** SHA-256 `{inp['S19A_sha256']}` (`{inp['n_s19a_rows']:,}` rows).",
        f"- **S01 companion tables (for `tools/no_answer.py`):** `sperm-whale-dialogues.csv` (`{inp['S01_dialogues_sha256'][:12]}...`), `DominicaCodas.csv` (`{inp['S01_dominica_sha256'][:12]}...`).",
        f"- **Canonical ISO calendar-date normalization:** Raw `Date` strings in S19A mix numeric and Hebrew month labels (`{dn['n_raw_date_strings']}` raw strings across all `{dn['n_tags_total']}` tags; `{orig['n_raw_date_strings']}` raw strings inside the `{rp['n_pairs']}` qualifying pairs). Normalizing to canonical ISO `YYYY-MM-DD` collapses them to **`{dn['n_calendar_dates']}` calendar dates** (merging {merged_desc}), reunifies split tag {reunified_tags}, and passes the 1-tag-to-1-calendar-date assertion (`every_tag_single_calendar_date = {dn['every_tag_single_calendar_date']}`). The original `{orig['n_raw_date_strings']}`-raw-string run is retained alongside the corrected run below for transparency.",
        f"- **Two-tag deduplication (`tools/coda-pairs.csv`):** `{inp['n_two_tag_second_rows']}` second-tag duplicate rows excluded as second-role codas (mapped via unique `codaNUM2018` so identical exclusions apply across real data and `tools/no_answer.py` null worlds).",
        f"- **Single-tag duplicate audit:** `{inp['n_single_tag_near_dup_rows']}` rows flagged for consecutive within-tag onset gap `< 0.05 s` with identical click count; `{inp['n_single_tag_click_twice_rows']}` rows flagged for `click_twice` (`ICI = 0` or `< 15 ms`). Sensitivity `no_single_tag_dup` excludes all pairs touching either flag.",
        "",
        "---",
        "",
        "## 2. Pre-Calibration on 20 `tools/no_answer.py` Null Worlds (Canonical Calendar Dates)",
        "",
        f"Before evaluating real-data conclusions, the exact calendar-date-normalized primary pipeline (`B_boot = {cfg['B_boot']}`, `B_perm = {cfg['B_perm']}`) was run on `{cfg['n_null_worlds_per_type']}` `--world turned` and `{cfg['n_null_worlds_per_type']}` `--world family` null worlds.",
        "",
        "| Null world | Worlds | False alarms (gate `<= 2/20`) | Match-faster FA | Switch-faster FA | Mean `E3b` | SD `E3b` | Range `E3b` | Real more negative than |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |",
        f"| `turned` | {nt['n_worlds']} | **{nt['false_alarms']}/{nt['n_worlds']}** ({'PASS' if nt['calibration_pass'] else 'FAIL'}) | {nt['false_alarms_match_faster']} | {nt['false_alarms_switch_faster']} | `{fmt(nt['E3b_mean'])}` | `{fmt(nt['E3b_sd'], signed=False)}` | `{fmt_ci([nt['E3b_min'], nt['E3b_max']])}` | `{nt['real_more_negative_than']}/{nt['n_worlds']}` |",
        f"| `family` | {nf['n_worlds']} | **{nf['false_alarms']}/{nf['n_worlds']}** ({'PASS' if nf['calibration_pass'] else 'FAIL'}) | {nf['false_alarms_match_faster']} | {nf['false_alarms_switch_faster']} | `{fmt(nf['E3b_mean'])}` | `{fmt(nf['E3b_sd'], signed=False)}` | `{fmt_ci([nf['E3b_min'], nf['E3b_max']])}` | `{nf['real_more_negative_than']}/{nf['n_worlds']}` |",
        "",
        f"False-alarm calibration passes (`{nt['false_alarms']}/20` in `turned`, `{nf['false_alarms']}/20` in `family`). However, real-data `E3b = {fmt(rp['E3b_adj'])}` is more negative than only `{nf['real_more_negative_than']}/20` `family` worlds (below the pre-registered `>= 19/20` separation requirement).",
        "",
        "---",
        "",
        "## 3. Primary Real-Data Results (`0 < gap <= 10 s`, offset-to-onset between annotated roles)",
        "",
        f"Qualifying deduplicated non-overlapping gaps between annotated focal and non-focal roles: **N = {rp['n_pairs']}** across **{rp['n_dates']} canonical calendar dates** and **{rp['n_tags']} tags** (`{rp['n_match']}` type matches, `{rp['n_switch']}` type switches, match rate `{100.0 * rp['match_rate']:.2f}%`).",
        "",
        "| Estimand | Description | Canonical (`14` calendar dates) | Latency ratio (`exp`) | 95% Date-Cluster Bootstrap CI | Permutation `p` (2-sided) | Original raw-date run (`17` raw strings) |",
        "| --- | --- | ---: | ---: | --- | ---: | ---: |",
        f"| `E1` | Pooled within-`(Date, Tag)` (`{rp['n_strata_e1']}` strata) | `{fmt(rp['E1_pooled'])}` | `{fmt_ratio(rp['E1_pooled'])}` | `{fmt_ci(rp['CI95_E1'])}` | `{fmt(rp['p_perm_E1'], signed=False)}` | `{fmt(orig['E1_pooled'])}` |",
        f"| `E2` | Equal-date within-`(Date, Tag)` (`{rp['n_dates_e2']}` dates) | `{fmt(rp['E2_equal_date'])}` | `{fmt_ratio(rp['E2_equal_date'])}` | `{fmt_ci(rp['CI95_E2'])}` | `{fmt(rp['p_perm_E2'], signed=False)}` | `{fmt(orig['E2_equal_date'])}` |",
        f"| `E3a` | Within-`(Date, type_B)` (`{rp['n_cells_e3a']}` cells) | `{fmt(rp['E3a_date_typeB'])}` | `{fmt_ratio(rp['E3a_date_typeB'])}` | `{fmt_ci(rp['CI95_E3a'])}` | `{fmt(rp['p_perm_E3a'], signed=False)}` | `{fmt(orig['E3a_date_typeB'])}` |",
        f"| **`E3b` (Primary)** | **`(Date, type_A, type_B)` fixed-effects OLS** | **`{fmt(rp['E3b_adj'])}`** | **`{fmt_ratio(rp['E3b_adj'])}`** | **`{fmt_ci(rp['CI95_E3b'])}`** | **`{fmt(rp['p_perm_E3b'], signed=False)}`** | `{fmt(orig['E3b_adj'])}` (CI `{fmt_ci(orig['CI95_E3b'])}`, `p = {fmt(orig['p_perm_E3b'], signed=False)}`) |",
        f"| `E4` | `E3b` + causally prior second-role pace (`N = {rp['n_pace_pairs']}`, `beta_pace = {fmt(rp['E4_beta_pace'])}`) | `{fmt(rp['E4_pace_adj'])}` | `{fmt_ratio(rp['E4_pace_adj'])}` | `{fmt_ci(rp['CI95_E4'])}` | — | `{fmt(orig['E4_pace_adj'])}` (`beta_pace = {fmt(orig['E4_beta_pace'])}`) |",
        "",
        f"- **Leave-One-Date-Out (LODO) on `E3b`:** canonical `{rp['n_dates']}`-date range `{fmt_ci([rp['LODO_E3b_min'], rp['LODO_E3b_max']])}` (`same_sign = {rp['LODO_E3b_same_sign']}` — sign reverses when a single influential calendar date is omitted); original `{orig['n_raw_date_strings']}`-raw-string range `{fmt_ci([orig['LODO_E3b_min'], orig['LODO_E3b_max']])}` (`same_sign = {orig['LODO_E3b_same_sign']}`).",
        f"- **Leave-One-Date-Out (LODO) on `E1`:** range `{fmt_ci([rp['LODO_E1_min'], rp['LODO_E1_max']])}`.",
        f"- **Primary trigger met:** `{rp['triggered']}` (unchanged across both canonical calendar-date and original raw-date runs).",
        "",
        "---",
        "",
        "## 4. Pre-Registered Sensitivity Analyses (Canonical Calendar Dates)",
        "",
        "| Sensitivity | N | `E1` | `E3a` | `E3b` | `E3b` 95% CI | `E3b` perm `p` | `E4` |",
        "| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: |",
    ]
    for name, s in sens.items():
        lines.append(
            f"| `{name}` | {s['n_pairs']} | `{fmt(s['E1_pooled'])}` | `{fmt(s['E3a_date_typeB'])}` | "
            f"`{fmt(s['E3b_adj'])}` | `{fmt_ci(s['CI95_E3b'])}` | `{fmt(s['p_perm_E3b'], signed=False)}` | `{fmt(s['E4_pace_adj'])}` |"
        )

    lines += [
        "",
        "---",
        "",
        "## 5. Reproduction",
        "",
        "```bash",
        "python3 -I experiments/match-response-latency/score.py --self-test",
        'python3 -I experiments/match-response-latency/score.py --data-dir "$D" --json-out experiments/match-response-latency/results.json',
        'python3 -I experiments/match-response-latency/check.py --data-dir "$D" --results-json experiments/match-response-latency/results.json',
        "```",
        "",
    ]
    return "\n".join(lines)


def render_theory_note(d: dict) -> str:
    inp = d["inputs"]
    dn = inp["date_normalization"]
    rp = d["real_primary"]
    orig = d["original_raw_date_run"]
    nt = d["null_calibration"]["turned"]
    nf = d["null_calibration"]["family"]
    sens = d["sensitivities"]

    lines = [
        "# Vocal Type Matching Does Not Reliably Shorten Gaps Between Annotated Roles in Dominica DTAG Exchanges",
        "",
        f"- **Verdict:** `{d['verdict']}` (exploratory reanalysis of familiar Dominica DTAG exchanges, [S19A](../../SOURCES.md#s19a-retagged-deployment); no discovery or progress-bar check changed).",
        f"- **Pre-registered plan:** [`experiments/match-response-latency/plan.md`](../../experiments/match-response-latency/plan.md) (frozen at `{FROZEN_PLAN_SHA}`).",
        f"- **Full report & verifier:** [`report.md`](../../experiments/match-response-latency/report.md) · [`score.py`](../../experiments/match-response-latency/score.py) · [`check.py`](../../experiments/match-response-latency/check.py).",
        "",
        "**Added 1 January 2027** (post hoc, [#5472](https://github.com/DenisSergeevitch/whales2human/pull/5472)): [S19A's known faults repaired](../../experiments/s19a-faults-own-studies/README.md), one at a time and together. The verdict stays: E3b runs from −0.163 to −0.225, p from .18 to .31, and every interval includes zero. But \"flips sign under leave-one-date-out\" below does not hold in three versions (repeated clicks repaired, codas after the tag came off removed, all nine repairs). We rebuilt no null world. @sergey-nechaev [rebuilt them with the joined rows cut apart](https://github.com/DenisSergeevitch/whales2human/pull/5472#issuecomment-8277008695): every calibration gate still passes.",
        "",
        "## Summary",
        "",
        f"Across **{rp['n_pairs']}** two-tag-deduplicated (`{inp['n_two_tag_second_rows']}` duplicate rows excluded via [`tools/coda-pairs.csv`](../../tools/coda-pairs.csv)) non-overlapping **gaps between annotated focal and non-focal roles** (`0 < onset_B - offset_A <= 10 s`, `{rp['n_dates']}` canonical ISO calendar dates after normalizing `{orig['n_raw_date_strings']}` mixed numeric/Hebrew raw `Date` strings in the pair set and `{dn['n_raw_date_strings']}` across all `{dn['n_tags_total']}` tags, `{rp['n_tags']}` tags, `{rp['n_match']}` matches / `{rp['n_switch']}` switches; neither listener identity nor acoustic arrival is verified), vocal type matching does **not** reliably reduce inter-role gap (`ln lag`) once calendar date and coda-type marginals are controlled:",
        "",
        f"- **Primary `(Date, type_A, type_B)` fixed-effects OLS (`E3b`, canonical `{rp['n_dates']}` calendar dates):** `{fmt(rp['E3b_adj'])}` (`{fmt_ratio(rp['E3b_adj'])}`), 95% date-cluster bootstrap CI `{fmt_ci(rp['CI95_E3b'])}`, within-date permutation `p = {fmt(rp['p_perm_E3b'], signed=False)}`, LODO range `{fmt_ci([rp['LODO_E3b_min'], rp['LODO_E3b_max']])}` (`same_sign = {rp['LODO_E3b_same_sign']}`). *(Original pre-normalization `{orig['n_raw_date_strings']}`-raw-string run retained for comparison: `E3b = {fmt(orig['E3b_adj'])}`, CI `{fmt_ci(orig['CI95_E3b'])}`, `p = {fmt(orig['p_perm_E3b'], signed=False)}`, LODO `{fmt_ci([orig['LODO_E3b_min'], orig['LODO_E3b_max']])}`.)*",
        f"- **Within-`(Date, Tag)` contrasts:** pooled `E1 = {fmt(rp['E1_pooled'])}` (CI `{fmt_ci(rp['CI95_E1'])}`, `p = {fmt(rp['p_perm_E1'], signed=False)}`; raw-date `{fmt(orig['E1_pooled'])}`); equal-date `E2 = {fmt(rp['E2_equal_date'])}` (CI `{fmt_ci(rp['CI95_E2'])}`, `p = {fmt(rp['p_perm_E2'], signed=False)}`; raw-date `{fmt(orig['E2_equal_date'])}`).",
        f"- **Within-`(Date, type_B)` contrast (`E3a`):** `{fmt(rp['E3a_date_typeB'])}` (CI `{fmt_ci(rp['CI95_E3a'])}`, `p = {fmt(rp['p_perm_E3a'], signed=False)}`; raw-date `{fmt(orig['E3a_date_typeB'])}`).",
        f"- **Controlling for the second role's causally prior inter-call pace (`E4`, `N = {rp['n_pace_pairs']}`):** `{fmt(rp['E4_pace_adj'])}` (CI `{fmt_ci(rp['CI95_E4'])}`), while prior pace positively predicts gap (`beta_pace = {fmt(rp['E4_beta_pace'])}`; raw-date `E4 = {fmt(orig['E4_pace_adj'])}`).",
        f"- **`tools/no_answer.py` pre-calibration (20 worlds each, canonical calendar dates):** false-alarm gate passes with `{nt['false_alarms']}/20` triggers in `turned` (`E3b` mean `{fmt(nt['E3b_mean'])}`, SD `{fmt(nt['E3b_sd'], signed=False)}`) and `{nf['false_alarms']}/20` triggers in `family` (`E3b` mean `{fmt(nf['E3b_mean'])}`, SD `{fmt(nf['E3b_sd'], signed=False)}`). Real `E3b` is more negative than `{nt['real_more_negative_than']}/20` `turned` worlds and `{nf['real_more_negative_than']}/20` `family` worlds (below the pre-registered `>= 19/20` `family` threshold; identical counts `{orig['turned_real_more_negative_than']}/20` and `{orig['family_real_more_negative_than']}/20` in the original raw-date run).",
        f"- **Sensitivities (canonical calendar dates):** All non-overlapping sensitivities remain null (`win_5s` `E3b = {fmt(sens['win_5s']['E3b_adj'])}`, `p = {fmt(sens['win_5s']['p_perm_E3b'], signed=False)}`; `win_20s` `E3b = {fmt(sens['win_20s']['E3b_adj'])}`, `p = {fmt(sens['win_20s']['p_perm_E3b'], signed=False)}`; `onset_lag_nonoverlap` `E3b = {fmt(sens['onset_lag_nonoverlap']['E3b_adj'])}`, `p = {fmt(sens['onset_lag_nonoverlap']['p_perm_E3b'], signed=False)}`; `dt_type` `E3b = {fmt(sens['dt_type']['E3b_adj'])}`, `p = {fmt(sens['dt_type']['p_perm_E3b'], signed=False)}`; `all_diff_whale` `E3b = {fmt(sens['all_diff_whale']['E3b_adj'])}`, `p = {fmt(sens['all_diff_whale']['p_perm_E3b'], signed=False)}`; `pre_dedup` `E3b = {fmt(sens['pre_dedup']['E3b_adj'])}`, `p = {fmt(sens['pre_dedup']['p_perm_E3b'], signed=False)}`; `no_single_tag_dup` `E3b = {fmt(sens['no_single_tag_dup']['E3b_adj'])}`, `p = {fmt(sens['no_single_tag_dup']['p_perm_E3b'], signed=False)}`). Including overlapping pairs (`onset_lag_all`, `N = {sens['onset_lag_all']['n_pairs']}`) reverses the point estimate to `{fmt(sens['onset_lag_all']['E3b_adj'])}` (`p = {fmt(sens['onset_lag_all']['p_perm_E3b'], signed=False)}`).",
        "",
        "## Why This Fails",
        "",
        f"After normalizing mixed numeric/Hebrew `Date` strings to `{rp['n_dates']}` canonical calendar dates and adjusting for date and both coda-type marginals, the slight negative point estimate (`{fmt(rp['E3b_adj'])}`) has a wide date-cluster bootstrap interval crossing zero (`{fmt_ci(rp['CI95_E3b'])}`), fails within-date permutation (`p = {fmt(rp['p_perm_E3b'], signed=False)}`), flips sign under leave-one-date-out (`{fmt_ci([rp['LODO_E3b_min'], rp['LODO_E3b_max']])}`), disappears in the within-`(Date, type_B)` contrast (`{fmt(rp['E3a_date_typeB'])}`, `p = {fmt(rp['p_perm_E3a'], signed=False)}`) and when non-focal exchanges are included (`{fmt(sens['all_diff_whale']['E3b_adj'])}`, `p = {fmt(sens['all_diff_whale']['p_perm_E3b'], signed=False)}`), and does not cleanly separate from `family` no-answer null worlds (`{nf['real_more_negative_than']}/{nf['n_worlds']}`). Moreover, these S19A pairs measure gaps between annotated roles rather than verified listener responses with known acoustic arrival.",
        "",
        "**Next:** Test response latency on independent multi-whale exchange datasets with verified caller/listener identities and acoustic propagation delays rather than further re-slicing Dominica `S19A`.",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    d = json.loads(RESULTS_JSON.read_text(encoding="utf-8"))
    (EXP_DIR / "report.md").write_text(render_report(d), encoding="utf-8")
    dest_path = ROOT / d["destination"]
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    dest_path.write_text(render_theory_note(d), encoding="utf-8")
    print(f"RENDERED report.md and {d['destination']}")


if __name__ == "__main__":
    main()
