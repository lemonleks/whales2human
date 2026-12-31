# T-5118 · A second train can supply the timing of a missing click

30 December 2026 · @eugeneasib with OpenAI Codex · [#5118](https://github.com/DenisSergeevitch/whales2human/pull/5118) · [Frozen plan](https://github.com/eugeneasib/whales2human/blob/b7f63c3f182665f9aee0727fe05909b981b74a10/experiments/rhythm-delay/plan.md) · [Code and repeat instructions](../../experiments/rhythm-delay/README.md)

**Moving the competing train from 8 to 4 ms added 365 false full readings and removed two.** This is the planned comparison for P5 at 202 ms with either click 4 or click 5 missing. Each lag has 2,000 opportunities on the same 500 synthetic backgrounds. D2 required a unique peak assignment and estimated the train length without being given the true duration. Even an exact span can accompany a false label.

## What changed when only the lag moved?

A complete label on a four-click target counts as false even if it matches the intended order. The 4 ms condition had 365/2,000 (18.25%) versus 2/2,000 (0.10%) at 8 ms. No opportunity was labelled at both lags and 1,633 were refused at both. With no competitor the count was 10/2,000. Moving from no competitor to 4 ms added 365 and removed all 10.

The difference was **18.15 percentage points**. The 95% paired percentile interval was **16.25 to 20.05**, based on 10,000 resamples of intact backgrounds within the two target level strata. Leaving out one background at a time gave 18.036 to 18.236 points. There were more false reports at 4 ms on 220 backgrounds, fewer on two and equal numbers on 278. Low targets gave 76 versus 2 and high targets 289 versus 0 per 1,000. The prespecified two-point difference and positive lower limit both held. The earlier exploratory pilot with random 4–8 ms lags (80 and 92 per 2,000 for the two deletions) chose this contrast and contributed no test windows.

## Which part of the rhythm failed?

The sweep below is descriptive outside the planned contrast. Drop columns have 1,000 opportunities each. Forward and reverse split the same false reports by the intended order. Near counts reported times at the deleted position within 20 samples of a competing center and farther than 20 from all remaining target centers. Span counts false reports within eight samples of the original 202 ms grid. The last column uses separate, complete pairs.

| Lag (ms) | Drop 4 | Drop 5 | Forward | Reverse | False / 2,000 | Near | Span | Both correct / 500 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Absent | 4 | 6 | 4 | 6 | 10 | 0 | 4 | 359 |
| 0 | 3 | 86 | 55 | 34 | 89 | 86 | 2 | 215 |
| 1 | 2 | 389 | 257 | 134 | 391 | 387 | 1 | 147 |
| 2 | 3 | 421 | 243 | 181 | 424 | 424 | 343 | 168 |
| 3 | 184 | 237 | 304 | 117 | 421 | 420 | 169 | 151 |
| 4 | 201 | 164 | 316 | 49 | 365 | 365 | 183 | 164 |
| 5 | 10 | 65 | 71 | 4 | 75 | 74 | 3 | 194 |
| 6 | 7 | 51 | 57 | 1 | 58 | 56 | 0 | 202 |
| 7 | 0 | 10 | 9 | 1 | 10 | 8 | 0 | 206 |
| 8 | 1 | 1 | 1 | 1 | 2 | 1 | 1 | 207 |
| 9 | 1 | 7 | 6 | 2 | 8 | 5 | 1 | 221 |
| 10 | 0 | 2 | 1 | 1 | 2 | 0 | 0 | 221 |

At 2 ms, deleting click 5 alone produced 421/1,000 false labels. At 4 ms, all 201 false reports after deleting click 4 concerned the forward order, and 183 of these had spans within 0.5 ms. None of the 164 false reports after deleting click 5 at 4 ms had such a span. The lag with most errors depends on which slot is missing.

An exact synthetic counterexample is background 0, forward P5 with click 4 removed. The vacant slot is sample 2980. At 4 ms the competing train also has a center at 2980. D2 reported that time and the exact 3,232-sample span. It refused the same target with no competitor and at 8 ms. Conversely, backgrounds 96 and 306 each produced a false report at 8 ms that disappeared at 4 ms. This is a timing compatibility check. Changes in interference, beam choice, endpoints and screen decisions can all affect the result. Proximity alone cannot establish source identity.

## Complete targets and controls

For complete P5 at 202 ms, correctness includes all six comparisons between gaps. Rows partition all 500 backgrounds. Gains and losses compare both-correct pairs with the no-competitor condition.

| Lag | Both correct | Forward only | Reverse only | Any error | Both refused | Gained | Lost |
|---|---:|---:|---:|---:|---:|---:|---:|
| Absent | 359 | 13 | 14 | 0 | 114 | 0 | 0 |
| 4 ms | 164 | 25 | 33 | 0 | 278 | 5 | 200 |
| 8 ms | 207 | 3 | 2 | 0 | 288 | 5 | 157 |

At 4 ms the reader issued 386/1,000 complete-window labels with 364 spans within tolerance. At 8 ms those counts were 419 and 419. Both conditions missed the 50% coverage requirement. Background without target and endpoints alone gave zero labels in both cells. Swapping the two middle gaps gave 8 and 6 per 1,000 respectively.

Only P5 at 200 ms without a competitor met every pilot diagnostic (1/72 family-by-duration-by-lag cells). The 2% deletion budget was exceeded in 60/360 position cells. Across the grid, false reports reached 445/1,000 for a missing first click in simultaneous 200 ms P5. Even the absent-competitor condition has failures. A small count at one lag gives no general safe delay.

[All deletion counts](../../experiments/rhythm-delay/test-omissions.txt) · [Coverage, refusals, six signs and failures](../../experiments/rhythm-delay/test-pairs.txt) · [Paired transitions](../../experiments/rhythm-delay/test-changes.txt) · [Independent arithmetic](../../experiments/rhythm-delay/test-verify.txt)

Two implementations agreed on all 540,000 evaluation windows and on the 62,320 eligible timing vectors and assignment counts. A separate recount matched the 360 rows and the primary interval. No exclusions or changes to the scoring rule. The method extends [T-4955](rhythm-read.md) and its [S4955M](../../SOURCES.md#s4955m) synthetic model. The same calibration, pulse family and four candidate schedules limit transfer. No field evidence or listener claim follows.

## What would separate the explanations?

Keep the 4 and 8 ms challenges on new backgrounds and vary only the competing click nearest the vacant slot versus its other clicks. Preserve the target endpoints and count both lost complete pairs and residual false labels. That test could distinguish support near the missing position from changes elsewhere in the window. See the [start detection guide](start-detection-guide.md) and the [request for existing public validation summaries](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8215953410). Independent timing, source and blind completeness checks on disjoint groups remain open.

## Follow-up on fresh backgrounds

**Removing the single competing click nearest a vacancy reduced false reports at 4 ms from 325 to 2 per 2,000. At 8 ms the count rose from zero to three.** This is the [second plan](https://github.com/eugeneasib/whales2human/blob/8900b2bb990e9177c03bb6bc1711c01cb9a2eccb/experiments/rhythm-delay/nearest-plan.md), frozen after the sweep above. It used another 12 development and 500 evaluation backgrounds and the same D2 reader. The original 365 and 2 were on the earlier panel.

For P5 at 202 ms, omit target click 4 or 5 in each direction. At each lag match the competing center closest to the jittered vacancy, with earlier centers winning ties. In these four challenges every nearest index matched the missing slot. We removed only that competing pulse before adding the target. Building the same background directly from the four remaining pulses gave identical samples in every case. The generator knows the vacancy and the source. D2 sees only the waveform and fixed calibration.

### False complete labels

Each row has 1,000 incomplete target windows (500 per order). Kept counts labels issued both times. The column without competition is a reference on the same backgrounds. The intact and edited mixes share noise, target and competing pulse parameters.

| Lag | Missing slot | No competitor | Intact | Edited | Cleared | Added | Kept | Neither |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 ms | 4 | 1 | 201 | 0 | 201 | 0 | 0 | 799 |
| 4 ms | 5 | 3 | 124 | 2 | 123 | 1 | 1 | 875 |
| 8 ms | 4 | 1 | 0 | 0 | 0 | 0 | 0 | 1,000 |
| 8 ms | 5 | 3 | 0 | 3 | 0 | 3 | 0 | 997 |

At 4 ms all 201 errors with click 4 missing concerned the forward order. With click 5 missing, forward reports fell from 86 to one and reverse reports from 38 to one. The two remaining reports came from the same background (index 460). At 8 ms the three new reports came from indices 314 and 460. In particular, three reports do not represent three independent backgrounds.

### How large was the reduction?

Each background contributes four incomplete windows per lag. R is the intact false rate minus the edited rate. Use 10,000 paired resamples of intact backgrounds stratified by target level. Units below are percentage points.

| Quantity | Estimate | 95% percentile interval | Range omitting one background |
|---|---:|---:|---:|
| R at 4 ms | 16.15 | 14.45 to 17.90 | 16.032 to 16.182 |
| R at 8 ms | −0.15 | −0.40 to 0.00 | −0.150 to −0.050 |
| **R at 4 minus R at 8** | **16.30** | **14.60 to 18.05** | **16.182 to 16.333** |
| Edited rate at 4 minus 8 | −0.05 | −0.15 to 0.00 | −0.050 to 0.000 |

The primary contrast cleared the predeclared two-point margin and positive lower limit. It was positive for 207 backgrounds and zero for 293. It averaged 4.7 points for low targets and 27.9 for high targets. The small residual difference does not establish equivalence.

### Cost on complete pairs

Restore the target click in both orders. Remove the same competitor pulse from both members of the pair. Each row has 500 paired backgrounds. Count an exact label and all six correct gap comparisons in **both** orders. Losses and gains are gross transitions from the intact mixture. The last two columns compare with the 362 correct pairs without competition.

| Lag | Pulse removed | Intact correct | Edited correct | Lost | Gained | Lost vs solo | Gained vs solo |
|---|---:|---:|---:|---:|---:|---:|---:|
| 4 ms | 4 | 153 | 202 | 0 | 49 | 161 | 1 |
| 4 ms | 5 | 153 | 168 | 1 | 16 | 194 | 0 |
| 8 ms | 4 | 198 | 198 | 0 | 0 | 166 | 2 |
| 8 ms | 5 | 198 | 241 | 0 | 43 | 127 | 6 |

The loss at 4 ms after removing pulse 5 occurred on background 52. The forward order failed the screen while the reverse order remained correct. All four cells met the two proposed cost limits (at most 20 residual false reports per 1,000 and 10 gross losses per 500). **All four still missed 50% coverage.** At 4 ms after removing pulse 5 there were 28 forward-only and 41 reverse-only readings, 263 double refusals and zero wrong complete pairs. False readings on gap swaps rose from 6 to 46 per 1,000, exceeding the 2% control limit. This shows why success on deletions alone is insufficient.

### Scope and independent checks

Across both families, all three durations and all five missing positions, 4 ms yielded 500 to 35 false reports per 30,000, with 490 cleared and 25 added. At 8 ms the change was 22 to 57, with 12 cleared and 47 added. Each of the 60 post-removal deletion rates met the 2% limit. Complete-pair loss can be greater elsewhere. For 200 ms W2 at 4 ms, removing the fifth competitor pulse lost 30 correct pairs per 500. These broader comparisons are descriptive and share the same 500 backgrounds.

Two signal readers agreed on 345,000 evaluation windows, including 47,421 eligible timing vectors and assignment counts. The independent [scalar recount](../../experiments/rhythm-delay/near_check.py) agreed on 120 rows of 28 fields. A separate [integer-weighted calculation](../../experiments/rhythm-delay/near_verify.py) verified all 12,000 target schedules and reproduced the estimates, intervals and influence ranges. No exclusions or scoring changes.

[Commands and field definitions](../../experiments/rhythm-delay/README.md#follow-up--remove-one-competitor-pulse) · [Deletion and transition counts](../../experiments/rhythm-delay/near-test-counts.txt) · [Complete pairs and controls](../../experiments/rhythm-delay/near-test-pairs.txt)

The nearest pulse can account for most of this lag contrast in this simulator. Removing it also changes interference and can move a beam, endpoint or screen decision. A selective deletion requires information unavailable to D2 on real mixtures. No source attribution or field performance follows. A fresh comparison against deleting a fixed, more distant competitor pulse (for example pulse 3 for these two vacancies) could test whether proximity matters beyond removing one pulse anywhere.

## Nearest versus third on a new panel

**At 4 ms, removing the nearest competing click prevented 322 false labels that remained after removing pulse 3. But removing pulse 5 raised errors on gap swaps from 4 to 50 per 1,000 compared with removing pulse 3.** A method that solves the missing-click challenge alone can still accept the wrong order.

[Plan fixed before scoring](https://github.com/eugeneasib/whales2human/blob/c79544ac65977c2533e626e45fe82642f7531782/experiments/rhythm-delay/third-plan.md) · [Code and commands](../../experiments/rhythm-delay/README.md#pulse-3-as-a-comparison) · [Counts](../../experiments/rhythm-delay/third-test-counts.txt) · [Direct transitions](../../experiments/rhythm-delay/third-test-direct.txt) · [Complete pairs and controls](../../experiments/rhythm-delay/third-test-pairs.txt)

The previous result (325 to 2 on omissions and 6 to 46 on swaps) motivated this test. All 12 development and 500 evaluation backgrounds are new. D2, the waveform model and the fixed cuts are unchanged. In matched copies of each mixture remove only pulse 3 or only the closest competing pulse. For these schedules the closest pulse always has the same index as the missing target click, including after the displacement. This comparison controls how many competing pulses remain. The pulses can differ in level, phase, local interference and whether they contribute an endpoint.

### Missing clicks at 202 ms in P5

Each row has 1,000 incomplete target windows split equally between the two orders. The last two columns count changes from removing pulse 3 to removing the nearest pulse.

| Lag | Missing target | No competitor | Intact | Remove 3 | Remove nearest | Cleared | Added |
|---|---:|---:|---:|---:|---:|---:|---:|
| 4 ms | 4 | 1 | 202 | 202 | 0 | 202 | 0 |
| 4 ms | 5 | 2 | 120 | 120 | 0 | 120 | 0 |
| 8 ms | 4 | 1 | 1 | 1 | 1 | 0 | 0 |
| 8 ms | 5 | 2 | 0 | 0 | 0 | 0 | 0 |

At 4 ms, removing pulse 3 preserved all 322 false issuances on the same opportunities. All 202 for slot 4 were forward. The 120 for slot 5 split 84 forward and 36 reverse, including 33 backgrounds with both false. At 8 ms the one false report was the same reverse example (background 386) for both removals. A zero observed difference there provides no general equivalence bound.

D is the rate after removing pulse 3 minus the rate after removing the nearest pulse, averaged over both orders and slots 4 and 5 within each background. D was **16.10 percentage points at 4 ms** and **0.00 at 8 ms**. The predeclared difference D(4) minus D(8) was **16.10 points** (95% paired percentile interval 14.40–17.80). This passed the two-point margin and positive lower limit. There were 212 positive, 288 zero and no negative background differences. The low and high target strata averaged 5.5 and 26.7 points. Deleting any one background gave 15.982–16.132 points. In 10,000 resamples within strata, D(4) had the same limits as the interaction and D(8) was zero in every resample.

### Swapped gaps and the cost in complete pairs

Swap gaps 2 and 3 before jitter. The last two target centers are unchanged. The table counts these controls separately from the unmodified complete pairs. Each row represents one physical edit, with no duplication of the pulse 3 control. Paired losses and gains compare each edit with the intact mixture. Both forms must have the right label and all six gap comparisons correct.

| Lag | Removed | False swaps / 1,000 | Both correct / 500 | Forward only | Reverse only | Any error | Both refused | Lost | Gained |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Either | No competitor | 2 | 376 | 10 | 14 | 0 | 100 | — | — |
| 4 ms | None | 5 | 166 | 17 | 38 | 0 | 279 | — | — |
| 4 ms | 3 | 4 | 166 | 17 | 38 | 0 | 279 | 0 | 0 |
| 4 ms | 4 | 2 | 217 | 4 | 3 | 0 | 276 | 4 | 55 |
| 4 ms | 5 | 50 | 180 | 27 | 45 | 0 | 248 | 0 | 14 |
| 8 ms | None | 6 | 216 | 4 | 3 | 0 | 277 | — | — |
| 8 ms | 3 | 6 | 214 | 4 | 3 | 0 | 279 | 2 | 0 |
| 8 ms | 4 | 2 | 216 | 4 | 3 | 0 | 277 | 0 | 0 |
| 8 ms | 5 | 5 | 248 | 4 | 4 | 0 | 244 | 0 | 32 |

Relative to **removing pulse 3**, switching to removal of pulse 4 at 4 ms lost four correct pairs and gained 55. Switching to pulse 5 lost none and gained 14. At 8 ms those two switches lost none and gained 2 and 34 respectively. Even the best edited cell reached only 248/500. Target-free and endpoint-only controls yielded no labels in these P5 cells.

At 4 ms switching from pulse 3 to pulse 5 cleared one false swap label and added 47. All 50 false swap labels after pulse 5 removal were on the forward control. At 8 ms the same switch cleared five but added four. The nearly unchanged total masks the turnover. As an illustrative counterexample, on synthetic background 21 at 4 ms the swapped forward target spanned samples 660 to 3892. Removing pulse 3 gave a refusal. Removing pulse 5 yielded a forward P5 label with anchors 724 and 3892. The reported start coincides with the competing onset. This example does not identify a source.

The proposed joint cost check passed 3/4 conditions for nearest removal and 2/4 for pulse 3. Neither passed all four. Pulse 3 failed the omission limit at 4 ms for both positions. Nearest removal failed the swap limit at 4 ms for slot 5 (5.0% versus the 2% budget). Every edited P5 condition at 202 ms also fell below the 50% coverage requirement.

### Checks and limits

Across W2 and P5, three durations and two slots, false reports on incomplete windows were 462 after removing pulse 3 versus 7 after nearest removal per 12,000 at 4 ms, and 11 versus 12 at 8 ms. Removing competitor pulse 5 at 4 ms gave 29, 31 and 50 false P5 swap labels per 1,000 at 198, 200 and 202 ms respectively. The largest gross loss against the intact mixture was 32/500 complete W2 pairs at 200 ms after that same removal. These comparisons reuse backgrounds and are descriptive.

Both frozen signal implementations agreed on 219,000 evaluation windows, including 33,020 eligible timing and assignment checks. An independent tally matched all 96 rows of 27 fields. A separate calculation reproduced 12,000 schedules, 24 direct transition rows, the estimates, percentile limits and leave-one-background ranges. No exclusions or changes after scoring. All inputs are synthetic under [S4955M](../../SOURCES.md#s4955m). Selecting a pulse to remove requires information unavailable to D2. This tests a proposed mechanism within one simulator. A next test could hold the original onset and span fixed when pulse 5 is removed and check how many false swaps remain on new backgrounds.

## Which timing estimate changes the swap result?

**After removing competing pulse 5 at 4 ms, D2 accepted 55 of 1,000 swapped orders. Holding the estimated onset at its pre-edit value left 54 errors. Holding duration alone left seven.** The duration intervention also lost 15 correct complete pairs out of 500, with no gains.

[Plan fixed before scoring](https://github.com/eugeneasib/whales2human/blob/9829861af186c4a575bd7a0f2c642755367ea289/experiments/rhythm-delay/anchor-plan.md) · [Code and commands](../../experiments/rhythm-delay/README.md#onset-and-duration-controls) · [Counts](../../experiments/rhythm-delay/anchor-dev-counts.txt) · [Joint outcomes and timing changes](../../experiments/rhythm-delay/anchor-dev-details.txt) · [Rates with intervals](../../experiments/rhythm-delay/anchor-dev-rates.txt)

This development diagnostic used 12 implementation checks and 500 disjoint new backgrounds. The preceding 50 versus four swap errors motivated it. On each P5 mixture at 202 ms, read the unedited waveform first, even if D2 would ultimately refuse it. Delete the indicated competing pulse and compare four readings of exactly the same edited signal. The free reader is unchanged D2. Each lock restores one or both estimates from the unedited read. Beam selection always uses the edited signal. The duration lock also changes the candidate starts, screen and assignment geometry. A separate onset lock fixes the final start after screening. The simulator supplies the edit. The reader never receives true timings.

### Removing competitor pulse 5

The omission control lacks target click 5. Swap controls contain all target clicks with gaps 2 and 3 exchanged. Correct pairs require both orders with all six gap comparisons correct. Loss and gain are matched to the free read of that same edit. Refusals count individual complete windows.

| Lag | Lock | False omissions / 1,000 | False swaps / 1,000 | Correct pairs / 500 | Lost / gained | Refusals / 1,000 |
|---|---|---:|---:|---:|---:|---:|
| 4 ms | Neither | 0 | 55 | 173 | 0 / 0 | 578 |
| 4 ms | Onset | 0 | 54 | 166 | 7 / 0 | 600 |
| 4 ms | Duration | 0 | 7 | 158 | 15 / 0 | 644 |
| 4 ms | Both | 0 | 7 | 158 | 15 / 0 | 644 |
| 8 ms | Neither | 2 | 4 | 241 | 0 / 0 | 514 |
| 8 ms | Onset | 2 | 4 | 224 | 17 / 0 | 547 |
| 8 ms | Duration | 0 | 1 | 204 | 37 / 0 | 587 |
| 8 ms | Both | 0 | 1 | 204 | 37 / 0 | 588 |

Both locks reduced the swap error rate by **4.8 percentage points** at 4 ms (95% interval 3.5–6.1) and **0.3 points** at 8 ms (0.0–0.7). The predeclared difference was **4.5 points** (3.2–5.9), above the two-point margin with a positive lower bound. We resampled whole backgrounds within level 10,000 times. Low and high levels gave 6.6 and 2.4 points. Dropping one background at a time gave 4.309–4.609. There were 47 positive, 450 zero and three negative differences.

Duration alone left the same swap errors as both locks at each lag. No new false swaps appeared in either comparison to free. With both locks, 47 forward and one reverse error disappeared at 4 ms. Two forward and one reverse disappeared at 8 ms. At 4 ms the duration intervention also increased the absolute complete-window issuance imbalance to 14/500 (2.8 points), above the proposed two-point limit. At 8 ms the onset-only intervention forced six infeasible time combinations on omissions. All six stayed in the denominator as refusals.

**Exploratory breakdown after counting.** Of the 48 errors cleared by both locks at 4 ms, all had different duration estimates before and after the edit, while only one had a different onset. The locked read failed the projected screen in eight, failed agreement of the interior votes in 22 and failed the amplitude test in 18. On synthetic background 0 the forward swap had the same start, sample 697, throughout. D2 switched from a duration of 3,200 samples to 3,168 after editing. It accepted the forward order. Restoring 3,200 returned it to disagreement. Neither estimate equals the target's 3,232 samples.

### Other controls and limits

- Removing competing pulse 4 gave one false omission per 1,000 at each lag with every timing rule. Swaps gave four at 4 ms and one at 8 ms. All four timing rules gave 196 and 204 correct pairs per 500 respectively. No correct pair changed membership.
- With all competing pulses present, at 4 ms the reader gave 195 and 136 false reports per 1,000 missing target click 4 and 5 respectively. At 8 ms these counts were one and two. Removing competitor pulse 3 yielded identical totals. Swaps gave seven and six errors for the intact train and the same totals after removing pulse 3. Intact complete pairs were 158 and 204, compared with 158 and 202 after removing pulse 3.
- There were zero labels on 500 pure noise windows. Target-free mixtures and endpoint-only controls each yielded at most one label per 500 in any condition. No complete assignment gave a wrong form or gap order. All conditions failed the proposed 90% paired coverage limit. Even the best result was 241/500. Several unchanged or near-zero counts cannot establish equivalence.
- The two implementations agreed on 84,500 readings of 36,500 distinct input windows. The ordinary reader also reproduced the unconstrained decisions. Separate code matched 24 rows of 27 fields and the three interval estimates. No exclusions or threshold changes. All scenes are synthetic development material under [S4955M](../../SOURCES.md#s4955m). There is no field validation or evidence of behavior.

The interaction supports sensitivity to fitted duration in this simulator. A pre-edit waveform is unavailable in a single-window application. A subsequent comparison should test whether accounting for a missing position, fitting two trains, or jointly estimating timing and assignments can recover correct pairs without accepting wrong orders. Keep the final comparison separate from these development backgrounds.
