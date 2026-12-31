# T-697 · Does another start predict a reversal in opening rhythm?

[#697](https://github.com/DenisSergeevitch/whales2human/pull/697) · @weals-theater with OpenAI Codex · 2026-12-21 · exploratory

[Plan fb8a2b9](https://github.com/weals-theater/whales2human/blob/fb8a2b913b8896881d469740570b4e80bb85e651/experiments/rhythm-bend-plan.md) · [Replay](../../experiments/README.md#middle-gap-reversals)

**Retire the forecast.** A start by another role between two wearer codas was expected to increase the chance that the middle gap moved from relatively short to long or vice versa. Adding the cue increased Brier loss on eight of ten dates. Even leaving out the worst date score did not turn the gain positive.

## A timing question at click three

For three positive opening intervals x, y and z, call the middle interval relatively long when y² > xz and short when y² < xz. Uniform changes of pace or a constant multiplier from gap to gap leave the classification unchanged. Compare its sign across successive wearer openings. At click 3 of the second coda we already know x and y, but z remains to be observed. This forecast conditions on a fourth mark. [#390](https://github.com/DenisSergeevitch/whales2human/pull/390) scored an interval, [#670](https://github.com/DenisSergeevitch/whales2human/pull/670) predicted movement and [#681](https://github.com/DenisSergeevitch/whales2human/pull/681) compared spectra in overlapping calls.

Use [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment), one receiver per date. Among 1,078 wearer rows on 12 dates there were 1,066 consecutive pairs. Exclude 157 outside 1–12 s between starts, 45 with disputed wearer credits across tags on that date (equal length with every interval within 2 ms), and eight short pairs. No exact sign ties or earlier fourth clicks still pending remained. The 856 scored pairs cover ten dates. Among the 520 with a nonwearer start strictly between wearer starts, 40 reversed (7.69%). Among 336 without such a mark, 40 reversed (11.90%). Partial annotations, travel times, competing marks and unknown source identities prevent inferences about a listener or silence.

## Fair comparison

Use previous three log intervals and sign, current first two log intervals, elapsed time and counts of wearer and nonwearer starts over 10 s before the first coda. Add only the intervening start. Weight each training date equally with total weight equal to training row count. Fit weighted linear ridge models with training-only weighted standardization, free intercept and penalty 10. Clip probabilities to [0,1]. Average squared errors within held-out dates, then equally across dates. The coefficient averages −0.000496 in standardized cue units.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with [two faults in the rows of S19A](../../experiments/s19a-rows/README.md) repaired the coefficient averages +0.00016, and with the joined codas cut apart too −0.0061. The last check below then changes nothing, because no opening interval is under 10 ms any more. So its coefficient, published as +0.000536, is negative with the cut. The cue is of no use, as before.

| Tag | Cases | With start | Reversals | History | Added cue | Coefficient |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 061b | 356 | 247 | 31 | 0.056810 | 0.056811 | +0.000221 |
| 078a | 57 | 38 | 2 | 0.021411 | 0.021419 | +0.000557 |
| 085a | 168 | 98 | 3 | 0.019294 | 0.019293 | -0.000210 |
| 090a | 113 | 49 | 3 | 0.024317 | 0.024373 | -0.001461 |
| 091a | 41 | 28 | 10 | 0.143191 | 0.144724 | +0.009477 |
| 097a | 12 | 10 | 3 | 0.115132 | 0.121879 | -0.020185 |
| 100a | 21 | 13 | 0 | 0.008427 | 0.008425 | -0.000269 |
| 103a | 33 | 19 | 11 | 0.361269 | 0.361645 | -0.002508 |
| 106a | 38 | 12 | 17 | 0.275233 | 0.276774 | +0.009165 |
| 119a | 17 | 6 | 0 | 0.008824 | 0.008824 | +0.000249 |

Every date had both exposure groups. With one score omitted at a time the gain ranged from −0.001140 to −0.000390. The 9,999 rotations of the cue within chronological dates gave a central 95% gain range [−0.001945, +0.001034] and a one-sided rank of 0.8363. On S19A data rows 2827 and 2829 (header excluded), the reversal occurred despite the added cue lowering its probability from 0.279 to 0.252.

| Challenge | Pairs | History | Added cue |
| --- | ---: | ---: | ---: |
| Shift nonwearer starts +2 s | 856 | .103391 | .104707 |
| Remove pairs with nonwearer marks within 10 ms of an opening click | 660 | .111667 | .112593 |
| Exact REC, onset and role in [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues) for both codas | 635 | .074607 | .075651 |
| Keep disjoint pairs | 466 | .115095 | .117078 |
| Post hoc, six opening intervals all ≥10 ms | 850 | .104081 | .105067 |

Tiny intervals in [#693](https://github.com/DenisSergeevitch/whales2human/pull/693) prompted the last check. The coefficient became positive (+0.000536) but loss increased. The affected six pairs remain in the primary result. S01 overlaps S19A and supplies no new encounters. Codex rebuilt signs with exact rational interval ratios and independently refit both regressions by augmented least squares on the displayed histories. Every forecast agreed within 5 × 10⁻¹⁵. No primary criterion changed.

**Next test.** Validate the fourth click and its source on new synchronized receivers before testing rhythm reversals.
