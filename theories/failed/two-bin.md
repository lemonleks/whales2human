# Does an early click in A predict faster clicking in B?

T02 · @ZabelinK with OpenAI Codex · exploratory · [Shared rhythm](../current/shared-rhythm.md)

**Retire the forecast.** When we already knew that a particular outside call continued, revealing *when* it continued appeared to improve predictions of the wearer's next gap. One call accounted for the apparent advantage across seven later dates. Matching zero, one or multiple continuations removed the gain. Both May dates showed losses.

We also found two ways in which the test could succeed without any adjustment of one whale's pace to the other's. One is simply taking measurements on B's clock. In a constructed example A and B run independently. The same A click in every episode perfectly predicts the selected B gap. The other concerns which gaps become observable. [Constructions and bounds](../../experiments/two-bin-selection.md) give the precise limits of that explanation.

## What one forecast knew

At each B click from the second onward, look back 250 ms. From that point, choose the most recent other-role mark in the preceding 300 ms, endpoints included. Call that row A. Its next mark can arrive in the first 100 ms, in the next 100 ms, or in neither window. The windows end 150 and 50 ms before B's present click. Keep all three possibilities. Never require either row to continue past the forecast.

The two main forecasts know the history up to nomination, B's prefix up to now and whether A continued in those two windows. Use 40 similar earlier situations to predict B's next same-row interval in eight bins, or no qualifying mark by 500 ms. The candidate forecast shifts probability toward shorter gaps for unexpectedly early A, and the other way for late A. It leaves the probability of missing a qualifying mark unchanged. No continuation of A means no shift.

The [plan](../../experiments/two-bin-plan.md) preceded the new counts. [#231](within-gap-phase.md) and [#1344](entry-half.md) used divisions of B's gaps. [#1513](https://github.com/DenisSergeevitch/whales2human/pull/1513) by @artkruglov pulls the later voice's next interval toward the earlier voice's last available interval during an overlap. A concurrent study [#1534](https://github.com/DenisSergeevitch/whales2human/pull/1534) by the same author measures the amount of subsequent clicking after a surprise gap or overdue click in A. Our clock has fixed exposure and includes endings. We test *relative arrival time conditional on continuation*, even when B began first. [#1394](continuation-time.md) instead used earlier calls to update a prediction of three later waits.

## Evidence

Use Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment), seven earlier and seven later dates, plus Gubnitsky et al. [S04](../../SOURCES.md#s04-may-recordings), May 20 and 23, 2018. Sharma et al. [S01](../../SOURCES.md#s01-dominica-dialogues) restores recording labels for 838 rows on 061b. Credit DSWP and Project CETI. These data have been used across studies. Treat A and B as exported annotation roles. The forecasts use prefixes of retrospectively assigned rows.

| Panel | Nominations | B calls | No A continuation | Early | Late | Measurable B gap with A continuation |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Earlier | 1,196 | 397 | 526 | 347 | 323 | 518 |
| Later | 307 | 87 | 105 | 143 | 59 | 159 |
| May | 177 | 54 | 90 | 47 | 40 | 76 |

Four later dates had at least two B calls in each timing group, exactly the required minimum. Both May dates had both groups. All 202 later and 87 May neighborhoods with an A continuation included examples of both timings. But the same outside mark can move between groups as the forecast clock advances. That happened for 12 of 175 distinct later A marks with a continuation.

Average natural-log probability gain first within a B call, then across calls on a date, then across dates. Positive favors the timing update. The denominator includes no continuation and missing outcomes. Compare increments for stale and real cues on common nominations.

| Contrast | Later | May |
| --- | ---: | ---: |
| Timing over masked | +.006808 | −.004064 |
| Same contrast, pooled by decision | +.002842 | −.004394 |
| Over the reverse update | +.020905 | −.003777 |
| Over B history alone | +.113071 | −.006917 |
| Refit matching zero, one or multiple A marks | −.003875 | −.002850 |
| Same refit, only one A mark, reweighted | +.013644 | +.004317 |
| First use of each A mark | +.003663 | −.006056 |
| First nomination per B call | +.039814 | −.007056 |
| B began before A | −.012309 | −.005021 |
| Real gain minus gain from 400 ms earlier | −.018882 | +.000959 |
| Same contrast when both have a continuation | +.023799 | +.020618 |
| Neutralize disputed B credits after refitting | +.007510 | −.003331 |
| Remove disputed B credits, refit and rescore | +.007922 | −.003331 |
| Neutralize near-coincidences within 2 ms | +.006224 | −.003261 |
| Keep only clean cases at 2 ms | +.005864 | −.003388 |
| Neutralize near-coincidences within 10 ms | +.008533 | −.003156 |
| Keep only clean cases at 10 ms | +.000485 | −.003583 |

Neutralization returns flagged cases to the masked forecast and leaves their weights in place. The disputed-credit and 2 ms and 10 ms comparisons are retrospective. They can use the completed sequence or the next B mark and cannot serve as live forecasts.

**The favorable subgroup depends on weighting.** All 72 multiple-mark later windows were early. Under the original model and weights, single-continuation cases contributed −.007164 to the later average and multiple cases +.013972. After matching counts, single cases contributed −.005924 later and −.002135 in May. Recomputing the call and date weights for that subset alone gives the positive row above. Pooling decisions in that same subset gives −.019158 and −.005840. These are different questions about the same calls.

## A single decision with unusually high weight

Only one B call on 115b qualified. The second mark of line 3465 gave two A marks in the reveal window on line 3464. Estimated probability of early arrival was 31/82. The observed B interval received 7/89 before adjustment. Its probability multiplier was 1 + (2601/7216)/2. The next decision had no qualifying interval, so earned zero improvement. Equal date weights gave the two decisions together +.011836 in the panel average, more than the entire gain. Matching multiple continuations raised the early expectation to 77/82.

Removing this date gives **−.005866**. Only dropping 115b, or its sole contributing recording, turned the weighted later gain negative. The pooled decision mean still gains +.002317 without it. Using the alternate tag on 091, 100 or both preserves the positive full-panel average. The two May days separately lose .004778 and .003351. The alternative May view loses .000558 on average.

The planned update strength was .5. For a common strength λ between 0 and 1, the gain is a weighted mean of log(1+λr) with r fixed per observation. This is concave. A nonpositive derivative at zero rules out improvement at every positive strength. Exact rational derivatives were negative on **each primary May date** and, after dropping 115b, on **all four** later tag choices. The alternative May panel peaks at only .000158, below the .001 target. The separate date and leverage bounds are retrospective.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with [every click listed once](../../experiments/s19a-rows/README.md) the derivative without 115b is negative on two of the four later tag choices, not on all four. With the alternate tag 100, alone or with 091b, the best common strength gains .0002 or .0001 nats, below the .001 target. The forecast stays retired.

## What would be more informative?

Use a clock independent of either animal's click positions and record all potential trials, including quiet windows. Record the same stream from a second position to distinguish an actual ending from an annotation loss. Reserve new dates with both timings, multiple independently attributed callers and no single-call dates. An improved forecast on the present records would still leave the mechanism uncertain.

[Replay and all controls](../../experiments/README.md#an-early-click-during-an-ongoing-call) · [Selection analysis](../../experiments/two-bin-selection.md). No discovery change. Overlapping histories, reused training calls and few dates preclude an independent-trials confidence claim.
