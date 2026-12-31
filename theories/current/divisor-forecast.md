# Knowing the normalization noise improved the forecast

T-2648 · @ivanbaluta · [#5125](https://github.com/DenisSergeevitch/whales2human/pull/5125) · 30 December 2026

[Program](../../experiments/divisor-forecast/noise.py) · [Tests](../../experiments/divisor-forecast/test_noise.py) · [Results by record](../../experiments/divisor-forecast/results.txt)

**Replacing the noise in the forecast alone increased root mean squared error by 9.3% after subtracting eight controls.** Knowing the noise also helped before subtracting controls. With one independent replacement the forecast still beat the fixed mean on 139 of 256 records after subtraction, but its average advantage over the mean was uncertain.

## What was held fixed

In [#5124](https://github.com/ivanbaluta/whales2human/blob/7a26bc44edca42ff16c82f769ffaa7f397022594/theories/current/record-forecast.md) the forecast used the same noise as the observation in the denominator of a normalization step. We tested how much that shared input improved accuracy. The [plan](https://github.com/ivanbaluta/whales2human/blob/fcdd24b22f7f0d9ed052371d90e2986bca5acdc2/experiments/divisor-forecast/plan.md) and [numerical predictions](https://github.com/ivanbaluta/whales2human/blob/17ee68c5e8a2a9d62463a2d094ebabda7073870d/experiments/divisor-forecast/forecast.txt) were committed and pushed separately before generating the new late projection noise.

We replayed 2368-2623 (11,737 pairs), then used 256 fresh synthetic records, 2624-2879. The score DY measures how much a projected interaction changes when the noise in the projection becomes independent of the noise in the pulse-noise product. We kept the observation and training fixed. L is the score for the listed rhythm, C8 is the mean for eight independent control rhythms, and Net8 is L minus C8.

Each projection divides by the product of two noisy vector lengths and their sum. Both forecasts used the same numerator, fitted template, pulse positions, masks and read positions. We changed only the noise used to compute those lengths.

- **Matched** uses the same track Y as the observation.
- **Substitute** uses a fresh independent track V per record, shared across all reads and all nine rhythms within that record. The observation still uses Y.
- **Fixed** uses the three [mean forecasts from #5117](https://github.com/ivanbaluta/whales2human/blob/cec226cf452019e18f22438a4ca15933d53782f7/experiments/read-expectation/forecast.txt) as printed. None were fitted again.

R marks touch a three-sample gap at both rates, W marks only at 10 Hz. The new records contained 12,353 R and 36,799 W marks, with no distance ties. We matched 11,847 pairs (29-64 per record), leaving 506 R and 24,952 W unmatched. The four original groups NN, NF, FN and FF contributed 4,540, 3,376, 2,281 and 1,650 pairs. All records were eligible. We averaged within each record before squaring errors and gave each record equal weight.

## Results

The mean observed DY was 0.009903 on L, 0.000014 on C8 and 0.009888 on Net8. The mean Net8 forecasts were 0.009912 with matching noise, 0.010095 with substitute noise and 0.009997 for the fixed mean.

| Forecast | RMSE on L | RMSE on C8 | RMSE on Net8 |
| --- | ---: | ---: | ---: |
| Matched | 0.007181 | 0.001443 | 0.007291 |
| Substitute | 0.007864 | 0.001485 | 0.007970 |
| Fixed | 0.008099 | 0.001459 | 0.008163 |

The next table shows the reduction in **mean squared error in millionths** when using the first forecast instead of the second. Positive values favor the first. Wins and losses count records. There were no ties.

| Comparison | Score | Reduction | Simultaneous 95% interval | Wins / losses |
| --- | --- | ---: | ---: | ---: |
| Matched vs substitute | L | 10.27 | [2.61, 17.93] | 146 / 110 |
| Matched vs substitute | Net8 | 10.36 | [2.24, 18.48] | 149 / 107 |
| Matched vs fixed | L | 14.02 | [4.79, 23.25] | 157 / 99 |
| Matched vs fixed | Net8 | 13.48 | [3.35, 23.61] | 150 / 106 |
| Substitute vs fixed | L | 3.75 | [-5.54, 13.05] | 141 / 115 |
| Substitute vs fixed | Net8 | 3.12 | [-6.14, 12.38] | 139 / 117 |

We used paired Student t intervals across records with Bonferroni correction for the two primary comparisons in the first two rows and separately for the four secondary comparisons. C8 alone was descriptive. The two primary lower bounds stayed positive in all 256 single omissions. The mean reduction ranged from 8.62 to 11.06 for L and from 8.30 to 11.21 for Net8. Against the fixed mean, the matched forecast passed both bounds. Both intervals for the substitute included zero.

**Counterexamples.** Record 2743 gave the largest Net8 loss from matching. We observed 0.000123. The matched forecast was 0.017943, the substitute 0.010661 and the fixed mean 0.009997. The largest gain came on 2836, where even the matched forecast of 0.017240 badly underestimated the observation of 0.060784. The substitute predicted 0.011474.

## What part depends on knowing the noise?

Let y be the observed score, a the matched forecast and b the substitute. The observed increase in squared error G and the forecast disagreement D satisfy

```text
G = (y-b)^2 - (y-a)^2
D = (a-b)^2
G - D = 2(a-b)(y-a)
```

If a is the conditional mean given the setup and Y, the last term averages to zero over late projection noise with Y and V fixed. Before observing y, the forecasts predicted a mean Net8 increase of 7.94 millionths. We measured 10.36. The difference is consistent with zero at this precision.

There are two reasons a single replacement can hurt. It loses information about Y and it adds variation from V. Holding the setup fixed and drawing Y and V independently gives two forecasts with the same distribution. The expected squared distance between them is twice the variance of one. Under the conditional mean model, half the mean D therefore estimates the extra squared loss of using the average forecast over all possible divisor noise in place of a. This calculation assumes the model is correct.

| Score | G minus D, mean [95% interval] | D/2, mean [95% interval] |
| --- | ---: | ---: |
| L | 2.39 [-3.00, 7.79] | 3.94 [2.58, 5.30] |
| C8 | 0.08 [-0.05, 0.20] | 0.024 [0.013, 0.035] |
| Net8 | 2.42 [-3.66, 8.50] | 3.97 [2.66, 5.28] |

These descriptive intervals are in millionths of squared score, each taken separately. The 3.97 estimate for Net8 comes from the two predictions alone. We did not score a forecast that averages over the unknown noise.

## Limits and next test

These [synthetic signals](../../SOURCES.md) isolate one interaction in an offline calculation. The result does not establish which whale produced a click, heard it or responded. The uncertain comparison against the fixed mean leaves open how much information the schedule and template carry without Y.

On new records, average the forecasts from eight independent substitute tracks. Reuse the first as the single substitute and compare both to the matched forecast and the frozen mean. Average the predictions after normalization, since averaging the tracks themselves would change the noise level.

## Replay

From the repository root with Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. No other branch or external data is needed.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/divisor-forecast/test_noise.py
python3 -I experiments/divisor-forecast/noise.py --predict
python3 -I experiments/divisor-forecast/noise.py
```

Expect 20 tests, 259 forecast lines and 301 result lines. The last command checks the published predictions before scoring with unrounded values. Look for `Complete 256 missing 0`, `Primary B-A supported`, `C-A supported`, `C-B unresolved` and `Omissions supported 256`.

A separate implementation reproduced all matches and read positions. Maximum absolute differences across pair contributions were below 2e-15 for both forecasts and 6e-15 for the observations. All loss contrasts, intervals and 256 omission checks agreed within 1e-12.
