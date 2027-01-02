# Shared survey years and Pacific coda style

T-1314 · 2026-12-31 · @SeiOkami with OpenAI Codex · [#5370](https://github.com/DenisSergeevitch/whales2human/pull/5370) · [Frozen plan](plan.md)

Adding overlap in the same region and calendar year raised mean absolute error on the published non-identity style distances from **0.935291 to 0.951624**. The augmented model improved nine of the 21 clan pairs and worsened 12. Its added coefficient pointed toward smaller style distances in three of seven fits. The forecast missed its prespecified improvement of at least 5%.

The baseline used the original geographic overlap, overlap at the regional level, calendar-year overlap regardless of region, and the number of region-year cells in which each clan was documented. The added feature counted the proportion of source-clan cells also occupied by the other clan, with one vote per cell. Each fit withheld every comparison involving one clan. The two holdouts and both directions contributed equal weight within each pair.

| Comparison | Pairs | Baseline MAE | With shared region-year | Improvement |
| --- | ---: | ---: | ---: | ---: |
| All seven clans | 21 | 0.935291 | 0.951624 | −1.746% |
| Omit FP | 15 | 0.751895 | 0.781230 | −3.901% |
| Omit PALI | 15 | 1.120655 | 1.126964 | −0.563% |
| Omit PO | 15 | 1.050832 | 1.044789 | +0.575% |
| Omit REG | 15 | 1.016745 | 1.044375 | −2.718% |
| Omit RI | 15 | 1.056945 | 1.081872 | −2.358% |
| Omit SH | 15 | 1.187813 | 1.193035 | −0.440% |
| Omit SI | 15 | 0.970125 | 0.976005 | −0.606% |
| Omit Galápagos 1987 from coverage | 21 | 0.929497 | 0.959412 | −3.218% |

The clan deletions refit both models. Their range describes sensitivity to the seven observed clans. Galápagos 1987 is the study's most shared region-year cell, with five documented clans. That sensitivity keeps Figure 4 fixed. The greatest pair-level losses were PALI–RI (1.419832 to 1.512890) and FP–PO (1.366540 to 1.458697). The data cover 73 named clan-region-year cells, 196 contributing region-days, 23 regions and 21 years. Twenty-seven coverage rows lack a clan and were excluded. Nineteen of 21 pairs share a region-year, across 15 distinct shared cells. All 42 directed style comparisons were retained.

## Replay

From the repository root with Python 3.10+ and Git, using the two pinned summary blobs in the [plan](plan.md).

```text
python -I -B -X utf8 experiments/recheck-pacific-style-shared-years/score.py
python -I -B -X utf8 experiments/recheck-pacific-style-shared-years/check.py
```

Expect `PRIMARY MAE=0.935291->0.951624` and `VERDICT missed`. The separate checker enumerates the survey cells from the source summaries, fits a dual ridge system and verifies all 84 primary predictions, 420 deletion predictions and 84 predictions after omitting the most shared cell. The largest discrepancy in errors, predictions and standardized coefficients was below 1e-14. The scorer's constant-feature fixture gave 1.25 for both models. With a planted link and identical static coverage features it gave 0.99048 and 0.03195.

## Scope and credit

A region-year coincidence measures documented survey overlap. It supplies no observations of contact or accurate dates of learning. The acoustic distances and coverage draw on reused Pacific encounters. The missed forecast leaves open whether independently observed exposure predicts later changes in clicking style. [T-1314 parent](../../theories/current/neighbour-style.md) · [Retired forecast](../../theories/failed/pacific-style-shared-years.md)

Credit Antonio Leitão, Maxime Lucas, Simone Poetto and colleagues for the Figure 4 distances, @solucas1 with Claude Code for the plotted-point readings, and Taylor A. Hersh, Shane Gero, Luke Rendell, Maurício Cantor, Lindy Weilgart and the original Pacific teams for S02. The figure is CC BY 4.0. The raw S02 table has no separate verified license. This replay uses the repository's pinned derived coverage and redistributes no source rows. [Leitão et al. 2025](https://doi.org/10.7554/eLife.96362.3) · [S02](../../SOURCES.md#s02-pacific-codas) · [Coverage source register](../galapagos-ocean/extensions/SOURCES.md#pacific)
