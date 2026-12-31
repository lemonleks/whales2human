#!/usr/bin/env python3
"""Programmatically render report.md and the destination theory note from results.json.

Usage:
  python3 -I experiments/bout-rhythm-warmup-fatigue/render_docs.py
  python3 -I experiments/bout-rhythm-warmup-fatigue/render_docs.py --check
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

HERE = Path("experiments/bout-rhythm-warmup-fatigue")
UP = "../../experiments/bout-rhythm-warmup-fatigue"

TABLE_HEADER = (
    "| Specification | Codas | Obs | Runs | Dates | Pooled slope (95% CI) | Perm p | "
    "Equal-date slope (95% CI) | Perm p | Neg dates | LODO pooled range |\n"
    "| :--- | ---: | ---: | ---: | ---: | :--- | ---: | :--- | ---: | ---: | :--- |"
)

TYPE_TABLE_HEADER = (
    "| Group | Codas | Runs | Dates | Median L | Pooled slope (95% CI) | Perm p | "
    "Equal-date slope | Neg dates |\n"
    "| :--- | ---: | ---: | ---: | ---: | :--- | ---: | ---: | ---: |"
)


def fmt_num(x: float | None, nd: int = 4) -> str:
    if x is None:
        return "NA"
    return f"{x:+.{nd}f}".replace("-", "−")


def fmt_ci(ci: list[float] | None, nd: int = 4) -> str:
    if not ci or ci[0] is None or ci[1] is None:
        return "NA"
    return f"{fmt_num(ci[0], nd)} to {fmt_num(ci[1], nd)}"


def fmt_p(p: float | None) -> str:
    if p is None:
        return "NA"
    return f"{p:.4f}"


def fmt_row(label: str, d: dict[str, Any], nd: int = 4) -> str:
    ci_p = fmt_ci(d.get("boot_ci95_pooled"), nd)
    ci_e = fmt_ci(d.get("boot_ci95_eq_date"), nd)
    lodo = d.get("lodo_pooled")
    lodo_s = fmt_ci([lodo["min"], lodo["max"]], nd) if lodo else "NA"
    return (
        f"| {label} | {d['n_codas']:,} | {d['n_obs']:,} | {d['n_runs']:,} | {d['n_dates']} "
        f"| {fmt_num(d['beta_pooled'], nd)} ({ci_p}) | {fmt_p(d.get('perm_p_pooled'))} "
        f"| {fmt_num(d['beta_eq_date'], nd)} ({ci_e}) | {fmt_p(d.get('perm_p_eq_date'))} "
        f"| {d['n_dates_neg']} of {d['n_dates']} | {lodo_s} |"
    )


def fmt_type_row(label: str, d: dict[str, Any]) -> str:
    ci_p = fmt_ci(d.get("boot_ci95_pooled"), 4)
    slope_str = f"{fmt_num(d['beta_pooled'], 4)} ({ci_p})" if ci_p != "NA" else fmt_num(d["beta_pooled"], 4)
    return (
        f"| `{label}` | {d['n_codas']:,} | {d['n_runs']:,} | {d['n_dates']} "
        f"| {d['median_run_len']:.1f} | {slope_str} | {fmt_p(d.get('perm_p_pooled'))} "
        f"| {fmt_num(d['beta_eq_date'], 4)} | {d['n_dates_neg']} of {d['n_dates']} |"
    )


def lead_with_correction(res: dict[str, Any]) -> dict[str, Any]:
    """The run without the T-3340 second copies leads. The frozen run stays under "frozen"."""
    return {**res, **res["corrected_t3340"], "frozen": res}


def correction_section(res: dict[str, Any]) -> list[str]:
    old = res["frozen"]

    def row(label: str, pick: Any) -> str:
        return f"| {label} | {pick(res)} | {pick(old)} |"

    def slope(fit: dict[str, Any]) -> str:
        return f"{fmt_num(fit['beta_pooled'], 6)} ({fmt_ci(fit['boot_ci95_pooled'], 6)})"

    left = old["hygiene_counts"]["S782M"]["clean_dedup_rows"] - res["hygiene_counts"]["S782M"]["clean_dedup_rows"]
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
        row("`S782M` clean codas", lambda r: f"{r['hygiene_counts']['S782M']['clean_dedup_rows']:,}"),
        row("`S782M` runs, codas in runs", lambda r: f"{r['S782M_primary']['n_runs']:,}, {r['S782M_primary']['n_codas']:,}"),
        row("`S782M` pooled slope (95% CI)", lambda r: slope(r["S782M_primary"])),
        row("`S782M` without the opening coda (95% CI)", lambda r: slope(r["S782M_sensitivities"]["pos_ge_1_guard"])),
        row("`BAL` (95% CI)", lambda r: slope(r["S782M_sensitivities"]["BAL"])),
        row("`HEL` (95% CI)", lambda r: slope(r["S782M_sensitivities"]["HEL"])),
        row("Verdict", lambda r: f"`{r['verdict']}`"),
        "",
    ]


def render_report(res: dict[str, Any]) -> str:
    p19 = res["S19A_primary"]
    s19 = res["S19A_sensitivities"]
    p78 = res["S782M_primary"]
    s78 = res["S782M_sensitivities"]
    h19 = res["hygiene_counts"]["S19A"]
    h78 = res["hygiene_counts"]["S782M"]
    sha = res["verified_sha256"]
    chk = res["decision_checks"]

    lines = [
        "# T-5075 · Within-Run Coda Rhythm Precision Warm-Up vs. Fatigue Across Oceans",
        "",
        f"**Verdict:** `{res['verdict']}` → [`{res['destination']}`](../../{res['destination']}).  ",
        f"**Plan:** [plan.md](plan.md) (frozen in commit `{res['frozen_plan_commit']}` prior to writing or running `score.py`).  ",
        "**Stage & Framing:** Stage 2 exploratory reanalysis of reused public catalogues (`S19A` and `S782M`). "
        "In `S19A`, `Focal == 1` is a provisional tag-level loudness/near-wearer label (`coda-loudness-label` in [known-faults.csv](../../tools/known-faults.csv)), "
        "not verified individual caller identity. No discovery-table row or translation progress bar is altered.",
        "",
        *correction_section(res),
        "---",
        "",
        "## 1. Summary of Findings",
        "",
        f"- **Primary 1 (`S19A`, Dominica DTAG, `Focal == 1`, `sw106a < 30,625 s`, `coda-pairs.csv` dedup, `T_bout <= 10 s`, `L >= 4`):** "
        f"Across {p19['n_runs']:,} runs ({p19['n_codas']:,} codas, {p19['n_dates']} canonical ISO dates), the pooled within-run slope of rhythm deviation "
        f"`d_i = ‖r_i − r_bar‖₂` on normalized position `pos_norm` is {fmt_num(p19['beta_pooled'], 6)} "
        f"(date-cluster 95% CI {fmt_ci(p19['boot_ci95_pooled'], 6)}, within-run permutation `p = {fmt_p(p19['perm_p_pooled'])}`, "
        f"LODO range {fmt_ci([p19['lodo_pooled']['min'], p19['lodo_pooled']['max']], 6)}). "
        f"However, the date-cluster CI spans zero, the equal-date slope is {fmt_num(p19['beta_eq_date'], 6)} "
        f"(95% CI {fmt_ci(p19['boot_ci95_eq_date'], 6)}, `p = {fmt_p(p19['perm_p_eq_date'])}`, {p19['n_dates_neg']}/{p19['n_dates']} dates negative), "
        f"and excluding the opening position (`pos >= 1` guard) gives a pooled slope of {fmt_num(s19['pos_ge_1_guard']['beta_pooled'], 6)} "
        f"(95% CI {fmt_ci(s19['pos_ge_1_guard']['boot_ci95_pooled'], 6)}, `p = {fmt_p(s19['pos_ge_1_guard']['perm_p_pooled'])}`). "
        f"Thus, `s19a_clear` is `{str(chk['warmup']['s19a_clear']).lower()}` for warm-up and `{str(chk['fatigue']['s19a_clear']).lower()}` for fatigue.",
        f"- **Primary 2 (`S782M`, Mediterranean clean recording-file order, all listed second copies left out, `L >= 4`):** "
        f"Across {p78['n_runs']:,} runs ({p78['n_codas']:,} codas, {p78['n_dates']} dates), the pooled within-run slope is "
        f"{fmt_num(p78['beta_pooled'], 6)} (95% CI {fmt_ci(p78['boot_ci95_pooled'], 6)}, `p = {fmt_p(p78['perm_p_pooled'])}`, "
        f"LODO range {fmt_ci([p78['lodo_pooled']['min'], p78['lodo_pooled']['max']], 6)}), and equal-date slope is "
        f"{fmt_num(p78['beta_eq_date'], 6)} (95% CI {fmt_ci(p78['boot_ci95_eq_date'], 6)}, `p = {fmt_p(p78['perm_p_eq_date'])}`). "
        f"Both `BAL` ({fmt_num(s78['BAL']['beta_pooled'], 6)}, `p = {fmt_p(s78['BAL']['perm_p_pooled'])}`) and "
        f"`HEL` ({fmt_num(s78['HEL']['beta_pooled'], 6)}, `p = {fmt_p(s78['HEL']['perm_p_pooled'])}`) have intervals that include zero, so drift in either direction remains uncertain. "
        f"Thus, `s782m_clear` is `{str(chk['warmup']['s782m_clear']).lower()}` for warm-up and `{str(chk['fatigue']['s782m_clear']).lower()}` for fatigue.",
        "",
        "---",
        "",
        "## 2. Inputs, SHA-256 Verification, and Corpus Hygiene",
        "",
        f"- **`S19A`** ([SOURCES.md](../../SOURCES.md#s19a-retagged-deployment), Assayag et al. 2026 / DSWP): SHA-256 `{sha['S19A']}`. "
        f"Raw rows: {h19['raw_rows']:,} across {h19['n_raw_tags']} tags and {h19['n_canonical_dates']} canonical ISO dates (1-tag-to-1-day assertion passed). "
        f"Raw `Focal == 1` rows: {h19['raw_focal_rows']:,}; dropped {h19['dropped_sw106a_cutoff_focal']} focal rows at `sw106a >= 30,625 s` "
        f"({h19['dropped_sw106a_cutoff']} all-row), {h19['dropped_nclicks_lt3_or_gt41_focal']} focal row with `nClicks < 3` or `> 41`, "
        f"and {h19['dropped_ici_hygiene_focal']} focal rows failing `ICI >= 15 ms` hygiene, leaving {h19['valid_focal_before_dedup']:,} valid focal rows. "
        f"Across {h19['valid_dual_focal_pairs_count']} dual-focal pairs in [coda-pairs.csv](../../tools/coda-pairs.md) (SHA-256 `{sha['coda_pairs']}`), "
        f"`coda-pairs.csv` dedup retains {h19['retained_focal_coda_pairs_dedup']:,} rows, drop-both retains {h19['retained_focal_drop_both_dual']:,}, "
        f"and single-tag-per-day retains {h19['retained_focal_single_tag']:,}.",
        f"- **`S782M`** ([SOURCES.md](../../SOURCES.md#s782m-mediterranean-dialects), Hersh et al. 2026): SHA-256 `{sha['S782M']}`. "
        f"Raw rows: {h78['raw_rows']:,}; dropped {h78['dropped_contam']:,} non-clean rows and {h78['dropped_ici_hygiene']} ICI-hygiene row, "
        f"leaving {h78['clean_valid_rows']:,} clean valid rows. Raw exact-duplicate Balearic rows: {h78['raw_exact_dups']} "
        f"({h78['raw_exact_dups_BAL']} in `BAL`). The frozen filter removed {res['frozen']['hygiene_counts']['S782M']['clean_exact_dups_removed']} clean copies. The corrected run leaves out {h78['dropped_t3340_second']} clean second copies listed by T-3340, leaving {h78['clean_dedup_rows']:,} clean rows.",
        f"- **Inference parameters:** Date-cluster bootstrap `B = {res['draws']['bootstrap']:,}` (seed `{res['seeds']['bootstrap']}`, refit OLS per draw); "
        f"within-run order permutation `P = {res['draws']['permutation']:,}` (seed `{res['seeds']['permutation']}`).",
        "",
        "---",
        "",
        "## 3. Primary 1 (`S19A`, Dominica DTAG) Results",
        "",
        TABLE_HEADER,
        fmt_row("**Primary (`Focal == 1`, `coda-pairs.csv` dedup, 10 s)**", p19),
        fmt_row("Unnormalized `k` (`0..L−1`)", s19["unnormalized_k"]),
        fmt_row("Guard `pos >= 1` (drop `pos == 0`)", s19["pos_ge_1_guard"]),
        fmt_row("Drop both of 51 dual-focal pairs", s19["drop_both_dual_focal"]),
        fmt_row("Single tag per canonical date (14 tags)", s19["single_tag_per_day"]),
        fmt_row("Global `coda_pairs.second` dedup", s19["global_coda_pairs_second"]),
        fmt_row("Bout gap cutoff `<= 5 s`", s19["T_bout_5s"]),
        fmt_row("Bout gap cutoff `<= 20 s`", s19["T_bout_20s"]),
        fmt_row("Onset-to-onset gap `<= 10 s`", s19["onset_gap_10s"]),
        fmt_row("`decision_tree_coda_type` strata", s19["decision_tree_type"]),
        fmt_row("All whales (no `Focal == 1` filter)", s19["all_whales_no_focal"]),
        "",
        "### `S19A` Per-Coda-Type Heterogeneity (Primary Run)",
        "",
        TYPE_TABLE_HEADER,
        *[fmt_type_row(k, v) for k, v in res["S19A_per_type"].items()],
        "",
        "### `S19A` Per-Social-Unit Breakdown (Primary Run)",
        "",
        TYPE_TABLE_HEADER,
        *[fmt_type_row(k, v) for k, v in res["S19A_per_unit"].items()],
        "",
        "---",
        "",
        "## 4. Primary 2 (`S782M`, Mediterranean) Results",
        "",
        TABLE_HEADER,
        fmt_row("**Primary (clean, listed second copies left out)**", p78),
        fmt_row("Balearic only (`BAL`)", s78["BAL"]),
        fmt_row("Hellenic only (`HEL`)", s78["HEL"]),
        fmt_row("High-confidence `codamax >= 0.80`", s78["codamax_ge_080"]),
        fmt_row("Unnormalized `k` (`0..L−1`)", s78["unnormalized_k"]),
        fmt_row("Guard `pos >= 1` (drop `pos == 0`)", s78["pos_ge_1_guard"]),
        fmt_row("Frozen filter (clean exact duplicates removed)", res["frozen"]["S782M_primary"]),
        fmt_row("All copies kept (`with_exact_dups`)", res["frozen"]["S782M_sensitivities"]["with_exact_dups"]),
        "",
        "### `S782M` Per-Coda-Type Heterogeneity (Primary Run)",
        "",
        TYPE_TABLE_HEADER,
        *[fmt_type_row(k, v) for k, v in res["S782M_per_type"].items()],
        "",
        "---",
        "",
        "## 5. Interpretation and Limitations",
        "",
        "1. **No cross-ocean warm-up or fatigue precision trend:** Under the pre-registered criteria, neither `WARMUP_CROSS_OCEAN` nor `FATIGUE_CROSS_OCEAN` is supported. "
        f"`S782M` fails the bootstrap criterion: its pooled slope is `{fmt_num(p78['beta_pooled'], 6)}` and the date-cluster 95% CI ({fmt_ci(p78['boot_ci95_pooled'], 6)}) includes zero, as do the `BAL` and `HEL` intervals. This does not show that drift is absent.",
        f"2. **First-position (`pos == 0`) sensitivity in `S19A`:** Although `S19A_primary` yields a small negative pooled slope (`{fmt_num(p19['beta_pooled'], 4)}`, permutation `p = {fmt_p(p19['perm_p_pooled'])}`), "
        f"its date-cluster bootstrap 95% CI ({fmt_ci(p19['boot_ci95_pooled'], 4)}) crosses zero, equal-date weighting is near zero (`{fmt_num(p19['beta_eq_date'], 4)}`, `p = {fmt_p(p19['perm_p_eq_date'])}`), "
        f"and dropping `pos == 0` (`pos >= 1` guard) gives `{fmt_num(s19['pos_ge_1_guard']['beta_pooled'], 6)}` (95% CI {fmt_ci(s19['pos_ge_1_guard']['boot_ci95_pooled'], 5)}, `p = {fmt_p(s19['pos_ge_1_guard']['perm_p_pooled'])}`). That slope is still negative, so it passes the plan's sign guard. The criterion that fails is the bootstrap interval. "
        "Much of the point estimate comes from the opening coda, but the interval after dropping it is wide enough for drift in either direction.",
        "3. **Provisional caller labels and file order:** `Focal == 1` in `S19A` reflects received acoustic prominence rather than verified caller identity (`all_whales_no_focal` gives "
        f"`{fmt_num(s19['all_whales_no_focal']['beta_pooled'], 4)}`, `p = {fmt_p(s19['all_whales_no_focal']['perm_p_pooled'])}`), and `S782M` relies on `codanum` ordering within recording files without inter-coda gap timestamps.",
        "",
        "## 6. Verification",
        "",
        "```sh",
        "python3 -I experiments/bout-rhythm-warmup-fatigue/score.py --self-test",
        "python3 -I experiments/bout-rhythm-warmup-fatigue/score.py --data-dir \"$D\"",
        "python3 -I experiments/bout-rhythm-warmup-fatigue/check.py --data-dir \"$D\"",
        "python3 -I experiments/bout-rhythm-warmup-fatigue/render_docs.py --check",
        "```",
        "",
    ]
    return "\n".join(lines)


def render_theory(res: dict[str, Any]) -> str:
    p19 = res["S19A_primary"]
    s19 = res["S19A_sensitivities"]
    p78 = res["S782M_primary"]
    s78 = res["S782M_sensitivities"]
    h19 = res["hygiene_counts"]["S19A"]
    h78 = res["hygiene_counts"]["S782M"]

    lines = [
        "# T-5075 · Within-Run Coda Rhythm Precision Warm-Up vs. Fatigue Across Oceans",
        "",
        f"**Pre-registered verdict: `{res['verdict']}`.** Neither consistent cross-ocean rhythm warm-up nor fatigue is established within contiguous same-type coda runs (`L >= 4`).",
        "",
        f"@lebedevilya with Antigravity · exploratory reanalysis of reused catalogues · "
        f"[plan]({UP}/plan.md) frozen in `{res['frozen_plan_commit']}` before scoring · "
        f"[report]({UP}/report.md) · [scorer]({UP}/score.py) · [independent verifier]({UP}/check.py) · [results]({UP}/results.json)",
        "",
        "## What was tested",
        "",
        "Within contiguous same-type coda runs of length `L >= 4`, we measured each coda's Euclidean rhythm deviation `d_i = ‖r_i − r_bar‖₂` from its full-stratum simplex centroid `r_bar` "
        "over all eligible tokens in `(Date, Tag/File, CodaType, nClicks)`, and fit within-run fixed-effects OLS of `d_i` on normalized run position `pos_norm = k / (L − 1) in [0, 1]` "
        f"with {res['draws']['bootstrap']:,}-draw date-cluster bootstrap 95% CIs (refit on each draw), {res['draws']['permutation']:,}-draw within-run order-permutation p-values, and LODO checks.",
        "",
        "- **Primary 1 (`S19A`, Dominica DTAG, Assayag et al. 2026):** `Focal == 1` (provisional loudness/near-wearer label, not verified caller identity), "
        f"{h19['n_canonical_dates']} canonical ISO dates with 1-tag-to-1-day assertion, `sw106a < 30,625 s` cutoff ([tools/s06.py](../../tools/s06.py#L31)), "
        f"[coda-pairs.csv](../../tools/coda-pairs.md) deduplication ({h19['retained_focal_coda_pairs_dedup']:,} codas), and `TsTo` inter-coda gap `<= 10 s`.",
        f"- **Primary 2 (`S782M`, Mediterranean, Hersh et al. 2026):** `codacontam == clean` recording-file order (`codanum`), leaving out the {h78['dropped_t3340_second']} clean "
        f"second copies listed by T-3340 ({h78['clean_dedup_rows']:,} codas).",
        "",
        *correction_section(res),
        "## Core Results",
        "",
        TABLE_HEADER,
        fmt_row("`S19A` primary (`Focal == 1`, `coda-pairs` dedup, 10 s)", p19),
        fmt_row("`S19A` guard `pos >= 1` (drop `pos == 0`)", s19["pos_ge_1_guard"]),
        fmt_row("`S19A` drop both of 51 dual-focal pairs", s19["drop_both_dual_focal"]),
        fmt_row("`S19A` single tag per canonical date", s19["single_tag_per_day"]),
        fmt_row("`S782M` primary (clean, listed second copies left out)", p78),
        fmt_row("`S782M` Balearic (`BAL`)", s78["BAL"]),
        fmt_row("`S782M` Hellenic (`HEL`)", s78["HEL"]),
        fmt_row("`S782M` `codamax >= 0.80`", s78["codamax_ge_080"]),
        fmt_row("`S782M` guard `pos >= 1` (drop `pos == 0`)", s78["pos_ge_1_guard"]),
        "",
        "## Why the pre-registered cross-ocean claim fails",
        "",
        f"1. **Mediterranean, bootstrap criterion failed:** the pooled `S782M` slope is `{fmt_num(p78['beta_pooled'], 6)}`. Its date-cluster 95% CI (`{fmt_ci(p78['boot_ci95_pooled'], 5)}`) includes zero, and permutation gives `p = {fmt_p(p78['perm_p_pooled'])}`. "
        f"The `BAL` (`{fmt_ci(s78['BAL']['boot_ci95_pooled'], 5)}`) and `HEL` (`{fmt_ci(s78['HEL']['boot_ci95_pooled'], 5)}`) intervals also include zero.",
        f"2. **Dominica, bootstrap criterion failed:** `S19A` has a negative pooled slope (`{fmt_num(p19['beta_pooled'], 6)}`, permutation `p = {fmt_p(p19['perm_p_pooled'])}`), "
        f"but its date-cluster 95% CI (`{fmt_ci(p19['boot_ci95_pooled'], 5)}`) includes zero. That alone fails the plan's gate. "
        f"Without the opening coda the slope is `{fmt_num(s19['pos_ge_1_guard']['beta_pooled'], 6)}`. It is still negative, so it passes the plan's sign guard.",
        f"3. **Drift after the opening coda remains uncertain:** without `pos == 0` the pooled 95% intervals run from `{fmt_ci(s19['pos_ge_1_guard']['boot_ci95_pooled'], 5)}` in `S19A` and from `{fmt_ci(s78['pos_ge_1_guard']['boot_ci95_pooled'], 5)}` in `S782M`. Only the point estimates are close to zero.",
        "",
        "## What to preserve and next step",
        "",
        f"- **What to preserve:** Across {p19['n_runs']:,} Dominica runs and {p78['n_runs']:,} Mediterranean runs (`L >= 4`), no cross-ocean drift in rhythm precision was established. The intervals after the opening coda still allow drift in either direction, so this is not evidence of zero drift. "
        f"Full-table breakdown and per-type heterogeneity (`S782M` type `41` `{fmt_num(res['S782M_per_type']['41']['beta_pooled'], 4)}`, `p = {fmt_p(res['S782M_per_type']['41']['perm_p_pooled'])}`; "
        f"`S19A` `1+1+3` `{fmt_num(res['S19A_per_type']['1+1+3']['beta_pooled'], 4)}`, `5R1` `{fmt_num(res['S19A_per_type']['5R1']['beta_pooled'], 4)}`) are preserved in [report.md]({UP}/report.md).",
        "- **Next:** Test whether `pos == 0` excess deviation reflects coda-type switching or bout-initiation acoustics on independent, caller-verified multi-hydrophone deployments with continuous timestamps.",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify generated docs match results.json without modifying files.")
    args = parser.parse_args()

    res = lead_with_correction(json.loads((HERE / "results.json").read_text(encoding="utf-8")))
    report_path = HERE / "report.md"
    theory_path = Path(res["destination"])

    targets = [
        (report_path, render_report(res)),
        (theory_path, render_theory(res)),
    ]

    if args.check:
        mismatches: list[str] = []
        for path, expected in targets:
            if not path.is_file():
                mismatches.append(f"Missing generated file: {path}")
            elif path.read_text(encoding="utf-8") != expected:
                mismatches.append(f"Out-of-sync generated file: {path}")
        if mismatches:
            for m in mismatches:
                print(f"RENDER CHECK FAIL: {m}", file=sys.stderr)
            return 1
        print("RENDER_CHECK_PASS")
        return 0

    for path, content in targets:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        print(f"Wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
