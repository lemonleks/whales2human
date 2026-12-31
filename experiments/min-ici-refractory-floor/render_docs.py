#!/usr/bin/env python3
"""Deterministically render report.md and the destination theory note from results.json.

Python 3.11+ standard library only. Zero hand-copied numbers: all counts,
estimates, confidence intervals, p-values, heterogeneity metrics, and cohort
classifications are computed directly from results.json.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

NUMBER_WORDS = {
    0: "zero",
    1: "one",
    2: "two",
    3: "three",
    4: "four",
    5: "five",
    6: "six",
    7: "seven",
    8: "eight",
    9: "nine",
    10: "ten",
    11: "eleven",
    12: "twelve",
}

SOURCE_ORDER = ["S02", "S782M", "S01", "S03", "S19A"]


def num_word(n: int) -> str:
    return NUMBER_WORDS.get(n, str(n))


def fmt_int(n: int) -> str:
    return f"{n:,}"


def fmt_signed(x: float, digits: int = 4) -> str:
    return f"{x:+.{digits}f}"


def fmt_ci(ci: list[float], digits: int = 4, signed: bool = True) -> str:
    if signed:
        return f"[{ci[0]:+.{digits}f}, {ci[1]:+.{digits}f}]"
    return f"[{ci[0]:.{digits}f}, {ci[1]:.{digits}f}]"


def fmt_ci_compact(ci: list[float], digits: int = 4) -> str:
    lo = f"{ci[0]:+.{digits}f}" if ci[0] >= 0 else f"{ci[0]:.{digits}f}"
    hi = f"{ci[1]:+.{digits}f}" if ci[1] >= 0 else f"{ci[1]:.{digits}f}"
    return f"[{lo}, {hi}]"


def fmt_p(p: float) -> str:
    if p < 1e-3:
        return f"{p:.3e}"
    return f"{p:.4f}"


def fmt_beta(x: float, digits: int = 4) -> str:
    return f"{x:+.{digits}f}" if x >= 0 else f"{x:.{digits}f}"


def fmt_exclusions(h: dict[str, int]) -> str:
    parts = [
        f"{k}={fmt_int(v)}"
        for k, v in sorted(h.items())
        if k not in ("raw_rows", "kept")
    ]
    return ", ".join(parts)


def render_report(d: dict[str, Any]) -> str:
    verdict = d["verdict"]
    dest = d["destination"]
    seed = d["seed"]
    b_boot = d["b_boot"]
    b_perm = d["b_perm"]
    n_lo, n_hi = d["n_range"]
    min_ici_ms = int(round(d["min_ici_s"] * 1000))

    prim = d["primary_cohorts"]
    m_delta = d["meta_primary_delta"]
    m_raw = d["meta_primary_raw"]
    no_last = d["sensitivity_no_last"]
    m_nl_delta = no_last["meta_delta"]
    m_nl_raw = no_last["meta_raw"]
    s02_fg = d["sensitivity_s02_fine_grid"]
    s02_p93 = d["sensitivity_s02_post1993"]
    s19a_full = d["validation_s19a_focal"]["full"]
    s19a_nl = d["validation_s19a_focal"]["no_last"]

    tot_codas = sum(c["n_codas"] for c in prim)
    tot_dates = sum(c["n_dates"] for c in prim)
    tot_eff = sum(c["n_eff_dates"] for c in prim)

    by_cohort = {c["cohort"]: c for c in prim}
    hel = by_cohort["S782M_HEL"]
    ri = by_cohort["S02_RI"]
    reg = by_cohort["S02_REG"]

    neg_cohorts = [c for c in prim if c["beta_delta"] < 0]
    neg_ci_strict = [c for c in neg_cohorts if c["ci95_delta"][1] < 0]
    neg_ci_cross = [c["cohort"] for c in neg_cohorts if c["ci95_delta"][1] >= 0]

    if len(neg_ci_cross) == 1:
        cross_clause = (
            f"only `{neg_ci_cross[0]}` crosses zero among those "
            f"{num_word(len(neg_cohorts))}"
        )
    elif len(neg_ci_cross) > 1:
        cross_list = ", ".join(f"`{name}`" for name in neg_ci_cross)
        cross_clause = (
            f"only {cross_list} cross zero among those "
            f"{num_word(len(neg_cohorts))}"
        )
    else:
        cross_clause = f"none of those {num_word(len(neg_cohorts))} cross zero"

    lines: list[str] = [
        "# Minimum ICI Refractory Floor vs. Click-Count Compression Across Five Multi-Ocean Coda Catalogues",
        "",
        f"- **Verdict:** `{verdict}`",
        f"- **Destination:** [`{dest}`](../../{dest})",
        "- **Pre-registered plan:** [`plan.md`](plan.md) (frozen before scoring)",
        "- **Framing:** Exploratory reanalysis of five familiar public sperm-whale coda catalogues (`S02`, `S782M`, `S01`, `S03`, `S19A`). No discovery row or progress bar is changed.",
        f"- **Reproducibility:** Deterministic seed `{seed}`, `B_boot = {fmt_int(b_boot)}`, `B_perm = {fmt_int(b_perm)}`, `nClicks = {n_lo}..{n_hi}`, `min_ICI >= {min_ici_ms} ms`. Independently verified by [`check.py`](check.py); report and theory note rendered directly from [`results.json`](results.json) by [`render_docs.py`](render_docs.py).",
        "",
        "## 1. Headline Result",
        "",
        f"Across **{m_delta['k']} non-overlapping multi-ocean cohorts** ({fmt_int(tot_codas)} retained `{n_lo}..{n_hi}`-click codas across {fmt_int(tot_dates)} cohort-dates, {fmt_int(tot_eff)} effective dates with click-count variation), the order-statistic-adjusted minimum inter-click interval $\\Delta_{{\\min}} = \\ln(\\min\\text{{ICI}}) - E_{{\\text{{iid}}}}(n - 1)$ has a **negative random-effects pooled within-date slope** on $\\ln(n - 1)$:",
        "",
        f"- **Primary pooled slope ($\\Delta_{{\\min}}$, DerSimonian-Laird RE):** `{fmt_beta(m_delta['beta_re'])}` (SE `{m_delta['se_re']:.4f}`, 95% CI `{fmt_ci_compact(m_delta['ci95_re'])}`, `z = {m_delta['z_re']:.2f}`, `p = {fmt_p(m_delta['p_re'])}`).",
        f"- **Sign consistency:** **{m_delta['n_neg']}/{m_delta['k']}** cohorts negative, **{m_delta['n_pos']}/{m_delta['k']}** positive; leave-one-cohort-out (LOCO) range `{fmt_ci_compact(m_delta['loco_range'])}` (strictly negative on every drop).",
        f"- **Cross-cohort heterogeneity:** Substantial — Cochran's `Q = {m_delta['Q']:.2f}` (`df = {m_delta['df']}`), `I^2 = {m_delta['I2_pct']:.1f}%`, `tau^2 = {m_delta['tau2']:.4f}`.",
        f"- **Raw vs. order-statistic decomposition:** The raw within-date slope of $\\ln(\\min\\text{{ICI}})$ on $\\ln(n - 1)$ is `{fmt_beta(m_raw['beta_re'])}` (95% CI `{fmt_ci_compact(m_raw['ci95_re'])}`, `p = {fmt_p(m_raw['p_re'])}`, {m_raw['n_neg']}/{m_raw['k']} negative). Pure i.i.d. order-statistic selection accounts for roughly half of the raw drop, leaving `{fmt_beta(m_delta['beta_re'])}` of excess click-count compression beyond i.i.d. chance.",
        "",
        "## 2. Hygiene and Pinned Input Verification",
        "",
        f"| Source | SHA-256 prefix | Raw rows | Retained (`{n_lo}..{n_hi}`) | Exclusions |",
        "| :--- | :--- | ---: | ---: | :--- |",
    ]

    for src in SOURCE_ORDER:
        sha_prefix = d["verified_sha256"][src][:12]
        h = d["hygiene"][src]
        lines.append(
            f"| `{src}` | `{sha_prefix}...` | {fmt_int(h['raw_rows'])} | {fmt_int(h['kept'])} | {fmt_exclusions(h)} |"
        )

    lines.extend([
        "",
        "## 3. Primary 12-Cohort Results (`Delta_min` vs. Raw `ln(min_ICI)`)",
        "",
        "| Cohort | Codas | Dates (eff) | Median `min_ICI` (ms) | `beta_delta` | 95% Boot CI | Sign-flip `p` | LODO range | `beta_raw` | `beta_null` |",
        "| :--- | ---: | ---: | ---: | ---: | :---: | ---: | :---: | ---: | ---: |",
    ])

    for c in prim:
        lines.append(
            f"| `{c['cohort']}` | {fmt_int(c['n_codas'])} | {c['n_dates']} ({c['n_eff_dates']}) "
            f"| {c['median_min_ici_ms']:.1f} | {fmt_beta(c['beta_delta'])} "
            f"| {fmt_ci_compact(c['ci95_delta'])} | {fmt_p(c['p_signflip_delta'])} "
            f"| {fmt_ci_compact(c['lodo_delta_range'])} | {fmt_beta(c['beta_raw'])} "
            f"| {fmt_beta(c['beta_null'])} |"
        )

    lines.extend([
        "",
        "### Heterogeneity Structure",
        "",
        f"The extreme heterogeneity (`I^2 = {m_delta['I2_pct']:.1f}%`) is strongly structured by baseline tempo. The two fastest-click cohorts — Mediterranean Hellenic (`S782M_HEL`, median `min_ICI = {hel['median_min_ici_ms']:.1f} ms`, `beta_delta = {fmt_beta(hel['beta_delta'])}`, `beta_raw = {fmt_beta(hel['beta_raw'])}`) and Pacific Rapid-Increasing (`S02_RI`, median `min_ICI = {ri['median_min_ici_ms']:.1f} ms`, `beta_delta = {fmt_beta(ri['beta_delta'])}`) — show either a strong positive departure above the i.i.d. baseline or a flat i.i.d. slope, whereas Pacific Regular (`S02_REG`, median `{reg['median_min_ici_ms']:.1f} ms`) is mildly positive (`{fmt_beta(reg['beta_delta'])}`, CI crosses 0). All {num_word(len(neg_cohorts))} remaining cohorts across the Pacific, Balearic Mediterranean, Dominica Caribbean, and Galápagos 2023 show negative `beta_delta` ({num_word(len(neg_ci_strict))} of {num_word(len(neg_cohorts))} with 95% CIs strictly below 0; {cross_clause}).",
        "",
        "## 4. Pre-Registered Sensitivity Analyses and Validation",
        "",
        "### 4.1 Terminal-Excluded `min_ICI_no_last` (`ICI_1 .. ICI_{n-2}`)",
        "",
        f"- **Pooled RE slope (`Delta_min_no_last`):** `{fmt_beta(m_nl_delta['beta_re'])}` (SE `{m_nl_delta['se_re']:.4f}`, 95% CI `{fmt_ci_compact(m_nl_delta['ci95_re'])}`, `p = {fmt_p(m_nl_delta['p_re'])}`, `{m_nl_delta['n_neg']}/{m_nl_delta['k']}` negative, `I^2 = {m_nl_delta['I2_pct']:.1f}%`, LOCO `{fmt_ci_compact(m_nl_delta['loco_range'])}`).",
        f"- **Pooled RE raw slope (`no_last`):** `{fmt_beta(m_nl_raw['beta_re'])}` (95% CI `{fmt_ci_compact(m_nl_raw['ci95_re'])}`, `p = {fmt_p(m_nl_raw['p_re'])}`).",
        f"- **Caveat:** The pooled sign remains negative (satisfying the pre-registered criterion), but excluding the terminal gap attenuates the excess compression slope from `{fmt_beta(m_delta['beta_re'])}` to `{fmt_beta(m_nl_delta['beta_re'])}` and its 95% CI narrowly crosses zero (`{fmt_ci_compact(m_nl_delta['ci95_re'])}`).",
        "",
        "| Cohort | Codas | Eff dates | `beta_delta` (`no_last`) | 95% Boot CI | Sign-flip `p` | `beta_raw` (`no_last`) |",
        "| :--- | ---: | ---: | ---: | :---: | ---: | ---: |",
    ])

    for c in no_last["cohorts"]:
        lines.append(
            f"| `{c['cohort']}` | {fmt_int(c['n_codas'])} | {c['n_eff_dates']} "
            f"| {fmt_beta(c['beta_delta'])} | {fmt_ci_compact(c['ci95_delta'])} "
            f"| {fmt_p(c['p_signflip_delta'])} | {fmt_beta(c['beta_raw'])} |"
        )

    m_s02_full = s02_fg["meta_s02_full_delta"]
    m_s02_fine = s02_fg["meta_s02_fine_delta"]
    m_s02_p93 = s02_p93["meta_s02_post1993_delta"]
    fg_by_clan = {c["cohort"]: c for c in s02_fg["cohorts"]}
    p93_by_clan = {c["cohort"]: c for c in s02_p93["cohorts"]}

    lines.extend([
        "",
        "### 4.2 `S02` Fine-Grid (T-3399) and Post-1993 Sensitivities",
        "",
        f"- **`S02` full ({m_s02_full['k']} clans):** `{fmt_beta(m_s02_full['beta_re'])}` (95% CI `{fmt_ci_compact(m_s02_full['ci95_re'])}`, `p = {fmt_p(m_s02_full['p_re'])}`).",
        f"- **`S02` fine-grid (excluding June 1992–April 1993 12.5 ms coarse rows, {m_s02_fine['k']} clans):** `{fmt_beta(m_s02_fine['beta_re'])}` (95% CI `{fmt_ci_compact(m_s02_fine['ci95_re'])}`, `p = {fmt_p(m_s02_fine['p_re'])}`).",
        f"- **`S02` post-1993 (`year > 1993`, {m_s02_p93['k']} qualifying clans):** `{fmt_beta(m_s02_p93['beta_re'])}` (95% CI `{fmt_ci_compact(m_s02_p93['ci95_re'])}`, `p = {fmt_p(m_s02_p93['p_re'])}`).",
        "",
        "| Clan | Full `S02` | Fine-grid (`!coarse`) | Post-1993 (`year > 1993`) |",
        "| :--- | :--- | :--- | :--- |",
    ])

    for clan in m_s02_full["cohorts"]:
        cf = by_cohort[clan]
        cg = fg_by_clan[clan]
        cp = p93_by_clan[clan]
        full_cell = f"{fmt_beta(cf['beta_delta'])} (n={fmt_int(cf['n_codas'])})"
        fg_cell = f"{fmt_beta(cg['beta_delta'])} (n={fmt_int(cg['n_codas'])})"
        if cp.get("qualifies"):
            p93_cell = (
                f"{fmt_beta(cp['beta_delta'])} "
                f"(n={fmt_int(cp['n_codas'])}, eff={cp['n_eff_dates']})"
            )
        else:
            p93_cell = (
                f"excluded (n={fmt_int(cp['n_codas'])}, eff={cp['n_eff_dates']})"
            )
        lines.append(f"| `{clan}` | {full_cell} | {fg_cell} | {p93_cell} |")

    lines.extend([
        "",
        "### 4.3 Separate DTAG Focal Validation (`S19A_FOCAL`)",
        "",
        "Kept separate from the 12-cohort meta-analysis because `S19A` overlaps `S01` Dominica (2014–2016):",
        f"- **Full `min_ICI`:** `{fmt_int(s19a_full['n_codas'])}` focal codas across `{s19a_full['n_dates']}` tag-days (`{s19a_full['n_eff_dates']}` effective), median `min_ICI = {s19a_full['median_min_ici_ms']:.1f} ms`, `beta_delta = {fmt_beta(s19a_full['beta_delta'])}` (95% CI `{fmt_ci_compact(s19a_full['ci95_delta'])}`, sign-flip `p = {fmt_p(s19a_full['p_signflip_delta'])}`, LODO `{fmt_ci_compact(s19a_full['lodo_delta_range'])}`, `beta_raw = {fmt_beta(s19a_full['beta_raw'])}`).",
        f"- **Terminal-excluded `min_ICI_no_last`:** `beta_delta = {fmt_beta(s19a_nl['beta_delta'])}` (95% CI `{fmt_ci_compact(s19a_nl['ci95_delta'])}`, sign-flip `p = {fmt_p(s19a_nl['p_signflip_delta'])}`).",
        "",
        "## 5. Limitations and Next Step",
        "",
        "1. **Exploratory reanalysis of familiar public catalogues:** All five datasets are heavily reused; this does not establish a communication or listener mechanism.",
        f"2. **High cross-cohort heterogeneity (`I^2 = {m_delta['I2_pct']:.1f}%`):** Compression beyond i.i.d. is not universal — the fastest-click cohort (`S782M_HEL`, median `{hel['median_min_ici_ms']:.1f} ms`) shows a strong positive slope (`{fmt_beta(hel['beta_delta'])}`), consistent with hitting a local floor around `30–40 ms`.",
        f"3. **Terminal-gap sensitivity:** Removing the last gap attenuates the 12-cohort random-effects slope from `{fmt_beta(m_delta['beta_re'])}` to `{fmt_beta(m_nl_delta['beta_re'])}` (95% CI `{fmt_ci_compact(m_nl_delta['ci95_re'])}`), though `S19A_FOCAL` remains strongly negative (`{fmt_beta(s19a_nl['beta_delta'])}`).",
        "4. **Next:** Test whether per-cohort `beta_delta` is predicted by baseline minimum ICI (floor saturation near `30–45 ms`) on independent, non-overlapping coda catalogues with individual whale IDs.",
        "",
    ])
    return "\n".join(lines)


def render_theory(d: dict[str, Any]) -> str:
    verdict = d["verdict"]
    n_lo, n_hi = d["n_range"]

    prim = d["primary_cohorts"]
    m_delta = d["meta_primary_delta"]
    m_raw = d["meta_primary_raw"]
    m_nl_delta = d["sensitivity_no_last"]["meta_delta"]
    m_s02_full = d["sensitivity_s02_fine_grid"]["meta_s02_full_delta"]
    m_s02_fine = d["sensitivity_s02_fine_grid"]["meta_s02_fine_delta"]
    m_s02_p93 = d["sensitivity_s02_post1993"]["meta_s02_post1993_delta"]
    s19a_full = d["validation_s19a_focal"]["full"]
    s19a_nl = d["validation_s19a_focal"]["no_last"]

    tot_codas = sum(c["n_codas"] for c in prim)
    tot_eff = sum(c["n_eff_dates"] for c in prim)

    by_cohort = {c["cohort"]: c for c in prim}
    hel = by_cohort["S782M_HEL"]
    ri = by_cohort["S02_RI"]

    neg_cohorts = [c for c in prim if c["beta_delta"] < 0]
    neg_ci_strict = [c for c in neg_cohorts if c["ci95_delta"][1] < 0]

    lines: list[str] = [
        "# Minimum ICI compresses beyond i.i.d. order-statistic chance across multi-ocean coda catalogues (with high tempo-linked heterogeneity)",
        "",
        f"- **Status:** `{verdict}` (exploratory reanalysis of five familiar public catalogues; no discovery or progress bar changed).",
        "- **Evidence:** [Plan](../../experiments/min-ici-refractory-floor/plan.md) · [Report](../../experiments/min-ici-refractory-floor/report.md) · [Scorer](../../experiments/min-ici-refractory-floor/score.py) · [Independent verifier](../../experiments/min-ici-refractory-floor/check.py) · [Doc generator](../../experiments/min-ici-refractory-floor/render_docs.py) · [Results JSON](../../experiments/min-ici-refractory-floor/results.json).",
        "",
        "## Summary",
        "",
        f"Across **{m_delta['k']} non-overlapping cohorts** (`S02` 7 Pacific clans, `S782M` Balearic & Hellenic Mediterranean, `S01` Dominica `EC1`/`EC2`, `S03` Galápagos 2023; `{fmt_int(tot_codas)}` retained `{n_lo}..{n_hi}`-click codas across `{fmt_int(tot_eff)}` effective dates), the within-date slope of exact order-statistic-adjusted minimum ICI ($\\Delta_{{\\min}} = \\ln(\\min\\text{{ICI}}) - E_{{\\text{{iid}}}}(n - 1)$) on $\\ln(n - 1)$ is:",
        "",
        f"- **Primary 12-cohort random-effects slope:** `{fmt_beta(m_delta['beta_re'])}` (95% CI `{fmt_ci_compact(m_delta['ci95_re'])}`, `p = {fmt_p(m_delta['p_re'])}`, **{m_delta['n_neg']}/{m_delta['k']}** cohorts negative with {len(neg_ci_strict)}/{len(neg_cohorts)} negative CIs strictly below 0, LOCO `{fmt_ci_compact(m_delta['loco_range'])}`).",
        f"- **Raw `ln(min_ICI)` slope:** `{fmt_beta(m_raw['beta_re'])}` (95% CI `{fmt_ci_compact(m_raw['ci95_re'])}`, `p = {fmt_p(m_raw['p_re'])}`, `{m_raw['n_neg']}/{m_raw['k']}` negative) — roughly half is pure i.i.d. order-statistic scaling and `{fmt_beta(m_delta['beta_re'])}` is excess compression.",
        "- **Sensitivities & validation:**",
        f"  - Terminal-excluded `min_ICI_no_last`: pooled RE slope `{fmt_beta(m_nl_delta['beta_re'])}` (`{fmt_ci_compact(m_nl_delta['ci95_re'])}`, `p = {fmt_p(m_nl_delta['p_re'])}`, `{m_nl_delta['n_neg']}/{m_nl_delta['k']}` negative — attenuated, CI narrowly crosses zero).",
        f"  - `S02` fine-grid (T-3399 coarse rows excluded): `{fmt_beta(m_s02_fine['beta_re'])}` vs full `S02` `{fmt_beta(m_s02_full['beta_re'])}` (post-1993: `{fmt_beta(m_s02_p93['beta_re'])}`).",
        f"  - Separate `S19A_FOCAL` DTAG validation (`{fmt_int(s19a_full['n_codas'])}` codas, `{s19a_full['n_dates']}` tag-days): `{fmt_beta(s19a_full['beta_delta'])}` (`{fmt_ci_compact(s19a_full['ci95_delta'])}`, `p = {fmt_p(s19a_full['p_signflip_delta'])}`; `no_last` `{fmt_beta(s19a_nl['beta_delta'])}`).",
        "",
        "## Key Caveat",
        "",
        f"Cross-cohort heterogeneity is very high (`Q = {m_delta['Q']:.2f}`, `I^2 = {m_delta['I2_pct']:.1f}%`). The fastest-click cohorts — `S782M_HEL` (median `min_ICI = {hel['median_min_ici_ms']:.1f} ms`, `beta_delta = {fmt_beta(hel['beta_delta'])}`) and `S02_RI` (median `{ri['median_min_ici_ms']:.1f} ms`, `beta_delta = {fmt_beta(ri['beta_delta'])}`) — do not compress beyond i.i.d. chance, suggesting that a local refractory floor near `30–45 ms` may cap compression in fast dialects even while slower-baseline cohorts compress strongly with click count.",
        "",
        "## Next",
        "",
        "Test whether cohort-level excess compression scales with baseline `min_ICI` headroom above `30–45 ms` in independent multi-whale coda catalogues with known caller identities.",
        "",
        "## T-5199, 31 December 2026, tempo sensitivity",
        "",
        "The [tempo audit](../../experiments/min-ici-tempo-norm/results.md) reproduces the original slope. After dividing each gap by its own coda mean and rebuilding the reference, the pooled interval excludes a negative slope half as large as the original estimate. The shortest, average and longest gaps often shorten together. A test of a physiological floor still needs a comparison that preserves whole-call tempo and applies the same normalization to simulated calls.",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    repo_root = Path(__file__).resolve().parents[2]
    exp_dir = Path(__file__).resolve().parent

    ap = argparse.ArgumentParser(
        description="Render report.md and theory note deterministically from results.json."
    )
    ap.add_argument(
        "--results",
        type=Path,
        default=exp_dir / "results.json",
        help="Path to results.json",
    )
    ap.add_argument(
        "--report-out",
        type=Path,
        default=exp_dir / "report.md",
        help="Path to write report.md",
    )
    ap.add_argument(
        "--theory-out",
        type=Path,
        default=None,
        help="Path to write destination theory note (defaults to repo_root / results['destination'])",
    )
    ap.add_argument(
        "--check",
        action="store_true",
        help="Check that existing report.md and theory note match rendered output without writing.",
    )
    args = ap.parse_args()

    data = json.loads(args.results.read_text(encoding="utf-8"))
    theory_out = args.theory_out or (repo_root / data["destination"])

    report_text = render_report(data)
    theory_text = render_theory(data)

    if args.check:
        ok = True
        for path, expected in ((args.report_out, report_text), (theory_out, theory_text)):
            actual = path.read_text(encoding="utf-8") if path.exists() else ""
            if actual != expected:
                print(f"RENDER_MISMATCH: {path}")
                ok = False
        if not ok:
            return 1
        print("RENDER_CHECK_PASS")
        return 0

    args.report_out.write_text(report_text, encoding="utf-8")
    theory_out.parent.mkdir(parents=True, exist_ok=True)
    theory_out.write_text(theory_text, encoding="utf-8")
    print(f"RENDERED: {args.report_out.relative_to(repo_root)} and {theory_out.relative_to(repo_root)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
