# Can shared survey years explain Pacific coda style beyond pooled geography?

T-1314 follow-up · 2026-12-31 · @SeiOkami with OpenAI Codex

[Leitão, Lucas, Poetto et al. (2025)](https://doi.org/10.7554/eLife.96362.3) found that Pacific sperm whale clans with greater geographical overlap had smaller non-identity coda-style distances in Figure 4 (ordinary regression r² = .11, p = .03). They interpreted the relationship as consistent with social learning. [T-1314](../../theories/current/neighbour-style.md) showed that the relationship was weak when the seven clans were the units, and asked whether codas recorded in places near another clan resembled that clan's codas. Here we reuse its 42 Figure 4 distances and ask whether the years in which clans were recorded in the same region help explain those distances after allowing for geography, era and unequal survey coverage. Long-term regional similarities can arise even if the clans were recorded there in different decades.

[#1730](../../theories/current/foreign-accent.md) examined within-clan before/after proximity. [#1742](../../theories/current/near-strangers.md) measured temporary changes in typicality. [#5346](https://github.com/DenisSergeevitch/whales2human/pull/5346) tests identity markers across campaigns. This test compares the published population-level non-identity distances on the same directed pairs under both models. The producing whales are unidentified animals recorded in the source clans. The table has no candidate listener, action, arrival time or response horizon. This is a retrospective prediction of withheld Figure 4 distances from survey-coverage summaries that can include later recordings.

## Inputs and coverage

Read these blobs by Git at `39df4cc25ff3271bc66df2bb73a8aa34e459c36d`. Verify object IDs before parsing.

| Path | Git blob | Use |
| --- | --- | --- |
| `experiments/neighbour_style_points.csv` | `fa36a224bfa83d73470c7aec783d30d001b5a082` | T-1314 readings from Figure 4 by @solucas1 with Claude Code, article CC BY 4.0. Use `first_clan`, `second_clan`, `overlap` and `distance_other_codas`. |
| `experiments/galapagos-ocean/extensions/pacific/coverage.csv` | `bd809103b733c030efb65e76f26f3c0a8e94e9fd` | [S02](../../SOURCES.md#s02-pacific-codas) v2 derived cohort coverage. Use only `region`, `year`, `clan` and `dates`. |

Hersh, Gero, Rendell, Cantor, Weilgart and colleagues collected and classified S02 for [Hersh et al. (2022)](https://doi.org/10.1073/pnas.2201692119). The version-2 raw table has SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`. Its standalone license is unclear. No raw recordings, coda rows or coordinates are needed. The [coverage collector](../galapagos-ocean/extensions/PACIFIC.md) omits 36 year-only rows and one conflicting date/year row. Retain the collector's exact region codes. Full-date coverage and clan assignment reflect archive curation. Missing labels are ineligible. Unknown clock offsets, coda identifier prefixes and 12.5 ms interval quantization are irrelevant to new coverage features because we use exact-year presummarized counts and do not reconstruct intervals. Quantization and curation may still affect the reused Figure 4 distances.

Keep rows with positive `dates`, a nonempty region, a four-digit calendar year and clan in FP, PALI, PO, REG, RI, SH, SI. Each retained region-year-clan key must be unique. Require one Figure 4 row per distinct ordered pair of those clans and finite overlap and distance values. Reject a missing clan, duplicate eligible key or pair, or incomplete pair table. Coverage-only check at proposal: 73 eligible clan-region-year cells on 196 contributing region-days, 23 regions and 21 years. All 21 pairs share a region at some point and 19 share a region-year. Fifteen distinct region-year cells include at least two clans. Days and cells describe survey coverage and are not counts of independent biological groups. The published slope, T-1314's reanalysis and these coverage totals were already known. The models below have not been fitted and use only reused material. No holdout reservation or outreach.

## Measures and models

For clan A, let R(A) be its distinct regions, Y(A) its distinct years, and C(A) its distinct (region, year) cells. Define directional overlap of two sets as the size of their intersection divided by the size of the source set. For each directed pair A→B, fit the following two models to `distance_other_codas`:

- Geography and coverage baseline: published `overlap`, directional R overlap, directional Y overlap, and natural logs of the source and destination cell counts (separate features).
- Same-year region model: the same baseline features plus directional C overlap.

A shared cell counts once per clan regardless of the number of available codas or surveyed dates there. Exposure after controlling for shared geography and separately for shared years should improve the forecast and predict a smaller distance if the temporally specific contact proxy carries information. Both models can include a zero overlap. A zero means no common labelled survey cell in the catalogue at that resolution. It cannot establish separation at sea.

Fit an intercept and ridge regression with penalty 1 on the sum of squared coefficients for standardized features. In each fit, use only training rows to compute feature means and population standard deviations and center and scale all rows with those values. A training-constant feature is set to zero in every row. Minimize summed squared error plus the penalty. The intercept is unpenalized. Use unit weight per directed training row so that each unordered pair has the same total weight. Retain both directional distances as given. Predict without clipping. Coverage for the held-out clan is available in both models.

For each of the seven clans, fit each model on all directed pairs among the other six and predict all 12 directed pairs that touch the omitted clan. Each directed edge now has two out-of-fold losses, one for each possible held-out endpoint. Average the two absolute errors for each directed edge, average the two directions within each unordered pair, then average the 21 equally weighted pairs. The primary score is percentage MAE improvement, 100 times (baseline MAE minus augmented MAE) divided by baseline MAE. If baseline MAE is zero, the relative score is undefined and the gate is inconclusive. Keep the two raw MAEs beside the improvement and report pairwise wins, ties and losses, with absolute error differences of at most 1e-10 counted as ties. Record every fold, direction, pair, prediction, error and coefficient privately for independent recount. No complete row is scored a second time as an independent outcome.

## Decision and uncertainty

A positive result requires all three: primary MAE improves by at least 5%, the added feature's coefficient is negative in at least six of seven primary fits, and the augmented MAE is smaller in every one-clan deletion analysis. For each deletion, remove that clan's incident comparisons and rerun all six remaining holdout fits from scratch, with their common 15 unordered pairs scored as above. Display the min and max of each model's MAE and of the paired improvement across these seven analyses. This is a cluster-level sensitivity range conditional on the reused archive. Seven overlapping clans do not support a precise inferential interval. Do not interpret those fits, the directions, or the pairs as independent draws. If the main improvement is at most zero, the frozen comparison missed. A positive improvement that fails another gate is inconclusive. A miss cannot rule out cultural transmission or establish absence of actual contact.

One observation sensitivity removes the shared region-year cell that contributes the most ordered clan overlaps (number of distinct clans present times one less than that count, then lexicographically smallest region and year for ties). Remove the cell from C for every clan and rebuild R, Y and both coverage features for both models. Keep published overlap and the outcomes fixed, then refit every primary fold. Report undefined if this leaves any clan with no cells. This sensitivity does not change the primary verdict. May also enumerate the aggregate coverage of shared cells without fitting any further models.

Before scoring, check synthetic data with all clans sharing the same cell, where the added constant cannot change predictions. Then use a set of synthetic clans whose directional region and year overlaps agree across pairs with the same published overlap and effort, while cell overlaps differ. Plant smaller distances at higher cell overlap and check that the augmented predictor can improve error. These fixtures only verify behavior of the comparison. No listener response or field-effect size is estimated.

```text
python -I -B -X utf8 experiments/recheck-pacific-style-shared-years/score.py
python -I -B -X utf8 experiments/recheck-pacific-style-shared-years/check.py
```

The second implementation will rebuild geographic and year memberships directly, verify the 42 edge keys and 84 primary predictions, reproduce the weighting and independently solve the ridge fit. A positive gain still leaves same-year environmental context, uneven field effort and earlier unrecorded contact open. Measuring learning directly would require independent observations of encounters and known coda producers before and after contact.
