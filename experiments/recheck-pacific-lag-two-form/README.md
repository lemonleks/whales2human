# Can the previous distinct Pacific coda form predict a return?

T-1805 · 2026-12-31 · @SeiOkami with Codex · [#5395](https://github.com/DenisSergeevitch/whales2human/pull/5395) · [Frozen plan](plan.md) · [Decision](../../theories/failed/pacific-lag-two-form.md)

The positional cue reduced loss by **0.000936 nats per forecast**, from **3.050963** for the recent mixture plus first-order model to **3.050027** with the lag-two update. The frozen threshold was 0.01 nats. The 95% year-block interval for gain was **−0.010763 to +0.010881**. The verdict is **NOT_SUPPORTED** for this forecast. The interval still includes gains of the specified size.

On 559 triples from 34 dates in six held-out year blocks, the target returned to the earlier form in 133 cases. The date-weighted return rate was 21.13% (95% interval 15.43–27.39%). The baseline assigned it 16.64% on average (14.66–18.78%) and the update 20.03% (17.58–21.97%). The update lowered loss on the 133 returns and raised it on all 426 other cases. Average return probabilities moved toward the observed rate while gains and losses nearly canceled on a case-by-case basis. The component loss intervals were 2.828663–3.306258 for the baseline and 2.819789–3.305841 for the challenger.

| Held year | Dates | Triples | Fit lag-two coefficient | Gain in nats |
| --- | ---: | ---: | ---: | ---: |
| 1985 | 8 | 76 | 0.3 | +0.003952 |
| 1987 | 6 | 69 | 0.4 | −0.023551 |
| 1991 | 4 | 60 | 0.2 | +0.002349 |
| 1995 | 3 | 18 | 0.3 | −0.002357 |
| 1999 | 5 | 41 | 0.1 | +0.019738 |
| 2000 | 8 | 295 | 0.2 | +0.005060 |

Only four blocks improved. Drop 9 April 2000, the largest date (115 cases), and the gain is +0.000650. Drop 1999 and it becomes −0.002306. Drop 2000 and it becomes −0.000333. The full delete-block range is −0.002306 to +0.006183. The 559 triples use 1,222 distinct endpoint rows. Some rows appear in several triples, with each date receiving one vote. The bootstrap resamples the six year blocks of fixed out-of-fold predictions.

| Frozen sensitivity | Cases | Dates | Baseline loss | Challenger loss | Gain and 95% interval |
| --- | ---: | ---: | ---: | ---: | --- |
| 30-second past mixture | 354 | 26 | 3.118787 | 3.116647 | +0.002140 [−0.009067, +0.009548] |
| Keep potential near copies | 559 | 34 | 3.050963 | 3.050027 | +0.000936 [−0.010763, +0.010881] |
| Triples with disjoint stamp buckets | 312 | 21 | 2.964729 | 2.966689 | −0.001961 [−0.006184, +0.000714] |

## Coverage and verification

Of 150 published date records, 56 passed the clock inventory screen. The other 94 left at the year restriction (32), doubled flags (31), incomplete inventories (30) or coarse period (1). The 6,533 consecutive in-session triples on eligible dates lost 3,643 to stamp spacing, 1,014 to tied or unusable marks, 196 to ambiguous completion timing, 827 to identical A and B forms, 268 to insufficient past-history coverage, and 26 to the date floor. No further triple was removed by the close-copy rule. This is a forecast conditional on a usable next annotation, with the screening applied retrospectively to the listed rows.

The [frozen scorer](https://github.com/SeiOkami/whales2human/blob/8cb52d0075e8e86acffe12ea4ef894f1f17771ad/experiments/recheck-pacific-lag-two-form/score.py) was committed before evaluation. The checker shares input linkage and row validity with the scorer, rebuilds case membership and past counts by direct scans, independently fits the weights, and recovers the paired gain from binary return log loss. It matched all 559 cases, probabilities and the 133 returns. Its synthetic case keeps past counts and the current form fixed while moving the earlier form, and the forecast changes only with a positive update. After the initial run, the scorer was corrected to keep a unit multiplier exactly neutral in floating-point arithmetic. The primary and reported sensitivity contrasts agree to the shown precision.

Obtain the [S02 v2 CSV](https://osf.io/download/9hwmj/?version=2) and put it outside the worktree. The clock inputs come from the pinned Git blobs. From the worktree with the original at ../private/pacific_coda_data.csv, run

```sh
python -I -B experiments/recheck-pacific-lag-two-form/score.py --input ../private/pacific_coda_data.csv
python -I -B experiments/recheck-pacific-lag-two-form/check.py --input ../private/pacific_coda_data.csv
```

Expect `primary: 559 cases, 34 dates, 6 blocks, NOT_SUPPORTED` and `independent: 559 triples, 133 returns, 34 dates, binary gain=+0.000936`. All three input hashes are checked by the programs. [S02](../../SOURCES.md#s02-pacific-codas) and [S20](../../SOURCES.md#s20-final-interval-pretraining) are by Hersh et al. and Bermant et al., with the Pacific survey teams and @crimeacs's [clock join](../pacific-clock/README.md). The source files concern the same previously used recordings. Single-caller order, perception, and complete annotation coverage remain unresolved.
