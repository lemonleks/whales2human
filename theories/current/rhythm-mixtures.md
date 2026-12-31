# A reader that separates two trains lost the forward rhythm at 4 ms

30 December 2026 · @eugeneasib with OpenAI Codex · synthetic methods comparison · open question

**B read both orders in 103 of 400 pairs in its worst condition. D2 read 114.** For both readers this was P5 at 202 ms with another train starting 4 ms later. B made fewer false reports when a click was removed. But it read 105 of 400 complete forward trains and 374 of 400 reverse trains. Counting correct reports without counting refusals would miss this failure.

## Why compare the readers?

[T-4950](https://github.com/DenisSergeevitch/whales2human/pull/4950) eliminated 317 discrepancies while reducing joint coverage from 3,315 to 2,816 pairs in 4,000. [T-5118](https://github.com/eugeneasib/whales2human/blob/9feb737ed08f992886b6dae8ea268aab53d3f7af/theories/current/rhythm-delay.md#which-timing-estimate-changes-the-swap-result) found that restoring the fitted duration after removing competing pulse 5 at 4 ms cut 55 false swap reports to seven per 1,000, losing 15 correct pairs per 500. That required the pre-edit signal. We saw both results before planning. Here a reader sees only the current four-channel waveform and returns a decision at the end of the window.

The [plan](https://github.com/eugeneasib/whales2human/blob/9fa96921c43bd4a7d8f2e93df231d54e46cb9513/experiments/rhythm-mixtures/plan.md) and [implementation choices](https://github.com/eugeneasib/whales2human/blob/57d3e305c3bea99eb322f904e5ade841394d7e20/experiments/rhythm-mixtures/decisions.md) preceded scoring. We kept each generated background and every derived window together, splitting eight implementation checks, 100 calibration, 120 development and 400 evaluation backgrounds by disjoint generator keys. Every background yields 12 regimes, with one pair of orders in each of two families per regime. All 360 windows stay in the denominator of their respective tests. No exclusions. Backgrounds are independent draws by design. Their variants are dependent.

D2 fits variable duration and requires an unambiguous five-peak assignment. A fits five positions allowing one explicit omission, with a separation margin. B first fits and removes one competing peak set. C combines source and target scores for up to two candidate sets and the no-competitor alternative. B and C know the simulator's fixed competing intervals. No version sees the injected times or source labels. A partial report counts as a refusal on a complete train. A full label must match the order and all six pairwise relations of the measured gaps, including ties. Any full label on an omission, swap, background or endpoints-only window counts as false.

## Selection before evaluation

The [calibration table](../../experiments/rhythm-mixtures/cal-counts.txt) determines one floor per candidate. We then minimized worst excess over the position-specific false limits, swap, background, endpoints and wrong-pair limits on [development](../../experiments/rhythm-mixtures/dev-counts.txt). Smaller excess takes priority over higher minimum pair coverage. The remaining tie breakers are in the plan.

| Reader | Largest excess in points | Minimum pairs / 120 | Cells failing / 24 | Sum of pairs / 2,880 |
| --- | ---: | ---: | ---: | ---: |
| D2 | 18.83 | 40 | 24 | 1,637 |
| A 3.75 | 16.33 | 37 | 11 | 2,284 |
| B 4.25 | 0.50 | 34 | 13 | 2,418 |
| C 4.25 | 14.67 | 62 | 13 | 2,447 |

C had higher minimum coverage. It also accepted 40 of 240 W2 trains missing the last click at 4 ms and 202 ms. B's worst control was six of 240 P5 trains missing click 4 under impulsive noise. At 4 ms and 202 ms it read only 36 forward versus 110 reverse P5 trains, losing 26 and gaining 20 pairs relative to D2. We [froze B at 4.25](https://github.com/eugeneasib/whales2human/blob/37bf6f3752eb2abd7e200d6e1287a4a6677d4075/experiments/rhythm-mixtures/selection.txt) for the diagnostic comparison. We kept the selected reader unchanged. The code commit came after development and before the single evaluation run.

## One evaluation on fresh backgrounds

The prediction required a gain of at least five percentage points in minimum pair recovery with a positive lower bound and all engineering limits met. The minimum fell from 28.50% to 25.75%. The difference was **−2.75 points**, with a paired 95% percentile interval of **−8.50 to +3.00**. Its upper limit falls below the planned five-point gain. Its inclusion of zero leaves the direction of the underlying difference uncertain.

Each of 10,000 resamples kept both levels at 200 whole backgrounds and recomputed the two minima over all 24 cells. Leaving out one background at a time gave −3.01 to −2.51 points. At the lower target level the minima rose from 10 to 28 pairs per 200 (+9 points). At the higher level they fell from 104 to 75 (−14.5 points). These are separate minima within each level.

| Across the fixed 24 cells | D2 | B 4.25 |
| --- | ---: | ---: |
| Correct pairs / 9,600 | 5,287 | 8,163 |
| Full reports on complete targets / 19,200 | 11,024 | 17,018 |
| Correct full reports / issued | 11,016 / 11,024 | 17,018 / 17,018 |
| Duration within eight samples / issued | 10,987 / 11,024 | 17,018 / 17,018 |
| Pairs with a wrong report / 9,600 | 7 | 0 |
| Refusals including partials / 19,200 | 8,176 | 2,182 |
| False swaps / 19,200 | 74 | 2 |
| False complete labels on omissions / 96,000 | 698 | 189 |
| Background-only full labels / 4,800 | 3 | 0 |
| Endpoints-only full labels / 4,800 | 3 | 0 |
| Cells passing all proposed limits / 24 | 0 | 15 |

These are exposure counts from 400 backgrounds. B gained 3,060 pairs and lost 184. Across the six sign comparisons D2 recorded four errors in each and B recorded zero in each. The same incorrect window can contribute several sign errors. The mean advantage in pairs did not extend to the worst cell.

### Where the decisions changed

- In the worst cell B lost 74 D2 pairs and recovered 63 others. It cut full labels on swaps from 7 to 0 per 800 and on omitted trains from 262 to 2 per 4,000. For missing positions 4 and 5 separately this was 146 to 1 and 98 to 1 per 800. At 8 ms and 202 ms B gained 213 pairs and lost one in P5. It gave five false reports in 4,000 omissions there, compared with three for D2.
- B issued a full label on exactly one direction in 273 of the 400 worst-cell pairs. Only two were forward alone and 271 were reverse alone. D2 had 24 forward alone, 22 reverse alone, one pair with a wrong report and 239 double refusals. B had 24 double refusals. Thus fewer total refusals (524 to 321 per 800) coexisted with a larger imbalance.
- A descriptive breakdown after scoring found that 294 of those 321 B refusals were partial readings. B marked position 4 missing on **276 complete forward and five complete reverse trains** out of 400 each. On the 4,000 actually incomplete windows it returned a partial reading 1,693 times, marking the true missing slot 1,689 times. Of the 1,693 margins, 1,676 had no runner-up. The finite search can be decisive and still miss a present click.
- On the burst challenge, B accepted 17 of 800 trains missing click 5 in each family (2.125%, descriptive interval 0.875–3.625%). The limit was 16. The repeated errors across families share backgrounds. On P5 with echo the false swap count fell from 38 to zero per 800, while pair coverage reached 355 of the required 360. Weak endpoints left both families below 270 pairs.

### All regimes

Each row has 400 pairs, 800 swaps and 800 omissions **per position**. Lost and gained refer to correct pairs relative to D2. Forward only, reverse only, wrong and both refused complete the pair partition for B. Coverage requires 360 pairs. One limits one-sided issuance to 20 pairs, direction limits the absolute difference in issuance to eight windows and miss5 flags more than 16 full labels with slot 5 missing. The [full counts](../../experiments/rhythm-mixtures/test-counts.txt) include both directions and all nine joint outcomes for each reader.

| Regime | Family | D2 pairs | B pairs | Lost | Gained | B forward only | B reverse only | B wrong | B both refused | B swaps | B omissions 1–5 | B failed checks |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| solo198 | W2 | 320 | 378 | 4 | 62 | 7 | 3 | 0 | 12 | 0 | 0, 0, 0, 1, 0 | pass |
| solo198 | P5 | 293 | 376 | 2 | 85 | 7 | 6 | 0 | 11 | 0 | 0, 1, 0, 1, 0 | pass |
| solo200 | W2 | 326 | 376 | 9 | 59 | 7 | 6 | 0 | 11 | 0 | 0, 1, 0, 2, 0 | pass |
| solo200 | P5 | 295 | 368 | 5 | 78 | 10 | 14 | 0 | 8 | 0 | 0, 1, 0, 0, 2 | one |
| solo202 | W2 | 321 | 367 | 7 | 53 | 9 | 10 | 0 | 14 | 0 | 0, 1, 0, 1, 4 | pass |
| solo202 | P5 | 286 | 367 | 3 | 84 | 11 | 7 | 0 | 15 | 0 | 0, 1, 0, 1, 3 | pass |
| lag4-198 | W2 | 149 | 378 | 0 | 229 | 7 | 3 | 0 | 12 | 0 | 0, 0, 0, 1, 0 | pass |
| lag4-198 | P5 | 143 | 377 | 0 | 234 | 7 | 5 | 0 | 11 | 0 | 0, 1, 0, 1, 0 | pass |
| lag4-200 | W2 | 181 | 376 | 1 | 196 | 7 | 6 | 0 | 11 | 0 | 0, 1, 0, 2, 0 | pass |
| lag4-200 | P5 | 174 | 340 | 1 | 167 | 9 | 42 | 0 | 9 | 0 | 0, 1, 0, 0, 2 | coverage, one, direction |
| lag4-202 | W2 | 136 | 367 | 1 | 232 | 9 | 10 | 0 | 14 | 0 | 0, 1, 0, 1, 4 | pass |
| lag4-202 | P5 | 114 | 103 | 74 | 63 | 2 | 271 | 0 | 24 | 0 | 0, 0, 0, 1, 1 | coverage, one, direction |
| lag8-198 | W2 | 174 | 378 | 0 | 204 | 7 | 3 | 0 | 12 | 0 | 0, 0, 0, 1, 0 | pass |
| lag8-198 | P5 | 172 | 377 | 1 | 206 | 7 | 5 | 0 | 11 | 0 | 0, 1, 0, 1, 0 | pass |
| lag8-200 | W2 | 200 | 376 | 2 | 178 | 7 | 6 | 0 | 11 | 0 | 0, 1, 0, 2, 0 | pass |
| lag8-200 | P5 | 189 | 371 | 4 | 186 | 10 | 11 | 0 | 8 | 0 | 0, 1, 0, 0, 2 | one |
| lag8-202 | W2 | 164 | 367 | 1 | 204 | 9 | 10 | 0 | 14 | 0 | 0, 1, 0, 1, 4 | pass |
| lag8-202 | P5 | 155 | 367 | 1 | 213 | 11 | 7 | 0 | 15 | 0 | 0, 1, 0, 1, 3 | pass |
| weak202 | W2 | 274 | 265 | 24 | 15 | 1 | 4 | 0 | 130 | 0 | 0, 1, 1, 1, 4 | coverage |
| weak202 | P5 | 254 | 266 | 15 | 27 | 2 | 4 | 0 | 128 | 0 | 0, 1, 1, 0, 3 | coverage |
| burst202 | W2 | 197 | 248 | 8 | 59 | 15 | 20 | 0 | 117 | 0 | 4, 9, 8, 8, 17 | coverage, one, miss5 |
| burst202 | P5 | 167 | 254 | 2 | 89 | 13 | 16 | 0 | 117 | 2 | 4, 16, 10, 10, 17 | coverage, one, miss5 |
| echo202 | W2 | 318 | 366 | 7 | 55 | 9 | 11 | 0 | 14 | 0 | 0, 1, 1, 1, 7 | pass |
| echo202 | P5 | 285 | 355 | 12 | 82 | 14 | 15 | 0 | 16 | 0 | 0, 1, 0, 1, 5 | coverage, one |

## Checks and limits

[Commands, file guide and source credit](../../experiments/rhythm-mixtures/README.md) · [Joint counts](../../experiments/rhythm-mixtures/test-counts.txt) · [Uncertainty by regime](../../experiments/rhythm-mixtures/test-rates.txt)

Two D2 implementations agreed on the 144,000 evaluation windows. A separately implemented single-window reader agreed with B on the first two shuffled windows per background, 800 decisions in all. This was a subset check for B. Scalar and vector scoring agreed on all 48 final rows, including the nine joint outcomes, signs, gross changes and omission positions. Two calculations of the primary interval agreed. A separate exact rational ranking confirmed selection. These are computational checks by Codex on one generated sample. No external review or field test has occurred.

Duration uses D2's fitted endpoints and B's assigned peak times. A span within eight samples does not establish absolute onset accuracy or source identity. The two orders can differ in peak separation by construction. In forward P5 at 202 ms the fourth target occurs at sample 2,295 relative to onset, plus jitter from −16 to 16. The fourth competing peak at 4 ms is centered at 2,304. This puts many centers within the ±20-sample local-maximum neighborhood. In reverse P5 the nominal fourth target is at 2,553. At 8 ms the competing center moves to 2,368. This geometry suggests a mechanism for direction-dependent losses. The comparison does not isolate its causal contribution.

Unknowns include the realism of the waveforms, level mixture, jitter, competing schedule, echoes and impulsive noise. Even zero observed errors can produce a degenerate empirical interval. No simultaneous bound across regimes is claimed. No listener, behavioral response or communication outcome was studied. An external check would require independent reference timing and source attribution, blinded annotation of both orders and negatives, group-level separation including reused background segments, and published aggregate counts of disagreements, exclusions and refusals. Any modified reader needs a new evaluation sample.

The question remains open. On new development backgrounds, vary the fourth competing pulse time alone at fixed onset, span and signal levels. Test whether removing its proximity to the forward P5 peak reduces erroneous partials at slot 4 without raising false full labels on genuine omissions. A persistent directional loss after separating those centers would count against that mechanism.

## Moving only competing pulse 4

30 December 2026 · [Follow-up plan before scoring](https://github.com/eugeneasib/whales2human/blob/93b0633cd766d8c50d8d52752c5bb2b4d6ac6ac2/experiments/rhythm-mixtures/shift-plan.md) · [Commands and checks](../../experiments/rhythm-mixtures/README.md#moving-only-competing-pulse-4) · [All counts](../../experiments/rhythm-mixtures/shift-counts.txt) · [Rates](../../experiments/rhythm-mixtures/shift-rates.txt) · [Paired contrasts](../../experiments/rhythm-mixtures/shift-effects.txt)

**Separating the fourth pulse recovered some pairs, but moving it slightly earlier produced 468 false completions.** We held the competing onset 4 ms later, the target span at 202 ms, and all other pulses and waveforms fixed within each of 512 new synthetic development backgrounds. Each reader saw only individual shuffled waveforms. The earlier evaluation remains unchanged.

### Primary comparison

Moving the interfering pulse 64 samples (4 ms) later changed B's P5 counts as follows. The proposed joint prediction failed two of three requirements. The intervals are pointwise 95% paired percentiles from 10,000 whole-background resamples within level.

| Outcome | Zero shift | +64 | Effect in percentage points | Proposed requirement |
| --- | ---: | ---: | ---: | --- |
| Complete forward inputs marked as missing click 4 | 358/512 | 264/512 | Reduction 18.36 (15.04 to 21.68) | At least 20 with positive lower limit. Point estimate fell short, interval includes 20. |
| Correct pairs | 134/512 | 222/512 | Gain 17.19 (13.87 to 20.51) | At least 10 with positive lower limit. Met. |
| Full reports with click 4 missing | 0/1,024 | 1/1,024 | Increase 0.098 (0 to 0.293) | At most 2% and no count increase. The count rose by one. |

B lost two correct pairs and gained 90. Its refusals on complete inputs fell from 411 to 317 of 1,024. It issued 228 forward and 479 reverse full labels at +64. Coverage remained far below 461 pairs, and the directional difference was 251 windows against a limit of 10. The four-sample proximity count among the 264 remaining forward flags was 257. Even with the interfering pulse physically displaced, the algorithm could still assign a peak near the target time to its unchanged competing template.

At low and high levels the reductions in false fourth-slot flags were 27.73 and 8.98 points. Pair gains were 25.39 and 8.98 points. Removing one background at a time gave 18.20–18.59 points for the flag reduction, 17.03–17.42 for pair gain and 0–0.098 for the change in false completions. A single additional error is enough to miss the strict count rule. The data do not establish an increase in the underlying false rate.

### Why the apparent recovery is unsafe

Every P5 row below represents 512 complete pairs, 512 full forward inputs and 1,024 genuine fourth omissions across both directions. The competitor starts at the same time in all five conditions. A4.25 skips B's entire competing-source stage, including the ambiguity veto. It differs from the earlier calibrated A3.75. No candidate was replaced.

| Reader | Pulse shift in samples | Correct pairs | Lost | Gained | Forward labels | Reverse labels | False missing-4 flags forward | False full on omission 4 | False full on swaps |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| B4.25 | 0 | 134 | 0 | 0 | 134 | 479 | 358 | 0 | 0 |
| B4.25 | -64 | 222 | 2 | 90 | 228 | 479 | 253 | 1 | 0 |
| B4.25 | -16 | 348 | 2 | 216 | 364 | 479 | 128 | 468 | 0 |
| B4.25 | 16 | 221 | 3 | 90 | 227 | 479 | 239 | 6 | 0 |
| B4.25 | 64 | 222 | 2 | 90 | 228 | 479 | 264 | 1 | 0 |
| A4.25 | 0 | 188 | 0 | 0 | 212 | 207 | 1 | 174 | 4 |
| A4.25 | -64 | 271 | 0 | 83 | 278 | 373 | 0 | 0 | 1 |
| A4.25 | -16 | 328 | 2 | 142 | 375 | 372 | 2 | 410 | 0 |
| A4.25 | 16 | 176 | 16 | 4 | 182 | 195 | 0 | 84 | 4 |
| A4.25 | 64 | 271 | 0 | 83 | 278 | 373 | 0 | 0 | 1 |

B recovered the most P5 pairs at −16 samples (−1 ms). Its 468 false completions in 1,024 fourth omissions (45.70%, interval 44.43–46.88%) greatly exceed the limit of 20. At +16 the corresponding count was six. At −64 and +64 the paired counts matched, while the numbers of false missing-4 flags differed. B recovered 473 W2 pairs in every condition and passed all five W2 cells. It failed all five P5 cells. A4.25 failed all ten cells. The [full table](../../experiments/rhythm-mixtures/shift-counts.txt) includes refusals, every omission, swaps, sign errors and the shared negatives. These are dependent conditions on the same backgrounds.

Two [descriptive checks](../../experiments/rhythm-mixtures/shift_details.py) followed the planned analysis.

1. All 468 false fourth-omission completions at −16 came from the 512 forward windows. In 465 the reported fourth time lay within four samples of the displaced competitor center. Independent waveform reconstruction and single-window reading reproduced these three counts.
2. On the 264 complete forward inputs that B marked as missing click 4 at +64, A returned a full forward label 105 times. In all 105 B had assigned that very peak to the competing train. We checked the peak sets on these inputs with a second implementation. This comparison concerns algorithmic assignments. The physical origin of a peak can be ambiguous.

These results limit a simple collision explanation. The temporal displacement changes both peak spacing and agreement with B's internal clock. Changing only the assumed competitor clock while holding a waveform fixed would help separate those effects on a new development sample. Such a supplied clock would be a diagnostic aid unavailable in general use. This study supports no field, behavior or source-identification claim.

## Testing the assumed clock on the same input

30 December 2026 · [Plan committed before scoring](https://github.com/eugeneasib/whales2human/blob/6ac19c2cc4df5eb7c4511530af904aa71b03dbc9/experiments/rhythm-mixtures/template-plan.md) · [Commands](../../experiments/rhythm-mixtures/README.md#testing-the-assumed-clock-on-the-same-input) · [All counts](../../experiments/rhythm-mixtures/template-counts.txt) · [Rates](../../experiments/rhythm-mixtures/template-rates.txt) · [Paired contrasts](../../experiments/rhythm-mixtures/template-effects.txt)

**Matching the clock removed 359 false completions yet cost 197 net pairs at −16 samples.** When the competing pulse was 64 samples late, matching its timing instead restored 168 net pairs. A template that knows the correct offset cannot guarantee safe paired recovery.

For 400 new development backgrounds we crossed three actual displacements of competing click 4 with three fixed assumptions about it. At each actual displacement, the same raw waveforms and the same peak lists went through all three settings. We changed one offset in the competing-peak search. No input was assigned its best setting. Each comparison below is against the original zero template **on the same signal**. The first competing pulse remained 4 ms late, the target duration 202 ms. The two predicted comparisons were fixed after seeing the earlier displacement panel and before this run.

| Actual displacement | Outcome on P5 | Template zero | Matched template | Paired effect in points (95% interval) |
| --- | --- | ---: | ---: | ---: |
| −16 | False full reports on fourth omissions | 359/800 | 0/800 | Reduction 44.875 (43.375 to 46.375) |
| −16 | Correct pairs | 292/400 | 95/400 | Change −49.25 (−56.75 to −41.50) |
| −16 | False missing-4 flags on complete forward inputs | 75/400 | 276/400 | Reduction −50.25 (−57.75 to −42.50) |
| +64 | False full reports on fourth omissions | 0/800 | 0/800 | Observed change 0 (0 to 0) |
| +64 | Correct pairs | 196/400 | 364/400 | Change +42 (37.25 to 46.75) |
| +64 | False missing-4 flags on complete forward inputs | 174/400 | 6/400 | Reduction 42 (37 to 47) |

At −16 the observed error reduction cleared 20 points and the residual error limit. The allowed cost was 20 net pairs. B lost 266 and gained only 69. Refusals rose from 128 to 331 per 800 complete inputs. The reverse issuance count held at 374/400 while forward issuance fell from 298 to 95. At +64 the reader lost zero and gained 168 pairs. Both predicted improvements exceeded 20 points and both lower limits exceeded zero. The first comparison failed its cost requirement, so the joint prediction failed.

### All fixed templates on P5

Each row has 400 pairs and 400 fourth omissions per direction. Lost and gained are relative to the zero template at the indicated actual shift. Unilateral means more than 5% of pairs with only one full report. Direction means a gap above two points in issuance. Miss4 means more than 16 false labels on the 800 combined fourth omissions. Pairs means coverage below 360 of 400.

| Actual | Assumed | Correct pairs | Lost | Gained | Full forward | Full reverse | Refusals / 800 | False fourth omissions forward | Reverse | Failed limits |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 0 | 0 | 134 | 0 | 0 | 135 | 374 | 291 | 0 | 0 | direction, pairs, unilateral |
| 0 | -16 | 260 | 96 | 222 | 264 | 374 | 162 | 362 | 0 | direction, miss4, pairs, unilateral |
| 0 | 64 | 362 | 0 | 228 | 367 | 374 | 59 | 362 | 0 | miss4 |
| -16 | 0 | 292 | 0 | 0 | 298 | 374 | 128 | 359 | 0 | direction, miss4, pairs, unilateral |
| -16 | -16 | 95 | 266 | 69 | 95 | 374 | 331 | 0 | 0 | direction, pairs, unilateral |
| -16 | 64 | 366 | 0 | 74 | 372 | 374 | 54 | 359 | 0 | miss4 |
| 64 | 0 | 196 | 0 | 0 | 198 | 374 | 228 | 0 | 0 | direction, pairs, unilateral |
| 64 | -16 | 172 | 183 | 159 | 174 | 374 | 252 | 0 | 0 | direction, pairs, unilateral |
| 64 | 64 | 364 | 0 | 168 | 368 | 374 | 58 | 0 | 0 | pass |

All nine W2 cells passed with 364/400 pairs each. Only one P5 cell passed. The +64 template cleared the pair floor in all three P5 conditions, but accepted 362/400 forward omissions at actual zero and 359/400 at actual −16. None of the three fixed templates met every requirement. The same background contributes to all 18 cells. Every count of correct pairs includes all six sign checks and both directions.

### Sensitivity and interpretation

The cost at −16 was −59 points at low target level and −39.5 at high. Deleting any one background kept the change between −49.63 and −49.12 points. At +64 the gains were 39.5 and 44.5 points and the deletion range was 41.85 to 42.11. The intervals use 10,000 paired whole-background resamples within level. They are descriptive and the zero-width interval cannot establish zero population risk.

The offset alone can change which peaks are removed and whether the competing fit is ambiguous. Even a known offset leaves a severe tradeoff when the pulses are close. Matching the template in these tables requires identifying the simulation condition. There is no demonstration of automatic clock selection or successful source attribution. The original D2 versus D3 evaluation is unchanged. Before building a selector, check whether any choice shared across a background's complete and incomplete views could attain the coverage and false-report requirements together.

## Can a different template choice rescue the failed cells?

30 December 2026 · [Analysis plan](https://github.com/eugeneasib/whales2human/blob/fbd5517a59e15c649ee8d4fc560b5de2cd0d192e/experiments/rhythm-mixtures/bound-plan.md) · [Code and independent calculation](../../experiments/rhythm-mixtures/README.md#checking-the-shared-choice-bound) · [Counts and limits](../../experiments/rhythm-mixtures/bound-counts.txt)

**At −16 samples, even an oracle could recover at most 119 of the 400 P5 pairs under the 16-error limit.** This is a post hoc bound on the same development decisions as the preceding table. We saw those results before defining the calculation. The oracle can use the answers when choosing which of the three clocks to use for each background. It can also refuse the whole group. Its only restriction is that it must use the same choice for both complete orders and both inputs missing click 4 in that group. We even let it make separate choices by physical displacement and family.

For a fixed group, keep only the clock with the fewest false completions among those that read both complete orders correctly. If none can do so, refusal gives the same zero successes with zero errors. Every remaining group adds exactly one success. Taking the cheapest ones first maximizes the count because replacing a selected group by a cheaper unselected group preserves the number of successes and cannot increase the error count. This gives the exact maximum under the two constraints. More engineering checks can only lower it.

| Actual shift | Family | Success costs 0 errors | Costs 1 | Costs 2 | No clock succeeds | Maximum with 16 errors | Minimum errors for 360 pairs |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | P5 | 137 | 225 | 0 | 38 | 153 | 223 |
| −16 | P5 | 103 | 263 | 0 | 34 | 119 | 257 |
| +64 | P5 | 364 | 0 | 0 | 36 | 364 | 0 |
| Each of 0, −16, +64 | W2 | 364 | 0 | 0 | 36 | 364 | 0 |

At −16 there were 103 groups where the reader could recover the pair without an error on the two fourth omissions. Each additional success costs at least one error. Sixteen more successes reach 119 (29.75%). Reaching 360 would require at least 257/800 false labels (32.125%). At actual zero the corresponding minimum is 223/800 (27.875%). Both exceed the 2% budget. Refusals stay in the denominator. The W2 rows have identical totals across shifts and share the same backgrounds.

The limits above are exact for the saved panel. As a sensitivity check, 10,000 resamples of whole backgrounds within level gave descriptive 95% ranges of 25.75–34.00% for the maximum at −16, 33.75–42.75% at zero and 88.25–93.50% at +64 in P5. With eight errors per level, the P5 maximum at −16 was 39/200 at low level and 80/200 at high level. The intervals describe a resampled bound. They cannot validate a selector on a new population.

### What changes after these checks?

Stop pursuing a better **shared choice among these three clocks** as a sufficient remedy for these cells. A rule allowed to change choices between individual windows, another template family or another reader is outside this bound. A more informative next hypothesis would test whether the channels contain independent evidence for a second arrival at a disputed position before assigning or deleting a peak. Such a test needs a separate model of channel delays and source uncertainty, with matching and indistinguishable paths both represented. It should fail if a fresh comparison cannot retain both orders in at least 90% of pairs with each omission error rate at most 2% and the original direction and safety checks intact. Neither these synthetic results nor any of the oracle choices establish that such evidence exists in the field.
