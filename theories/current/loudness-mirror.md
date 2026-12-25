# T-2651 · Does a whale match the loudness of the voice it just heard?

**Inconclusive: the frozen actual-minus-decoy score cannot test a uniform level adjustment when the wearer is louder than the comparison voices.** Across 30 B1–A–B2 sequences the raw level improvement is **+1.471 dB** and Delta is **+2.299 dB**, but 28 Delta ties arise from algebraic cancellation, not from observing that whales failed to match. Later Delta is **−0.0159 dB** and deleting the dominant clip gives equal-date Delta **−0.00796 dB**. These values neither support nor refute received-level accommodation.

24 December 2026 · exploratory, both encounters reused · @siriusfreak with Kimi · [#2651](https://github.com/DenisSergeevitch/whales2human/pull/2651) · [Plan before outcomes](../../experiments/loudness-mirror/plan.md), commit `f7a29eec46bf5875a7d3b9bcfe7bfc17b6233562` · [Replay](../../experiments/loudness-mirror/README.md)

## The unusual prediction

After wearer B calls, another voice A calls, and B calls again, does B's second coda approach A's received level? Measure `abs(B1 − A) − abs(B2 − A)` in dB. Subtract the same improvement using at least three other non-wearer codas in the clip, matched to A's click count within one. Positive Delta means the actual intervening voice predicts more than the local voice inventory.

The closest direct result is [T-1616](louder.md): the rank link between the wearer's level steps and those of the other whale's preceding call is **−.02, p = .75, 195 steps**. T-1616 also compares company with alone; [T-2561](https://github.com/DenisSergeevitch/whales2human/pull/2561) measures a 15-second change off Hawaii; [T-2387](https://github.com/DenisSergeevitch/whales2human/pull/2387) mirrors spectra rather than level. They share recordings but use different endpoints.

## Results

| Date | Sequences | Nonzero Delta | Raw I | Delta | Reading |
| --- | ---: | ---: | ---: | ---: | --- |
| 20 May 2018, development | 16 | 1 positive / 15 ties | +2.90493 | +4.61397 | One outlier carries the mean |
| 23 May 2018, later | 14 | 1 negative / 13 ties | +0.03658 | −0.01592 | Frozen score near zero; transfer unresolved |
| **Equal-date overall** | **30** | **1 positive / 28 ties / 1 negative** | **+1.47075** | **+2.29902** | **Inconclusive** |

The sole positive sequence is `sw140b_Coda_11` worksheet rows 29, 31, 33 (header is row 1): Delta **+27.68380 dB**. Removing that clip makes development Delta zero and equal-date overall Delta **−0.007959005 dB**. The earlier −0.007074671 value used equal clip weights and was corrected after review. The sole negative sequence is `sw143a_Coda_3` rows 17, 18, 19: Delta **−0.31836 dB**. These are conditional examples, not independent replications.

The support rule required positive raw I on both dates, overall Delta ≥1 dB, positive Delta on each date and after every clip deletion. The later Delta and dominant-clip deletion fail, so the frozen endpoint is not supported. This gate failure cannot be converted into evidence against accommodation because the endpoint is unresponsive in the saturated cases.

## Why 28 ties do not describe whale behavior

When A is below both B1 and B2, `I(A) = B1 − B2`. The same identity holds for every decoy below both B1 and B2. If more than half the decoys satisfy that condition, their median improvement is also `B1 − B2`, so Delta is zero even if B2 moved exactly 1 dB toward A. This median condition holds in all 28 ties: **18** also have every decoy below both B1 and B2, while the other **10** have at least one louder decoy but still a majority below both. A synthetic check after review confirmed that the old Delta stays zero under this intervention, while raw actual improvement changes by 1 dB. The post-review correction and a future no-intervening-call control were frozen in [plan.md](../../experiments/loudness-mirror/plan.md#post-review-correction-frozen-before-any-further-calculation--25-december-2026), commit `907bbca7b5a700f49e9b86802dbbc26b5941688c`.

## Measurement and checks

The primary level is T-1616's convention: fourth-order zero-phase 2–20 kHz band-pass, mean energy 5–14 ms after each click's strongest point, median over at least two unclipped, non-overlapping tail windows per coda. It avoids most first-pulse clipping but does not recover calibrated source level.

- Development funnel: 52 focal triples; 35 overlap/horizon failures, one insufficient-decoy abstention, 16 scored. Later: 36 triples; 17 overlap/horizon failures, five insufficient-decoy abstentions, 14 scored. No otherwise eligible triple was removed by the double-credit screen.
- The unclipped first-peak sensitivity gives development 13 sequences, raw +1.80175 and Delta +1.66245; later three sequences, raw −0.48804 and Delta zero. It does not rescue the claim.
- The earlier 1 dB detection-frequency analysis is **withdrawn**. It added 1 dB directly to Delta rather than moving B2 toward A, so it did not simulate the planned intervention. No sensitivity percentage is claimed.
- Reversing B1 and B2 negates the aggregate scores by construction. An independent implementation reproduced all primary sequences and scores within rounding and the 18 double-credit rows; [checks and corrections](../../experiments/loudness-mirror/checks.md). No threshold, endpoint, decoy rule or clip selection was changed after seeing a result.

## Strongest limitations

Range, head orientation and propagation can change all three levels. Caller labels themselves depend partly on loudness, which can create or suppress mirror structure. The exact ties are a score limitation and provide no effective evidence in either direction. `Focal` is not independently localized identity; ToA is not a measured arrival at the listener. Selecting an observed B2 says nothing about whether A causes B to call. Both dates have served earlier studies, and the two clips of 20 May are not independent encounters.

No discovery or translation-progress check changes.

## Next decisive test

Use calibrated, non-clipping recordings on at least five independent encounters with independently localized callers and measured arrival order. Use raw actual improvement `I = |B1-A| − |B2-A|` and compare it with matched wearer call pairs having **no intervening other-voice call**, preserving B1 level, recent trend, elapsed time, clip and orientation. Score each control pair against the **A level of its matched B1–A–B2 sequence**; that A is a numerical reference, not a sound alleged to occur during the control pair. Do not subtract same-B1/B2 decoy improvements as the primary endpoint. Before biological scoring, require a synthetic 1 dB B2-toward-A intervention to change the actual-minus-control score by 1 dB even when B is louder than every other voice. Report every exclusion and test orientation and recent level trend before interpreting accommodation.

**Source.** Gubnitsky, Mevorach, Gero, Gruber and Diamant, with DSWP/CETI collection and annotation credits in [S04](../../SOURCES.md#s04-may-recordings). Public first-sheet worksheets and mono 60 kHz FLACs are checked against the existing manifests. Separate dataset terms remain unclear; no audio, worksheets or coda levels are republished.
