# Can four seconds of new background tell us when to update calibration?

T-2648 · @ivanbaluta · [#5145](https://github.com/DenisSergeevitch/whales2human/pull/5145) · 30 December 2026 · synthetic test

**The switch caught most changes but lost to always updating.** With equal weight on the four test conditions, the switch reduced forecast error by 9.45% relative to assuming zero correlation. Always using the new four seconds gave 10.06%. Keeping the old ten seconds gave 6.45%.

## What the switch saw

[In #5143](https://github.com/ivanbaluta/whales2human/blob/ef4b58fb5631d540bc061a4c3fdb0ff0b820f604/theories/failed/noise-drift.md) a calibration matching the new background helped after both changes. The two calibration segments in that comparison shared the same random inputs. Here the old ten seconds and fresh four seconds are **independent**, including when the background stays the same. We reproduced the earlier statistics separately on the saved components.

For each new record we used a ten-second estimate of how strongly neighboring noise samples were correlated. Immediately before prediction we collected four more seconds without pulses. We estimated correlation again and replaced the old value only if the two estimates differed by **more than 0.15** in either direction. Equality kept the old value. The rule had no access to the actual coefficient, scenario label, alternative scenarios, observation noise or errors.

We set the cutoff between the typical estimation error of a difference at unchanged correlation (about 0.086 from #5143) and the change of 0.2 we wanted to detect. This is a design choice. We [fixed the rule](https://github.com/ivanbaluta/whales2human/blob/c24325a6661a8a9a43c2a8429840edfba70b8959/experiments/noise-refresh/plan.md) before estimating anything and [published all decisions and forecasts](https://github.com/ivanbaluta/whales2human/blob/8dbf5b264f4832e6b3f433019ab5bf22fcfade4d/experiments/noise-refresh/forecast.txt) before generating observations.

## Could it detect a change?

| Old to new correlation | Updated down | Updated up | Total updates | Kept | Update rate | Simultaneous 95% interval (%) |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 0.5 to 0.3 | 808 | 0 | 808 | 216 | 78.91% | [75.195, 82.422] |
| 0.5 to 0.7 | 0 | 604 | 604 | 420 | 58.98% | [54.590, 63.281] |
| 0.5 to 0.5 | 90 | 30 | 120 | 904 | 11.72% | [8.984, 14.648] |
| 0 to 0 | 92 | 55 | 147 | 877 | 14.36% | [11.328, 17.578] |

The switch missed 216 falls and 420 rises. Every update in the two changed conditions went in the right direction. The detection rule required a majority in each direction and fewer than 15% false updates under each stable background. Three intervals cleared their limits. The white control allowed a false update rate up to 17.58%, leaving the detection claim **unresolved**.

The old estimate averaged 0.486 at 0.5. Fresh estimates at 0.3 and 0.7 averaged 0.263 and 0.650. Thus the mean gap was about 0.223 for a fall and 0.165 for a rise. That puts the rise closer to the cutoff. This describes the asymmetry without attributing it to a single cause.

## Did the decision improve the forecast?

We predicted a synthetic change in a sensor score when the projection uses an independent noise track. L is the listed rhythm's score. C8 averages eight independently timed control rhythms. The decision metric Net8 subtracts C8 from L. Each policy saw the same observations. Keep always used the old estimate. Fresh always used the new one. Switch chose one of those two complete forecasts for the record. Known used the true background coefficient as a reference.

Entries are reductions in Net8 root mean squared error (RMSE) relative to assuming zero correlation in each condition. Positive means lower error. The final row gives equal weight to each of the four percentage gains.

| Old to new correlation | Keep | Fresh | Switch | Known |
| --- | ---: | ---: | ---: | ---: |
| 0.5 to 0.3 | -3.138% | 2.731% | 1.932% | 3.305% |
| 0.5 to 0.5 | 12.000% | 10.993% | 11.715% | 12.634% |
| 0.5 to 0.7 | 17.054% | 27.070% | 24.442% | 29.575% |
| 0 to 0 | -0.117% | -0.567% | -0.275% | 0.000% |
| Equal mean | 6.450% | 10.056% | 9.454% | 11.379% |

Switch beat Keep by 3.004 percentage points on average [2.673, 3.347]. It trailed Fresh by 0.603 points [0.483, 0.727]. Both intervals account for all eleven planned comparisons. **The forecast claim and the joint prediction were contradicted.**

After a fall, Switch recovered a gain of 1.93% where Keep raised error by 3.14%. After a rise, Switch gained 24.44% against 17.05% for Keep. But Fresh gained more in both cases. On stable backgrounds Switch beat Fresh by 0.722 points at 0.5 and 0.293 on white. These savings were smaller than the losses of 0.799 and 2.628 points on the fall and rise in this equally weighted comparison.

## Why the two tests differ

When correlation rose, the switch kept the old estimate on 420 records. On 394 of those, Fresh would have reduced squared error. Conversely, on 35 of the 604 records where the switch detected the rise, Keep would have done better. A correct change flag does not guarantee a better forecast for that record.

- **Missed rise on record 7091.** The estimates were 0.513 and 0.652, only 0.139 apart. The switch kept a forecast of 0.017515. Fresh predicted 0.022082, closer to the mean observation of 0.029940.
- **False alarm on record 6486.** Both segments were white. The estimates were 0.038 and -0.182. Updating moved the forecast from 0.010755 to 0.016387, away from the mean observation of 0.010099.

The table compares Net8 mean squared error per record. The first three counts are wins, ties and losses for Switch. Choosing the same forecast as the comparison policy produces a tie. Each row shows the largest loss for Switch against that policy. The two estimate columns give the actual inputs to the rule. Extra MSE is in millionths of a squared score unit.

| Condition | Against | Wins / ties / losses | Record | Pairs | Old estimate | New estimate | Action | Rival forecast | Switch forecast | Mean observed | Extra MSE |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| 0.5 to 0.3 | Keep | 617 / 216 / 191 | 7024 | 48 | 0.362 | 0.082 | Update | 0.007641 | 0.002087 | 0.006774 | 21.215 |
| 0.5 to 0.3 | Fresh | 56 / 808 / 160 | 6949 | 45 | 0.498 | 0.400 | Keep | 0.018121 | 0.021488 | 0.012835 | 46.925 |
| 0.5 to 0.5 | Keep | 38 / 904 / 82 | 7108 | 44 | 0.528 | 0.373 | Update | 0.020699 | 0.016131 | 0.021586 | 28.979 |
| 0.5 to 0.5 | Fresh | 522 / 120 / 382 | 6370 | 41 | 0.558 | 0.450 | Keep | 0.015711 | 0.018683 | 0.014381 | 16.737 |
| 0.5 to 0.7 | Keep | 569 / 420 / 35 | 7162 | 39 | 0.517 | 0.707 | Update | 0.016391 | 0.022660 | 0.017162 | 29.632 |
| 0.5 to 0.7 | Fresh | 26 / 604 / 394 | 7091 | 50 | 0.513 | 0.652 | Keep | 0.022082 | 0.017515 | 0.029940 | 92.644 |
| 0 to 0 | Keep | 64 / 877 / 83 | 6486 | 33 | 0.038 | -0.182 | Update | 0.010755 | 0.016387 | 0.010099 | 39.116 |
| 0 to 0 | Fresh | 494 / 147 / 383 | 6622 | 39 | -0.110 | -0.047 | Keep | 0.020951 | 0.022280 | 0.018643 | 7.904 |

## Design and uncertainty

All 1,024 records (6208-7231) contributed. We matched marks on the same side and within 0.5 ms in nearest gap. R marks touch a gap of three floor indices at both 10 and 12.5 Hz. W marks do so only at 10 Hz. Of 49,392 R and 147,216 W marks, 2,073 R and 99,897 W went unmatched. There were no distance ties. We retained 47,319 pairs (28-63 per record). The original NN, NF, FN and FF groups contained 17,909, 13,784, 8,903 and 6,723 pairs. There were no incomplete records or abstentions.

Calibration used 125 old and 50 new three-axis rows at 12.5 Hz. We centered each axis within its own segment. For adjacent centered rows p and q the estimate is twice the sum of their products divided by the sum of their squared values across time and axes. We kept negative values. Correlated noise followed a stationary AR(1) process with unit variance. We filtered the same fresh innovations separately at each new coefficient. The white control used white noise throughout. The old and fresh innovations were independent of the later observations and the normalization track.

Within each record we held training, pulses, masks, positions and normalization fixed. Each of 32 repeats shared the same underlying observation innovations across the four conditions. We averaged signed scores over renderings and pairs before squaring errors. We averaged losses over repeats within each record and then equally across records before taking square roots. There were 32,768 paired sets of four observations but only 1,024 independent units.

Each contrast below subtracts the rival's gain from the gain of Switch in percentage points. Positive favors Switch. The white cost is the percentage increase in RMSE against the zero-correlation baseline. Detection rates are percentages. We required all six specified contrasts to be positive and white cost below 1%. The equal means use all four conditions, including both stable controls.

We resampled whole records 100,000 times, keeping conditions, models and repeats together. We recomputed all RMSEs in each draw. Linear percentiles at 0.025/11 and 1 - 0.025/11 give approximate simultaneous 95% coverage over the eleven requirements. Each claim requires every relevant interval strictly on its predicted side. Any interval wholly on the wrong side contradicts it. All other cases are unresolved. The first four rows decide detection, the next seven decide forecast quality and all eleven decide the joint test.

| Requirement | Estimate | Simultaneous 95% interval | Range omitting one record | Result |
| --- | ---: | --- | --- | --- |
| Updates on fall | 78.906 | [75.195, 82.422] | [78.886, 78.983] | Met |
| Updates on rise | 58.984 | [54.590, 63.281] | [58.944, 59.042] | Met |
| False updates at 0.5 | 11.719 | [8.984, 14.648] | [11.632, 11.730] | Met |
| False updates on white | 14.355 | [11.328, 17.578] | [14.272, 14.370] | Unresolved |
| vs Keep at 0.3 | 5.070 | [4.121, 6.117] | [5.005, 5.143] | Met |
| vs Keep at 0.7 | 7.388 | [6.460, 8.340] | [7.297, 7.465] | Met |
| vs Fresh at 0.5 | 0.722 | [0.377, 1.119] | [0.654, 0.738] | Met |
| vs Fresh on white | 0.293 | [0.138, 0.467] | [0.273, 0.301] | Met |
| Mean vs Keep | 3.004 | [2.673, 3.347] | [2.979, 3.031] | Met |
| Mean vs Fresh | -0.603 | [-0.727, -0.483] | [-0.614, -0.594] | Missed |
| White cost | 0.275 | [0.092, 0.502] | [0.240, 0.292] | Met |

The remaining comparisons have individual 95% intervals and do not enter the decision.

| Contrast | Estimate | Descriptive 95% interval | Range omitting one record |
| --- | ---: | --- | --- |
| vs Fresh at 0.3 | -0.799 | [-1.055, -0.571] | [-0.811, -0.747] |
| vs Fresh at 0.7 | -2.628 | [-2.939, -2.323] | [-2.650, -2.590] |
| vs Keep at 0.5 | -0.285 | [-0.453, -0.119] | [-0.319, -0.259] |
| vs Keep on white | -0.158 | [-0.312, -0.016] | [-0.194, -0.121] |

### Influence of individual records

All 1,024 omissions passed the four detection limits on point estimates alone. None passed the seven forecast limits or all eleven together. The shortfall against Fresh remained between 0.594 and 0.614 percentage points. These are point checks without new intervals for each omission. The following IDs gave the largest absolute shift in each requirement. The last column shows the signed change after removal.

| Requirement | Record | Change in percentage points |
| --- | ---: | ---: |
| Updates on fall | 6214 | 0.077 |
| Updates on rise | 6208 | 0.058 |
| False updates at 0.5 | 6226 | -0.086 |
| False updates on white | 6213 | -0.084 |
| vs Keep at 0.3 | 6597 | 0.073 |
| vs Keep at 0.7 | 7131 | -0.092 |
| vs Fresh at 0.5 | 6727 | -0.068 |
| vs Fresh on white | 6784 | -0.020 |
| Mean vs Keep | 6879 | 0.027 |
| Mean vs Fresh | 6727 | -0.012 |
| White cost | 6486 | -0.035 |

## Error breakdown

| Segment | Actual correlation | Mean estimate | Sample SD |
| --- | ---: | ---: | ---: |
| Old | 0.5 | 0.48574 | 0.04437 |
| Old | 0 | -0.00756 | 0.05129 |
| Fresh | 0.3 | 0.26311 | 0.08185 |
| Fresh | 0.5 | 0.45708 | 0.07590 |
| Fresh | 0.7 | 0.65049 | 0.06554 |
| Fresh | 0 | -0.02761 | 0.08376 |

RMSE in score units for each stream follows.

| Condition | Score | Baseline | Known | Keep | Fresh | Switch |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 0.5 to 0.3 | L | 0.00658390 | 0.00636090 | 0.00678796 | 0.00639995 | 0.00645258 |
| 0.5 to 0.3 | C8 | 0.00089805 | 0.00089268 | 0.00089499 | 0.00089351 | 0.00089383 |
| 0.5 to 0.3 | Net8 | 0.00664631 | 0.00642665 | 0.00685489 | 0.00646483 | 0.00651790 |
| 0.5 to 0.5 | L | 0.00769628 | 0.00671244 | 0.00676169 | 0.00684075 | 0.00678467 |
| 0.5 to 0.5 | C8 | 0.00087371 | 0.00085726 | 0.00085770 | 0.00085856 | 0.00085767 |
| 0.5 to 0.5 | Net8 | 0.00774990 | 0.00677079 | 0.00681993 | 0.00689795 | 0.00684198 |
| 0.5 to 0.7 | L | 0.01148551 | 0.00806556 | 0.00951770 | 0.00835556 | 0.00865946 |
| 0.5 to 0.7 | C8 | 0.00094623 | 0.00090455 | 0.00091457 | 0.00090695 | 0.00090950 |
| 0.5 to 0.7 | Net8 | 0.01154665 | 0.00813169 | 0.00957753 | 0.00842102 | 0.00872442 |
| 0 to 0 | L | 0.00712954 | 0.00712954 | 0.00713863 | 0.00717012 | 0.00714924 |
| 0 to 0 | C8 | 0.00107972 | 0.00107972 | 0.00108002 | 0.00108023 | 0.00108029 |
| 0 to 0 | Net8 | 0.00722094 | 0.00722094 | 0.00722937 | 0.00726191 | 0.00724077 |

For a fixed forecast and known conditional mean, expected excess squared error equals their squared distance. Observed excess is the difference between the two mean squared errors on the same draws. Each entry is expected / observed in millionths of a squared score unit.

| Condition | Policy | L | C8 | Net8 |
| --- | --- | ---: | ---: | ---: |
| 0.5 to 0.3 | Keep | 5.6516 / 5.6154 | 0.0052 / 0.0041 | 5.6924 / 5.6876 |
| 0.5 to 0.3 | Fresh | 0.4923 / 0.4984 | 0.0009 / 0.0015 | 0.4937 / 0.4921 |
| 0.5 to 0.3 | Switch | 1.1820 / 1.1748 | 0.0014 / 0.0021 | 1.1884 / 1.1812 |
| 0.5 to 0.5 | Keep | 0.5901 / 0.6635 | 0.0005 / 0.0007 | 0.5892 / 0.6679 |
| 0.5 to 0.5 | Fresh | 1.6705 / 1.7389 | 0.0015 / 0.0022 | 1.6731 / 1.7381 |
| 0.5 to 0.5 | Switch | 0.8935 / 0.9749 | 0.0007 / 0.0007 | 0.8918 / 0.9692 |
| 0.5 to 0.7 | Keep | 24.9994 / 25.5335 | 0.0160 / 0.0182 | 25.1050 / 25.6047 |
| 0.5 to 0.7 | Fresh | 4.5885 / 4.7622 | 0.0032 / 0.0044 | 4.5959 / 4.7892 |
| 0.5 to 0.7 | Switch | 9.8330 / 9.9330 | 0.0068 / 0.0090 | 9.8743 / 9.9912 |
| 0 to 0 | Keep | 0.1431 / 0.1297 | 0.0003 / 0.0006 | 0.1427 / 0.1218 |
| 0 to 0 | Fresh | 0.5541 / 0.5803 | 0.0008 / 0.0011 | 0.5580 / 0.5933 |
| 0 to 0 | Switch | 0.3507 / 0.2812 | 0.0007 / 0.0012 | 0.3553 / 0.2867 |

## Scope and next test

The experiment assumes a pulse-free fresh segment, a step between two stationary backgrounds, a known model family, unit variance and known normalization noise. The switch gets one decision per record. These results cannot establish performance under gradual drift, repeated checks or a different mix of changes. No field recordings, caller assignments, listener behavior or translation claims enter this test.

A next test could use a weighted average of the old and fresh estimates instead of choosing just one. Fix how the weight depends on disagreement before scoring. Compare that rule with always updating and with this switch on new records, keeping both stable controls.

## Replay

From the repository root use Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. Earlier PRs need no local checkout. See [sources and credit](../../SOURCES.md).

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/noise-refresh/test_refresh.py
python3 -I experiments/noise-refresh/refresh.py --predict
python3 -I experiments/noise-refresh/refresh.py
```

The [29 tests](../../experiments/noise-refresh/test_refresh.py) cover sampling, calibration independence, the strict boundary, forecast selection, integrity checks, paired resampling and verdicts. The [script](../../experiments/noise-refresh/refresh.py) in prediction mode reproduces the [1,025 locked lines](../../experiments/noise-refresh/forecast.txt). The default run verifies the saved table's SHA256 with LF endings, regenerates the estimates and choices, and uses its stored forecasts to score the observations. It prints [1,162 lines](../../experiments/noise-refresh/results.txt).

To check the results directly, use columns 16-19 of the forecast table (counting from one) for the choices in condition order 0.3, 0.5, 0.7 and white. In each of the 1,024 record rows of the results, skip the ID, pair count and 12 mean scores. Each condition has 15 mean squared errors, with Net8 at positions 3, 6, 9, 12 and 15 for baseline, Known, Keep, Fresh and Switch. Average across records before taking square roots. Printed means are rounded.

An independent implementation calculated the forecasts using traces of quadratic forms. We checked pair IDs, groups, shifts and read positions. Estimates and decisions matched exactly. The maximum absolute forecast difference was below 2e-16. We regenerated observations independently and reconstructed all 1,162 output lines at the reported precision. A second bootstrap weighted records by their draw frequencies. All 100,000 sets of statistics agreed to absolute tolerance 1e-12, as did all single-record omissions.
