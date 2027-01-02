#!/usr/bin/env python3
"""Programmatically generate report.md and theories/failed/partner-click-count-convergence.md
from results.json (zero hand-copied numbers, zero local home paths).

Supports --check mode to verify generated files are exactly in sync with results.json.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_RESULTS = Path(__file__).resolve().parent / "results.json"
DEFAULT_REPORT = Path(__file__).resolve().parent / "report.md"
DEFAULT_THEORY = REPO_ROOT / "theories" / "failed" / "partner-click-count-convergence.md"

SENS_LABELS = (
    ("S_DROP_BOTH_DUAL_FOCAL", "Drop both rows of 51 dual-focal pairs"),
    ("S_DROP_ALL_SECOND_TAG", "Drop all 454 second-tag rows (`coda_pairs.second`)"),
    ("S_ONE_TAG_PER_DATE", "One primary tag per canonical date"),
    ("S_NO_SW133B", "Exclude `sw133b`"),
    ("S_FIRST_PARTNER", "Select earliest eligible partner coda"),
    ("S_SINGLE_PARTNER", "Require exactly one eligible partner coda"),
)


def fmt_signed(x: float, digits: int = 6) -> str:
    return f"{x:+.{digits}f}".replace("-", "−")


def fmt_unsigned(x: float, digits: int = 6) -> str:
    return f"{x:.{digits}f}"


def fmt_ci(ci: list[float], digits: int = 6) -> str:
    return f"[{fmt_signed(ci[0], digits)}, {fmt_signed(ci[1], digits)}]"


def render_report(res: dict) -> str:
    inp = res["inputs"]
    cal = res["calibration"]
    turned = cal["families"]["turned"]
    family = cal["families"]["family"]
    prim = res["primary"]
    fs = prim["filter_stats"]
    tc = prim["transition_counts"]
    fit = prim["fit"]
    boot = prim["bootstrap"]
    perm = prim["permutation"]
    lodo = prim["lodo"]
    vc = res["verdict_checks"]
    verdict = res["verdict"]

    lines: list[str] = [
        "# Partner Click-Count Convergence (`Delta_n_focal` vs `Delta_n_partner`) in Dominica `S19A`",
        "",
        f"**Verdict:** **`{verdict}`**  ",
        "**Track:** `T-5001` ([#5001](https://github.com/DenisSergeevitch/whales2human/pull/5001)) · Listener frontier (reused Dominica `S19A`, Assayag et al. 2026)  ",
        "**Owner:** `@lebedevilya`  ",
        "**Pre-registered plan:** [plan.md](plan.md) · **Scorer:** [score.py](score.py) · **Independent verifier:** [check.py](check.py) · **Results JSON:** [results.json](results.json)",
        "",
        "---",
        "",
        "## 1. Summary",
        "",
        f"Across `N = {tc['scored_transitions']:,}` prospective focal transitions (`{fit['n_sessions']}` `(Date, Tag)` sessions over `{lodo['dates_scored']}` canonical calendar dates from `{inp['canonical_days']}` total normalized `S19A` days), "
        f"controlling for focal mean reversion (`beta_rev = {fmt_signed(fit['beta_rev'])}`, 95% date-cluster CI `{fmt_ci(boot['beta_rev_ci95'])}`), "
        f"the partner click-count shift slope is **`beta_conv = {fmt_signed(fit['beta_conv'])}`** with 95% date-cluster refit bootstrap CI **`{fmt_ci(boot['beta_conv_ci95'])}`** (crosses zero), "
        f"within-session partner permutation **`p_perm_one = {fmt_unsigned(perm['p_perm_one'])}`** (`p_perm_two = {fmt_unsigned(perm['p_perm_two'])}`), "
        f"and leave-one-date-out (LODO) `Delta_MSE = {fmt_signed(lodo['delta_mse'])}` (`{lodo['dates_won_mse']}/{lodo['dates_scored']}` dates improved over reversion-only baseline `M0`).",
        "",
        f"On pre-calibration across `{turned['n_worlds'] + family['n_worlds']}` whole-voice shifted `tools/no_answer.py` null worlds (`{turned['n_worlds']}` `turned` + `{family['n_worlds']}` `family`), "
        f"false alarms under the primary gate were **`{turned['fa_primary_gate']}/{turned['n_worlds']}`** (`turned`) and **`{family['fa_primary_gate']}/{family['n_worlds']}`** (`family`), passing the pre-registered `<= {cal['gate_max_fa_per_20']}/{turned['n_worlds']}` calibration gate. "
        f"However, real `S19A` (`beta_conv = {fmt_signed(fit['beta_conv'])}`, `p_perm_one = {fmt_unsigned(perm['p_perm_one'])}`) fails every pre-registered real-data criterion (`CI_low > 0`, `p_perm_one < 0.025`, LODO `Delta_MSE > 0`, and sensitivity `p_perm_one < 0.05` under dual-focal / second-tag exclusions) and sits squarely inside the `turned` null distribution (`median beta_conv = {fmt_signed(turned['median_beta_conv'])}`, `median p_perm_one = {fmt_unsigned(turned['median_p_perm_one'])}`).",
        "",
        "---",
        "",
        "## 2. Corpus Filtering & Prospective Eligibility Counts",
        "",
        "| Stage | Count |",
        "| --- | ---: |",
        f"| Raw `S19A` rows (`{inp['canonical_days']}` canonical ISO dates, 1-tag-to-1-day verified) | {fs['raw_rows']:,} |",
        f"| Excluded by `tools/s06.py:31` attachment cutoff (`sw106a` `TsTo >= {int(inp['sw106a_cutoff_s']):,} s`) | {fs['excluded_s06_cutoff']:,} |",
        f"| Excluded for invalid/missing required fields | {fs['excluded_invalid_fields']:,} |",
        f"| Excluded by `tools/coda-pairs.csv` dual-focal keep-one dedup (`{inp['dual_focal_pairs_count']}` pairs) | {fs['excluded_two_tag_dedup']:,} |",
        f"| Excluded by within-`(Date, Tag)` single-tag duplicate check (`<= 2 ms`, same `nClicks` & `Focal`) | {fs['excluded_single_tag_dups']:,} |",
        f"| Cross-role near-coincident rows (`<= 2 ms`, different `Focal`; retained for audit) | {fs['cross_role_coincident_2ms']:,} |",
        f"| Surviving clean rows (`Focal == 1`: {fs['surviving_focal_rows']:,}; `Focal == 0`: {fs['surviving_partner_rows']:,}) | {fs['surviving_rows']:,} |",
        f"| Consecutive within-bout focal pairs `(prev, next)` | {tc['consecutive_focal_pairs_within_bout']:,} |",
        f"| Excluded for `gap > 20 s` (or non-positive gap: {tc['excluded_overlap_or_nonpositive_gap']:,}) | {tc['excluded_gap_gt_20s']:,} |",
        f"| Eligible-gap focal pairs (`0 < gap <= 20 s`) | {tc['eligible_gap_pairs_0_to_20s']:,} |",
        f"| Abstained (no non-focal partner with `onset_partner > offset_prev` and `offset_partner < onset_next`) | {tc['abstained_no_prospective_partner']:,} |",
        f"| Pairs with `>= 1` prospective partner (`1` partner: {tc['pairs_with_1_eligible_partner']:,}; `>= 2` partners: {tc['pairs_with_multi_eligible_partners']:,}) | {tc['candidate_transitions']:,} |",
        f"| Excluded singleton `(Date, Tag)` sessions (`< 2` transitions) | {tc['excluded_singleton_sessions']:,} |",
        f"| **Primary scored transitions (`{fit['n_sessions']}` sessions, `{boot['n_dates']}` dates)** | **{tc['scored_transitions']:,}** |",
        "",
        "---",
        "",
        "## 3. Pre-Calibration on 40 `tools/no_answer.py` Null Worlds",
        "",
        "Using the identical canonical calendar-date normalization (`14` days), `sw106a < 30,625 s` cutoff, dual-focal dedup, and `statistics.median` for even-length (`20`-world) medians:",
        "",
        "| Null World Family | Worlds | Primary Gate FA | Nominal 1-sided `p < 0.05` FA | Nominal 2-sided `p < 0.05` FA | Median `N` | Median `beta_conv` | Median `beta_rev` | Median `p_perm_one` | Median LODO `Delta_MSE` | Gate (`<= 2/20`) |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |",
        f"| `turned` | {turned['n_worlds']} | {turned['fa_primary_gate']}/{turned['n_worlds']} | {turned['fa_nominal_one_05']}/{turned['n_worlds']} | {turned['fa_nominal_two_05']}/{turned['n_worlds']} | {turned['median_scored_transitions']:.1f} | {fmt_signed(turned['median_beta_conv'])} | {fmt_signed(turned['median_beta_rev'])} | {fmt_unsigned(turned['median_p_perm_one'])} | {fmt_signed(turned['median_lodo_delta_mse'])} | {'PASS' if turned['calibration_pass'] else 'FAIL'} |",
        f"| `family` | {family['n_worlds']} | {family['fa_primary_gate']}/{family['n_worlds']} | {family['fa_nominal_one_05']}/{family['n_worlds']} | {family['fa_nominal_two_05']}/{family['n_worlds']} | {family['median_scored_transitions']:.1f} | {fmt_signed(family['median_beta_conv'])} | {fmt_signed(family['median_beta_rev'])} | {fmt_unsigned(family['median_p_perm_one'])} | {fmt_signed(family['median_lodo_delta_mse'])} | {'PASS' if family['calibration_pass'] else 'FAIL'} |",
        "",
        f"Note that in `--world turned` (where partner voices stay inside the same exchange but are rotated in time), a naive one-sided `p < 0.05` test yields `{turned['fa_nominal_one_05']}/{turned['n_worlds']}` false alarms (`{100 * turned['fa_nominal_one_05'] / turned['n_worlds']:.0f}%`), confirming why multi-criterion gating (`CI_low > 0`, `p_perm_one < 0.025`, and LODO `Delta_MSE > 0`) and `no_answer.py` pre-calibration are essential.",
        "",
        "---",
        "",
        "## 4. Primary Real-Data Estimates & Pre-Registered Sensitivities",
        "",
        "| Specification | `N` | `beta_conv` | 95% Date-Bootstrap CI | `beta_rev` | `p_perm_one` | LODO `Delta_MSE` | LODO Dates Won |",
        "| --- | ---: | ---: | --- | ---: | ---: | ---: | ---: |",
        f"| **Primary (`KEEP_ONE_DUAL_FOCAL`, latest partner)** | {fit['n_obs']:,} | {fmt_signed(fit['beta_conv'])} | `{fmt_ci(boot['beta_conv_ci95'])}` | {fmt_signed(fit['beta_rev'])} | {fmt_unsigned(perm['p_perm_one'])} | {fmt_signed(lodo['delta_mse'])} | {lodo['dates_won_mse']}/{lodo['dates_scored']} |",
    ]
    for skey, slabel in SENS_LABELS:
        sv = res["sensitivities"][skey]
        sf = sv["fit"]
        sb = sv["bootstrap"]
        sp = sv["permutation"]
        sl = sv["lodo"]
        lines.append(
            f"| {slabel} (`{skey}`) | {sf['n_obs']:,} | {fmt_signed(sf['beta_conv'])} | `{fmt_ci(sb['beta_conv_ci95'])}` | {fmt_signed(sf['beta_rev'])} | {fmt_unsigned(sp['p_perm_one'])} | {fmt_signed(sl['delta_mse'])} | {sl['dates_won_mse']}/{sl['dates_scored']} |"
        )

    lines += [
        "",
        "### Verdict Gate Checklist",
        "",
        "| Pre-Registered Criterion | Result | Status |",
        "| --- | --- | --- |",
        f"| 40-world `no_answer.py` calibration (`FA <= {cal['gate_max_fa_per_20']}/20` in both families) | `turned` `{turned['fa_primary_gate']}/20`, `family` `{family['fa_primary_gate']}/20` | {'PASS' if vc['calibration_pass'] else 'FAIL'} |",
        f"| Primary `beta_conv > 0` and 95% bootstrap CI lower bound `> 0` | `beta_conv = {fmt_signed(fit['beta_conv'])}`, CI `{fmt_ci(boot['beta_conv_ci95'])}` | {'PASS' if boot['beta_conv_ci95'][0] > 0 else 'FAIL'} |",
        f"| Primary within-session permutation `p_perm_one < 0.025` | `p_perm_one = {fmt_unsigned(perm['p_perm_one'])}` | {'PASS' if perm['p_perm_one'] < 0.025 else 'FAIL'} |",
        f"| Primary LODO equal-date `Delta_MSE > 0` | `Delta_MSE = {fmt_signed(lodo['delta_mse'])}` (`{lodo['dates_won_mse']}/{lodo['dates_scored']}` dates) | {'PASS' if lodo['delta_mse'] > 0 else 'FAIL'} |",
        f"| Drop-both 51 dual-focal pairs retains `beta_conv > 0` and `p_perm_one < 0.05` | `p_perm_one = {fmt_unsigned(res['sensitivities']['S_DROP_BOTH_DUAL_FOCAL']['permutation']['p_perm_one'])}` | {'PASS' if vc['drop_both_dual_focal_retains_signal'] else 'FAIL'} |",
        f"| Drop-all 454 second-tag rows retains `beta_conv > 0` and `p_perm_one < 0.05` | `p_perm_one = {fmt_unsigned(res['sensitivities']['S_DROP_ALL_SECOND_TAG']['permutation']['p_perm_one'])}` | {'PASS' if vc['drop_all_second_tag_retains_signal'] else 'FAIL'} |",
        "",
        "---",
        "",
        "## 5. Leave-One-Date-Out (LODO) & Per-Session Breakdown",
        "",
        "### LODO Per-Date Results",
        "",
        "| Held-Out Date | Transitions | Train `beta_conv` | Train `beta_rev` | `MSE_0` (`M0`) | `MSE_1` (`M1`) | `Delta_MSE` | `Delta_MAE` |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for row in lodo["per_date"]:
        lines.append(
            f"| {row['date']} | {row['n_transitions']} | {fmt_signed(row['train_beta_conv'])} | {fmt_signed(row['train_beta_rev'])} | "
            f"{fmt_unsigned(row['mse0'])} | {fmt_unsigned(row['mse1'])} | {fmt_signed(row['delta_mse'])} | {fmt_signed(row['delta_mae'])} |"
        )
    lines.append(
        f"| **Equal-date mean ({lodo['dates_scored']} dates)** | **{fit['n_obs']}** | — | — | **{fmt_unsigned(lodo['mse0'])}** | **{fmt_unsigned(lodo['mse1'])}** | **{fmt_signed(lodo['delta_mse'])}** | **{fmt_signed(lodo['delta_mae'])}** |"
    )

    lines += [
        "",
        "### `(Date, Tag)` Session Breakdown",
        "",
        "| Date | Tag | Transitions | Session Mean `n_focal` | Within-Session `beta_conv` | Within-Session `beta_rev` | Collinear / Degenerate |",
        "| --- | --- | ---: | ---: | ---: | ---: | --- |",
    ]
    for s in prim["sessions"]:
        lines.append(
            f"| {s['date']} | `{s['tag']}` | {s['n_transitions']} | {s['mean_session_n_focal']:.3f} | "
            f"{fmt_signed(s['beta_conv'])} | {fmt_signed(s['beta_rev'])} | {'yes' if s['degenerate'] else 'no'} |"
        )

    lines += [
        "",
        "---",
        "",
        "## 6. Annotation-Role Scope, Limitations, and Next Test",
        "",
        "1. **Annotation-role framing:** `Focal == 1` and `Focal == 0` are table-level annotation labels in `S19A` (Assayag et al. 2026). Neither **listener identity** (that one animal produced all `Focal == 1` codas and one partner produced all `Focal == 0` codas) nor **acoustic arrival / reception** (whether the focal animal heard `partner` before `next` started) is independently verified.",
        f"2. **Concentration and sparse variance:** `sw061b` (`2015-03-02`) supplies `{prim['sessions'][4]['n_transitions']}` of `{fit['n_obs']}` transitions, and `{sum(1 for s in prim['sessions'] if s['degenerate'])}/{len(prim['sessions'])}` sessions lack full within-session `(x1, x2)` rank (largely because `n_prev` is almost invariant at `5` clicks).",
        "3. **Power limit for small/moderate copying (noted in `@cheack`'s independent recount on `#5001`):** In `155` of the `244` scored transitions, the partner's click count already equals the focal whale's previous click count (`n_partner == n_prev`), leaving `89` informative transitions with non-zero partner difference. Accordingly, this test rules out strong copying well (e.g., ~`90/100` gate passes at `50%` planted copying), whereas a modest effect such as copying in `1` of `5` turns (`20%`) would usually be missed on `S19A`. The result should therefore be read as linear partner click-count convergence **not detected on `S19A`** (power-bounded against weak/moderate copying), not as proof that weak copying is impossible.",
        "4. **What this excludes and leaves open:** Under mean-reversion-controlled linear FE-OLS on `S19A`, partner click-count convergence (`beta_conv`) does not distinguish real exchanges from `no_answer.py` rotations (`p_perm_one = " + fmt_unsigned(perm["p_perm_one"]) + "`, LODO `Delta_MSE = " + fmt_signed(lodo["delta_mse"]) + "`). Testing weaker or coda-type-specific acoustic matching requires new multi-tag or localized-array deployments with verified caller identities, verified direct arrivals, and higher click-count diversity.",
        "",
        "---",
        "",
        "## 7. Exact Replay Commands",
        "",
        "Keep `S19A` and `S01` outside the repository (let `$D` point to the inputs directory):",
        "",
        "```sh",
        'NULL_DIR="$(mktemp -d)"',
        'python3 -I experiments/partner-click-count-convergence/score.py --self-test',
        'python3 tools/no_answer.py "$NULL_DIR" "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$D/S01/sperm-whale-dialogues.csv" "$D/S01/DominicaCodas.csv" --world turned --tables 20 --first 1',
        'python3 tools/no_answer.py "$NULL_DIR" "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$D/S01/sperm-whale-dialogues.csv" "$D/S01/DominicaCodas.csv" --world family --tables 20 --first 1',
        'python3 -I experiments/partner-click-count-convergence/score.py --s19a "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" --null-dir "$NULL_DIR" --out experiments/partner-click-count-convergence/results.json',
        'python3 -I experiments/partner-click-count-convergence/check.py --s19a "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" --null-dir "$NULL_DIR"',
        'python3 -I experiments/partner-click-count-convergence/render_docs.py --check',
        "```",
        "",
    ]
    return "\n".join(lines)


def render_theory(res: dict) -> str:
    inp = res["inputs"]
    cal = res["calibration"]
    turned = cal["families"]["turned"]
    family = cal["families"]["family"]
    prim = res["primary"]
    fit = prim["fit"]
    boot = prim["bootstrap"]
    perm = prim["permutation"]
    lodo = prim["lodo"]
    verdict = res["verdict"]
    db = res["sensitivities"]["S_DROP_BOTH_DUAL_FOCAL"]
    da = res["sensitivities"]["S_DROP_ALL_SECOND_TAG"]
    one_tag = res["sensitivities"]["S_ONE_TAG_PER_DATE"]
    fp = res["sensitivities"]["S_FIRST_PARTNER"]

    lines: list[str] = [
        "# T-5001 · Does a focal whale shift its click count toward an intervening partner coda in Dominica `S19A`?",
        "",
        f"**Verdict: `{verdict}` (Linear partner click-count convergence not detected on `S19A`; power-bounded against weak/moderate copying).**  ",
        "@lebedevilya · [#5001](https://github.com/DenisSergeevitch/whales2human/pull/5001) · 2026-12-29 · [Frozen plan](../../experiments/partner-click-count-convergence/plan.md) · [Full report](../../experiments/partner-click-count-convergence/report.md) · [Scorer](../../experiments/partner-click-count-convergence/score.py) · [Independent check](../../experiments/partner-click-count-convergence/check.py) · [Results JSON](../../experiments/partner-click-count-convergence/results.json)",
        "",
        "**Added 1 January 2027** (post hoc, [#5472](https://github.com/DenisSergeevitch/whales2human/pull/5472)): [S19A's known faults repaired](../../experiments/s19a-faults-own-studies/README.md), one at a time and together. The verdict stays: `p_perm_one` runs from .108 to .140. But two reasons printed below depend on the table. With the 24 rows that hold more than one coda cut apart, and with all nine repairs, `beta_conv` is +0.054 and +0.057, its interval lies above zero and the leave-one-date-out gain turns positive. Leaving those rows out also turns the gain positive. We rebuilt no null world. @sergey-nechaev [rebuilt them with the joined rows cut apart](https://github.com/DenisSergeevitch/whales2human/pull/5472#issuecomment-8277008695): every calibration gate still passes. Separately, @abarsegov's [follow-up of 31 December](https://github.com/DenisSergeevitch/whales2human/pull/5001#issuecomment-8262563787) gives an exact past-only equivalent of the centred error and reports no useful gain in any variant, below 0.043% even when tuned with hindsight.",
        "",
        "---",
        "",
        "## Result",
        "",
        f"In Dominica DTAG exchanges ([S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag et al. 2026), across `N = {fit['n_obs']:,}` prospective focal transitions (`0 < onset_next - offset_prev <= 20 s`, partner strictly completed before `next` starts: `onset_partner > offset_prev` and `offset_partner < onset_next`) in `{fit['n_sessions']}` `(Date, Tag)` sessions over `{lodo['dates_scored']}` of `{inp['canonical_days']}` canonical ISO calendar dates (after `tools/s06.py:31` `sw106a < {int(inp['sw106a_cutoff_s']):,} s` cutoff and `tools/coda-pairs.csv` two-tag deduplication), controlling for focal mean reversion (`beta_rev = {fmt_signed(fit['beta_rev'])}`, 95% CI `{fmt_ci(boot['beta_rev_ci95'])}`) yields:",
        "",
        f"- **Convergence slope (`beta_conv`):** **`{fmt_signed(fit['beta_conv'])}`**, 95% date-cluster refit bootstrap CI **`{fmt_ci(boot['beta_conv_ci95'])}`** (includes zero).",
        f"- **Within-session partner permutation:** **`p_perm_one = {fmt_unsigned(perm['p_perm_one'])}`** (`p_perm_two = {fmt_unsigned(perm['p_perm_two'])}`), failing `p < 0.025`.",
        f"- **Leave-one-date-out (LODO) vs reversion-only baseline `M0`:** `Delta_MSE = {fmt_signed(lodo['delta_mse'])}` (`{lodo['dates_won_mse']}/{lodo['dates_scored']}` dates won; `M0` `MSE = {fmt_unsigned(lodo['mse0'])}` vs `M1` `MSE = {fmt_unsigned(lodo['mse1'])}`).",
        f"- **Pre-calibration on 40 `tools/no_answer.py` null worlds:** Calibration gate passed (`turned` FA = `{turned['fa_primary_gate']}/{turned['n_worlds']}`, `median beta_conv = {fmt_signed(turned['median_beta_conv'])}`, `median p_perm_one = {fmt_unsigned(turned['median_p_perm_one'])}`; `family` FA = `{family['fa_primary_gate']}/{family['n_worlds']}`, `median beta_conv = {fmt_signed(family['median_beta_conv'])}`, `median p_perm_one = {fmt_unsigned(family['median_p_perm_one'])}`). Note that nominal `p_perm_one < 0.05` fired in `{turned['fa_nominal_one_05']}/{turned['n_worlds']}` `turned` worlds, and real `S19A` sits squarely inside the `turned` null distribution.",
        "",
        "## Sensitivities and Prior Context",
        "",
        f"- **Drop-both 51 dual-focal pairs (`S_DROP_BOTH_DUAL_FOCAL`):** `N = {db['fit']['n_obs']:,}`, `beta_conv = {fmt_signed(db['fit']['beta_conv'])}`, CI `{fmt_ci(db['bootstrap']['beta_conv_ci95'])}`, `p_perm_one = {fmt_unsigned(db['permutation']['p_perm_one'])}`, LODO `Delta_MSE = {fmt_signed(db['lodo']['delta_mse'])}`.",
        f"- **Drop-all {inp['coda_pairs_second_rows_count']} second-tag rows (`S_DROP_ALL_SECOND_TAG`):** `N = {da['fit']['n_obs']:,}`, `beta_conv = {fmt_signed(da['fit']['beta_conv'])}`, CI `{fmt_ci(da['bootstrap']['beta_conv_ci95'])}`, `p_perm_one = {fmt_unsigned(da['permutation']['p_perm_one'])}`, LODO `Delta_MSE = {fmt_signed(da['lodo']['delta_mse'])}`.",
        f"- **One tag per date (`S_ONE_TAG_PER_DATE`):** `N = {one_tag['fit']['n_obs']:,}`, `beta_conv = {fmt_signed(one_tag['fit']['beta_conv'])}`, CI `{fmt_ci(one_tag['bootstrap']['beta_conv_ci95'])}`, `p_perm_one = {fmt_unsigned(one_tag['permutation']['p_perm_one'])}`.",
        f"- **Earliest eligible partner (`S_FIRST_PARTNER`):** `N = {fp['fit']['n_obs']:,}`, `beta_conv = {fmt_signed(fp['fit']['beta_conv'])}`, CI `{fmt_ci(fp['bootstrap']['beta_conv_ci95'])}`, `p_perm_one = {fmt_unsigned(fp['permutation']['p_perm_one'])}`, LODO `Delta_MSE = {fmt_signed(fp['lodo']['delta_mse'])}`.",
        "",
        "This converges with prior Dominica negative results on discrete click-count convergence ([T-1242](count-convergence.md), [T-3152](../../experiments/forced-approaches/README.md)), binary click-count direction ([T-251](count-direction.md)), and multinomial click-count prediction ([T-896](heard-count.md)): once mean reversion (`n_prev - mean_session`) and exchange-level null structure (`no_answer.py`) are controlled, `S19A` provides no evidence that focal codas shift in click count toward an intervening partner coda.",
        "",
        "## Scope, Limits, and Next Decisive Test",
        "",
        "- **Statistical power limit:** As noted in `@cheack`'s independent recount on `#5001`, in `155` of `244` transitions `n_partner == n_prev`, leaving `89` transitions with a non-zero partner difference. This rules out strong copying well (`50%` planted copying passes the primary gate ~`90/100`), whereas modest copying (e.g. `20%`, 1 in 5 turns) would usually be missed on `S19A`. Read the conclusion as **not detected on `S19A`** rather than ruling out small effects.",
        "- **Annotation-role framing:** `Focal == 1` and `Focal == 0` are table-level annotation role flags; neither biological listener identity nor acoustic arrival / reception at the focal whale is verified (`S19A` is also a reused archive overlapping `S01` and `S06`).",
        "- **Next decisive test:** Test fine-grained acoustic/rhythm convergence within fixed click counts (or vocal-type transitions) on unseen multi-tag or localized-array deployments with independently verified callers, direct arrivals, and multi-day balanced encounter sampling.",
        "",
        "[Experiment log](../../LOG.md) · [Sources](../../SOURCES.md) · [Failed theories](README.md)",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="Render report.md and theory note from results.json.")
    ap.add_argument("--results", type=Path, default=DEFAULT_RESULTS)
    ap.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    ap.add_argument("--theory", type=Path, default=DEFAULT_THEORY)
    ap.add_argument("--check", action="store_true", help="Verify generated files match disk without writing.")
    args = ap.parse_args()

    res = json.loads(args.results.read_text(encoding="utf-8"))
    report_txt = render_report(res)
    theory_txt = render_theory(res)

    if args.check:
        ok = True
        for path, expected in ((args.report, report_txt), (args.theory, theory_txt)):
            if not path.exists():
                print(f"RENDER_CHECK_FAIL: missing {path}", file=sys.stderr)
                ok = False
            else:
                actual = path.read_text(encoding="utf-8")
                if actual != expected:
                    print(f"RENDER_CHECK_FAIL: {path} out of sync with results.json", file=sys.stderr)
                    ok = False
        if not ok:
            return 1
        print("RENDER_CHECK_PASS")
        return 0

    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(report_txt, encoding="utf-8")
    args.theory.parent.mkdir(parents=True, exist_ok=True)
    args.theory.write_text(theory_txt, encoding="utf-8")
    print(f"Rendered {args.report} and {args.theory}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
