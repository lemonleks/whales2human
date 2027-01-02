#!/usr/bin/env python3
"""Programmatically render report.md and theories/failed/partner-bout-termination.md from results.json."""

from __future__ import annotations

import json
import pathlib

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
EXP_DIR = REPO_ROOT / "experiments" / "partner-bout-termination"
RESULTS_PATH = EXP_DIR / "results.json"
REPORT_PATH = EXP_DIR / "report.md"
THEORY_PATH = REPO_ROOT / "theories" / "failed" / "partner-bout-termination.md"
FROZEN_PLAN_SHA = "b3c72be59d"


def fmt_beta(v: float) -> str:
    return f"{v:+.5f}"


def fmt_ci(ci: list[float]) -> str:
    return f"[{ci[0]:+.5f}, {ci[1]:+.5f}]"


def fmt_p(v: float) -> str:
    return f"{v:.4f}"


def render_report(r: dict) -> str:
    cfg = r["config"]
    ls = r["real_load_stats"]
    ec = r["real_event_counts"]
    nc = r["null_calibration"]
    rp = r["real_primary"]
    sens = r["sensitivities"]
    prov = r["provenance_raw_date_strings"]["predictors"]
    gates = r["gates"]
    verdict = r["verdict"]

    lines: list[str] = []
    lines.append("# Report: Retrospective Association Between Partner Call Annotations and Focal Bout Termination")
    lines.append("")
    lines.append(f"- **Verdict:** `{verdict}` (retrospective association test between annotations on reused `S19A`; zero listener claim supported)")
    lines.append(f"- **Frozen plan:** [`plan.md`](plan.md) (committed in `{FROZEN_PLAN_SHA}` prior to scoring)")
    lines.append("- **Scorer & independent verifier:** [`score.py`](score.py) · [`check.py`](check.py) · [`results.json`](results.json)")
    lines.append("- **Data provenance (pinned SHA-256):**")
    lines.append(f"  - `S19A`: `{r['sha256']['S19A']}`")
    lines.append(f"  - `S01` (`sperm-whale-dialogues.csv`): `{r['sha256']['S01_dialogues']}`")
    lines.append(f"  - `S01` (`DominicaCodas.csv`): `{r['sha256']['S01_dominica']}`")
    lines.append("")
    lines.append("## 1. Sample Construction, Date Normalization, and Annotation Scope")
    lines.append("")
    lines.append(
        f"From `{ls['total_csv_rows']}` rows in `S19A`, `{ls['valid_rows']}` rows had valid `Tag`, `Date`, `TsTo`, `Duration > 0`, `Focal in {{0, 1}}`, and `nClicks`. "
        f"Raw `Date` strings were normalized to canonical ISO calendar dates (`YYYY-MM-DD`, collapsing mixed numeric and Hebrew month labels from `17` raw strings / `20` raw `(Date, Tag)` strata to **`{rp['ln_dur_partner']['n_dates']}`** calendar dates / **`{rp['ln_dur_partner']['n_strata']}`** `(Date, Tag)` strata). "
        f"Single-tag duplicate removal dropped `{ls['single_tag_dups_removed']}` rows. "
        f"Across all tags there were `{ec['n_focal_total']}` focal codas (`Focal == 1`), of which `{ec['n_focal_with_partner']}` had a non-focal partner coda annotated within `0 < lag <= {cfg['partner_window_max_s']:.1f} s` prior to the focal whale's next annotated coda. "
        f"Applying `tools/coda-pairs.csv` (`{r['coda_pairs_second_count']}` second-row lines in `S19A`, `{r['cross_tag_focal_keys_count']}` focal duplicate keys) excluded `{ec['n_focal_excluded_cross_tag']}` cross-tag duplicate focal events, leaving **`{ec['n_events_final']}`** scored focal-with-partner events (`{ec['n_stops_total']}` stops at `T_stop = {cfg['primary_t_stop_s']:.1f} s`)."
    )
    lines.append("")
    lines.append(
        f"**Scope (retrospective associations between annotations):** These measurements reflect retrospective associations between `S19A` coda annotations rather than causal listener responses to completed calls. "
        f"Specifically, in `{ec['n_next_focal_precedes_partner_end']}` of `{ec['n_events_final']}` events the next focal coda onset precedes the partner coda's end (`t_next < partner_TsTo + partner_Duration`), "
        f"`{ec['n_stops_final_annotation_inf_gap']}/{ec['n_stops_total']}` stops are final focal annotations on a tag with an infinite next-focal gap (recording/annotation truncation), "
        f"and `{ec['n_sw106a_post_detachment']}` events occur at or after the `sw106a` attachment cutoff (`TsTo >= {cfg['sw106a_detach_cutoff_s']:.1f} s`, `tools/s06.py:31`)."
    )
    lines.append("")
    lines.append("## 2. Pre-Calibration on 40 `tools/no_answer.py` Null Worlds")
    lines.append("")
    lines.append(
        f"Before unblinding on real `S19A`, the exact primary pipeline (`T_stop = {cfg['primary_t_stop_s']:.1f} s`, canonical ISO `(Date, Tag)` FE-OLS controlling for `ln(pos_in_bout)` and `(ln(pos_in_bout))^2`, `B = {cfg['n_boot']}` date-cluster bootstraps, `P = {cfg['n_perm']}` within-`(Date, Tag)` permutations, Bonferroni `p < {cfg['bonferroni_alpha']}`, LODO same sign) was run on 20 `--world turned` and 20 `--world family` null worlds (medians computed as the even-length mean of the two central values)."
    )
    lines.append("")
    lines.append("| Predictor | `turned` false alarms | `turned` median `beta` | `family` false alarms | `family` median `beta` | Null gate (`<= 2/20` each) |")
    lines.append("| :--- | ---: | ---: | ---: | ---: | :--- |")
    for pred in ("ln_dur_partner", "type_match"):
        g = gates[pred]
        lines.append(
            f"| `{pred}` | `{g['null_turned_false_alarms']}/20` | `{fmt_beta(nc['turned']['median_beta'][pred])}` "
            f"| `{g['null_family_false_alarms']}/20` | `{fmt_beta(nc['family']['median_beta'][pred])}` "
            f"| `{'PASS' if g['null_gate_pass'] else 'FAIL'}` |"
        )
    lines.append("")
    lines.append(
        f"Both predictors met the `<= 2/20` false-alarm threshold in these 40 null worlds (`{gates['ln_dur_partner']['null_turned_false_alarms']}/20` `turned` and `{gates['ln_dur_partner']['null_family_false_alarms']}/20` `family` for `ln_dur_partner`; `{gates['type_match']['null_turned_false_alarms']}/20` `turned` and `{gates['type_match']['null_family_false_alarms']}/20` `family` for `type_match`). "
        "This observation is limited strictly to false-alarm counts in those 40 null worlds and cannot rule out bout-end, overlap, or truncation artifacts."
    )
    lines.append("")
    lines.append("## 3. Primary Results on Real `S19A` (`T_stop = 30.0 s`, Canonical ISO Calendar Dates)")
    lines.append("")
    lines.append("| Predictor | Events | Dates | Strata | Stop rate | `beta` | 95% Date-Cluster Boot CI | Perm `p` | LODO range | LODO same sign | Real gate |")
    lines.append("| :--- | ---: | ---: | ---: | ---: | ---: | :--- | ---: | :--- | :--- | :--- |")
    for pred in ("ln_dur_partner", "type_match"):
        p = rp[pred]
        g = gates[pred]
        lodo_rng = f"[{fmt_beta(p['lodo_min'])}, {fmt_beta(p['lodo_max'])}]"
        lines.append(
            f"| `{pred}` | `{p['n_events']}` | `{p['n_dates']}` | `{p['n_strata']}` | `{p['stop_rate']:.4f}` "
            f"| `{fmt_beta(p['beta'])}` | `{fmt_ci(p['ci_95'])}` | `{fmt_p(p['p_perm'])}` "
            f"| `{lodo_rng}` | `{p['lodo_same_sign']}` | `{'PASS' if g['real_gate_pass'] else 'FAIL'}` |"
        )
    lines.append("")
    lines.append(
        f"*Provenance note (unnormalized raw `Date` strings, `17` labels / `20` strata):* "
        f"`ln_dur_partner` `beta = {fmt_beta(prov['ln_dur_partner']['beta'])}` (`p = {fmt_p(prov['ln_dur_partner']['p_perm'])}`); "
        f"`type_match` `beta = {fmt_beta(prov['type_match']['beta'])}` (`p = {fmt_p(prov['type_match']['p_perm'])}`)."
    )
    lines.append("")
    lines.append("## 4. Pre-Registered and Post-Hoc Sensitivity Checks")
    lines.append("")
    lines.append("| Sensitivity | Predictor | Events | Stop rate | `beta` | 95% Boot CI | Perm `p` | LODO same sign |")
    lines.append("| :--- | :--- | ---: | ---: | ---: | :--- | ---: | :--- |")
    for label, key in (("`T_stop = 15 s`", "t_stop_15s"), ("`T_stop = 60 s`", "t_stop_60s")):
        for pred in ("ln_dur_partner", "type_match"):
            p = sens[key]["predictors"][pred]
            lines.append(
                f"| {label} | `{pred}` | `{p['n_events']}` | `{p['stop_rate']:.4f}` | `{fmt_beta(p['beta'])}` | `{fmt_ci(p['ci_95'])}` | `{fmt_p(p['p_perm'])}` | `{p['lodo_same_sign']}` |"
            )
    dt = sens["decision_tree_coda_type"]
    lines.append(
        f"| `decision_tree_coda_type` | `type_match` | `{dt['n_events']}` | `{dt['stop_rate']:.4f}` | `{fmt_beta(dt['beta'])}` | `{fmt_ci(dt['ci_95'])}` | `{fmt_p(dt['p_perm'])}` | `{dt['lodo_same_sign']}` |"
    )
    for pred in ("ln_dur_partner", "type_match"):
        p = sens["extra_controls_focal_dur_and_lag"][pred]
        lines.append(
            f"| `+ ln(Dur_focal) + lag` | `{pred}` | `{p['n_events']}` | `{p['stop_rate']:.4f}` | `{fmt_beta(p['beta'])}` | `{fmt_ci(p['ci_95'])}` | `{fmt_p(p['p_perm'])}` | `{p['lodo_same_sign']}` |"
        )
    for pred in ("ln_dur_partner", "type_match"):
        p = sens["pre_timeline_cross_tag_dedup"]["predictors"][pred]
        lines.append(
            f"| Pre-timeline cross-tag dedup | `{pred}` | `{p['n_events']}` | `{p['stop_rate']:.4f}` | `{fmt_beta(p['beta'])}` | `{fmt_ci(p['ci_95'])}` | `{fmt_p(p['p_perm'])}` | `{p['lodo_same_sign']}` |"
        )
    sw = sens["sw106a_attachment_cutoff_30625s"]
    for pred in ("ln_dur_partner", "type_match"):
        p = sw["predictors"][pred]
        lines.append(
            f"| Post-hoc `sw106a < 30625 s` (`-{ec['n_sw106a_post_detachment']}` events) | `{pred}` | `{p['n_events']}` | `{p['stop_rate']:.4f}` | `{fmt_beta(p['beta'])}` | `{fmt_ci(p['ci_95'])}` | `{fmt_p(p['p_perm'])}` | `{p['lodo_same_sign']}` |"
        )
    lines.append("")
    lg_d = sens["ridge_logistic_irls"]["ln_dur_partner"]
    lg_t = sens["ridge_logistic_irls"]["type_match"]
    lines.append(
        f"**Secondary ridge-stabilized logistic regression (`lambda = 1e-4`, `(Date, Tag)` indicators + bout position):** "
        f"`ln_dur_partner` `beta_logit = {lg_d['beta_logit']:+.4f}` (`SE = {lg_d['se_logit']:.4f}`, `z = {lg_d['z_stat']:+.3f}`, converged=`{lg_d['converged']}`); "
        f"`type_match` `beta_logit = {lg_t['beta_logit']:+.4f}` (`SE = {lg_t['se_logit']:.4f}`, `z = {lg_t['z_stat']:+.3f}`, converged=`{lg_t['converged']}`)."
    )
    lines.append("")
    lines.append("## 5. Reproduction")
    lines.append("")
    lines.append("```bash")
    lines.append("python3 -I experiments/partner-bout-termination/score.py --self-test")
    lines.append('python3 -I experiments/partner-bout-termination/score.py --data-dir "$DATA_DIR" --null-dir /tmp/partner_bout_termination_nulls --json-out experiments/partner-bout-termination/results.json')
    lines.append('python3 -I experiments/partner-bout-termination/check.py --data-dir "$DATA_DIR" --null-dir /tmp/partner_bout_termination_nulls --score-json experiments/partner-bout-termination/results.json')
    lines.append("```")
    lines.append("")
    return "\n".join(lines)


