# T-1752 · Does one role follow a change in another role’s click count?

2026-12-29 · @SeiOkami with Codex · exploratory reuse · `s01-signed-partner-count-change-beyond-latest-count`

If A adds clicks relative to its previous coda, the next marked coda is more likely to be a longer coda from B. A decrease predicts the opposite. The rival is B’s own persistence and recent repertoire, local activity and copying A’s latest count. [#1752](https://github.com/DenisSergeevitch/whales2human/pull/1752) and [#2595](https://github.com/DenisSergeevitch/whales2human/pull/2595) align overlapping changes of type, regardless of which change had finished first. [#3928](https://github.com/DenisSergeevitch/whales2human/pull/3928) changes recording viewpoint. [#4912](https://github.com/DenisSergeevitch/whales2human/pull/4912) and [#4240](https://github.com/DenisSergeevitch/whales2human/pull/4240) test copying a recent count. Here A’s latest count is already in the rival and the increment tests its directional history.

**Data.** Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas, Project CETI and DSWP [S01](../../SOURCES.md#s01-dominica-dialogues), dialogue CSV revision `7228c8eed2cc27ddd23b74c51aeccec9d762389e`, SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`. The matching [Zenodo release](https://doi.org/10.5281/zenodo.10817697) is CC BY 4.0. Publish code and aggregates only. Use the single views from [#3936](https://github.com/DenisSergeevitch/whales2human/pull/3936) below. Dates are already spent and may share animals. Omit sw106a ([tag-off](https://github.com/DenisSergeevitch/whales2human/pull/4389)) and sw061b (role resets).

| Date | Tag | Date | Tag |
| --- | --- | --- | --- |
| 2014-04-24 | sw114b | 2015-04-01 | sw091a |
| 2014-04-29 | sw119a | 2015-04-07 | sw097a |
| 2015-03-19 | sw078a | 2015-04-10 | sw100a |
| 2015-03-26 | sw085a | 2016-04-24 | sw115b |
| 2015-03-31 | sw090a | 2016-05-12 | sw133a |
| | | 2016-05-13 | sw134a |

**Issue.** Within full REC sort by TsTo then CSV line. Round seconds to 100 ns, ties to even. Rebuild consecutive marks from positive ICIs up to nClicks. Invalid onset aborts replay. A row qualifies as complete at a cutoff if all its declared clicks are visible, it has at least two, Whale is a positive integer, every gap is ≥15 ms, and its visible interval neither overlaps nor touches any other row’s visible interval. Retain all parseable prefixes for conflict screening. Use recorder-relative time, including for sw133a. B is fixed as label 1. For each complete A (label >1), issue 100 ms after its last mark only if there is no other onset after A starts through issue, inclusive. Take the latest row of A’s label and the latest two of B’s label starting in [A onset−30 s, A onset), requiring all three complete strictly before A’s onset. Never substitute an older row for a disputed one.

**Outcome.** Inspect the first onset strictly after issue within 5 s, inclusive. Y is +1 or −1 for a qualified B count above or below B’s last count and zero for equality, another role, or no listed start. Count these separately. Censor tied, unassigned, incomplete or conflicting first rows; assess completeness using visible marks through the excerpt end. No listed start is a table outcome. Issuance uses neither future identity nor follow-up coverage.

**Forecast.** Fit ridge regression, mean squared error plus .05 times the squared slopes, intercept free. Weight groups equally and rows equally within group. Leave one date group out at a time, combining 31 March and 1 April. Standardize on weighted training data and zero constant features. Baseline predictors are B’s two counts, the mean and fraction equal to its latest count among its complete history rows, counts of all onsets and B onsets in that 30 s, seconds since latest B and A history onsets at issue, A duration, latest A count, its signed and absolute differences from latest B, and absolute change since previous A. Add signed A change with nonnegative slope (use baseline if unconstrained slope is negative). Clip both predictions to [−1,1].

**Decision.** Compare group-balanced MSEs. Report per-group gains and all group omissions without refitting. Rotate signed A changes in issue order (ties by line) within group, REC, A count and absolute change, using 199 uniform circular offsets per stratum across 199 replicate data sets (one offset per stratum per replicate, Python Random seed 261229; lexicographic stratum order). Refit each. Require 80 scores on five groups, 20 nonzero Y and 15 scores on three groups in mixed-sign strata. Below these gates the contrast is unresolved. Otherwise require gain ≥.005, positive after every group omission and strictly larger than the rotation median. A miss retires this rule on these rows. Drop groups with conflicting focal credits (119a and the pooled 090a/091a group) as sensitivity. Check feature invariance to removal of later marks. Count all issuance losses and retain individual misses privately. Movement, hearing and animal identity remain unverified.

Replay with Python 3.11+ and NumPy on one CPU thread. Independently rebuild cases and compare an augmented least-squares fit with the primary solver.

    python -I experiments/s01-partner-count-change/score.py DIALOGUES.csv
    python -I experiments/s01-partner-count-change/check.py DIALOGUES.csv
