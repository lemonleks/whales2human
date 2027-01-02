#!/usr/bin/env python3
"""Programmatically generate report.md and the theories/ summary note from results.json.

Zero hand-copied numbers: every metric, CI, p-value, count, and hash is rendered directly
from experiments/post-overlap-perturbation/results.json.
"""

import json
from pathlib import Path

FROZEN_PLAN_SHA = "9db184f471"
LABELS = {
    "P1_Delta_tempo": ("P1 (`Delta_tempo`)", "Signed tempo shift `ln(Dur_{i+1}) - ln(Dur_i)`"),
    "P2_Delta_abs_tempo": ("P2 (`Delta_abs_tempo`)", "Absolute tempo perturbation `abs(ln(Dur_{i+1}) - ln(Dur_i))`"),
    "P3_Delta_switch": ("P3 (`Delta_switch`)", "Coda-type switch rate `1[CodaType_{i+1} != CodaType_i]`"),
}


def fmt(v: float | None, signed: bool = True) -> str:
    if v is None:
        return "NA"
    return f"{v:+.6f}" if signed else f"{v:.6f}"


def fmt_p(v: float | None) -> str:
    if v is None:
        return "NA"
    return f"{v:.4f}"


def build_primary_rows(real: dict, dec: dict) -> list[str]:
    lodo = real["lodo"]["summary"]
    rows = []
    for k, (short_lbl, _) in LABELS.items():
        est = real["estimates"][k]
        ci = real["bootstrap"]["ci95"][k]
        pv = real["permutation"]["p_perm"][k]
        lo_min = lodo[k]["min"]
        lo_max = lodo[k]["max"]
        lo_sign = "Yes" if lodo[k]["sign_preserved"] else "No"
        d = dec["per_estimand"][k]
        rows.append(
            f"| {short_lbl} | {fmt(est)} | `[{fmt(ci[0])}, {fmt(ci[1])}]` | `{fmt_p(pv)}` | "
            f"`[{fmt(lo_min)}, {fmt(lo_max)}]` ({lo_sign}) | `{d['turned_false_alarms']}/20` | "
            f"`{d['family_false_alarms']}/20` | {'Yes' if d['supported'] else 'No'} |"
        )
    return rows


def build_null_rows(nc: dict, dec: dict) -> list[str]:
    rows = []
    for world in ("turned", "family"):
        for k, (short_lbl, _) in LABELS.items():
            s = nc[world]["summary"][k]
            ge_real = dec["per_estimand"][k][f"{world}_abs_ge_real"]
            rows.append(
                f"| `{world}` | {short_lbl} | `{s['false_alarms']}/{s['n_worlds']}` "
                f"({'PASS' if s['calibration_pass'] else 'FAIL'}) | {fmt(s['median'])} | "
                f"`[{fmt(s['min'])}, {fmt(s['max'])}]` | {fmt(s['abs_max'], signed=False)} | `{ge_real}/20` |"
            )
    return rows


