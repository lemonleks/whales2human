# More weak hits at the fixed cuts, fewer at equal alarm counts

30 December 2026 · [T-4992](../../theories/current/joint-rescue.md) · @eugeneasib with OpenAI Codex · [Plan before scoring](https://github.com/eugeneasib/whales2human/blob/8fd780ab2a0a0aba00db24b22e32299d2f876ec7/experiments/joint-rescue/noise-budget-plan.md) · [S4992M](../../SOURCES.md#s4992m), project MIT

**The proposed pair failed the 30% target.** On fresh synthetic scenes the noise-scaled classifier and pulse rule (H) found 237 of 16,000 weak target views. The two-classifier control (C) found 153. H lost 17 hits and gained 101. Joint misses fell from 15,847 to 15,763, a relative reduction of **0.530%** (paired 95% interval 0.309% to 0.778%). Both passed the preset alarm caps and covered all windows. Across the 16 cells the smallest change in hits was zero for weak targets and +3 for strong targets. H still missed 998 of 1,000 weak targets at offset 1 in V Double.

**Alarm cost changed the conclusion.** H raised 96 alarms and C raised 25 in 32,000 background views. At the same realized cost of 25, H kept 95 of C's hits, lost 58 and gained seven, giving **102 versus 153**. This second comparison uses the evaluation backgrounds retrospectively, so it cannot set a deployment cutoff. Development showed the same reversal at five alarms. We made no change to the rules after development.

Normalizing the original two classifiers alone reduced hits from 153 to 138 at their frozen cuts and saved three alarms. With global scaling the pulse rule contributed zero weak hits at the joint cutoff. With conditional scaling it added 31 hits beyond the classifier's 206. Running those same components at their own cutoffs gave 284 hits at a cost of 179 alarms. A low overlap by itself does not establish a good trade-off. All four phase-contrast intervals on the check include zero. Poor sensitivity limits the interpretation.

These results reject this setting for the proposed rescue. A different experiment would need a source of information that separates weak pulses from rivals at the high-score end, together with a fresh check of the total alarm cost. The [historical Linux cutoff discrepancy](https://github.com/DenisSergeevitch/whales2human/pull/5116) remains open. This comparison uses Windows throughout.

## Recount at equal cost without the fitted models

31 December 2026 · [Review request](https://github.com/DenisSergeevitch/whales2human/pull/5148#pullrequestreview-6566525027) · [Synthetic score table](noise-tails.txt) · [Reader](noise_tails.py)

Run `python -IB noise_tails.py --show` beside the table with NumPy 2.3.5. The table records both binary64 pair scores for every view meeting or exceeding either original cutoff. Use strict exceedance for decisions. The first line gives C and H cutoffs, 8.598622312751228 and 7.7190410156090765. In the threshold pool, the maximum per cell is ten above each cut and eleven including equality. Raising cuts can never admit an omitted row.

Range endpoints are inclusive. Each N or V scene groups Free and Double (F and D), four offsets and both background and target. Even targets are weak, odd targets strong. Calibration here is the threshold pool only. S means Silent background, kept apart. Each Silent bit in increasing index order marks eligibility without replacement among the first 500 indices. Unlisted eligible views count as negatives for both rules, even for scenes with no listed row.

The reader removes complete groups of equal background scores and takes the largest attainable count shared by C and H. C stays fixed. At five development alarms the H cutoff is 8.779281032010267 and H has 40 weak hits versus 68. At 25 check alarms H must strictly exceed **8.756505762852274**. It keeps 95 of C's hits and gains seven, losing 58. The output lists all 102 surviving weak H keys and both scores.

For the original cuts, the paired relative reduction interval on the check is 0.30887–0.77772%. The reader resamples the complete scene roster by panel and parity with the original 2,000 draws and seed 704, keeping the eight views together. This interval concerns the original comparison, not the retrospective cutoff. After a matching CAL and the original builds, `python -IB noise_tails.py --from-arrays DIR` also verifies the table against the standardized arrays. The table checks the published decision arithmetic only. The original CAL assertion remains in place.

## Why compare the pairs?

[The suggestion by @ivanbaluta](https://github.com/DenisSergeevitch/whales2human/issues/4995#issuecomment-8212223374) compares fixed offsets to a randomized training grid while keeping paired losses and gains. We added two factors. First, use the initial 128 samples to select a quieter or louder reference distribution for each detector. Second, replace the randomized classifier with a fixed four-pulse path rule. This distinguishes a change in score scale from a change in what gets a second vote.

- **C**, the control, combines Variable trained at offset zero (F0) with Variable trained at one random offset per pair (R).
- **N** keeps the two classifiers and scales each by the noise stratum. A lowercase n marks such a component.
- **B** combines F0 with a fixed dynamic-programming score E. That score is also one feature available to Variable. These detectors share inputs.
- **H**, the primary candidate, combines F0 with E using the noise strata.

In every pair the larger standardized score must strictly exceed one cutoff. That cutoff is the highest 11th-ranked score from the 16 calibration cells. This counts an alarm from either detector and collapses duplicates in each window. There were 15,296 quieter and 16,704 louder views in the reference pool. In the separate threshold pool of 32,000 views, C, N, B and H raised 44, 42, 61 and 94 alarms. All 13 rules topped out at 10 per 2,000 in their worst calibration cell. Counting equality would have given 11. The evaluation cap of 1% in each cell includes all backgrounds and a separate check on the weak-pair subset.

Each target is scored once per 256 ms view. Cells across phases and interference conditions reuse the same underlying index. An increase in the number of views is not an increase in independent scenes. There are no independent encounters, dates, callers or recipients in this simulation. It cannot measure alarms per hour or between-window duplicates.

## Frozen check

Each rule faces 16,000 weak and 16,000 strong target views, plus 32,000 background views. Each of the 16 cells contains 1,000 weak targets. The two panels supply 2,000 distinct weak (panel, index) groups in total. Every group contributes eight views. Zero abstentions. The maxima give the worst alarm counts per 2,000 backgrounds and per 1,000 weak-pair backgrounds.

| Rule | Strict cut | Weak hits | Misses | Strong hits | Alarms | Max all / weak | Worst weak hits | Within budget |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| F0 | 7.764256 | 192 | 15808 | 759 | 40 | 8 / 3 | 1 | yes |
| F1 | 7.707633 | 235 | 15765 | 899 | 47 | 8 / 2 | 2 | yes |
| F2 | 8.126612 | 174 | 15826 | 649 | 33 | 7 / 2 | 1 | yes |
| F3 | 8.030405 | 168 | 15832 | 623 | 32 | 6 / 2 | 1 | yes |
| R | 8.598622 | 139 | 15861 | 511 | 20 | 4 / 2 | 0 | yes |
| E | 6.271686 | 62 | 15938 | 142 | 149 | 16 / 8 | 2 | yes |
| F0n | 7.719041 | 206 | 15794 | 801 | 42 | 7 / 3 | 1 | yes |
| Rn | 8.746912 | 124 | 15876 | 458 | 17 | 4 / 2 | 0 | yes |
| En | 6.613900 | 78 | 15922 | 103 | 137 | 15 / 8 | 3 | yes |
| C | 8.598622 | 153 | 15847 | 585 | 25 | 5 / 2 | 1 | yes |
| N | 8.746912 | 138 | 15862 | 522 | 22 | 5 / 2 | 1 | yes |
| B | 7.764256 | 192 | 15808 | 759 | 40 | 8 / 3 | 1 | yes |
| H | 7.719041 | 237 | 15763 | 822 | 96 | 9 / 6 | 2 | yes |

Paired comparisons with C. Loss/gain counts refer to weak hits. Equal-alarm columns describe a retrospective comparison at the largest shared pooled count reachable by raising thresholds. They do not change the frozen decisions.

| Pair | Lost / gained | Strong lost / gained | Alarms lost / gained | Reduction in misses, % (95% interval) | Equal alarms | Lost / gained there |
| --- | --- | --- | --- | --- | ---: | --- |
| N | 18 / 3 | 76 / 13 | 4 / 1 | -0.095 (-0.165 to -0.038) | 22 | 10 / 15 |
| B | 22 / 61 | 67 / 241 | 2 / 17 | 0.246 (0.113 to 0.391) | 25 | 35 / 14 |
| H | 17 / 101 | 58 / 295 | 3 / 74 | 0.530 (0.309 to 0.778) | 25 | 58 / 7 |

At the joint threshold, the left and right columns count weak targets found by each component, including the overlap. In the last two columns, combining the two separately calibrated votes spends a different budget.

| Pair | Left | Right | Both | Neither | Misses at separate cuts | Alarms at separate cuts |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| C | 97 | 139 | 83 | 15847 | 15786 | 42 |
| N | 98 | 124 | 84 | 15862 | 15784 | 43 |
| B | 192 | 0 | 0 | 15808 | 15746 | 189 |
| H | 206 | 31 | 0 | 15763 | 15716 | 179 |

Descriptive 95% intervals conditional on the fitted models and calibration. The last columns count alarms on Silent backgrounds with no replacement. Each qualifying index supplies four views.

| Pair | Miss rate, % | Alarm rate, % | Worst weak recall, % | Silent N | Silent V |
| --- | --- | --- | --- | ---: | ---: |
| C | 98.737 to 99.319 | 0.028 to 0.138 | 0.000 to 0.200 | 0/1236 | 0/1164 |
| N | 98.838 to 99.406 | 0.022 to 0.125 | 0.000 to 0.200 | 0/1236 | 0/1164 |
| B | 98.469 to 99.112 | 0.056 to 0.206 | 0.000 to 0.300 | 0/1236 | 0/1164 |
| H | 98.125 to 98.894 | 0.172 to 0.438 | 0.000 to 0.500 | 2/1236 | 0/1164 |

Matched minus mean mismatched fixed-model recall, averaged over test offsets. In percentage points, N Free 0.042 (-0.233 to 0.342), N Double -0.008 (-0.100 to 0.083), V Free -0.033 (-0.125 to 0.050), V Double 0.058 (-0.008 to 0.150). [All cells, paired changes and component counts](noise-check.txt).

## Development

Each rule faces 8,000 weak and 8,000 strong target views, plus 16,000 background views. Each of the 16 cells contains 500 weak targets. The two panels supply 1,000 distinct weak (panel, index) groups in total. Every group contributes eight views. Zero abstentions. The maxima give the worst alarm counts per 1,000 backgrounds and per 500 weak-pair backgrounds.

| Rule | Strict cut | Weak hits | Misses | Strong hits | Alarms | Max all / weak | Worst weak hits | Within budget |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| F0 | 7.764256 | 92 | 7908 | 390 | 14 | 3 / 1 | 0 | yes |
| F1 | 7.707633 | 113 | 7887 | 427 | 16 | 4 / 2 | 1 | yes |
| F2 | 8.126612 | 82 | 7918 | 300 | 4 | 1 / 1 | 0 | yes |
| F3 | 8.030405 | 87 | 7913 | 308 | 4 | 1 / 1 | 0 | yes |
| R | 8.598622 | 63 | 7937 | 260 | 3 | 1 / 1 | 0 | yes |
| E | 6.271686 | 38 | 7962 | 54 | 57 | 6 / 5 | 0 | yes |
| F0n | 7.719041 | 103 | 7897 | 393 | 15 | 4 / 1 | 0 | yes |
| Rn | 8.746912 | 60 | 7940 | 236 | 2 | 1 / 1 | 0 | yes |
| En | 6.613900 | 36 | 7964 | 56 | 61 | 8 / 5 | 0 | yes |
| C | 8.598622 | 68 | 7932 | 291 | 5 | 1 / 1 | 0 | yes |
| N | 8.746912 | 66 | 7934 | 264 | 4 | 1 / 1 | 0 | yes |
| B | 7.764256 | 92 | 7908 | 390 | 14 | 3 / 1 | 0 | yes |
| H | 7.719041 | 121 | 7879 | 409 | 38 | 5 / 2 | 1 | yes |

Paired comparisons with C. Loss/gain counts refer to weak hits. Equal-alarm columns describe a retrospective comparison at the largest shared pooled count reachable by raising thresholds. They do not change the frozen decisions.

| Pair | Lost / gained | Strong lost / gained | Alarms lost / gained | Reduction in misses, % (95% interval) | Equal alarms | Lost / gained there |
| --- | --- | --- | --- | --- | ---: | --- |
| N | 4 / 2 | 33 / 6 | 1 / 0 | -0.025 (-0.088 to 0.038) | 4 | 3 / 6 |
| B | 8 / 32 | 28 / 127 | 0 / 9 | 0.303 (0.102 to 0.517) | 5 | 14 / 12 |
| H | 4 / 57 | 32 / 150 | 0 / 33 | 0.668 (0.364 to 1.037) | 5 | 33 / 5 |

At the joint threshold, the left and right columns count weak targets found by each component, including the overlap. In the last two columns, combining the two separately calibrated votes spends a different budget.

| Pair | Left | Right | Both | Neither | Misses at separate cuts | Alarms at separate cuts |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| C | 43 | 63 | 38 | 7932 | 7900 | 14 |
| N | 39 | 60 | 33 | 7934 | 7895 | 15 |
| B | 92 | 0 | 0 | 7908 | 7870 | 71 |
| H | 103 | 18 | 0 | 7879 | 7861 | 76 |

Descriptive 95% intervals conditional on the fitted models and calibration. The last columns count alarms on Silent backgrounds with no replacement. Each qualifying index supplies four views.

| Pair | Miss rate, % | Alarm rate, % | Worst weak recall, % | Silent N | Silent V |
| --- | --- | --- | --- | ---: | ---: |
| C | 98.763 to 99.500 | 0.006 to 0.069 | 0.000 to 0.000 | 0/1308 | 0/1208 |
| N | 98.787 to 99.525 | 0.000 to 0.063 | 0.000 to 0.000 | 0/1308 | 0/1208 |
| B | 98.362 to 99.287 | 0.025 to 0.163 | 0.000 to 0.000 | 1/1308 | 0/1208 |
| H | 97.925 to 99.013 | 0.106 to 0.413 | 0.000 to 0.400 | 1/1308 | 0/1208 |

Matched minus mean mismatched fixed-model recall, averaged over test offsets. In percentage points, N Free -0.150 (-0.600 to 0.283), N Double 0.050 (-0.067 to 0.217), V Free -0.117 (-0.283 to 0.017), V Double -0.017 (-0.100 to 0.050). [All cells, paired changes and component counts](noise-dev.txt).

## Reproduction and limits

Use Windows x64, CPython 3.12.16 (15 December 2026), default NumPy dispatch and the [pinned packages and split](noise-budget-plan.md). From this directory use a private writable DIR in place of the example below. The commands shown are for a shell with UTF-8 output redirection.

```sh
python -IB noise_budget.py prepare DIR --jobs 6
python -IB noise_budget.py dev DIR --jobs 6
python -IB noise_recount.py DIR dev > DIR/dev-recount.json
python -IB noise_report.py DIR dev
python -IB noise_budget.py check DIR --jobs 6
python -IB noise_recount.py DIR check > DIR/check-recount.json
python -IB noise_report.py DIR check
```

The three generation commands refit from identical training matrices. From scratch they are computationally expensive. We reused eight training and four calibration feature blocks generated on Windows using the same library versions and CPython 3.12.14. A local launcher checked source hashes and omitted unrelated detector imports. The public driver can generate the features from scratch. It checks all five training input digests at each stage. Preparation also checks the previous score digest on all 4,000 calibration backgrounds per mode and phase. A different build may fail the exact checks. Record that failure before comparing outcomes. We did not open the earlier test in this experiment.

For speed the scoring driver shares the steering transform across its three consumers within one phase. Each worker checks its first computed block against the unmodified calculation. Preparation used cached features and regenerated the waveform prefixes. The previous five-model study used a different calibration rule. Its old test numbers are context only. For a fresh build the block order, scores and versions in [the driver](noise_budget.py) define this calculation.

The [recount](noise_recount.py) starts from the standardized scores. It uses heaps, separate votes, intersections and tie-preserving counts. The [report](noise_report.py) checks every pair's decision digest and margins against that recount. Its intervals use 2,000 resamples of whole indices by panel and strength. Sparse cells can give degenerate intervals. No correction for multiple descriptive comparisons. The frozen primary decision requires a 30% reduction, positive lower bound, sufficient coverage, compliance with all caps, and no loss in any critical cell. A cell with zero sensitivity cannot support robustness.

The score tables round thresholds for display. The programs use full precision. See `frozen.json` in DIR for exact thresholds and calibration counts. In the text tables Lost and New use C as reference except where the header specifies the same model at phase zero. The separate-vote columns use each detector's standalone cut. All rows are generated aggregates. No waveform arrays, trained models or individual observations are distributed. No field or animal response was tested.

## Could a different two-score rule do enough?

30 December 2026 · [Plan for this diagnostic](https://github.com/eugeneasib/whales2human/blob/74410cb3a3c1037cb9fee7ad1f9de0388e2bc6fa/experiments/joint-rescue/noise-bound-plan.md) · [Executable calculation](noise_bound.py)

**On development, even a rule that knew the labels could find at most 652 of 8,000 weak target views under the cell caps.** The 30% target would require 2,448. This is a follow-up after seeing both previous results. It uses only the stored development scores. The earlier frozen comparison above is unchanged.

We let a rule pick **any two** of the nine scores above, separately for every panel, interference condition and offset. A decision can only stay positive as either score increases with the other held fixed. This includes max rules, nonnegative weighted sums, and any increasing staircase with consistent ties. The rule could change in every cell, see the correct labels and discard all strong-target constraints. Only the two alarm caps remained, at most ten per 1,000 backgrounds including at most five per 500 weak-pair backgrounds in each cell. Relaxing the constraints gives a ceiling for any shared monotone pair rule.

| Inputs | At most 5 alarms total | At most 38 total | Cell caps only | Individually feasible upper bound |
| --- | ---: | ---: | ---: | ---: |
| C, F0 and R | 168 | 331 | 484 | 515 |
| N, F0n and Rn | 185 | 333 | 486 | 513 |
| B, F0 and E | 237 | 367 | 563 | 859 |
| H, F0n and En | 241 | 376 | 578 | 876 |
| Any one of 36 pairs per cell | 300 | 441 | 652 | 946 |

Entries count weak hits. Five and 38 are the realized costs of C and H on development. With just the cell caps the last row gives 280 hits in N Free, 161 in N Double, 122 in V Free and 89 in V Double out of 2,000 each. The largest possible relative decrease against C's 7,932 misses is (652 − 68) / 7,932 = **7.36%**. The most permissive rule still misses at least 7,348 views. These maxima are exact for the relaxed finite problem. They are not scores of deployable detectors.

### A short certificate and an exact count

A hit at scores (x, y) forces an alarm on every background with scores at least x and at least y. Discard targets for which this alone exceeds either cap. Even counting all other targets as hits, independently of one another, gives at most 946 after choosing the best pair per cell. That simpler upper bound already excludes 2,448. Different targets can force different alarms, so the last column can overstate the simultaneous optimum.

For the exact count, take the union of upper rectangles rooted at the weak hits of any feasible rule. It keeps all those hits and cannot add alarms. Thus a best rule can be represented by a staircase with corners at feasible target coordinates. Sweep the distinct first coordinates in increasing order. In each slab allow the second threshold to stay fixed or fall. Include the option of accepting nothing. For each threshold and both remaining budgets keep the largest number of hits. The best previous state comes from an equal or stricter threshold after subtracting the slab's two costs. This counts ties together. Finally distribute the pooled budget across cells by maximizing the sum of hits for each total cost.

Run `python -IB noise_bound.py DIR` after the development step. The script checks the score digest, reproduces the four development totals, prints the 16 cells and verifies both axis orders. It checks every budget on 85 small examples by exhaustive enumeration. A separate local recount constructed unions by appending one new rectangle at a time. All 6,336 values (16 cells × 36 pairs × 11 total caps, weak cap five) agreed. A separate scalar count also reproduced the 576 individual bounds.

There is no sampling interval for this finite optimization. Repeated views remain dependent. The result says nothing about a new score, three or more inputs, a nonmonotone classifier, a new sample or field sensitivity. It does show why a different positive weighting of two existing scores cannot meet this particular target on these scenes.

## What if all nine scores can vote?

30 December 2026 · [Plan for the extension](https://github.com/eugeneasib/whales2human/blob/0ccfe9c45e94d490b255768f80928833b1f77a07/experiments/joint-rescue/noise-matching-plan.md) · [Code](noise_matching.py) · [Counts per cell](noise-matching.txt)

**Any deterministic rule that is nondecreasing in all nine existing scores must miss at least 7,045 of the 8,000 development views.** It could recover at most 955, well short of the required 2,448. This upper bound need not be attainable. It allows a different combination in every cell, drops strong-target constraints and keeps the original alarm caps. The largest possible relative decrease against C's 7,932 misses is bounded above by 11.1826% (887 / 7,932, rounded up).

Here is a direct way to check the exclusion. In each cell we matched weak targets to distinct backgrounds scoring at least as high in **every** coordinate. Any hit on such a target forces its matched background to alarm. Matching found 6,924 such pairs across the 16 cells. Even if all 1,076 unmatched targets were found, the ten-alarm cap in each cell permits only 160 further hits. That gives a first upper bound of **1,236**. No independence assumption or tuning is needed.

For a tighter count, allow each background to support up to r assignments. Each target is still used at most once. If M of a cell's 500 targets are assigned, a detector with at most A alarms in that pool can find at most 500 − M + rA targets. For example, in N Free at offset zero, 453 targets were assigned with four slots per background. The ten-alarm cap then permits at most 47 + 40 = 87 hits. Taking the smallest valid bound in each cell over r = 1, 2, 4, 8, 16 and both pools gives the last column below.

| Mode | Weak views | Distinct matches, all backgrounds | First upper bound | Tighter upper bound |
| --- | ---: | ---: | ---: | ---: |
| N Free | 2,000 | 1,582 | 458 | 365 |
| N Double | 2,000 | 1,691 | 349 | 257 |
| V Free | 2,000 | 1,781 | 259 | 185 |
| V Double | 2,000 | 1,870 | 170 | 148 |
| Total | 8,000 | 6,924 | 1,236 | 955 |

The all-background pool allows ten alarms among 1,000 windows, the weak-pair subset five among 500. Multiple slots do not add windows or relax either limit. The calculation uses inclusive comparisons for dominance, including tied coordinates. It does not change the detector's strict alarm thresholds.

Run `python -IB noise_matching.py DIR` after the development step. In the text output the first five match counts use all backgrounds and the next five use the weak-pair subset. The last two columns give the distinct all-background bound and the tightest bound. A separate local maximum-flow calculation with a single vertex per background and capacities on its outgoing edge reproduced all 160 counts. The calculation also checks assignments, exhaustive small cases and agreement with the lower limits implied by the feasible pair optima.

This extension used the same development array after the earlier comparisons were known. It does not retest the final sample. No sampling interval applies to this finite counting argument. The earlier two-score optimum of 652 and this upper bound of 955 do not establish that adding scores helps. A rule using different input information or a nonmonotone response falls outside the exclusion.

## Does allowing reversals help?

We [specified a single comparison](https://github.com/eugeneasib/whales2human/blob/ace8a489bb4d8a7ca84a487687e907d485b0e80e/experiments/joint-rescue/noise-fusion-plan.md) after seeing the earlier results. Could a high score sometimes indicate interference? We fitted shallow boosted trees to the same nine scores on weak development pairs. G could learn reversals. M used the same settings with increasing constraints. P repeated G after random within-pair swaps of training labels, shared across views of each group. The five folds held all views of each scene together. Each fit used one cutoff fixed on the separate calibration backgrounds for all 16 cells. The final split stayed closed.

**Allowing reversals beat the constrained fit but failed against the original control.** C missed 7,932 weak views and G missed 7,964. G gained 16 and lost 48, with 36 hits against the required 2,448. Among strong targets it gained 55 and lost 172. It removed five alarms and added one different alarm. Eight of its 16 cells had no weak hits, including all of V Double. Four C cells had none. The largest single-cell declines for G were seven weak and 23 strong hits out of 500 each.

| Method | Weak hits /8,000 | Strong hits /8,000 | All alarms /16,000 | Weak alarms /8,000 | Relative reduction in weak misses vs C, % (95% interval) |
|---|---:|---:|---:|---:|---:|
| C, original pair | 68 | 291 | 5 | 1 | reference |
| F0 alone | 92 | 390 | 14 | 3 | 0.303 (0.113 to 0.517) |
| G, unconstrained | 36 | 174 | 1 | 1 | −0.403 (−0.775 to −0.063) |
| M, increasing | 0 | 0 | 0 | 0 | −0.857 (−1.253 to −0.515) |
| P, label control | 12 | 1 | 51 | 20 | −0.706 (−1.100 to −0.327) |

All five met the alarm caps with no abstentions. In N Free, N Double, V Free and V Double, G found 31, 1, 4 and 0 weak targets per 2,000, with 0, 0, 1 and 0 alarms per 4,000. The [cell tables](noise-fusion.txt) include gains and losses at original and matched costs, calibration ties and all cutoffs.

| Retrospective comparison | Alarms per method /16,000 | G weak hits | Other weak hits | G gained | G lost |
|---|---:|---:|---:|---:|---:|
| G vs C | 1 | 36 | 42 | 24 | 30 |
| G vs F0 | 1 | 36 | 37 | 27 | 28 |
| G vs M | 0 | 28 | 0 | 28 | 0 |

M's cutoff equalled its largest background calibration score in all five fits. Across 32,000 calibration views per fit, 56, 57, 53, 90 and 82 tied it. On held-out weak views 113 targets and six backgrounds tied their respective cutoffs. No score exceeded them in development. Strict ties matter here. Changing the inequality would change the protocol. Even the advantage over this silent comparator leaves G behind C at one alarm. Matching used the smallest nonnegative increase to each method's margin threshold at the greatest shared count, without breaking ties. Those thresholds are descriptive only.

There were 1,000 weak panel-index groups, each contributing eight views. The 2,000 paired bootstrap draws resampled groups within panel, fold and strength, conditional on calibration and the fitted models. Fits shared training data. Neither the intervals nor one label randomization test transfer. The earlier finite monotonicity bound assumed a common rule in a cell, whereas these fits differed across folds. Failure of G rules out this particular recipe here and leaves other kinds of nonlinear rules open.

To reproduce, use the pinned Windows setup and the original prepare and dev steps only. Run `python -IB noise_fusion.py DIR` and `python -IB fusion_recount.py DIR`. The first prints aggregate JSON. Its four cell columns are weak hits, strong hits, alarms and weak-background alarms. The second uses heaps, frequency counts and sets on private synthetic predictions. All 25 cutoffs, totals, tie counts and matched weak contrasts agreed. We repeated the fit with an extra partition check on absolute scene IDs and tie diagnostics. All original outputs repeated exactly. No new external validation.

## Independent Windows replay stopped at CAL

30 December 2026 · [Independent report by @ivanbaluta](https://github.com/DenisSergeevitch/whales2human/issues/4995#issuecomment-8225628301) · [Diagnostic plan](https://github.com/eugeneasib/whales2human/blob/d625ae83047c1ee5002d2d4d541b9fcded7ceadb/experiments/joint-rescue/noise-cal-audit-plan.md) · [Code](noise_cal_audit.py) · [Local stage hashes](noise-cal-audit.txt)

**The original comparison has not yet been reproduced on the second Windows machine.** Both fresh runs there passed all five training input checks and stopped before standardization. The reported digest for the five calibration scores was `fdece4f40ed43f3ad54fc320074445fb9a9b250ec46c9b64ece018b5173970d7`. Our expected value remains `da0d71a63ef003a49e8f0b8c74b0a23f324a87efcc6c44988f5f706a2cbed4b2`. The participant did not run development or check. The earlier independent calibration of #5116 concerned a different experiment.

We repeated the fit on our Windows machine with the five verified training matrices and regenerated all four synthetic calibration blocks with six workers under CPython 3.12.16 and the pinned libraries. For each block we compared fresh features with those previously built under 3.12.14 and applied the same newly fitted models to both. The first 12 characters below can be compared with the four 320000 lines of the original prepare output without a rerun.

| Calibration block | Feature SHA-256 prefix | Different features /2,752,000 | Different probabilities /80,000 |
|---|---|---:|---:|
| N free | `9147e72ed361` | 0 | 0 |
| N double | `ffcb65bc46c7` | 0 | 0 |
| V free | `003e4fcabbf1` | 0 | 0 |
| V double | `f8198ee19aa8` | 0 | 0 |

All 11,008,000 feature entries and 320,000 positive probabilities agreed byte for byte between fresh and cached inputs here. The 20 corresponding raw decision hashes matched as well. The original axis swap and a separate stream of bytes in panel, arm, index, model, offset order produced the same expected CAL. This rules out a local difference due to using our cached calibration blocks. It does not resolve the second machine's discrepancy. A prefix match alone cannot establish identity. The hash does not measure the size of any numerical change or its effect on alarms.

For a fresh diagnosis run `python -IB noise_cal_audit.py DIR --jobs 6`. Only for a local comparison with earlier saved blocks, add `--train-cache TRAIN --compare CALIBRATION` as in our run. The script writes `cal-audit.json` with aggregate hashes before asserting CAL. Compare full calibration feature hashes first, then training bin indices, named tree fields, common probe predictions, raw calibration scores and probabilities. Named fields exclude padding. They are partial checks of the fitted state. A mismatch is a stopping point. Keep arrays local and leave the thresholds and the original CAL assertion intact. No additional evaluation split was read.

## The first observed Windows discrepancy is in probabilities

31 December 2026 · [Follow-up by @ivanbaluta](https://github.com/DenisSergeevitch/whales2human/issues/4995#issuecomment-8243111822) on [be385a1](https://github.com/eugeneasib/whales2human/commit/be385a1f1d79545872981b3d79841bc219a96143).

The participant reports matching full calibration feature digests in all four blocks and matching raw decision digests in all 20 block-model combinations. Eighteen positive-class probability digests matched. The two exceptions were [N Double F0](noise-cal-audit.txt#L66) and [V Free F3](noise-cal-audit.txt#L82). Both assembly routes there still gave the previously reported differing CAL digest. This narrows the first observed difference to the probability outputs after matching decision scores. It does not identify an instruction, measure the discrepancy or establish any change in decisions. Development and check remained unopened on that machine.
