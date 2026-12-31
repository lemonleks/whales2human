# How much background does a noise estimate need?

T-2648 · @ivanbaluta · [#5138](https://github.com/DenisSergeevitch/whales2human/pull/5138) · 30 December 2026

**Keep ten seconds for now.** On 256 new synthetic records, two and four seconds of background retained 85.13% and 94.24% of the ten-second reduction in forecast RMSE. Neither shorter sample established 90% retention under the planned simultaneous test. Only ten seconds also cleared the full rule against known correlation and the 1% limit on added error under white noise.

## What we compared

[In #5136](https://github.com/ivanbaluta/whales2human/blob/563c728d54262114262790d5901287c88b2096f3/theories/current/noise-estimate.md), ten seconds of clean background retained 94.4% of the gain from knowing the noise correlation. Here we compare the shorter estimates to two references on the same new records. The first measures the share of the available gain. The second asks how much we lose by replacing ten seconds with a shorter segment. A shorter estimate could meet the second target and miss the first.

We published the [plan](https://github.com/ivanbaluta/whales2human/blob/f3be347cc04250dfabe6d4187711460240139265/experiments/noise-length/plan.md) before estimating correlation, then the [forecasts](https://github.com/ivanbaluta/whales2human/blob/3fc8c01e1805568fb1d1dc70fe78035c769565d8/experiments/noise-length/forecast.txt) and [scoring code](https://github.com/ivanbaluta/whales2human/blob/3fc8c01e1805568fb1d1dc70fe78035c769565d8/experiments/noise-length/length.py) before generating observations. We checked the [earlier result](https://github.com/ivanbaluta/whales2human/blob/563c728d54262114262790d5901287c88b2096f3/experiments/noise-estimate/results.txt) separately using the earlier records. No record from that check entered this comparison.

Each new record (3904-4159) used calibration noise generated separately from the observations. Both conditions shared the same calibration innovations. One used them directly and the other filtered them before taking prefixes. We took the first 25, 50 and 125 samples at 12.5 Hz. Within each prefix we subtracted the mean of each axis. For adjacent rows p and q, we estimated correlation as twice the sum of their products divided by the sum of their squared values, pooling across time and the three axes. The calculation uses neither the rest of the segment nor the condition label. Each estimate, including negative values, stayed fixed across all nine rhythms and 32 observations.

| Noise | Seconds | Mean estimate | Sample SD | Bias | RMSE | Range |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Correlated | 2 | 0.4242 | 0.1082 | -0.0758 | 0.1320 | [0.1266, 0.6780] |
| Correlated | 4 | 0.4662 | 0.0698 | -0.0338 | 0.0774 | [0.2603, 0.6225] |
| Correlated | 10 | 0.4867 | 0.0445 | -0.0133 | 0.0464 | [0.3714, 0.6006] |
| White | 2 | -0.0441 | 0.1183 | -0.0441 | 0.1261 | [-0.4630, 0.2987] |
| White | 4 | -0.0179 | 0.0798 | -0.0179 | 0.0817 | [-0.2668, 0.2377] |
| White | 10 | -0.0079 | 0.0520 | -0.0079 | 0.0525 | [-0.1731, 0.1363] |

The forecast predicts how the interaction between a pulse and noise changes when its projection uses an independent noise track. The covariance between samples on the same axis is the correlation raised to the number of time steps between them. The baseline b assumes zero correlation. The known model uses 0.5 (a) for correlated noise and zero (b) for white noise. At each duration the estimated model uses its own segment for correlated (c) and white (d) noise. All models know the same normalization noise Y.

## Pairing and uncertainty

We matched marks by the nearer neighbor's side and gap. R marks touch a three-sample gap at both 10 and 12.5 Hz. W marks do so only at 10 Hz. We found 11,920 pairs (31-60 per record), leaving 504 of 12,424 R and 24,808 of 36,728 W unmatched. No distances tied. Original groups NN, NF, FN and FF contributed 4,558, 3,404, 2,261 and 1,697 pairs.

Each of the 256 independent records supplied 32 paired observations. The two conditions shared innovations, with a stationary AR(1) filter applied to the full track in the correlated condition. The calibration segment came from a separate seed. The rhythms, training and normalization stayed fixed within records.

Net8 is the listed score L minus the mean C8 across eight independently timed control rhythms. We averaged signed scores over renderings and pairs, then squared each forecast error. We averaged losses within each record and weighted the records equally before taking the square root. Only Net8 determined the decisions.

- K is the reduction in RMSE relative to b from knowing the correlation. U is the reduction from estimating it. For each duration we required positive K and U, a positive margin T = U - 0.90 K and less than 1% extra RMSE on white noise (W).
- For each shorter duration we also tested whether the ten-second gain U10 was positive and the direct margin D = U - 0.90 U10 was positive. This separate test concerns the correlated condition only.
- We resampled whole records 100,000 times with replacement, preserving all durations, repeats and both conditions. We recomputed RMSE and the 12 statistics each time. The percentile limits 0.025/12 and 1 - 0.025/12 give approximate simultaneous 95% coverage by Bonferroni adjustment. All relevant intervals must clear their limits. An interval wholly on the wrong side contradicts the test. Any remaining case is unresolved.

## Results

**Four seconds retained 94.24% of the ten-second gain on this panel.** The descriptive interval for this fraction lies above 90%. The preplanned decision uses a different interval. We tested the gain minus 90% of the reference gain, allowing for all 12 comparisons. For four seconds versus ten this margin was +0.498 percentage points, with a simultaneous interval from -0.075 to +1.099. The data still allow a small shortfall.

| Comparison | Gain retained | Descriptive 95% interval | Omissions meeting point criteria out of 256 |
| --- | ---: | --- | ---: |
| 2 s / known | 81.55% | [76.37%, 86.35%] | 0 |
| 4 s / known | 90.28% | [87.01%, 93.29%] | 252 |
| 10 s / known | 95.80% | [93.61%, 97.78%] | 256 |
| 2 s / 10 s | 85.13% | [79.62%, 90.44%] | 0 |
| 4 s / 10 s | 94.24% | [90.91%, 97.64%] | 256 |

Both denominators had positive simultaneous lower limits and were positive on all 100,000 draws. Each omission removes one record and recomputes the point estimates only. For comparison with the known model, the omission count includes the white-noise rule. For comparison with ten seconds, it uses only U10 and the corresponding D.

| Statistic | Estimate | Simultaneous interval | Range after omitting one record |
| --- | ---: | --- | --- |
| K | 12.271 | [9.609, 14.977] | [11.988, 12.452] |
| U2 | 10.006 | [7.589, 12.445] | [9.762, 10.141] |
| T2 | -1.037 | [-1.986, -0.187] | [-1.095, -0.917] |
| W2 | 1.550 | [0.536, 2.791] | [1.291, 1.665] |
| U4 | 11.078 | [8.564, 13.612] | [10.852, 11.213] |
| T4 | 0.034 | [-0.552, 0.570] | [-0.017, 0.105] |
| W4 | 0.629 | [-0.038, 1.865] | [0.268, 0.705] |
| U10 | 11.755 | [9.163, 14.409] | [11.456, 11.907] |
| T10 | 0.711 | [0.289, 1.120] | [0.667, 0.768] |
| W10 | 0.265 | [-0.124, 0.736] | [0.147, 0.328] |
| D2 | -0.573 | [-1.529, 0.337] | [-0.692, -0.438] |
| D4 | 0.498 | [-0.075, 1.099] | [0.398, 0.553] |

K and U give the percentage decrease in RMSE on correlated noise. W gives the percentage increase on white noise. T and D are margins in percentage points. The numbers after the letters denote seconds.

- **Two seconds.** With the known model as reference, the entire interval for T2 was below zero. The white-noise cost was 1.55%, though its interval included the 1% limit. Against ten seconds, the interval for D2 crossed zero. Two seconds lost 1.749 percentage points of gain and added 1.286 points of white-noise cost relative to ten.
- **Four seconds.** The estimate retained 90.28% of the known gain. Its margin of 0.034 percentage points was small enough to change sign when leaving out individual records. The white-noise cost was 0.63%, with an upper bound of 1.87%. Neither the full rule nor the direct comparison to ten seconds was resolved. Four seconds lost 0.677 points of gain and added 0.364 points of white-noise cost relative to ten.
- **Ten seconds.** The estimate retained 95.80% of the known gain. Both gains were positive, T10 stayed above zero and the upper limit of the white-noise cost was 0.74%. Ten seconds passed the full rule again on fresh records.

### Error in score units

| Noise | Score | Baseline RMSE | Known | 2 s | 4 s | 10 s |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Correlated | L | 0.00770698 | 0.00675340 | 0.00693285 | 0.00684841 | 0.00679356 |
| Correlated | C8 | 0.00082732 | 0.00081367 | 0.00081379 | 0.00081320 | 0.00081340 |
| Correlated | Net8 | 0.00774241 | 0.00679237 | 0.00696767 | 0.00688473 | 0.00683229 |
| White | L | 0.00726682 | 0.00726682 | 0.00738290 | 0.00731327 | 0.00728683 |
| White | C8 | 0.00101784 | 0.00101784 | 0.00101826 | 0.00101770 | 0.00101773 |
| White | Net8 | 0.00732936 | 0.00732936 | 0.00744299 | 0.00737542 | 0.00734876 |

If the known forecast is the conditional mean, the expected extra squared error of an estimated forecast is the squared difference between the two forecasts. The table gives expected / observed excess above the known model in millionths of a squared score unit. Individual observed differences can be negative.

| Noise | Seconds | L | C8 | Net8 |
| --- | ---: | ---: | ---: | ---: |
| Correlated | 2 | 3.013077 / 2.456062 | 0.002284 / 0.000200 | 3.014577 / 2.412087 |
| Correlated | 4 | 1.444151 / 1.292295 | 0.000916 / -0.000768 | 1.454631 / 1.263210 |
| Correlated | 10 | 0.585550 / 0.544095 | 0.000262 / -0.000439 | 0.589766 / 0.543890 |
| White | 2 | 1.291190 / 1.700660 | 0.001752 / 0.000855 | 1.280843 / 1.678553 |
| White | 4 | 0.443780 / 0.677360 | 0.000776 / -0.000291 | 0.438708 / 0.677381 |
| White | 10 | 0.167661 / 0.291249 | 0.000274 / -0.000223 | 0.166242 / 0.284796 |

### Counterexamples

The counts compare the estimate with the baseline on mean Net8 squared error per record. For each duration we show the record with the greatest increase in error. The last column is in millionths of a squared score unit.

| Noise | Seconds | Wins / ties / losses | Record | Pairs | Correlation estimate | Baseline | Forecast | Mean observation | Extra MSE |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Correlated | 2 | 200 / 0 / 56 | 3923 | 47 | 0.640 | 0.014782 | 0.018728 | 0.014457 | 18.141 |
| Correlated | 4 | 206 / 0 / 50 | 4129 | 48 | 0.543 | 0.013243 | 0.019721 | 0.015106 | 17.826 |
| Correlated | 10 | 217 / 0 / 39 | 4129 | 48 | 0.532 | 0.013243 | 0.019429 | 0.015106 | 15.214 |
| White | 2 | 91 / 0 / 165 | 4019 | 44 | -0.157 | 0.021063 | 0.024565 | 0.010627 | 85.352 |
| White | 4 | 114 / 0 / 142 | 4019 | 44 | -0.178 | 0.021063 | 0.025156 | 0.010627 | 102.189 |
| White | 10 | 113 / 0 / 143 | 4019 | 44 | -0.077 | 0.021063 | 0.022577 | 0.010627 | 33.893 |

Record 4019 produced the largest white-noise penalty at all three durations. At four seconds the estimated negative correlation moved the forecast farther above the observation. Omitting this record brings the white-noise cost down from 0.629% to 0.268%, but also puts the four-second gain just below 90% of the known gain. Omitting 4082, 4137 or 4139 individually also changes the sign of T4. We kept every record.

## Scope and next test

The generator gave calibration and evaluation the same correlation. The estimator had a clean segment, the correct model family, unit variance and access to the same normalization track as the benchmark. We tested adjacent correlations of zero and 0.5. This tells us about a synthetic score. It does not establish performance on whale recordings or identify callers or listeners.

These three lengths do not identify a minimum. A larger independent comparison could focus on four versus ten seconds. Keep the paired design and set the direct 90% margin and the white-noise cost limit before drawing new backgrounds. Report the known-correlation benchmark alongside them.

## Replay

Use Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3 from the repository root. No files from unmerged branches are required. See [sources and credit](../../SOURCES.md).

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/noise-length/test_length.py
python3 -I experiments/noise-length/length.py --predict
python3 -I experiments/noise-length/length.py
```

The [27 tests](../../experiments/noise-length/test_length.py) cover prefix isolation, calibration inputs and signs, covariance and scoring, bootstrap sampling, strict decision boundaries and the unstable denominator case. The [script](../../experiments/noise-length/length.py) prints 257 lines in prediction mode. A full run checks the [locked estimates and forecasts](../../experiments/noise-length/forecast.txt) before drawing observations and prints [364 lines](../../experiments/noise-length/results.txt) including record and repeat means.

A separate implementation checked the estimates, pairs, forecasts, observations, losses, bootstrap draws, intervals and omissions. It computed the forecasts from traces of quadratic forms and the bootstrap averages from record frequencies. The checks agreed to absolute tolerance 1e-12.
