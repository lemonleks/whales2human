# What if background correlation changes after calibration?

T-2648 · @ivanbaluta · [#5143](https://github.com/DenisSergeevitch/whales2human/pull/5143) · 30 December 2026 · synthetic test

**The prediction failed when correlation fell from 0.5 to 0.3.** Compared with assuming zero correlation, a four-second estimate from the old background raised forecast RMSE by 2.47%. Ten seconds raised it by 3.05%. When correlation rose to 0.7, those same two forecasts reduced RMSE by 15.88% and 17.35%.

## What recalibration changed

The table shows the reduction in Net8 RMSE relative to assuming zero correlation. Positive values mean lower error. The first two forecasts use the same calibration at 0.5 in every row. Matched estimates use equally long samples generated at the new coefficient. Every comparison within a row uses identical observations.

| Observation correlation | Old 4 s | Old 10 s | Matched 4 s | Matched 10 s | Known coefficient |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0.3 | -2.472% | -3.053% | 3.070% | 3.330% | 3.557% |
| 0.5 | 11.377% | 12.144% | 11.377% | 12.144% | 12.732% |
| 0.7 | 15.875% | 17.351% | 27.544% | 28.839% | 29.582% |

At 0.3, using four seconds of matched background turned a 2.47% penalty into a 3.07% improvement. At 0.7, recalibrating for four seconds improved the gain from 15.88% to 27.54%. The gain from matching the new background exceeded the difference between the two old durations in both directions. This comparison assumes access to a clean sample from the new background.

## What is held fixed

[In #5139](https://github.com/ivanbaluta/whales2human/blob/b50957816d4c6334939bcbc1b49fb08fd793e151/theories/current/noise-confirm.md), four seconds retained 92.61% of the ten-second improvement. Both calibration and observations had correlation 0.5. We replayed that calculation from its saved components. The present comparison uses only new records 5184-6207. We published the [plan](https://github.com/ivanbaluta/whales2human/blob/adcc33b0c68ea7f3b2ad63a43917b240fcefbb66/experiments/noise-drift/plan.md) before calibration and the [forecasts](https://github.com/ivanbaluta/whales2human/blob/d23c7a5a91689bae0992d6f289a0b476f971f9be/experiments/noise-drift/forecast.txt) and [code](https://github.com/ivanbaluta/whales2human/blob/d23c7a5a91689bae0992d6f289a0b476f971f9be/experiments/noise-drift/drift.py) before generating observations.

We predict how much a synthetic score changes when its projection uses independent noise. L is the listed rhythm's score and C8 is the mean across eight independently timed control rhythms. Only Net8, their difference, determines the decisions. All models know the same normalization noise Y. For each record we keep training, pulse schedules, placements, masks, normalization and sampling positions fixed.

Each record has a separate ten-second noise segment without pulses. We take the first 50 samples at 12.5 Hz for four seconds and all 125 for ten. Within each prefix we center each of three axes separately. From adjacent centered rows p and q we estimate correlation as twice the sum of their products divided by the sum of their squared values, pooling over time and axes. The estimator sees no later samples or condition label.

- **Primary forecasts.** Filter the calibration innovations with stationary AR(1) coefficient 0.5. Estimate the correlation once at each duration. Use exactly the same two predictions on observations with correlation 0.3, 0.5 and 0.7.
- **Matched controls.** Use those same calibration innovations filtered at the observation coefficient. Compare both calibrations on exactly the same observation. The matched estimate is a benchmark for what a fresh sample from the new background could offer. The estimate still has sampling error.
- **White control.** Leave both calibration and observation innovations unfiltered. This tests the cost of estimating a correlation when it is zero. It says nothing about an abrupt change from 0.5 to zero.
- **Fixed references.** The baseline assumes zero correlation. The known forecast uses the actual observation coefficient. With coefficient h the model uses covariance h to the power of the sample lag on a given axis, and zero between axes.

The late tracks use independent innovations from calibration. Within each repeat the conditions share those late innovations. Each record supplies 32 repeats with two separate tracks for the projection contrast. Thus there are 32,768 sets of four observations, grouped into 1,024 independent records.

We match marks by gap and the side of the nearer neighbor. R marks touch a gap of three floor indices at 10 and 12.5 Hz. W marks do so at 10 Hz alone. There were 49,078 R and 147,530 W marks, with 1,991 R and 100,443 W unmatched and no distance ties. All 1,024 records contributed, giving 47,087 pairs (31-63 per record). Original groups NN, NF, FN and FF contained 18,083, 13,551, 8,806 and 6,647 pairs.

## What would count as success

Average signed scores over renderings and pairs, then square each error. Average losses over repeats within each record and then equally across records before taking the square root. Let B be the baseline RMSE on the same observations.

- **Absolute gain.** U4 and U10 are the percentage reductions in RMSE from B using the primary estimates. Both must be positive in each changed condition.
- **Retention.** D = U4 - 0.90 U10 must be positive in each changed condition. A positive D alone cannot rescue a nonpositive ten-second gain.
- **White-noise cost.** W4 is the percentage increase in RMSE from B on white noise. It must stay below 1%. Both directions share this one control.
- **Cost of the old calibration.** E is the primary RMSE minus the matched RMSE, divided by B. A positive value means the old calibration cost accuracy. A negative value means it helped. These four contrasts measure the cost of a mismatch. They do not enter the seven requirements.

We drew 100,000 bootstrap samples of whole records with replacement. Every draw keeps the four conditions, durations and repeats together and recomputes each RMSE. Linear percentile limits 0.025/11 and 1 - 0.025/11 give approximate simultaneous 95% coverage across the seven requirements and four calibration contrasts. Support requires every relevant interval strictly on its predicted side. An interval wholly on the wrong side contradicts the claim. All remaining cases are unresolved. Each direction uses its own three requirements plus W4. The joint verdict uses all seven.

## Results against the plan

**The joint prediction was contradicted.** Both gain intervals at 0.3 lie entirely below zero. The interval for the retention margin crosses zero in each direction. On white noise the four-second cost stayed below 1%. The following table reports U and W in percent and D and E in percentage points. Loss denotes higher RMSE when keeping the old calibration.

| Statistic | Estimate | Simultaneous 95% interval | Range omitting one record | Result |
| --- | ---: | --- | --- | --- |
| U4 at 0.3 | -2.472 | [-3.761, -1.235] | [-2.560, -2.383] | Missed |
| U10 at 0.3 | -3.053 | [-4.227, -1.920] | [-3.133, -2.995] | Missed |
| D at 0.3 | 0.276 | [-0.376, 0.891] | [0.242, 0.343] | Unresolved |
| U4 at 0.7 | 15.875 | [14.665, 17.089] | [15.782, 15.947] | Met |
| U10 at 0.7 | 17.351 | [16.147, 18.566] | [17.244, 17.424] | Met |
| D at 0.7 | 0.259 | [-0.199, 0.719] | [0.225, 0.297] | Unresolved |
| W4 | 0.384 | [0.216, 0.566] | [0.358, 0.394] | Met |
| E4 at 0.3 | 5.542 | [4.543, 6.617] | [5.453, 5.606] | Loss |
| E10 at 0.3 | 6.384 | [5.438, 7.365] | [6.318, 6.457] | Loss |
| E4 at 0.7 | 11.669 | [10.979, 12.363] | [11.619, 11.713] | Loss |
| E10 at 0.7 | 11.488 | [10.825, 12.149] | [11.442, 11.525] | Loss |

- **0.5 to 0.3, contradicted.** There was no ten-second gain to retain. D is positive only because the four-second loss was less than 90% of the ten-second loss. A ratio of these losses would be misleading.
- **0.5 to 0.7, unresolved.** Both gains cleared zero. Four seconds retained 91.49% of the ten-second improvement on this panel. The simultaneous interval for D still allows a shortfall of 0.199 percentage points.
- **Old versus matched.** All four E intervals were positive. Even in the upward direction, where the old forecasts beat the baseline, the mismatch cost over 11 percentage points of improvement at each duration. Matched and primary predictions were identical at 0.5 and in the separate white control.

### Descriptive benchmarks

K is the percentage reduction in RMSE obtained by using the true coefficient. The unchanged 0.5 condition gave a four-to-ten share of 93.69%, compared with 92.61% in #5139. These results describe the controls. They do not alter the two transition verdicts.

| Statistic | Estimate | Individual 95% interval | Range omitting one record |
| --- | ---: | --- | --- |
| K at 0.3 | 3.557 | [3.149, 3.979] | [3.491, 3.589] |
| K at 0.5 | 12.732 | [11.822, 13.650] | [12.603, 12.821] |
| K at 0.7 | 29.582 | [28.514, 30.631] | [29.479, 29.694] |
| U4 at 0.5 | 11.377 | [10.514, 12.244] | [11.258, 11.462] |
| U10 at 0.5 | 12.144 | [11.256, 13.037] | [12.018, 12.229] |
| D at 0.5 | 0.448 | [0.260, 0.630] | [0.423, 0.477] |
| W10 | 0.155 | [0.092, 0.223] | [0.143, 0.160] |

| Observation correlation | Gain ratio | Estimate | Descriptive 95% interval |
| --- | --- | ---: | --- |
| 0.3 | 4 s / 10 s | Unstable | Unstable |
| 0.3 | 4 s / known | -69.51% | [-101.88%, -42.33%] |
| 0.3 | 10 s / known | -85.85% | [-117.82%, -59.06%] |
| 0.5 | 4 s / 10 s | 93.69% | [92.17%, 95.14%] |
| 0.5 | 4 s / known | 89.36% | [87.62%, 91.04%] |
| 0.5 | 10 s / known | 95.38% | [94.24%, 96.48%] |
| 0.7 | 4 s / 10 s | 91.49% | [89.65%, 93.32%] |
| 0.7 | 4 s / known | 53.66% | [51.94%, 55.36%] |
| 0.7 | 10 s / known | 58.65% | [57.17%, 60.10%] |

The first ratio is withheld because the ten-second gain is negative. All other denominators had positive lower limits and were positive in every resample. Negative shares relative to K mean the estimate made the forecast worse than assuming zero.

### Influence of individual records

Removing each record in turn left the joint point rule unmet in all 1,024 omissions. The rule for 0.3 passed in none, and the rule for 0.7 passed in all 1,024. These checks use point estimates only. We did not bootstrap each omission. The table shows the record causing the largest absolute change in each simultaneous statistic and the signed change on removal.

| Statistic | Omitted record | Change in percentage points |
| --- | ---: | ---: |
| U4 at 0.3 | 6072 | 0.089 |
| U10 at 0.3 | 5657 | -0.079 |
| D at 0.3 | 5767 | 0.067 |
| U4 at 0.7 | 5561 | -0.093 |
| U10 at 0.7 | 5561 | -0.107 |
| D at 0.7 | 5649 | 0.037 |
| W4 | 5283 | -0.026 |
| E4 at 0.3 | 6072 | -0.089 |
| E10 at 0.3 | 6033 | 0.073 |
| E4 at 0.7 | 6128 | -0.050 |
| E10 at 0.7 | 6128 | -0.046 |

## Calibration and errors

The table labels the coefficient used to generate the calibration sample. The four-second mean from 0.5 was lower than the ten-second mean. That put it closer to 0.3 on average. At 0.3 both means were still high. The mean alone cannot explain the error because the forecasts depend nonlinearly on the estimated correlation.

| Calibration | Seconds | Mean estimate | Sample SD | Bias | RMSE | Range |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 0.3 | 4 | 0.2713 | 0.0784 | -0.0287 | 0.0835 | [0.0222, 0.4840] |
| 0.3 | 10 | 0.2886 | 0.0492 | -0.0114 | 0.0505 | [0.1065, 0.4532] |
| 0.5 | 4 | 0.4632 | 0.0726 | -0.0368 | 0.0814 | [0.2256, 0.6688] |
| 0.5 | 10 | 0.4851 | 0.0453 | -0.0149 | 0.0476 | [0.3283, 0.6323] |
| 0.7 | 4 | 0.6540 | 0.0627 | -0.0460 | 0.0777 | [0.3869, 0.8285] |
| 0.7 | 10 | 0.6813 | 0.0382 | -0.0187 | 0.0426 | [0.5453, 0.7944] |
| White | 4 | -0.0173 | 0.0805 | -0.0173 | 0.0823 | [-0.2705, 0.2541] |
| White | 10 | -0.0065 | 0.0509 | -0.0065 | 0.0513 | [-0.1958, 0.1604] |

RMSE in score units for all three streams follows. The two primary columns in the white rows use white calibration.

| Observation | Score | Baseline | Known | Primary 4 s | Primary 10 s | Matched 4 s | Matched 10 s |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.3 | L | 0.00661583 | 0.00637662 | 0.00678015 | 0.00681748 | 0.00640946 | 0.00639165 |
| 0.3 | C8 | 0.00091373 | 0.00090745 | 0.00091041 | 0.00091009 | 0.00090797 | 0.00090737 |
| 0.3 | Net8 | 0.00665546 | 0.00641875 | 0.00682001 | 0.00685868 | 0.00645115 | 0.00643381 |
| 0.5 | L | 0.00773540 | 0.00674098 | 0.00684788 | 0.00678725 | 0.00684788 | 0.00678725 |
| 0.5 | C8 | 0.00087579 | 0.00085651 | 0.00085761 | 0.00085665 | 0.00085761 | 0.00085665 |
| 0.5 | Net8 | 0.00776891 | 0.00677976 | 0.00688505 | 0.00682548 | 0.00688505 | 0.00682548 |
| 0.7 | L | 0.01151559 | 0.00808877 | 0.00967843 | 0.00950785 | 0.00832666 | 0.00817540 |
| 0.7 | C8 | 0.00094473 | 0.00089913 | 0.00090965 | 0.00090811 | 0.00090084 | 0.00089939 |
| 0.7 | Net8 | 0.01155088 | 0.00813389 | 0.00971716 | 0.00954669 | 0.00836926 | 0.00821971 |
| White | L | 0.00708525 | 0.00708525 | 0.00711182 | 0.00709616 | 0.00711182 | 0.00709616 |
| White | C8 | 0.00113004 | 0.00113004 | 0.00113004 | 0.00112968 | 0.00113004 | 0.00112968 |
| White | Net8 | 0.00713982 | 0.00713982 | 0.00716722 | 0.00715090 | 0.00716722 | 0.00715090 |

For a known conditional mean the expected extra squared error from estimation equals the squared distance between the two forecasts. Entries below are expected / observed excess above the known model in millionths of a squared score unit, using the primary estimates.

| Observation | Seconds | L | C8 | Net8 |
| --- | ---: | ---: | ---: | ---: |
| 0.3 | 4 | 5.343351 / 5.309196 | 0.005594 / 0.005365 | 5.349548 / 5.312063 |
| 0.3 | 10 | 5.852433 / 5.816865 | 0.006172 / 0.004786 | 5.861729 / 5.841075 |
| 0.5 | 4 | 1.456092 / 1.452655 | 0.001086 / 0.001886 | 1.462859 / 1.438755 |
| 0.5 | 10 | 0.591530 / 0.626064 | 0.000474 / 0.000248 | 0.590383 / 0.622018 |
| 0.7 | 4 | 28.350266 / 28.243811 | 0.018215 / 0.019033 | 28.410451 / 28.263016 |
| 0.7 | 10 | 24.986433 / 24.971058 | 0.015982 / 0.016240 | 25.016925 / 24.979247 |
| White | 4 | 0.380304 / 0.377237 | 0.000656 / 0.000001 | 0.384006 / 0.392092 |
| White | 10 | 0.135543 / 0.154638 | 0.000374 / -0.000822 | 0.135692 / 0.158415 |

### Counterexamples

Counts compare the primary estimate with the baseline on mean Net8 squared error per record. Each row shows the largest increase in that error. Extra MSE is in millionths of a squared score unit.

| Observation | Seconds | Wins / ties / losses | Record | Pairs | Estimate | Baseline | Forecast | Mean observation | Extra MSE |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.3 | 4 | 470 / 0 / 554 | 6072 | 45 | 0.583 | 0.013870 | 0.028598 | 0.018149 | 90.856 |
| 0.3 | 10 | 405 / 0 / 619 | 5928 | 45 | 0.596 | 0.006915 | 0.013733 | 0.006006 | 58.881 |
| 0.5 | 4 | 852 / 0 / 172 | 5374 | 53 | 0.613 | 0.013214 | 0.017165 | 0.012817 | 18.755 |
| 0.5 | 10 | 860 / 0 / 164 | 5703 | 46 | 0.490 | 0.016200 | 0.018877 | 0.013757 | 20.247 |
| 0.7 | 4 | 831 / 0 / 193 | 5592 | 42 | 0.315 | 0.018322 | 0.015006 | 0.020329 | 24.301 |
| 0.7 | 10 | 848 / 0 / 176 | 5689 | 51 | 0.422 | 0.017687 | 0.016160 | 0.024652 | 23.615 |
| White | 4 | 456 / 0 / 568 | 5283 | 53 | -0.191 | 0.024180 | 0.029574 | 0.023914 | 31.968 |
| White | 10 | 460 / 0 / 564 | 5647 | 47 | -0.112 | 0.015370 | 0.017323 | 0.012959 | 13.233 |

At 0.3 the four-second forecast on record 6072 overshot the mean observation by about 0.01045. Even with that record removed the four-second RMSE increased by 2.38%. Conversely, at 0.7 the four-second forecast still lost to the baseline on 193 records despite the positive overall gain.

## Scope and next test

The coefficient changed between independent segments and stayed fixed within each. Calibration was pulse-free. We knew the model family, variance and normalization track. These tests cannot establish performance on field recordings, a minimum duration or any fact about callers or listeners.

A next test could use only a fresh four-second background and the previous ten-second estimate to decide whether to update. Freeze the rule before scoring and compare it with always keeping the old estimate and always using the new one, including when correlation stays unchanged.

## Replay

Use Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3 from the repository root. No files from unmerged branches are required. See [sources and credit](../../SOURCES.md).

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/noise-drift/test_drift.py
python3 -I experiments/noise-drift/drift.py --predict
python3 -I experiments/noise-drift/drift.py
```

The [29 tests](../../experiments/noise-drift/test_drift.py) cover prefix isolation, the separation of primary and matched calibration, covariance and scoring, bootstrap sampling, strict decision boundaries, tied influence values and the unstable denominator case. The [script](../../experiments/noise-drift/drift.py) prints 1,025 lines in prediction mode. A full run checks the [locked estimates and forecasts](../../experiments/noise-drift/forecast.txt) before drawing observations and prints [1,170 lines](../../experiments/noise-drift/results.txt) including record and repeat means.

A separate implementation verified the estimates, pairs, forecasts, observations, losses, bootstrap draws, intervals and omissions. It computed the forecasts from traces of quadratic forms and the bootstrap averages from record frequencies. The checks agreed to absolute tolerance 1e-12.

To recompute the point statistics from the [printed tables](../../experiments/noise-drift/results.txt), take the 1,024 per-record rows. After the ID and pair count skip the 12 mean scores. The remaining four blocks of 18 mean squared errors correspond to 0.3, 0.5, 0.7 and white noise. In each block use positions 3, 6, 9, 12, 15 and 18 for Net8, counting from one. Their order is baseline, known, primary four and ten seconds, then matched four and ten seconds. Average each column across records before taking square roots. The printed rows are rounded.