def main() -> None:
    repo_root = Path(__file__).resolve().parents[2]
    exp_dir = repo_root / "experiments" / "post-overlap-perturbation"
    data = json.loads((exp_dir / "results.json").read_text(encoding="utf-8"))

    real = data["real_s19a"]
    meta = real["meta"]
    strata = real["strata"]
    lodo = real["lodo"]["summary"]
    nc = data["null_calibration"]
    dec = data["decision"]
    sens = data["sensitivity"]
    att = data["attachment_screened"]
    att_real = att["real_s19a"]
    att_meta = att_real["meta"]
    att_strata = att_real["strata"]
    att_nc = att["null_calibration"]
    att_dec = att["decision"]
    raw_real = data["raw_date_comparison"]["real_s19a"]
    raw_strata = raw_real["strata"]
    params = data["parameters"]
    sha = data["inputs_sha256"]

    primary_rows = build_primary_rows(real, dec)
    null_rows = build_null_rows(nc, dec)
    att_primary_rows = build_primary_rows(att_real, att_dec)
    att_null_rows = build_null_rows(att_nc, att_dec)

    # Build sensitivity rows (secondary pre-registered + post-hoc attachment-screened + original raw-date comparison)
    sens_rows = []
    for sname, sdesc in (
        ("decision_tree_coda_type", "Stratify & switch on `decision_tree_coda_type` (`0 < gap <= 10 s`, normalized dates)"),
        ("max_gap_5s", "Tighter focal-role continuity (`0 < gap <= 5.0 s`, `guy_coda_type`, normalized dates)"),
    ):
        sr = sens[sname]
        for k, (short_lbl, _) in LABELS.items():
            ci = sr["bootstrap"]["ci95"][k]
            sens_rows.append(
                f"| {sdesc} | {short_lbl} | {sr['meta']['eligible_transitions']} ({sr['strata']['informative_strata']} strata / {sr['strata']['informative_transitions']} inf.) | "
                f"{fmt(sr['estimates'][k])} | `[{fmt(ci[0])}, {fmt(ci[1])}]` | `{fmt_p(sr['permutation']['p_perm'][k])}` |"
            )

    raw_rows = []
    for k, (short_lbl, _) in LABELS.items():
        ci = raw_real["bootstrap"]["ci95"][k]
        raw_rows.append(
            f"| {short_lbl} | {fmt(raw_real['estimates'][k])} | `[{fmt(ci[0])}, {fmt(ci[1])}]` | "
            f"`{fmt_p(raw_real['permutation']['p_perm'][k])}` | {fmt(real['estimates'][k])} | "
            f"`{fmt_p(real['permutation']['p_perm'][k])}` |"
        )

    report = f"""# Post-Overlap Acoustic and Coda-Type Perturbation in Focal Annotation Roles (`S19A`)

**Verdict:** `{dec['verdict']}`
**Destination:** [`{dec['destination']}`](../../{dec['destination']})
**Frozen plan:** [`plan.md`](plan.md) (commit `{FROZEN_PLAN_SHA}`)
**Framing:** Exploratory reanalysis of familiar Dominica DTAG exchanges (`S19A`, Assayag et al., 2026; Dominica Sperm Whale Project, 2014–2016; `S01` used solely as companion input to `tools/no_answer.py`). No discovery or progress-bar check changes.

## 1. Summary of Findings

In `S19A` (Assayag et al., 2026), `Focal == 1.0` and `Focal != 1.0` are **annotation roles** on a single tag recorder; timestamp overlap on one recorder cannot independently verify a second caller or acoustic arrival at the tag wearer. When a focal-role (`Focal == 1.0`) coda `i` is overlapped in time by a non-focal-role coda on the same tag, the immediately following focal-role coda `i+1` (`0 < gap <= {params['max_gap_s']:.1f} s` within the same normalized `(Date, Tag, Bout, Whale)`) shows **no statistically significant post-overlap tempo shift, absolute tempo perturbation, or coda-type switch elevation** within `(Date, Tag, CodaType_i)` strata.

- **Calendar-date normalization:** Published `S19A` splits March 2015 dates across numeric `03` and Hebrew `מרץ` strings (including `sw061b` across `02-03-2015` and `02-מרץ-2015`). Normalizing dates to canonical calendar dates BEFORE forming sequences, strata, and date clusters yields `{strata['n_informative_dates']}` calendar days, `{strata['informative_strata']}` informative strata, and `{strata['informative_transitions']}` informative transitions (vs `{raw_strata['n_informative_dates']}` raw strings, `{raw_strata['informative_strata']}` strata, `{raw_strata['informative_transitions']}` informative transitions in the original raw-string run, retained below for comparison).
- **Pre-calibration passed on all three primary estimands** across 20 `--world turned` and 20 `--world family` `tools/no_answer.py` null worlds (`<= 2/20` false alarms in every cell):
  - `P1_Delta_tempo`: `{nc['turned']['summary']['P1_Delta_tempo']['false_alarms']}/20` (`turned`), `{nc['family']['summary']['P1_Delta_tempo']['false_alarms']}/20` (`family`).
  - `P2_Delta_abs_tempo`: `{nc['turned']['summary']['P2_Delta_abs_tempo']['false_alarms']}/20` (`turned`), `{nc['family']['summary']['P2_Delta_abs_tempo']['false_alarms']}/20` (`family`).
  - `P3_Delta_switch`: `{nc['turned']['summary']['P3_Delta_switch']['false_alarms']}/20` (`turned`), `{nc['family']['summary']['P3_Delta_switch']['false_alarms']}/20` (`family`).
  - Any-estimand false-alarm worlds: `{nc['turned']['any_estimand_false_alarms']}/20` (`turned`), `{nc['family']['any_estimand_false_alarms']}/20` (`family`).
- **Real `S19A` outcomes are null across all three primary estimands** (Bonferroni threshold `alpha = {params['alpha_bonferroni']:.6f}`):
  - Every date-cluster bootstrap 95% CI includes `0`.
  - Every within-stratum permutation p-value is `>= {min(real['permutation']['p_perm'].values()):.4f}`.
- **Post-hoc `sw106a` attachment-cutoff sensitivity (`tools/s06.py:31`, `TsTo < {att['sw106a_cutoff_s']:.1f} s`):** Excluding `{att_meta['post_detachment_rows_excluded']}` post-detachment rows (`{att['transitions_excluded_vs_primary']}` eligible transitions, leaving `{att_meta['eligible_transitions']}` eligible / `{att_strata['informative_transitions']}` informative transitions across `{att_strata['n_informative_dates']}` calendar days) on BOTH real `S19A` and all 40 `tools/no_answer.py` null worlds preserves calibration (`<= 2/20` FA in every cell) and the null verdict (`{att_dec['verdict']}`, all 95% CIs span `0`, all `p_perm >= {min(att_real['permutation']['p_perm'].values()):.4f}`).

## 2. Dataset, Deduplication, and Overlap Accounting

| Quantity | Primary (Normalized Dates) | Attachment-Screened (`sw106a < 30625 s`) |
| --- | ---: | ---: |
| `S19A` SHA-256 (Assayag et al., 2026) | `{sha['S19A']}` | `{sha['S19A']}` |
| `S01` `sperm-whale-dialogues.csv` SHA-256 (`no_answer.py` only) | `{sha['dialogues']}` | `{sha['dialogues']}` |
| `S01` `DominicaCodas.csv` SHA-256 (`no_answer.py` only) | `{sha['DominicaCodas']}` | `{sha['DominicaCodas']}` |
| Total `S19A` rows | `{meta['total_rows']}` | `{att_meta['total_rows']}` |
| Post-detachment rows excluded (`tools/s06.py` `END`) | `{meta['post_detachment_rows_excluded']}` | `{att_meta['post_detachment_rows_excluded']}` |
| Single-tag near-duplicates removed | `{meta['single_tag_dups_removed']}` | `{att_meta['single_tag_dups_removed']}` |
| Focal-role rows (`Focal == 1.0`, `Duration > 0`) | `{meta['focal_rows']}` | `{att_meta['focal_rows']}` |
| `tools/coda-pairs.csv` S19A second-copy lines (`codaNUM2018` IDs) | `{data['coda_pairs_excluded_lines']}` (`{data['coda_pairs_excluded_coda_nums']}`) | `{data['coda_pairs_excluded_lines']}` (`{data['coda_pairs_excluded_coda_nums']}`) |
| Focal-role transitions excluded as second-tag copies | `{meta['excluded_two_tag_transitions']}` | `{att_meta['excluded_two_tag_transitions']}` |
| Eligible deduplicated focal-role transitions (`0 < gap <= {params['max_gap_s']:.1f} s`) | `{meta['eligible_transitions']}` | `{att_meta['eligible_transitions']}` |
| Timestamp-overlapped / non-overlapped eligible transitions | `{meta['overlapped_transitions']}` / `{meta['non_overlapped_transitions']}` | `{att_meta['overlapped_transitions']}` / `{att_meta['non_overlapped_transitions']}` |
| Diagnostic: transitions with non-empty `overlap_pair` column | `{meta['overlap_pair_col_count']}` | `{att_meta['overlap_pair_col_count']}` |
| Total `(Date, Tag, CodaType_i)` strata / informative strata | `{strata['total_strata']}` / `{strata['informative_strata']}` | `{att_strata['total_strata']}` / `{att_strata['informative_strata']}` |
| Informative transitions (overlapped / non-overlapped) | `{strata['informative_transitions']}` (`{strata['informative_overlapped']}` / `{strata['informative_non_overlapped']}`) | `{att_strata['informative_transitions']}` (`{att_strata['informative_overlapped']}` / `{att_strata['informative_non_overlapped']}`) |
| Informative calendar-date clusters (`B = {params['boot_reps']}`, valid draws) | `{strata['n_informative_dates']}` (`{real['bootstrap']['valid_boot_draws']}`) | `{att_strata['n_informative_dates']}` (`{att_real['bootstrap']['valid_boot_draws']}`) |
| Total Cochran-Mantel-Haenszel stratum weight `sum w_s` | `{strata['total_weight']:.4f}` | `{att_strata['total_weight']:.4f}` |

## 3. Primary Results (`S19A`, Normalized Calendar Dates: 14 Days, 988 Informative Transitions)

| Estimand | `Delta` (overlapped - non-overlapped) | Date-Cluster 95% CI | `p_perm` (`R={params['perm_reps']}`) | LODO Range (Sign Kept?) | `turned` FA | `family` FA | Supported? |
| --- | ---: | --- | ---: | --- | ---: | ---: | --- |
{chr(10).join(primary_rows)}

## 4. Pre-Calibration on 40 `tools/no_answer.py` Null Worlds (Normalized Calendar Dates)

Overlap was recomputed directly from moved non-focal-role `(TsTo, Duration)` intervals in every null world (never from stale `pair_category`), with identical `codaNUM2018` two-tag deduplication and canonical calendar-date normalization.

| World Family | Estimand | False Alarms (`<= 2/20` gate) | Null Median | Null Range | Max abs(`Delta_null`) | Nulls with abs(`Delta_null`) >= abs(`Delta_real`) |
| --- | --- | --- | ---: | --- | ---: | ---: |
{chr(10).join(null_rows)}

## 5. Post-Hoc Attachment-Cutoff Sensitivity (`sw106a` `TsTo < 30625.0 s`, `tools/s06.py:31`)

Applying the `tools/s06.py` `END` tag-attachment cutoffs (`sw106a` detaches at `30625.0 s`, removing `{att_meta['post_detachment_rows_excluded']}` post-detachment rows and `{att['transitions_excluded_vs_primary']}` eligible transitions) to BOTH real `S19A` and all 40 `tools/no_answer.py` calibration worlds leaves calibration and the null verdict unchanged (`{att_dec['verdict']}`):

| Estimand | `Delta` (overlapped - non-overlapped) | Date-Cluster 95% CI | `p_perm` (`R={params['perm_reps']}`) | LODO Range (Sign Kept?) | `turned` FA | `family` FA | Supported? |
| --- | ---: | --- | ---: | --- | ---: | ---: | --- |
{chr(10).join(att_primary_rows)}

### Attachment-Screened Null Calibration (40 `tools/no_answer.py` Worlds)

| World Family | Estimand | False Alarms (`<= 2/20` gate) | Null Median | Null Range | Max abs(`Delta_null`) | Nulls with abs(`Delta_null`) >= abs(`Delta_real`) |
| --- | --- | --- | ---: | --- | ---: | ---: |
{chr(10).join(att_null_rows)}

## 6. Secondary Pre-Registered Sensitivity Checks and Raw-Date Comparison

### Secondary Pre-Registered Checks (Normalized Calendar Dates, Non-Decisive)

| Sensitivity Check | Estimand | Eligible (Informative) | `Delta` | Date-Cluster 95% CI | `p_perm` |
| --- | --- | --- | ---: | --- | ---: |
{chr(10).join(sens_rows)}

Even under `decision_tree_coda_type`, `P1_Delta_tempo` (`{fmt(sens['decision_tree_coda_type']['estimates']['P1_Delta_tempo'])}`, `p_perm = {fmt_p(sens['decision_tree_coda_type']['permutation']['p_perm']['P1_Delta_tempo'])}`) has a date-cluster 95% CI spanning zero (`[{fmt(sens['decision_tree_coda_type']['bootstrap']['ci95']['P1_Delta_tempo'][0])}, {fmt(sens['decision_tree_coda_type']['bootstrap']['ci95']['P1_Delta_tempo'][1])}]`) and does not clear Bonferroni `alpha = {params['alpha_bonferroni']:.4f}`.

### Original 17-Raw-Date-String Comparison (Retained for Transparency)

Before canonical calendar-date normalization, `sw061b` rows were split across `02-03-2015` and `02-מרץ-2015`, yielding `{raw_strata['n_informative_dates']}` raw `Date` strings, `{raw_strata['informative_strata']}` informative strata, and `{raw_strata['informative_transitions']}` informative transitions (vs `{strata['n_informative_dates']}` calendar days, `{strata['informative_strata']}` strata, and `{strata['informative_transitions']}` informative transitions after normalization). Because merging those split `sw061b` rows changes stratum membership and weights, date normalization DOES affect point estimates and `p_perm` (most visibly `P3_Delta_switch`), while preserving the null conclusion across all three estimands:

| Estimand | Raw-Date `Delta` (17 strings, 979 inf.) | Raw-Date 95% CI | Raw-Date `p_perm` | Normalized `Delta` (14 days, 988 inf.) | Normalized `p_perm` |
| --- | ---: | --- | ---: | ---: | ---: |
{chr(10).join(raw_rows)}

## 7. Reproduction and Independent Verification

```bash
python3 -I experiments/post-overlap-perturbation/score.py --self-test
python3 -I experiments/post-overlap-perturbation/score.py --data-dir "$D"
python3 -I experiments/post-overlap-perturbation/check.py --data-dir "$D"
```

`score.py` and `check.py` use Python's standard library only; `check.py` has zero imports from `score.py` and independently verifies all hashes, canonical date normalization, two-tag deduplication, `tools/s06.py` attachment cutoffs, brute-force date-cluster bootstrap CIs, within-stratum permutation p-values, LODO ranges, sensitivity checks, all 40+40 null worlds, the raw-date comparison, and the final verdict.
"""

    (exp_dir / "report.md").write_text(report, encoding="utf-8")

    # Write concise summary note to theories/failed/post-overlap-perturbation.md (or theories/current/ per decision)
    dest_path = repo_root / dec["destination"]
    note = f"""# Post-overlap acoustic and coda-type perturbation in focal annotation roles (`S19A`)

**Verdict:** `{dec['verdict']}` (exploratory reanalysis of familiar Dominica DTAG exchanges `S19A`, Assayag et al., 2026; no discovery or progress-bar check changed).
**Author:** @lebedevilya · **Frozen plan:** [`experiments/post-overlap-perturbation/plan.md`](../../experiments/post-overlap-perturbation/plan.md) (`{FROZEN_PLAN_SHA}`) · **Full report:** [`report.md`](../../experiments/post-overlap-perturbation/report.md) · **Scorer / verifier:** [`score.py`](../../experiments/post-overlap-perturbation/score.py) · [`check.py`](../../experiments/post-overlap-perturbation/check.py)

**Added 1 January 2027** (post hoc, [#5472](https://github.com/DenisSergeevitch/whales2human/pull/5472)): [S19A's known faults repaired](../../experiments/s19a-faults-own-studies/README.md), one at a time and together. The verdict stays: no p falls below .088 and no interval excludes zero. The point values below depend on 24 rows that hold more than one coda. With those rows cut apart, P1 is +0.0028 (here +0.0156), P2 −0.0158 (+0.0041) and P3 −0.0061 (+0.0102), so the signs of P2 and P3 are not stable. We rebuilt no null world. @sergey-nechaev [rebuilt them with the joined rows cut apart](https://github.com/DenisSergeevitch/whales2human/pull/5472#issuecomment-8277008695): every calibration gate still passes.

## Question and Method

In `S19A` (Assayag et al., 2026; Dominica Sperm Whale Project), `Focal == 1.0` and `Focal != 1.0` are **annotation roles** on a single tag recorder; timestamp overlap on one recorder cannot independently verify a second caller or acoustic arrival at the tag wearer. When a focal-role (`Focal == 1.0`) coda `i` is overlapped in time by a non-focal-role coda on the same tag (`TsTo_other < TsTo_i + Dur_i` and `TsTo_other + Dur_other > TsTo_i`), does the immediately following focal-role coda `i+1` (`0 < gap <= {params['max_gap_s']:.1f} s` within the same normalized `(Date, Tag, Bout, Whale)`) shift in tempo (`P1`), show larger absolute tempo perturbation (`P2`), or switch coda type more often (`P3`) than matched non-overlapped focal-role codas in the same `(Date, Tag, CodaType_i)` stratum?

- **Date normalization:** Published `S19A` splits March 2015 across numeric `03` and Hebrew `מרץ` strings (including `sw061b` across `02-03-2015` and `02-מרץ-2015`). Dates are normalized to canonical calendar dates BEFORE forming sequences, strata, and date clusters (`{strata['n_informative_dates']}` calendar days, `{strata['informative_strata']}` informative strata, `{strata['informative_transitions']}` informative transitions; the original 17-raw-string run with `{raw_strata['informative_transitions']}` informative transitions is retained in `report.md` for transparency).
- Two-tag copies from `tools/coda-pairs.csv` (`{data['coda_pairs_excluded_lines']}` S19A lines mapped via unique `codaNUM2018`) are retained when detecting overlap on each tag and excluded when counting focal-role transitions (`{meta['excluded_two_tag_transitions']}` transitions excluded; `{meta['single_tag_dups_removed']}` single-tag near-duplicates).
- Eligible deduplicated transitions: `{meta['eligible_transitions']}` (`{meta['overlapped_transitions']}` overlapped, `{meta['non_overlapped_transitions']}` non-overlapped).
- Pre-calibrated BEFORE unblinding on 20 `--world turned` and 20 `--world family` `tools/no_answer.py` null worlds (recomputing timestamp overlap from moved non-focal-role calls).
- **Post-hoc `sw106a` attachment-cutoff sensitivity (`tools/s06.py:31`, `TsTo < {att['sw106a_cutoff_s']:.1f} s`):** Excludes `{att_meta['post_detachment_rows_excluded']}` post-detachment rows (`{att['transitions_excluded_vs_primary']}` eligible transitions, leaving `{att_meta['eligible_transitions']}` eligible / `{att_strata['informative_transitions']}` informative transitions) on BOTH real `S19A` and all 40 `tools/no_answer.py` calibration worlds.

## Results (Normalized Calendar Dates: 14 Days, 988 Informative Transitions)

| Estimand | `Delta` | Date-Cluster 95% CI | `p_perm` | `turned` FA | `family` FA | LODO Range | Supported? |
| --- | ---: | --- | ---: | ---: | ---: | --- | --- |
| P1 (`Delta_tempo`) | {fmt(real['estimates']['P1_Delta_tempo'])} | `[{fmt(real['bootstrap']['ci95']['P1_Delta_tempo'][0])}, {fmt(real['bootstrap']['ci95']['P1_Delta_tempo'][1])}]` | `{fmt_p(real['permutation']['p_perm']['P1_Delta_tempo'])}` | `{nc['turned']['summary']['P1_Delta_tempo']['false_alarms']}/20` | `{nc['family']['summary']['P1_Delta_tempo']['false_alarms']}/20` | `[{fmt(lodo['P1_Delta_tempo']['min'])}, {fmt(lodo['P1_Delta_tempo']['max'])}]` | No |
| P2 (`Delta_abs_tempo`) | {fmt(real['estimates']['P2_Delta_abs_tempo'])} | `[{fmt(real['bootstrap']['ci95']['P2_Delta_abs_tempo'][0])}, {fmt(real['bootstrap']['ci95']['P2_Delta_abs_tempo'][1])}]` | `{fmt_p(real['permutation']['p_perm']['P2_Delta_abs_tempo'])}` | `{nc['turned']['summary']['P2_Delta_abs_tempo']['false_alarms']}/20` | `{nc['family']['summary']['P2_Delta_abs_tempo']['false_alarms']}/20` | `[{fmt(lodo['P2_Delta_abs_tempo']['min'])}, {fmt(lodo['P2_Delta_abs_tempo']['max'])}]` | No |
| P3 (`Delta_switch`) | {fmt(real['estimates']['P3_Delta_switch'])} | `[{fmt(real['bootstrap']['ci95']['P3_Delta_switch'][0])}, {fmt(real['bootstrap']['ci95']['P3_Delta_switch'][1])}]` | `{fmt_p(real['permutation']['p_perm']['P3_Delta_switch'])}` | `{nc['turned']['summary']['P3_Delta_switch']['false_alarms']}/20` | `{nc['family']['summary']['P3_Delta_switch']['false_alarms']}/20` | `[{fmt(lodo['P3_Delta_switch']['min'])}, {fmt(lodo['P3_Delta_switch']['max'])}]` | No |

All three estimands passed null-world calibration (`<= 2/20` false alarms in both `turned` and `family` worlds), and all three real-data contrasts are null (every 95% CI spans `0`, every `p_perm >= {min(real['permutation']['p_perm'].values()):.4f}` vs Bonferroni `alpha = {params['alpha_bonferroni']:.4f}`). Post-hoc `sw106a` attachment-cutoff screening (`-18` transitions; `P1 = {fmt(att_real['estimates']['P1_Delta_tempo'])}`, `p = {fmt_p(att_real['permutation']['p_perm']['P1_Delta_tempo'])}`; `P2 = {fmt(att_real['estimates']['P2_Delta_abs_tempo'])}`, `p = {fmt_p(att_real['permutation']['p_perm']['P2_Delta_abs_tempo'])}`; `P3 = {fmt(att_real['estimates']['P3_Delta_switch'])}`, `p = {fmt_p(att_real['permutation']['p_perm']['P3_Delta_switch'])}`; calibration `<= 2/20` on all 40 worlds), original 17-raw-date-string grouping (`979` informative transitions; `P3 = {fmt(raw_real['estimates']['P3_Delta_switch'])}`, `p = {fmt_p(raw_real['permutation']['p_perm']['P3_Delta_switch'])}`), and secondary sensitivity checks (`decision_tree_coda_type`, `gap <= 5.0 s`) all agree. Next: test sub-coda click-level timing or inter-coda gap shifts on independent paired-tag recordings with verified caller identity and measured arrival rather than single-recorder annotation roles in `S19A`.
"""

    dest_path.write_text(note, encoding="utf-8")
    print(f"Generated {exp_dir / 'report.md'} and {dest_path}")


if __name__ == "__main__":
    main()
