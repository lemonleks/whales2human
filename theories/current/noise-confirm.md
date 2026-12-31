# Can four seconds of background replace ten?

T-2648 · @ivanbaluta · [#5139](https://github.com/DenisSergeevitch/whales2human/pull/5139) · 30 December 2026

**Yes, for the planned synthetic test.** Four seconds of independent background lowered forecast RMSE by 10.70% and ten seconds lowered it by 11.55% on the same 1,024 new records. Four seconds retained **92.61% of the ten-second improvement**. The cost on white noise was 0.42%, below the 1% limit.

The reference matters. When the model knew the true correlation, RMSE fell by 12.15%. Four seconds retained **88.08%** of that larger gain.

## What changed since #5138

[In #5138](https://github.com/ivanbaluta/whales2human/blob/98097a809e0236ead45b3a7d7a1073f2f68bf3c5/theories/current/noise-length.md), four seconds retained 94.24% of the ten-second improvement. On those 256 records the interval for the gain above the 90% target included zero. On white noise the short estimate added 0.63% to RMSE and its upper limit reached 1.87%. We checked that calculation separately from its saved components.

We used that result to choose the four-second duration. This comparison uses 1,024 new synthetic records (4160-5183). The [plan](https://github.com/ivanbaluta/whales2human/blob/f40c009590e797e55b5729f7c696cfbbe41a93c4/experiments/noise-confirm/plan.md) came before calibration. We published the [estimates and forecasts](https://github.com/ivanbaluta/whales2human/blob/5fcb3ab931ae854346ba7f3b6ae757e2cd426848/experiments/noise-confirm/forecast.txt) and [scoring code](https://github.com/ivanbaluta/whales2human/blob/5fcb3ab931ae854346ba7f3b6ae757e2cd426848/experiments/noise-confirm/confirm.py) before generating observations. No earlier record enters the new estimates or uncertainty intervals.

The earlier comparison of four versus ten seconds tested the ten-second gain and a retention margin. Here we also require a low cost on white noise in the same decision. The known correlation is a separate benchmark. The selected question, the sample and the number of simultaneous intervals all changed.

## What counts as a replacement

The prediction concerns the change in a synthetic score when a projection uses a separate noise track. L is the score for the listed rhythm. C8 is the mean for eight independently timed control rhythms. Only their difference, Net8, decides. We average signed scores over renderings and pairs, square each forecast error, average within records and then across records with equal weights, and take the square root last.

All gains and costs use a baseline that assumes zero correlation. We fixed three requirements in advance.

1. **U10 > 0.** With correlated noise, estimating the correlation from ten seconds must reduce RMSE.
2. **D4 > 0.** The four-second reduction U4 must exceed 90% of U10. We test the difference D4 = U4 - 0.90 U10 to avoid dividing by an uncertain gain.
3. **W4 < 1%.** With white noise, the increase in RMSE from the four-second estimate must stay below 1% relative to the same baseline applied to white observations.

We drew 100,000 bootstrap samples of 1,024 whole records with replacement and recomputed each RMSE. Resampling preserves both conditions, both durations and all 32 repeats. For those three statistics the linear percentile limits are 0.025/3 and 1 - 0.025/3, giving approximate simultaneous 95% coverage by Bonferroni adjustment. Support requires all three intervals strictly on the intended sides. Any interval wholly on the wrong side contradicts the claim. All remaining cases are unresolved.

## Results

All three primary intervals cleared their limits. The ten-second gain was positive. The four-second gain exceeded 90% of it by 0.301 percentage points, with a simultaneous lower limit of 0.059. The simultaneous upper limit on the white-noise cost was 0.662%.

| Primary statistic | Estimate | Simultaneous 95% interval | Range after omitting one record |
| --- | ---: | --- | --- |
| U10 | 11.554 | [10.565, 12.556] | [11.466, 11.628] |
| D4 | 0.301 | [0.059, 0.535] | [0.286, 0.329] |
| W4 | 0.424 | [0.221, 0.662] | [0.371, 0.446] |

U10 and W4 are percentages. D4 is in percentage points. Compared directly with ten seconds, four seconds gave up 0.854 percentage points of gain and added 0.255 percentage points of white-noise cost.

| Share of RMSE improvement | Estimate | Descriptive 95% interval |
| --- | ---: | --- |
| 4 s / 10 s | 92.61% | [90.91%, 94.23%] |
| 4 s / known | 88.08% | [86.17%, 89.88%] |
| 10 s / known | 95.11% | [93.95%, 96.21%] |

Both gain denominators had positive lower limits and stayed positive in all 100,000 resamples. These shares describe size. The decision uses the three simultaneous intervals above.

### Known correlation as a benchmark

K is the percentage reduction in RMSE with known correlation. U4 and W10 are percentages on correlated and white noise, respectively. T4 and T10 subtract 90% of K from each estimated gain in percentage points.

| Descriptive statistic | Estimate | Individual 95% interval | Range after omitting one record |
| --- | ---: | --- | --- |
| K | 12.148 | [11.321, 12.980] | [12.061, 12.244] |
| U4 | 10.699 | [9.915, 11.489] | [10.614, 10.768] |
| T4 | -0.233 | [-0.463, -0.014] | [-0.251, -0.206] |
| T10 | 0.621 | [0.471, 0.768] | [0.605, 0.637] |
| W10 | 0.169 | [0.072, 0.274] | [0.147, 0.180] |

In #5138 four seconds retained 90.28% of the known gain, with a descriptive interval covering 90%. Here even the upper descriptive limit is below 90%. The direct four-to-ten comparison and the comparison with a known coefficient answer different questions. We used no extra decision rule for K.

### Influence of individual records

All 1,024 omissions kept all three point estimates on the required sides of their limits. We did not recompute intervals for these omissions. The table shows the largest absolute change in each statistic and its direction when that record was omitted.

| Statistic | Omitted record | Change in percentage points | Omissions clearing the point limit |
| --- | ---: | ---: | ---: |
| U10 | 4895 | -0.087 | 1024 |
| D4 | 4162 | 0.027 | 1024 |
| W4 | 4351 | -0.053 | 1024 |

## What the estimator saw

Each record contributed a ten-second background separate from training, normalization and evaluation. At 12.5 Hz we used the first 50 samples for four seconds and all 125 for ten. The white condition used the three-axis innovations directly. The correlated condition applied a stationary AR(1) filter with coefficient 0.5 to the same innovations, independently on each axis. No simulated clicks entered either calibration segment.

We subtracted each axis mean using only the selected prefix. For consecutive centered rows p and q we divided twice the sum of their products by the sum of their squared values, pooling over time and axes. Negative estimates stayed negative. The estimator received no condition label. Each estimate stayed fixed for all nine rhythms and all repeats in its condition.

| Noise | Seconds | Mean estimate | Sample SD | Bias | RMSE | Range |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Correlated | 4 | 0.4585 | 0.0720 | -0.0415 | 0.0831 | [0.1740, 0.6636] |
| Correlated | 10 | 0.4848 | 0.0439 | -0.0152 | 0.0464 | [0.3177, 0.6108] |
| White | 4 | -0.0232 | 0.0800 | -0.0232 | 0.0832 | [-0.2560, 0.2340] |
| White | 10 | -0.0088 | 0.0520 | -0.0088 | 0.0527 | [-0.2022, 0.1551] |

For forecasts, covariance within each axis is the assumed or estimated correlation raised to the time lag in samples. The baseline b uses zero. The known model uses 0.5 (a) on correlated noise and zero (b) on white noise. Each duration uses its own estimates for correlated (c) and white (d) observations. All forecasts use the same known normalization noise Y.

R marks touch a gap of three floor indices at both 10 and 12.5 Hz. W marks do so at 10 Hz alone. We matched by the side and gap of the nearer neighbor. Of 49,572 R and 147,036 W marks, 2,033 R and 99,497 W remained unmatched. There were no ties in distance. Every record supplied pairs, 47,539 in total (30-66 per record). The original NN, NF, FN and FF groups contained 17,885, 13,844, 8,936 and 6,874 pairs.

All durations shared the rhythms, training, marks, reads, normalization and observations within a record. Each record supplied 32 fresh pairs of late noise tracks. As in calibration the two conditions shared innovations, using a new seed for each track and repeat. The 32,768 paired observations form 1,024 independent units.

## Where the shorter calibration lost accuracy

| Noise | Score | Baseline RMSE | Known | 4 s | 10 s |
| --- | --- | ---: | ---: | ---: | ---: |
| Correlated | L | 0.00762050 | 0.00667683 | 0.00679004 | 0.00672451 |
| Correlated | C8 | 0.00086001 | 0.00084500 | 0.00084549 | 0.00084535 |
| Correlated | Net8 | 0.00767459 | 0.00674230 | 0.00685345 | 0.00678790 |
| White | L | 0.00724687 | 0.00724687 | 0.00727839 | 0.00725913 |
| White | C8 | 0.00111349 | 0.00111349 | 0.00111416 | 0.00111399 |
| White | Net8 | 0.00737488 | 0.00737488 | 0.00740615 | 0.00738733 |

For a known conditional mean, the expected extra squared error from estimation equals the squared distance between the forecasts. The table gives expected / observed excess above the known model in millionths of a squared score unit.

| Noise | Seconds | L | C8 | Net8 |
| --- | ---: | ---: | ---: | ---: |
| Correlated | 4 | 1.511972 / 1.524513 | 0.001074 / 0.000827 | 1.511166 / 1.511137 |
| Correlated | 10 | 0.550975 / 0.638887 | 0.000373 / 0.000589 | 0.549916 / 0.617019 |
| White | 4 | 0.481440 / 0.457745 | 0.000588 / 0.001492 | 0.483508 / 0.462277 |
| White | 10 | 0.178281 / 0.177741 | 0.000253 / 0.001117 | 0.179695 / 0.183752 |

### Counterexamples

Each row counts wins and losses against the zero-correlation baseline by mean Net8 squared error per record. The remaining columns show the record with the greatest increase in that error. Extra MSE is in millionths of a squared score unit.

| Noise | Seconds | Wins / ties / losses | Record | Pairs | Estimated correlation | Baseline | Forecast | Mean observation | Extra MSE |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Correlated | 4 | 855 / 0 / 169 | 4525 | 53 | 0.664 | 0.010563 | 0.015020 | 0.010805 | 17.704 |
| Correlated | 10 | 848 / 0 / 176 | 4917 | 44 | 0.457 | 0.014850 | 0.017304 | 0.013783 | 11.262 |
| White | 4 | 478 / 0 / 546 | 4351 | 38 | -0.253 | 0.015669 | 0.022142 | 0.014299 | 59.629 |
| White | 10 | 498 / 0 / 526 | 4176 | 39 | -0.095 | 0.017973 | 0.020124 | 0.013313 | 24.675 |

On record 4351 the four-second estimate of -0.253 moved the forecast upward when the mean observation was already below the baseline. Omitting this record reduced the white-noise cost from 0.424% to 0.371%. On correlated noise the four-second estimate beat the baseline on seven more records than the ten-second estimate, yet had higher overall RMSE. Counting wins ignores the size of the errors.

## Scope and next test

Calibration and evaluation used independent draws from the same noise model. We knew its family, its variance and the normalization track. The segment was free of pulses. Only zero and 0.5 were tested as true correlations. These simulations cannot establish a minimum calibration time, performance on field recordings or a result about callers or listeners.

A next test could keep the background correlation at 0.5 but change the evaluation correlation to 0.3 or 0.7 on fresh records. Check absolute gains against the zero-correlation baseline before comparing durations. This would test how much a change in background statistics costs both estimates.

## Replay

Use Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3 from the repository root. No files from unmerged branches are required. See [sources and credit](../../SOURCES.md).

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/noise-confirm/test_confirm.py
python3 -I experiments/noise-confirm/confirm.py --predict
python3 -I experiments/noise-confirm/confirm.py
```

The [28 tests](../../experiments/noise-confirm/test_confirm.py) cover prefix isolation, the calibration inputs and signs, covariance and scoring, bootstrap sampling, strict decision boundaries, tied influence values and the unstable denominator case. The [script](../../experiments/noise-confirm/confirm.py) prints 1,025 lines in prediction mode. A full run checks the [locked estimates and forecasts](../../experiments/noise-confirm/forecast.txt) before drawing observations and prints [1,109 lines](../../experiments/noise-confirm/results.txt) including record and repeat means.

A separate implementation checked the estimates, pairs, forecasts, observations, losses, bootstrap draws, intervals and omissions. It computed the forecasts from traces of quadratic forms and the bootstrap averages from record frequencies. The checks agreed to absolute tolerance 1e-12.

To check the point gains from the text alone, use the [per-record rows](../../experiments/noise-confirm/results.txt). After the ID and pair count, skip the six mean scores. Read the next 12 squared errors for correlated noise and the final 12 for white. Within each group, positions 3, 6, 9 and 12 (counting from one) give Net8 for the baseline, known, four-second and ten-second forecasts. Average each column over records before taking square roots. The printed values are rounded.
