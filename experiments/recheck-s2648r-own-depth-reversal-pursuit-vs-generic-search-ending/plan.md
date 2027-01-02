# Does a depth reversal predict a switch from search to pursuit?

2026-12-31 · T-2893 · @SeiOkami with Codex · exploratory reuse

Key: `s2648r-own-depth-reversal-pursuit-vs-generic-search-ending`.

At a completed tag minute during the wearer's regular clicking, does a reversal in minimum depth favor a marked BUZZ within the next minute? A whale steering into a pursuit may shift the mix of search exits toward a buzz. The rival allows the same movement to predict whether any exit happens, with the type of exit determined by earlier sound and dive phase. Both predictions are for annotations assigned to the wearer on its own tag. There is no recipient.

[T-2893](https://github.com/DenisSergeevitch/whales2human/pull/2893) asks how early an animal's own record forecasts its hunt ending. [#5289](https://github.com/DenisSergeevitch/whales2human/pull/5289) tested ascent acceleration before the last regular click using S06/S429C. [#5371](https://github.com/DenisSergeevitch/whales2human/pull/5371) uses the companion's ascent to predict an acoustic transition. [#4963](https://github.com/DenisSergeevitch/whales2human/pull/4963) tests the arrangement of prior search clicks, and [#5348](https://github.com/DenisSergeevitch/whales2human/pull/5348) tests prior search work after a buzz. [#3964](https://github.com/DenisSergeevitch/whales2human/pull/3964) predicts motion from click-rate changes in an ongoing buzz. Watwood, Miller, Johnson, Madsen and Tyack's independent [2006 study of foraging dives](https://www.marinebioacoustics.com/files/2006/Watwood_et_al_2006.pdf) motivates separating regular clicking from buzzes. This test compares the composition of exits after the same whale's completed depth history.

## Inputs and recording groups

S2648R, Burslem, Miller and Isojunno's [OSF g698z](https://doi.org/10.17605/osf.io/g698z) v1, CC BY 4.0. Credit the 3S field and sound audit teams for recordings and annotations. Read the compressed bytes from Git commit `39df4cc25ff3271bc66df2bb73a8aa34e459c36d` and verify SHA-256 before decoding as UTF-8.

| Adaptation | SHA-256 |
| --- | --- |
| [#3107 RC/BUZZ extract](../dc-blackfish-audit/extract/README.md), `experiments/dc-blackfish-audit/extract/s2648r_audit_rc_buzz.csv.gz` | `68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d` |
| [#3847 minutes](../../theories/current/norway-heading.md), `experiments/tagged-course/norway/headings.csv.gz` | `40861bc52ad8806c68e23821bbb3bee837b227b464123b85f6d0d28b3433759b` |

Use the six groups from [#4646](../brief-chase-transition/plan.md). A group includes overnight continuations and all alternate views from S429C, S101B, S299R, S148M, S160W and the field reports where present. The 2019 deployments 244a and 245a are one group. Known duplicate wearer cases outside the named tags, unmatched views such as 241b, and failed pressure on 255d are excluded. The compass fields and S160W buzz proxies are unused. Use the native UTC alignment from the published extracts, with no cross-tag time alignment or deployment start correction.

| Deployment day UTC | Tags | Prefix opportunities before one-per-train selection | With latest reversal |
| --- | --- | ---: | ---: |
| 2005-07-18 | sw05_199a/b/c | 516 | 137 |
| 2017-07-01 | sw17_182a/b | 475 | 187 |
| 2017-07-05 | sw17_186a/b | 478 | 75 |
| 2019-09-01 | sw19_244a/245a | 727 | 174 |
| 2019-09-12 | sw19_255b/c | 285 | 40 |
| 2019-09-16 | sw19_259a/b | 404 | 115 |

Prefix-only checks counted rows with a minute-table row at issue. Earlier published forecasts from these deployments were seen. No new target classes, losses or final eligible counts were calculated before this plan. There is no reserved sample. Dates may share an individual.

## Opportunities and outcomes

1. Use integer milliseconds. Parse ISO minute starts as UTC. Round epoch seconds, marker `GMTtime` seconds and `duration` seconds separately with Python `round(float_seconds * 1000)`, ties to even. Add rounded marker start and duration to get its end. On any named tag, a missing or invalid start in a used table invalidates that tag. A marker with a valid start and an invalid or nonpositive rounded duration invalidates that tag from that start onward, with a horizon ending at the invalid start allowed. An exact duplicate start in the minute table is an unusable minute. Drop colliding marker duplicates with the same tag, label, rounded start and end, retaining the first data row as locator. Union touching and overlapping intervals within each label. For a union locator use its earliest start, then lowest source row at that start. RC and BUZZ unions remain separate. A missing minute depth is ineligible for depth history.
2. Derive candidate issue times from the end of each minute whose start is unique. Let `t` be issue and `h=t+60000`. Require exactly one minute row at each of `t-300000,t-240000,t-180000,t-120000,t-60000`, with finite `least_depth_m` at least 100 in all five. Use the half-open intervals these rows describe. At `t` the wearer's RC union must have started at or before `t-15000` and cover every instant up to but excluding `t`. Reject an active BUZZ union with start before `t` and end after `t`. A BUZZ starting at `t` is a future mark. Let `z1,...,z5` be the five ordered depths. Latest reversal means `(z5-z4)*(z4-z3)<0`; stale reversal means `(z3-z2)*(z2-z1)<0`. Ties are not reversals. Larger depth is down. Report deep-to-shallow and shallow-to-deep changes separately without fitting separate coefficients.
3. Take the **first** eligible prefix per tag and RC union, in time order. Do this before reading a target, requiring the minute row at `t`, or consulting any invalid marker start at or after `t`. If coverage fails, keep the excluded locator and never substitute another issue for that union. All target windows are half-open 60 s intervals on the tag's minute grid, so consecutive windows on one tag do not share time. Simultaneous tags and successive issues in one group stay in one fold.
4. Require a unique minute row at `t` to document archive time support for `[t,h)`. Censor if the earliest invalid-duration marker start on the tag is before `h`. Let `e` be the end of the current RC union, and `b` the first BUZZ union start in `[t,h)`, or infinity if none. Mark **BUZZ transition** when `b<h` and `b<=e+1000`, including BUZZ onset while RC still runs. Otherwise mark **other RC end** when `e<h` and `e+1000<h`. A remaining case with `e<h` is censored because the one-second grace cannot be fully observed. Mark all remaining cases **continuation**. Equality at one second qualifies as a transition if the onset is still inside the half-open window. An RC end exactly at `h` alone is a continuation. A BUZZ exactly at `h` is outside the forecast. A later BUZZ after a fully observed other end belongs to a subsequent transition. No labels consult marks after `h`. Report how often a BUZZ transition is supported by overlap or an onset after RC ends. The outcome measures the first in-window exit from the prior search state and can include an undetected or unrelated mark.
5. Define a timing stress on the nominal held predictions. Omit rows with a BUZZ start within 1000 ms inclusive of `t` or `h`, an anchor RC end within 1000 ms inclusive of `t` or `h`, or a BUZZ start in `[t,h)` within 1000 ms inclusive of `e`. The boundary check may inspect marks outside the horizon only to flag sensitivity. This deletion does not rematch opportunities, refit predictions or replace the primary score.

## Forecasts

The common predictors are:

- `z5`, the latest depth, and `z5-z4`, its latest one-minute difference.
- `log1p` of the consecutive number of unique completed minutes with finite minimum depth at least 100 m, counting backward from the latest minute until the first failure. Also the largest of those recorded minimum depths minus `z5`. These are past-only depth phase proxies.
- `log1p` of the ongoing RC union age in seconds, the total seconds of RC union clipped to `[t-60000,t)`, and `log1p` of seconds since the latest BUZZ union ended, capped at 600 s before transformation with 600 for no such mark. Count a completed BUZZ ending at `t` in the history if it began before `t`. Count BUZZ union starts in `[t-300000,t)`.
- Whether the latest completed minute is Baseline and whether it has a sonar flag of `yes`. Baseline can have sonar marks. Use the record as given and also score the fixed held predictions on the subset with all five completed minutes Baseline and each sonar flag `no`; this does not establish sonar absence.

Fit two ridge logistic regressions in each leave-one-group-out training set. The first estimates `q=P(BUZZ transition or other RC end)` on all training cases. The second estimates `r=P(BUZZ transition | exit)` on training exits only. Forecast `(q*r, q*(1-r), 1-q)` in the order above. For each fit, weight a row by `N/(G*n_g)` where `N` is its training set size, `G` is the number of represented training groups and `n_g` is that group's fit rows. Standardize every predictor by its weighted training mean and population SD, dropping only zero-variance columns. Minimize the weighted sum of binary logistic losses plus one half the sum of squared slopes. The intercept is unpenalized. Use stable logistic arithmetic and require the maximum absolute gradient below `1e-7`; otherwise record numerical failure. A fold with only one class in either of the two fitted samples is unscorable under all models.

| Model | Exit model q | Composition model r |
| --- | --- | --- |
| Phase and sound | Common predictors | Common predictors |
| Generic exit rival | Common predictors plus latest reversal | Common predictors |
| Pursuit-specific | Common predictors plus latest reversal | Common predictors plus latest reversal |
| Stale composition | Common predictors plus latest reversal | Common predictors plus stale reversal |

All four use identical decisions and acoustic annotations. Holding q fixed across the last three models makes their differences depend on how they distribute exit probability. A sequence of successive differences `+20,-20` is a reversal with the same latest slope as `-20,-20`; the current depth and phase determine whether an empirical comparison is available. A zero step produces no reversal. The proposed cue assigns the same value to two monotonic histories with identical baseline predictors. Before real scores, check the scoring formulas on an admissible constructed pair where q is unchanged but r differs, and another where both predictions agree. Keep those checks separate from archive results.

## Decision and verification

A scored group needs at least 30 resolved rows, including at least eight latest reversals. Require at least five such groups and, pooled over all scored groups, at least ten exits of each type under each nominal reversal state. Retain all scorable groups if these gates pass. Define loss as the sum of three squared probability errors, averaged by case within group then equally across groups. For the primary contrast report generic loss minus pursuit-specific loss. Also report all model losses, type-specific Brier components, the fitted reversal slopes in each fold, all case-level forecast differences and which classes account for them. Conditional on the fitted held predictions and groups, form a 95% percentile interval for each model and paired difference by enumerating all ordered group bootstrap draws of the original group count with replacement, with linear interpolation at the quantiles. Recalculate the group means omitting each group one at a time while retaining fixed held predictions. The bootstrap does not incorporate refitting or population representativeness. The group folds share training data.

Report inconclusive if support fails. With support, call a pursuit-specific candidate only when the primary gain is at least 0.002 Brier points, its paired 95% lower endpoint is greater than zero, the model beats both the phase-and-sound and stale models, and the latest reversal slope in the composition model is positive in at least five folds. Require positive primary gain on each single-group omission, on the timing stress and on the quiet-prefix subset. Each stress must have at least three groups with at least one retained exit of each type per group or the guarded result is inconclusive. Other failures leave this fixed forecast unsupported. A miss cannot establish that reversals have no effect. Gain could reflect prey conditions, depth summary or auditors' mark placement. A minute minimum does not resolve true kinematic reversals. No independent tag-wear check, silence, capture, comprehension, translation progress check or causal attribution follows.

Replay with `python -I experiments/recheck-s2648r-own-depth-reversal-pursuit-vs-generic-search-ending/score.py` and `python -I experiments/recheck-s2648r-own-depth-reversal-pursuit-vs-generic-search-ending/check.py`. Independently rebuild union intervals, issue locators, exclusions, outcomes and group weights from the pinned bytes and check paired losses from committed scorer predictions. Preserve private case-level misses and boundary cases.
