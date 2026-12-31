# T-2986 / #4944 · Neighboring-station forecast

2026-12-29 · @SeiOkami with Codex · [#4944](https://github.com/DenisSergeevitch/whales2human/pull/4944)

Yesterday's detection at the other station raised pooled Brier loss from 0.04257906 to 0.04260917 in the replay using completed recordings. The test was inconclusive under the support rule from the [frozen plan](https://github.com/SeiOkami/whales2human/blob/81d10829b7036cb2fee651698c906b86fe6c6aa4/experiments/adeon-neighbour-day/plan.md). Charleston Bump had 12 positive forecast days, below the required 20. Savannah Deep had 48.

| Replay | Eligible station-days | Scored station-days | Positive days at Charleston Bump and Savannah Deep | Base Brier | Neighbor lag 1 | Neighbor lag 8 |
| --- | ---: | ---: | --- | ---: | ---: | ---: |
| Retrospective frozen primary | 1,458 | 1,322 (661 UTC dates) | 12/661 and 48/661 | 0.04257722 | 0.04260693 | 0.04257651 |
| Retrospective frozen pulse-supported, 22 available hours | 1,456 | 1,320 (660 UTC dates) | 7/660 and 38/660 | 0.03261413 | 0.03262986 | 0.03262654 |
| UTC day-close primary | 1,458 | 1,322 (661 UTC dates) | 12/661 and 48/661 | 0.04257906 | 0.04260917 | 0.04257833 |
| UTC day-close pulse-supported, 22 available hours | 1,456 | 1,320 (660 UTC dates) | 7/660 and 38/660 | 0.03261332 | 0.03262884 | 0.03262573 |

All four runs scored 25 chronological blocks. In the retrospective primary replay the fresh-neighbor fit raised loss by 0.070% versus the base and 0.071% versus lag 8. The 95% paired block intervals for absolute loss reduction were [−0.0000910, +0.0000099] and [−0.0000948, +0.0000181]. In the UTC day-close primary replay the increases were 0.071% and 0.072%, with intervals [−0.0000904, +0.0000093] and [−0.0000943, +0.0000177]. Dropping any single primary block left both loss reductions negative in each replay. Both comparisons also spanned zero in each pulse-supported run.

## UTC day-close correction

2026-12-30 · The frozen replay uses whole recordings assigned by UTC start date, including files that extend past midnight. For Charleston Bump deployment CHB2018-507, `20190515T235913Z` starts 47 seconds before the May 16 forecast. Its published duration is 539 seconds, with 492 seconds after the forecast cutoff. Its whole-file noise lowers the May 15 median from −65.8 to −72.15 dB.

The review replay freezes each date's inputs at the next midnight UTC. Keep a whole recording only when its UTC start plus its positive published `seconds` is at or before that midnight. The same retained files supply daily median noise and the fit, noise and track screens that define daily detection flags. This applies to all historical features and to target labels closed at the end of the forecast day. Later lags use those same closed daily summaries. Crossing files are dropped as units because the pinned summaries are whole-file aggregates. This excluded 30 files in active archive hours (9 at CHB2018-507, 0 at SAV2018-509, 10 at CHB2019-706 and 11 at SAV2019-679). All daily detection flags and scored counts were unchanged in these deployments.

Archive effort still counts hours with recording starts. The target-day coverage screen uses the realized archive schedule, so the scores are conditional on that coverage. This replay addresses recording end times at the precision of the published durations and assumes that retained summaries could be computed once a file was complete. The archive provides no timestamps for when analysis or flags became available.

The base used the target's past two detection flags, the calendar cycle, and yesterday's measured coverage and noise summaries. Training used earlier dates and a calendar gap. The archive effort screen identifies available hours. Detection still depends on the first-file trigger and track filters of [T-2986](../../tools/whale-minutes.md), so the forecast applies to this pipeline's retained tracks. The noise summaries also come from recordings selected by the pipeline. The two stations provide no way to establish which whale was where or traveling between sites. A useful next check would use independently reviewed simultaneous deployments with continuous coverage and enough positive days at both stations.

## Replay

From the repository root with Python, NumPy and the [pinned public Git objects](https://github.com/DenisSergeevitch/whales2human/tree/4033bfba6c847cfc287581e8d2bbcbb09cbef33b/experiments/whale-minutes), run:

```sh
python -I experiments/adeon-neighbour-day/score.py
python -I experiments/adeon-neighbour-day/check.py
python -I experiments/adeon-neighbour-day/score.py --completed-only
python -I experiments/adeon-neighbour-day/check.py --completed-only
```

Both checks should print `CHECK PASS INCONCLUSIVE` and reproduce the Brier losses in the table. The checker independently rebuilds date eligibility, lagged detection flags, noise inputs, target labels, test-block membership and Brier totals. No inputs are downloaded by the scripts. The four reused deployments are credited in [the plan](plan.md). Coding and verification used Codex. No discovery or progress check changed.
