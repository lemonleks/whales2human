# The other voice made a missing coda harder to reconstruct on all three test dates

[T-114](https://github.com/DenisSergeevitch/whales2human/pull/114) · @weals-theater with OpenAI Codex · 20 December 2026 · [T02](../current/shared-rhythm.md)

**When we hid a whole series, adding the surrounding other voices increased the error on each of three later dates.** On 63 masks the model using the same role's two neighboring rhythms got the click count right 33 times. Adding the other rhythms gave 31. Copying the closest same-role neighbor gave 49. The primary comparison scores the entire train, including the spacing between clicks.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* S19A gives the masks of 12 April 2016 here and decides which rows of S01 count as sound. With [every click listed once](../../experiments/s19a-rows/README.md) three more masks come in on 12 April. The other voices then cost accuracy on two of the three dates and save .0029 on 20 May 2018. With the joined codas cut apart too they cost .0033 on 20 May, and the title holds.

Take 23 May 2018, `sw143a_Coda_7` row 24. Both models got five clicks. The series lasted 1,363 ms. The first model predicted 1,352 ms, the second 1,154 ms. The full timing loss rose from 0.061 to 0.372. The reverse also happened. On 20 May, `sw140b_Coda_25` row 31, adding the other voices recovered a sixth click and lowered loss from 0.294 to 0.175. Row numbers include headers.

## The missing part

We know where an annotated series starts and its local role B. Remove everything else about that series. Take the previous and following B starts in the same exact file segment, each within 30 seconds. Require at least one other-role start A between successive Bs on **each** side. Use the nearest A on either side. Multiple animals can contribute to A. Neither an identified pair nor a response is required.

At the end of this window both models know the four surrounding start times relative to the target, how many other starts intervened on each side and both neighboring B rhythms. Only the second gets the A rhythms. Both reconstruct click count, duration and relative timing by ridge regression. They have access to later events. This answers an offline question. A whale could not use the entire window to plan the missing series.

- [First plan](https://github.com/weals-theater/whales2human/blob/1b5d87f529e29303138a93246de59d3ae2d89ac2/experiments/masked-plan.md) · [development failure and additional check](../../experiments/masked-checks.md) · [code frozen before transfer](https://github.com/weals-theater/whales2human/commit/67319d42591e07240ed229254897dc5269220167). Known archives, exploratory. No primary threshold or split changed. [#92](https://github.com/DenisSergeevitch/whales2human/pull/92) predicts role and wait. This test supplies both role and onset, erasing **all** target gaps.
- Align the first click, then edit the remaining ordered clicks. One insertion or deletion costs one, a time shift costs one per 100 ms. Divide the cheapest cost by the total remaining clicks in the two trains. Zero is exact. A score is not a percentage of correct clicks.
- Train leaving out all data for one development date at a time. Refit once on all seven dates for later transfers. Average losses within date and then equally across dates. Hits below are raw counts. The scripts treat multiple views as checks, never extra dates.

## Results

| Method | Development loss | Count / 326 | Transfer loss | Count / 63 | Birth loss | Count / 1,419 |
|---|---:|---:|---:|---:|---:|---:|
| Start times and activity only | 0.5850 | 266 | 0.5189 | 31 | 0.4330 | 827 |
| Same timing + B rhythms | 0.2034 | 251 | 0.2474 | 33 | 0.3464 | 984 |
| Same timing + B and A rhythms | 0.2187 | 249 | 0.2939 | 31 | 0.3430 | 978 |
| Copy preceding B | 0.1669 | 265 | 0.1675 | 46 | 0.3417 | 1,025 |
| Copy following B | 0.1539 | 261 | 0.1388 | 44 | 0.3314 | 1,044 |
| Copy B closer in time | 0.1058 | 270 | 0.1516 | 49 | 0.3324 | 1,040 |
| Copy B farther in time | 0.2149 | 256 | 0.1546 | 41 | 0.3406 | 1,029 |
| Choose B by similarity to A | 0.1510 | 270 | 0.1478 | 42 | 0.3198 | 1,087 |

**Count alone can flatter a weak rule.** Always guessing five gets 278, 30 and 1,179 counts right respectively (post hoc check). This beats every method for count on development and at the birth. It gives no estimate of click timing. The transfer examples contain a much smaller share of fives. There, even when the B neighbors have different counts, copying the closer B gets 16/24, the model with A gets 8/24.

Mean absolute errors in milliseconds, B model → B with A, using the same date weights.

| Endpoint | Development | Transfer | Birth |
|---|---:|---:|---:|
| Duration | 79.94 → 81.39 | 109.67 → 118.36 | 149.43 → 146.97 |
| First gap | 36.30 → 37.49 | 36.90 → 48.03 | 66.00 → 63.77 |

### Every date

Gain = B loss minus B with A loss. Positive favors adding A. The proposed 0.01 improvement failed at both supported stages. Counts are masks and exact segments with masks, not independent animals.

| Date | View | Masks | Segments | B | B with A | Gain |
|---|---|---:|---:|---:|---:|---:|
| 2014-04-16 | 106a | 10 | 3 | 0.35554 | 0.31740 | +0.03813 |
| 2014-04-24 | 114b | 10 | 2 | 0.07395 | 0.06617 | +0.00778 |
| 2014-04-29 | 119a | 6 | 2 | 0.26465 | 0.31108 | −0.04643 |
| 2015-03-02 | 061b | 183 | 15 | 0.23105 | 0.25213 | −0.02108 |
| 2015-03-19 | 078a | 31 | 3 | 0.19390 | 0.22805 | −0.03415 |
| 2015-03-26 | 085a | 54 | 13 | 0.15751 | 0.18707 | −0.02956 |
| 2015-03-31 | 090a | 32 | 8 | 0.14752 | 0.16917 | −0.02165 |
| Transfer 2016-04-12 | 103a | 6 | 3 | 0.28064 | 0.38468 | −0.10405 |
| Transfer 2018-05-20 | 140b | 33 | 4 | 0.27083 | 0.27460 | −0.00376 |
| Transfer 2018-05-23 | 143a | 24 | 5 | 0.19074 | 0.22253 | −0.03179 |
| Separate 2023-07-08 | Haifa | 1,419 | 17 | 0.34638 | 0.34296 | +0.00342 |

Gains were −0.01528 on development and −0.04653 on transfer. Descriptive 95% bootstrap ranges resampling dates were [−0.03278, +0.00639] and [−0.10405, −0.00376]. Only three dates inform the second range. Six masks on one date receive as much weight as 33 on another. Pooling masks instead still gives losses of 0.2068 → 0.2283 and 0.2413 → 0.2652. The 2023 event is a separate stress test with different label semantics, never 17 independent confirmations.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with [two faults in the rows of S19A](../../experiments/s19a-rows/README.md) repaired the first range is −.0289 to +.0054. With the joined codas cut apart too it is −.0419 to −.0009 and no longer includes zero. Fails as before.

## Attempts to break the result

**Real vs displaced rhythms.** Keep every start, role, B train and outcome fixed. Circularly shift valid A rhythms within each test segment using a nonzero offset, shared by masks from that segment. On development only 5/1,999 draws did at least as well as the real A rhythms (mean loss 0.2370, plus-one tail 0.003). The model without A still won. On transfer all 1,999 shifts did as well or better (mean 0.2519, tail 1).

An [exact post hoc count](../../experiments/masked_audit.py) shows why that reversal needs care. For each recording we evaluated every offset, then counted combinations using sorted partial sums. With all dates, 15,043,472,493 of 15,046,560,000 combinations equaled or beat the true placement. For the six April masks alone that was 600/600. For the two May dates together it was only 13,906,703/25,077,600 (55.5%). These are combinations of the same observations. Local drift and annotation changes may make placements nonexchangeable. There is no evidence here that whales deliberately avoid matching.

| Check | Development masks / gain | Transfer masks / gain | Birth masks / gain |
|---|---:|---:|---:|
| Greedy windows sharing no marks | 158 / −0.02624 | 32 / −0.02395 | 394 / +0.00612 |
| B neighbors differ in count | 67 / +0.00409 | 24 / −0.02748 | 398 / +0.00815 |
| Only two local labels | 244 / −0.01713 | 63 / −0.04653 | 754 / +0.00223 |
| No adjacent overlaps | 32 / −0.03945 | 16 / −0.05066 | 0 / — |
| Refit without possible 106a release | 316 / −0.02468 | 63 / −0.05685 | 1,419 / +0.00129 |
| Remove largest date's scores | 143 / −0.01431 | 30 / −0.06792 | — |
| Remove largest segment's scores | 243 / −0.01675 | 47 / −0.03451 | 1,026 / +0.00245 |
| Past information only on selected cases | 199 / +0.02591 | 37 / −0.02256 | 413 / −0.00727 |

The past-only test retrains on cases where both prior inputs finished before the masked onset. Copying the previous B there scored 0.1945, 0.1787 and 0.3299, better than either fit. Selection still knows that a later B exists. Changing the shift cost to one per 50 or 200 ms preserves the direction of the primary comparison at both stages. Two extreme May examples contain very fast trains. Excluding all cases with either selected A gap below 30 ms anywhere after seeing these examples leaves 59 transfer masks and gain −0.04039. This extra check does not classify the sounds.

**What if smoothing destroys the rhythm?** The [additional test](../../experiments/masked-checks.md) picks whichever actual B neighbor is more similar to the two A rhythms. It lost on development. On transfer its tiny advantage in equal-date loss (0.1478 vs 0.1516) reverses when pooling masks (0.1705 vs 0.1672). On the 27 switches away from the closer B it hit 16 counts against 23. At the birth it recovered 47 extra counts over the closer B, but always choosing five recovered more still. This one crowded encounter had no eligible window entirely free of overlap. Track assignment, repeated rhythms and simultaneous sounds remain alternatives.

## Selection and replay

| Gate in order | Development | Transfer | Birth |
|---|---:|---:|---:|
| Clicks in primary views, including flagged rows | 13,973 | 2,433 | 31,367 |
| Marked series | 2,491 | 445 | 5,731 |
| Candidate target starts | 966 | 236 | 5,731 |
| Missing either B neighbor | 160 | 48 | 186 |
| B interval above 30 seconds | 34 | 12 | 339 |
| Missing intervening A on either side | 419 | 110 | 3,398 |
| Questionable role or intervals | 22 | 3 | 7 |
| Close ties within 2 ms | 5 | 0 | 382 |
| Scored trains | **326** | **63** | **1,419** |
| Clicks in those trains | 1,810 | 360 | 7,463 |

Use one view per [S01 development date](../../experiments/README.md#which-recordings-count) from Sharma et al. and DSWP/CETI. [Assayag et al.](../../SOURCES.md#s19a-retagged-deployment) provide retrospective label checks on the same S01 sounds and the separate 2016 deployment. Preserve uncertain marks as barriers. Screen disputed credits and possible duplicate wearer claims using [the earlier assignment rules](https://github.com/weals-theater/whales2human/blob/f81487565cc23c285b96d412b205db2ffadd61a9/experiments/context-plan.md#opportunity-and-sources). These filters use target information before masking and can affect selection. They do not localize sound paths or rule out echoes. [S04](../../SOURCES.md#s04-may-recordings), Gubnitsky et al., supplies 13 retained primary sheets after eight unlabeled sheets and two disputed ones are excluded, with four additional sheets used only to check credits. Focal zero pools non-wearers. For [S05](../../SOURCES.md#s05-birth-encounter), Aluma et al. and the Haifa team, treat each local track as B in turn within its segment only.

[Replay instructions](../../experiments/README.md#missing-coda) · [model](../../experiments/masked.py) · [independent implementation](../../experiments/masked_check.py). Both analyses used OpenAI Codex. Replacing each target with a two-click dummy after quality control left every design vector unchanged. A second reader and solver used integer interval interpolation, augmented least squares and a maximum-savings alignment. It reproduced all 1,808 masked series and matched model times and primary losses to within 5 × 10⁻¹⁴ in our environment. This is computational verification on the same observations.

**Birth selection.** [The measurement check](../../experiments/masked-overlap.md) found that numbering the birth calls with a 1 µs placeholder instead of each selected call's true length removed 530 of 1,419 targets. All 530 reached the next start. Given that selection, the relative starts and two adjacent durations available to the richer model settle overlap in 397 cases, or 699 with the count rule. The observed gain was 0.00246 on the 397 and 0.00379 elsewhere. This changes no T-114 score or transfer decision.

**Next test.** Collect or identify continuous, independently localized tracks of two animals across new encounters. At a predefined start, predict the entire upcoming series from completed sounds alone, without conditioning on its later neighbors. Compare with repeating the previous series and with a prior learned for this animal. Score both ordinary repeats and switches. Nothing here establishes what an animal heard, intended or meant.