def render_theory(r: dict) -> str:
    cfg = r["config"]
    ec = r["real_event_counts"]
    rp = r["real_primary"]
    gates = r["gates"]
    sens = r["sensitivities"]
    sw = sens["sw106a_attachment_cutoff_30625s"]
    verdict = r["verdict"]
    d = rp["ln_dur_partner"]
    t = rp["type_match"]
    gd = gates["ln_dur_partner"]
    gt = gates["type_match"]

    lines: list[str] = []
    lines.append("# T-4571 · Partner Coda Duration and Type Match Do Not Predict Focal Bout Termination")
    lines.append("")
    lines.append(f"- **Verdict:** `{verdict}` (pre-registered retrospective association test between annotations on reused `S19A`; zero listener claim supported)")
    lines.append(f"- **Frozen plan:** [`experiments/partner-bout-termination/plan.md`](../../experiments/partner-bout-termination/plan.md) (`{FROZEN_PLAN_SHA}`)")
    lines.append("- **Full report & code:** [`report.md`](../../experiments/partner-bout-termination/report.md) · [`score.py`](../../experiments/partner-bout-termination/score.py) · [`check.py`](../../experiments/partner-bout-termination/check.py) · [`results.json`](../../experiments/partner-bout-termination/results.json)")
    lines.append(
        f"- **Inputs:** Reused `S19A` (`dswp-2014-2016-retagged-maor-2025.csv`, SHA-256 `{r['sha256']['S19A']}`, canonical ISO calendar dates, deduplicated via `tools/coda-pairs.csv` + single-tag duplicate check) and `S01` (`sperm-whale-dialogues.csv` `{r['sha256']['S01_dialogues']}`, `DominicaCodas.csv` `{r['sha256']['S01_dominica']}` for `tools/no_answer.py` null-world generation)."
    )
    lines.append("")
    lines.append("**Added 1 January 2027** (post hoc, [#5472](https://github.com/DenisSergeevitch/whales2human/pull/5472)): [S19A's known faults repaired](../../experiments/s19a-faults-own-studies/README.md), one at a time and together. The verdict stays: no interval excludes zero and p is never below .55. The sign of a near-zero slope can flip, and `type_match` keeps its sign under leave-one-date-out once the codas after the tag came off are removed. We rebuilt no null world. @sergey-nechaev [rebuilt them with the joined rows cut apart](https://github.com/DenisSergeevitch/whales2human/pull/5472#issuecomment-8277008695): every calibration gate still passes.")
    lines.append("")
    lines.append("## Summary")
    lines.append("")
    lines.append(
        f"In Dominica DTAG annotations (`S19A`), we tested the retrospective association between a non-focal partner coda annotated within `0 < lag <= {cfg['partner_window_max_s']:.0f} s` after a focal coda and whether the focal annotation series pauses (`stop = 1` if the next focal coda is `> {cfg['primary_t_stop_s']:.0f} s` away or absent). "
        f"Controlling for canonical ISO `(Date, Tag)` fixed effects and focal bout position (`ln(pos_in_bout)` and `(ln(pos_in_bout))^2`) across **`{ec['n_events_final']}`** deduplicated focal-with-partner events (`{d['n_dates']}` calendar dates, `{d['n_strata']}` `(Date, Tag)` strata, `{ec['n_stops_total']}` stops, baseline rate `{d['stop_rate']:.4f}`):"
    )
    lines.append("")
    lines.append(
        f"- **Partner duration (`ln_dur_partner`):** `beta = {fmt_beta(d['beta'])}`, date-cluster bootstrap 95% CI `{fmt_ci(d['ci_95'])}`, within-`(Date, Tag)` permutation `p = {fmt_p(d['p_perm'])}`, LODO same sign `{d['lodo_same_sign']}` (`[{fmt_beta(d['lodo_min'])}, {fmt_beta(d['lodo_max'])}]`). Observed null-world false alarms: `{gd['null_turned_false_alarms']}/20` `turned`, `{gd['null_family_false_alarms']}/20` `family`."
    )
    lines.append(
        f"- **Partner coda-type match (`type_match`, `guy_coda_type`):** `beta = {fmt_beta(t['beta'])}`, date-cluster bootstrap 95% CI `{fmt_ci(t['ci_95'])}`, within-`(Date, Tag)` permutation `p = {fmt_p(t['p_perm'])}`, LODO same sign `{t['lodo_same_sign']}` (`[{fmt_beta(t['lodo_min'])}, {fmt_beta(t['lodo_max'])}]`). Observed null-world false alarms: `{gt['null_turned_false_alarms']}/20` `turned`, `{gt['null_family_false_alarms']}/20` `family`."
    )
    lines.append("")
    lines.append(
        f"**Annotation-level scope & sensitivities:** These are retrospective associations between annotations, not causal listener responses: `{ec['n_next_focal_precedes_partner_end']}` of `{ec['n_events_final']}` next focal onsets precede the partner coda's end, `{ec['n_stops_final_annotation_inf_gap']}/{ec['n_stops_total']}` stops are final tag annotations with infinite gaps, and `{ec['n_sw106a_post_detachment']}` events follow the `sw106a` attachment cutoff (`{cfg['sw106a_detach_cutoff_s']:.0f} s`, `tools/s06.py:31`). "
        f"All pre-registered sensitivities (`T_stop = 15 s` and `60 s`, `decision_tree_coda_type`, `+ ln(Duration_focal) + lag` controls, ridge-stabilized logistic regression, pre-timeline cross-tag deduplication) and the post-hoc `sw106a < 30,625 s` attached-tag sensitivity (`n = {sw['event_counts']['n_events_final']}`, `ln_dur_partner` `beta = {fmt_beta(sw['predictors']['ln_dur_partner']['beta'])}`, `p = {fmt_p(sw['predictors']['ln_dur_partner']['p_perm'])}`; `type_match` `beta = {fmt_beta(sw['predictors']['type_match']['beta'])}`, `p = {fmt_p(sw['predictors']['type_match']['p_perm'])}`) show no supported association."
    )
    lines.append("")
    lines.append("## Interpretation and Next Step")
    lines.append("")
    lines.append(
        f"In the 40 `tools/no_answer.py` null worlds, observed false alarms met the pre-registered threshold (`{gd['null_turned_false_alarms']}/20` and `{gd['null_family_false_alarms']}/20` for `ln_dur_partner`; `{gt['null_turned_false_alarms']}/20` and `{gt['null_family_false_alarms']}/20` for `type_match`); this records only false-alarm counts in those 40 null worlds and does not rule out bout-end, overlap, or truncation artifacts. "
        "On real `S19A`, both estimated annotation-level associations are near zero with wide confidence intervals spanning zero. "
        "Next: test whether partner-call acoustic features or overlap timing predict focal dive/movement transitions on independent multi-tag datasets with verified caller identities, verified tag attachment, and continuous posture/depth."
    )
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    data = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))
    REPORT_PATH.write_text(render_report(data), encoding="utf-8")
    THEORY_PATH.write_text(render_theory(data), encoding="utf-8")
    print(f"WROTE {REPORT_PATH.relative_to(REPO_ROOT)} and {THEORY_PATH.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
