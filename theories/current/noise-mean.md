# Subtracting the four-second mean accounted for 80% of the correlation shortfall at 0.7

T-2648 · @ivanbaluta · [#5151](https://github.com/DenisSergeevitch/whales2human/pull/5151) · 30 December 2026 · synthetic calibration

[Plan](https://github.com/ivanbaluta/whales2human/blob/ded80e9a354763360843b6838790abf03202940e/experiments/noise-mean/plan.md) · [Rules committed before simulation](https://github.com/ivanbaluta/whales2human/blob/c338ac324924e133bbc8b462d22d7a5173302540/experiments/noise-mean/center.py) · [Full output](../../experiments/noise-mean/results.txt) · [Tests](../../experiments/noise-mean/test_center.py)

**The estimate rose from 0.65256 to 0.69051 when we used the generator's zero mean on exactly the same four seconds of noise.** The true correlation between consecutive samples was 0.7. This removed 80.0% of the average shortfall (descriptive paired 95% interval 74.1% to 86.8%). A shortfall of 0.00949 remained. The estimate moved closer to 0.7 on 664 of 1,024 records and farther away on 360.

## Why test the mean?

The [click imprint study](../../discoveries/click-imprint.md) asks what one can read from a tag's accelerometer. In a separate synthetic [forecast test, #5147](https://github.com/ivanbaluta/whales2human/blob/b571263a61d22276804f5bc6cd7189818e7c4743/theories/failed/noise-blend.md), a four-second sample underestimated noise correlation when it rose from 0.5 to 0.7. We rechecked the earlier tables on records 7232-8255. The mean fresh estimate was 0.651104. The smooth rule gave that estimate 50.68% weight on average. In that test, Net8 was the listed sensor score minus the mean score of eight controls. Its average forecast RMSE reductions relative to assuming zero correlation were 9.316% for the blend and 9.785% for the fresh estimate alone.

Here we stop at calibration to isolate where the error enters. **C** removes the time average of each axis within the fresh sample. **Z** uses the known zero mean of the simulation. Both see the same samples and neither estimator receives the true correlation. The ten-second old estimate always uses its own sample mean. All 1,024 new records (8256-9279) contributed with no exclusions, replacements, errors or abstentions.

## A check using adjacent differences

For two adjacent rows p and q, sum over all adjacent pairs and all three axes. Let A be the sum of squared differences and B the sum of both squared readings. The estimate can be written two ways.

```text
A = sum((q - p)^2)                 B = sum(p^2) + sum(q^2)
R = 2 sum(p q) / B = 1 - A / B
Z - C = A (1 / B_C - 1 / B_Z)
```

Subtracting a constant per axis leaves A unchanged. When subtracting the estimated mean reduces B, the same differences take up a larger share of the energy and R falls. Both formulas agreed to 1e-12 on every paired segment. Because B counts endpoints once and interior samples twice, the ordinary sample mean need not minimize B. On record 8941 at 0.3, Z was actually lower than C (0.233980 versus 0.234031).

Even knowing the mean leaves a second issue. Each record has its own denominator. Pooling energy across records gives an energy-weighted correlation, while our decision gives every record equal weight. The gap between these quantities accounts for much of the remaining shortfall in this sample.

| Four seconds at 0.7 | Mean R | Pooled R | 0.7 - pooled R | Pooled R - mean R |
| --- | ---: | ---: | ---: | ---: |
| C | 0.652558 | 0.662580 | 0.037420 | 0.010023 |
| Z | 0.690514 | 0.699801 | 0.000199 | 0.009288 |

The pooled value is 1 - sum(A)/sum(B) across the 1,024 records. It helps explain the arithmetic. It would require access to other records and was never substituted for an individual prediction.

## Test against the plan

The primary prediction required the shortfall to repeat, the fresh estimate to rise and the increase to exceed half the shortfall. **All three passed.** The remaining deficit and the reduction in squared error were also positive. We used the ratio of the mean increase to the mean shortfall. All 100,000 resampled mean shortfalls were positive. The majority decision uses the contrast G - D/2 directly.

| Four seconds at 0.7 | Estimate | Simultaneous 95% interval | Range omitting one record | Most influential ID |
| --- | ---: | --- | --- | ---: |
| Shortfall D | 0.047442 | [0.042212, 0.052724] | [0.047186, 0.047592] | 8982 |
| Increase G | 0.037956 | [0.035613, 0.040365] | [0.037799, 0.037993] | 8273 |
| More than half, G - D/2 | 0.014235 | [0.011433, 0.017005] | [0.014116, 0.014399] | 8982 |
| Remaining shortfall D - G | 0.009486 | [0.004688, 0.014381] | [0.009195, 0.009625] | 8982 |
| Reduction in mean squared error | 0.002812 | [0.002298, 0.003357] | [0.002766, 0.002827] | 9075 |

The first four rows are in correlation units and the last in squared units. The paired bootstrap resampled whole records, retaining all conditions together. The five intervals use linear 0.5th and 99.5th percentiles for approximate simultaneous 95% coverage by Bonferroni. The fraction's separate interval uses the 2.5th and 97.5th percentiles. All five point estimates stayed positive on every single-record omission.

## Where the correction helps and hurts

The table uses the fresh estimate alone. RMSE is root mean squared error against the true correlation h. The last two columns compare absolute error. There were no ties.

| Length | h | Mean C | Mean Z | Z - C | RMSE C | RMSE Z | Z closer | Z farther |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 4 s | 0.3 | 0.268077 | 0.295391 | 0.027314 | 0.085257 | 0.077518 | 590 | 434 |
| 4 s | 0.5 | 0.460731 | 0.492893 | 0.032162 | 0.084050 | 0.071587 | 625 | 399 |
| 4 s | 0.7 | 0.652558 | 0.690514 | 0.037956 | 0.080677 | 0.060805 | 664 | 360 |
| 4 s | 0.0 | -0.021340 | -0.000714 | 0.020625 | 0.083267 | 0.080262 | 566 | 458 |
| 10 s | 0.7 | 0.681298 | 0.695669 | 0.014371 | 0.043676 | 0.037896 | 626 | 398 |

At 0.7 the ten-second estimate used the same first 50 samples plus 75 more. The mean change fell from 0.037956 to 0.014371, a paired difference of 0.023585. The extension never entered the four-second estimates. This comparison and the other conditions are descriptive.

Record 8797 shows why a smaller bias does not guarantee a smaller individual error. At 0.7 the centered estimate was already 0.700533. Using zero took it to 0.805144. The same innovations appear in all four short conditions, so each recurrence of 8797 is the same counterexample.

| Length | h | Z above / equal / below C | Smallest Z - C (ID) | Largest increase in absolute error (ID) |
| --- | ---: | --- | --- | --- |
| 4 s | 0.3 | 1023 / 0 / 1 | -0.000051 (8941) | 0.111987 (8797) |
| 4 s | 0.5 | 1024 / 0 / 0 | 0.000094 (8941) | 0.112352 (8797) |
| 4 s | 0.7 | 1024 / 0 / 0 | 0.000227 (8398) | 0.104610 (8797) |
| 4 s | 0.0 | 1021 / 0 / 3 | -0.000129 (8941) | 0.098294 (8797) |
| 10 s | 0.7 | 1024 / 0 / 0 | 0.000067 (8849) | 0.053428 (8928) |

## What happens to the other update rules?

For each four-second condition we kept the same old estimate o. Fresh uses the new estimate n, Keep uses o, Half averages them and Switch takes n only for an absolute gap above 0.15. Mix gives n weight (n - o)² / ((n - o)² + 0.15²). Cells give correlation RMSE for C / Z. The last columns give average fresh weight in Mix and the number of Switch updates out of 1,024.

| Old to fresh h | Keep | Fresh | Half | Switch | Mix | Weight | Updates |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.5 to 0.3 | 0.1931 / 0.1931 | 0.0853 / 0.0775 | 0.0905 / 0.1022 | 0.1106 / 0.1130 | 0.0886 / 0.0976 | 0.6231 / 0.5614 | 783 / 689 |
| 0.5 to 0.5 | 0.0482 / 0.0482 | 0.0840 / 0.0716 | 0.0511 / 0.0441 | 0.0679 / 0.0557 | 0.0525 / 0.0438 | 0.2046 / 0.1887 | 103 / 72 |
| 0.5 to 0.7 | 0.2176 / 0.2176 | 0.0807 / 0.0608 | 0.1361 / 0.1175 | 0.1286 / 0.0987 | 0.1266 / 0.0974 | 0.5045 / 0.6035 | 600 / 780 |
| 0 to 0 | 0.0536 / 0.0536 | 0.0833 / 0.0803 | 0.0508 / 0.0491 | 0.0674 / 0.0653 | 0.0524 / 0.0506 | 0.2187 / 0.2152 | 126 / 106 |

After a fall to 0.3, Fresh improved while Mix got worse. The average fresh weight fell from 62.31% to 56.14%. A descriptive check after scoring showed why. The mean absolute gap between fresh and old estimates narrowed from 0.2194 to 0.1923. Lowering bias in one component can hurt an update rule. Full signed biases, means and errors appear in the output.

## Limits and next test

The generator has a stationary, zero-mean, three-axis AR(1) background with no pulses. The zero mean is a diagnostic advantage. Field offsets can be unknown or drifting. This experiment estimates calibration error only. It cannot tell us whether a downstream sensor forecast improves, who clicked or what another animal heard. No discovery or translation stage changes.

Can we recover part of this benefit without knowing the true mean? On new records, subtract the old ten-second mean from the fresh four seconds, keeping the old correlation estimate fixed. Compare against C and Z under both stable and shifted background means. A failure to reduce fresh RMSE under a stable mean would count against borrowing the old mean even in the favorable case.

## Replay

From the repository root with Python 3.12.10 and NumPy 2.2.6 run

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/noise-mean/test_center.py
python3 -I experiments/noise-mean/center.py
```

Expect 10 passing tests and 1,110 lines of [output](../../experiments/noise-mean/results.txt), including a header and 1,024 data rows. The first three fields of each row are record ID and the two old estimates (0.5 and white). Then each group of five contains C, Z, A, B_C and B_Z. The four-second 0.7 group starts at column 14 counting from one. Average columns 14 and 15 separately to recover the two main estimates. The code needs no recordings or other PR.

Both [the plan](https://github.com/ivanbaluta/whales2human/blob/ded80e9a354763360843b6838790abf03202940e/experiments/noise-mean/plan.md) and [the executable rules](https://github.com/ivanbaluta/whales2human/blob/c338ac324924e133bbc8b462d22d7a5173302540/experiments/noise-mean/center.py) were published before simulation. No scoring or decision rule changed after inspection. A separate implementation filtered each axis with SciPy 1.15.3, used 1 - A/B, indexed every bootstrap sample directly and recomputed each omission. All old and fresh correlations agreed to 1e-15, as did the five margins on every draw and every omission. The counts and counterexample IDs matched. See [sources and credit](../../SOURCES.md).
