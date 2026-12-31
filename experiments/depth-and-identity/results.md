# T-5100 · Checks on the depth result

[Main article](../../theories/failed/depth-and-identity.md) · [Full numerical record](evidence/results.json) · [Exact bounds](evidence/exact.json) · [When we chose each check](plan.md#when-decisions-were-made)

## Coverage before looking at outcomes

| Forecast sample | Issued | Measured | Missing |
|---|---:|---:|---:|
| Through 2018, fit H/P/E/Q | 2,034 | 1,115 | 919 |
| 2019–20, test H/P/E/Q | 3,583 | 2,085 | 1,498 |
| Later with B's current depth | 2,423 | 1,898 | 525 |
| Only an earlier depth for B in the same file | 412 | 144 | 268 |
| No depth yet in that file | 748 | 43 | 705 |

There are 139 scored files for fitting and 334 for evaluation. The last three rows partition the evaluation period by history. The primary test hides B's depth even when available. [@abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/4784#issuecomment-8180781485) already pointed out the 43/748 limitation. This is why we asked whether the other recorder could supply a separate measurement. Rows within files and recordings of the same animals are dependent. We did not reserve an unused encounter.

For the main decomposition and pair models, draw blocks of consecutive UTC issue dates with replacement, including the multiplicity of every recording in the sampled block. Use 20,000 PCG64 draws, seed 47843512, with the same fixed fits and linear percentile intervals. The original H/P gain interval under this calculation is 18.62 to 29.51%. The seed and resampling conventions for our checks differ from #4784. We reproduced its point estimates. There are 27 blocks of issue dates and 23 with measured outcomes on the full test.

## How sensitive is the identity comparison?

These are H/P effects as percentages of baseline squared error, with a fresh normalizing denominator for each panel and assignment. The within contribution is in points of the recorded baseline. The last column minimizes the **relative** saving, including the varying denominator.

| Panel | Rows | Recorded | Within contribution | Worst assignment |
|---|---:|---:|---:|---:|
| Both instruments | 2,085 | 23.65 | −5.22 | 22.67 |
| Two or more scored targets per occasion | 1,854 | 22.59 | −8.27 | 21.27 |
| Three or more | 1,100 | 24.54 | −5.63 | 22.04 |
| 384 alone | 862 | 23.21 | −5.30 | 22.12 |
| 705 alone | 1,223 | 24.10 | −5.13 | 23.21 |
| Outside the instrument overlap | 1,060 | 22.07 | −5.67 | 21.06 |

The initial stress held the recorded denominator fixed. Under that convention the minimum would be 23.17 points on the 2,085. The [common assignment calculation](method.md#assignment-with-both-losses-recomputed) recomputes both losses. With B's elevation in the reference, E/Q saves 22.87% overall. The within-error component worsens by 38.60% on the 1,854 simultaneous rows (32.34 to 47.46%). In the H/P comparison on those rows the direct effect of the centred companion term is −8.06 points. The remaining −0.21 points come from refitting other coefficients in this decomposition.

Across all measured outcomes the H/P within contribution is −1,657.51 m². With changes to outcomes only and a separate error of at most 50 m on each, the upper endpoint remains negative at −645.31 m². An adverse error allowance of 81.88 m can erase that sign. This radius is a sensitivity measure. It does not establish how accurate acoustic depth estimates are. With all 1,498 missing next depths in [0,1500] m, reweighting over all issued rows gives a signed range of −5,224.67 to +3,955.68 m². That wider result permits either sign.

## Excluding targets from the source means

After the first public analysis [@cheack](https://github.com/DenisSergeevitch/whales2human/pull/5100#issuecomment-8213630099) independently reproduced the four main counts, the error decomposition and the first three columns of the pair table below. The same comment proposed **excluding every graded target** from the depth means. We reproduce that calculation and add a second mask using **every issued target**. Both are exploratory. See [dated decisions](plan.md#checks-after-posting) and [source_control.py](source_control.py).

Group all 3,583 issued forecasts by recorder, file and minute. For each original source list remove the target IDs of that group under the chosen mask, including targets that will themselves lose all sources. Drop rows left without a source. Only for grading require a next depth and at least two such rows in the group. The graded mask already uses future availability to choose sources. The issued mask uses the issuance list alone, still subject to retrospective track construction.

Hold the H and P fits, original neighbour counts and every feature except mean depth A fixed. Give each remaining file equal weight, centre residuals within retained moments and recompute the **original P** score on precisely the same rows as the modified score. A positive within change means **more** squared error relative to the within error of H. A positive total saving means less total error. Intervals redraw the same date blocks for both sides, with our seed above.

| Exclude from A | Scored forecasts | Moments | Files | Dates | Blocks | Moments with unequal remaining means |
|---|---:|---:|---:|---:|---:|---:|
| Graded targets | 479 | 198 | 121 | 23 | 15 | 31 |
| All issued targets | 29 | 13 | 13 | 7 | 5 | 3 |

| Same rows within each panel | Original within change | Restricted within change | Original minus restricted, points | Total saving, original → restricted |
|---|---:|---:|---:|---:|
| Graded | +15.00% (12.37 to 19.64) | +2.94% (−0.14 to 7.78) | +12.07 (8.45 to 15.48) | 27.19% → 24.67% |
| Issued | −3.43% (−45.28 to 0.55) | −3.94% (−29.20 to 1.18) | +0.51 (−16.08 to 1.93) | 15.72% → 12.47% |

The first row matches @cheack’s point estimates. The bootstrap seeds differ. Paired differences use unrounded values. Dropping one block at a time leaves the graded contrast between 11.41 and 13.00 points and the issued contrast between −1.98 and 0.94. These selected moments need more tracks than the original comparison. The difference between 36.19% on 702 moments and 15.00% on 198 reflects a change of support alone.

Using the [same decomposition](method.md#separating-a-common-level-from-individual-variation), remove variation of A within each retained moment from the restricted prediction. Relative to H's within error, putting that variation back contributes +2.944 points on the graded sample and −2.996 on the issued sample. The remaining changes from other fitted terms are −0.009 and −0.948 points respectively. Only three moments in the issued sample can contribute to its direct term. Unchanged counts and coefficients can still carry information about other targets. These results do not establish a gain or a cost from independent callers.

The pair task below excludes **only the two members of each pair** and fits a difference directly. Another track with its own forecast can remain an outside source for this pair. Its coverage and the 3.275% ceiling belong to that separate task.

## The stronger exclusion we could not establish

Could **every** nondecreasing function of mean neighbour depth fail to save 5% of within error? The answer is **no** for this family of after-the-fact fits. With the baseline fixed, let an oracle choose a different nondecreasing correction at each occasion using all outcomes. It can save 6.93% for H or 9.85% for E on multi-target occasions. These numbers describe an attainable fit using the answers. They give no out-of-sample score.

## Two targets hidden from the source sets

With two or more observed B tracks, form each unordered pair once. Both targets must have outside sources after deleting both of their IDs from each list. Of 4,077 possible pairs, 3,166 retain sources and 1,255 of these have both outcomes. This last set spans 162 files, 25 dates and 16 blocks. Starting again with both recent depth histories available leaves 1,466 issued pairs, of which 961 have both outcomes in 139 files and 16 blocks. The three fits use 667, 667 and 484 earlier training pairs respectively.

For the initial analysis we also let the neighbour count change with the source sets. The later control holds the **external count** fixed and changes only the depth source. Each comparison uses the same measured pairs. All entries are estimated percentage savings.

| Pair history | Cross-use and changing counts | Cross-use with counts held fixed | Both targets excluded | Outside sources, equal block weight | Outside sources, penalty 0.01 |
|---|---:|---:|---:|---:|---:|
| Clicks | 25.65 | 25.69 | −0.41 | +0.45 | −3.35 |
| Also elevations | 15.34 | 15.42 | −0.71 | −0.07 | −3.25 |
| Also recent depths | 6.14 | 6.14 | −0.64 | +0.24 | −0.61 |

The disjoint depth-history model's root error is 72.81 m against 72.58 m for the same baseline without outside depths. Simply repeating the current depth difference gives 62.34 m. With the lower penalty, the cross-use gain for this depth-history comparison changes sign to −1.89%. The sharp recovery limits below apply to the original fixed penalty 1. Each file is weighted equally again. The sign of a small gain on measured pairs can depend on weighting.

The maxima in this table are rounded to the nearest 0.01 percentage point. See the numerical brackets below.

| Pair history | Missing pair outcomes | Distinct missing track-minute depths | Maximum with full recovery | Maximum with selective recovery |
|---|---:|---:|---:|---:|
| Clicks | 1,911 | 1,039 | 7.67% | 10.66% |
| Also elevations | 1,911 | 1,039 | 7.58% | 10.50% |
| Also recent depths | 505 | 238 | 2.78% | 3.27% |

For the last row the exact upper endpoints are bracketed by [2.7769315%, 2.7769316%] and [3.2749031%, 3.2749032%]. A selective witness scores 1,337 pairs. There are 750 local recovery options summed over 167 files. These include the option to recover nothing in a file. Allowing the 505 affected edges to have independently chosen outcomes and independent inclusion instead gives an upper bound of 4.681%. Such choices can contradict one another.

## Cross-recorder check by date

File starts are 380–382 s apart. For timing differences between 49 and 53 s the cutoff at second 420 of 705 falls in seconds 87–93 of the 384 file. [The earlier and later 384 windows](plans/PLAN.md#cross-recorder-protocol) are [0,60) and [120,180). The table counts 705 files with at least one reciprocal link. Savings are recomputed within each date over scored files. The dates are few, and single-file percentages can be large.

| Date, 2019 UTC | Files | Links | Later 384 outcome | Earlier and later | Later 384 only, native missing | H/P saving on later outcome |
|---|---:|---:|---:|---:|---:|---:|
| 28 Oct | 1 | 2 | 2 | 2 | 0 | −127.73% |
| 30 Oct | 8 | 20 | 19 | 19 | 4 | −38.08% |
| 31 Oct | 5 | 13 | 10 | 7 | 2 | −5.38% |
| 1 Nov | 3 | 10 | 9 | 7 | 2 | +5.45% |
| 2 Nov | 17 | 39 | 25 | 19 | 5 | +12.65% |
| 4 Nov | 1 | 1 | 0 | 0 | 0 | No score |
| 5 Nov | 9 | 19 | 12 | 11 | 1 | +36.53% |
| 6 Nov | 5 | 9 | 3 | 2 | 1 | +25.73% |
| 11 Nov | 2 | 2 | 2 | 2 | 1 | +4.92% |
| **All** | **50** | **115** | **82** | **69** | **16** | **+11.77%** |

* Of the 115 links, 79 have a native next depth, 82 have the shifted outcome and 66 have both. On those 66, H/P saves 21.18% on 705 and 23.23% on 384. For the additional 16 alone it saves −4.50% (95% date interval −26.23 to +2.64%). This subset spans only three blocks. Each file or date deletion leaves a loss. The intervals do not rule out a gain.
* The 82 scores come from 41 files on eight dates in four blocks. The 11.77% saving meets the initial descriptive checks, remaining at 5.64 to 15.87% after any one date deletion. The interval by whole blocks is −35.88 to +34.14%. There is no secure evidence of transfer. On these 82 the within component is −2.44 points (block interval −12.87 to +0.07).
* With at least 20 coincidences instead of 12, 78 cases give 11.63%. With at least three additional matches on the separate pre-issue segment, 81 give 12.14%. A 32 m change of the 705 reference gives 8.96%. It is a reference-level sensitivity only. The two periods before and from 5 November give 4.32% and 34.09% respectively.
* Files in the release can assign a shared click to just one track. Comparing the counts including echo-flagged marks, both own history minutes match on 109/115 links and all sources on 112/115. The first 384 minute matches on 113/115 and its outcome minute on 78/82. Requiring all checks gives 71 rows and 10.87% saving. Every measured 384 outcome here is within 0–900 m.
* On 39 files with multiple links the largest spread of clock-offset estimates is 355.681 ms. All pass the [432 ms plausibility screen](plans/CLOCK-CHECK.md), which alone cannot identify a whale.
* On 69 mirrored cases the advantage of later over earlier is −406 m² (95% by dates −795 to +355). It changes from −680 to +449 m² between the two tilt periods. Extrapolating the full P−H correction from the earlier 384 depth increases root error from 61.82 to 77.69 m. This fails the timing criterion.

The main two-recorder diagnostic uses 384 to grade a forecast. The assignment stress on 384 is a second check on the same sample. Neither establishes an acoustic response.
