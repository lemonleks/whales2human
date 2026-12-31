# Does giving fresh noise more weight as estimates diverge improve the forecast?

T-2648 · @ivanbaluta · [#5147](https://github.com/DenisSergeevitch/whales2human/pull/5147) · 30 December 2026 · synthetic test

**The smooth update beat the hard switch but trailed always taking the fresh estimate.** On 1,024 new synthetic records, mean error reductions were 9.316% for the smooth update, 9.143% for the switch and 9.785% for the fresh estimate. The four conditions had equal weight. The biggest loss against the fresh estimate came when correlation rose from 0.5 to 0.7.

## What changed

[In #5145](https://github.com/ivanbaluta/whales2human/blob/e7e81dbc68be89990bebc550781e064acca878fa/theories/failed/noise-refresh.md) a hard switch trailed always using fresh noise by 0.603 percentage points on average. We separately reproduced that result from its saved components. This test uses new records 7232-8255 only. We [published the formula and comparisons](https://github.com/ivanbaluta/whales2human/blob/4420cde56a1e94323caa2152f42391f7c8930e64/experiments/noise-blend/plan.md) before estimating correlations and [locked all weights and forecasts](https://github.com/ivanbaluta/whales2human/blob/e92fa098145587e730c08307bff39e1f6d22eb32/experiments/noise-blend/forecast.txt) before generating observations.

Each record provides two pulse-free samples, ten old seconds and four fresh seconds. We estimate the correlation between adjacent samples separately on each. The update sees just those two estimates. Call the old one o, the fresh one n and the gap d = n - o. The smooth update **Mix** uses

```text
fresh weight w = d² / (d² + 0.15²)
estimated correlation = o + w (n - o)
```

The half-weight point comes from the earlier cutoff. At gaps of 0.075, 0.15 and 0.30, the fresh weights are 20%, 50% and 80%. We combine the estimated correlations before computing the forecast. This matters because correlation enters the covariance at lag k as its kth power.

We compared four alternatives. **Keep** uses o, **Fresh** uses n and **Switch** uses n only for an absolute gap above 0.15. **Half** uses (o + n) / 2 regardless of disagreement. That last control tests whether giving more weight to a discrepant fresh estimate helps relative to simple averaging. **Known** uses the actual observation coefficient as a benchmark. No estimated rule receives that coefficient or the scenario label.

## Forecast accuracy

The forecast is for a synthetic change in a sensor score when its projection uses independent noise. L is the listed rhythm's score. C8 is the mean of eight independently timed controls. We subtract C8 from L to get Net8, the sole decision metric.

Entries give the reduction in Net8 root mean squared error (RMSE) relative to assuming zero correlation. Positive means lower error. The last row is the arithmetic mean of the four normalized gains. Each condition has equal weight.

| Old to new correlation | Mix | Switch | Fresh | Keep | Half | Known |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.5 to 0.3 | 2.380% | 1.947% | 2.767% | -2.927% | 2.363% | 3.276% |
| 0.5 to 0.5 | 11.405% | 11.080% | 10.455% | 11.521% | 11.411% | 11.962% |
| 0.5 to 0.7 | 23.650% | 23.846% | 26.403% | 16.626% | 22.721% | 28.766% |
| 0 to 0 | -0.171% | -0.299% | -0.483% | -0.165% | -0.157% | 0.000% |
| Equal mean | 9.316% | 9.143% | 9.785% | 6.264% | 9.084% | 11.001% |

Mix improved on Switch by 0.172 percentage points [0.057, 0.291] and on Half by 0.231 points [0.163, 0.298]. Its shortfall against Fresh was 0.470 points [0.354, 0.576]. **The narrower prediction against Switch held. The joint claim failed.**

Relative to Fresh, Mix gained 0.950 points at unchanged correlation and 0.312 on white noise. It lost 0.388 after a fall and 2.753 after a rise. Those two losses outweighed the savings in this test mixture. The mean advantage over Switch did not extend clearly to the rising condition, where the descriptive interval crossed zero.

### How much weight did the new sample receive?

All 1,024 records supplied weights in every condition. The table gives the fresh weight on a scale from zero to one. The last column counts updates the old hard switch would have made on these same records.

| Condition | Mean | Sample SD | 10th percentile | Median | 90th percentile | Switch updates |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.5 to 0.3 | 0.6176 | 0.2174 | 0.2722 | 0.6794 | 0.8382 | 781 |
| 0.5 to 0.5 | 0.2104 | 0.1944 | 0.0062 | 0.1566 | 0.5085 | 110 |
| 0.5 to 0.7 | 0.5068 | 0.2213 | 0.1533 | 0.5518 | 0.7578 | 594 |
| 0 to 0 | 0.2312 | 0.2032 | 0.0068 | 0.1835 | 0.5422 | 147 |

The mean fresh weight was 61.76% after a fall but 50.68% after a rise of equal size. The stable cases averaged 21.04% and 23.12%. The estimates below describe the inputs to that decision. Each old estimate at 0.5 was shared across the three correlated conditions.

| Segment | Actual correlation | Mean estimate | Sample SD |
| --- | ---: | ---: | ---: |
| Old | 0.5 | 0.48603 | 0.04492 |
| Old | 0 | -0.00719 | 0.05147 |
| Fresh | 0.3 | 0.26751 | 0.08263 |
| Fresh | 0.5 | 0.45948 | 0.07697 |
| Fresh | 0.7 | 0.65110 | 0.06662 |
| Fresh | 0 | -0.02058 | 0.08380 |

## Tests against the plan

For each comparison we subtracted the other policy's gain from the gain of Mix. Positive differences favor Mix. We required a positive mean difference against each of the four alternatives and a white-noise cost below 1%. White cost is the percentage increase in Mix RMSE over the zero-correlation baseline on the white control. The narrower comparison with Switch uses the same interval as the joint test.

We drew 100,000 paired bootstrap samples of whole records, preserving conditions, policies and repeats. We recomputed RMSEs and contrasts on each draw. Linear percentile limits at 0.005 and 0.995 give approximate simultaneous 95% coverage over the five requirements. Support requires all relevant intervals strictly on the predicted side. Any interval wholly on the wrong side contradicts a claim. All remaining cases are unresolved.

The first four entries are differences in percentage points. The last is a percentage. Omissions are the 1,024 checks leaving out one record at a time, using point estimates only.

| Requirement | Estimate | Simultaneous 95% interval | Range on omission | Omissions meeting limit | Result |
| --- | ---: | --- | --- | ---: | --- |
| Mean vs Keep | 3.052 | [2.799, 3.311] | [3.031, 3.068] | 1024 | Met |
| Mean vs Fresh | -0.470 | [-0.576, -0.354] | [-0.487, -0.463] | 0 | Missed |
| Mean vs Switch | 0.172 | [0.057, 0.291] | [0.159, 0.180] | 1024 | Met |
| Mean vs Half | 0.231 | [0.163, 0.298] | [0.225, 0.240] | 1024 | Met |
| White cost | 0.171 | [0.067, 0.310] | [0.137, 0.178] | 1024 | Met |

All 1,024 single-record omissions left Mix behind Fresh and ahead of Switch, Keep and Half on the mean point comparisons. None passed the joint point rule. The table shows the largest absolute change for each requirement, with its sign.

| Requirement | Most influential record | Change on removal in percentage points |
| --- | ---: | ---: |
| Mean vs Keep | 7930 | -0.021 |
| Mean vs Fresh | 7842 | -0.017 |
| Mean vs Switch | 8113 | -0.013 |
| Mean vs Half | 7778 | 0.009 |
| White cost | 7842 | -0.034 |

These condition-specific differences have individual descriptive 95% intervals. They do not enter the decision separately.

| Condition | Mix vs | Gain difference in points | Descriptive 95% interval | Range on omission |
| --- | --- | ---: | --- | --- |
| 0.5 to 0.3 | Keep | 5.307 | [4.744, 5.892] | [5.239, 5.348] |
| 0.5 to 0.3 | Fresh | -0.388 | [-0.548, -0.235] | [-0.404, -0.362] |
| 0.5 to 0.3 | Switch | 0.433 | [0.272, 0.608] | [0.393, 0.447] |
| 0.5 to 0.3 | Half | 0.017 | [-0.098, 0.131] | [0.006, 0.035] |
| 0.5 to 0.5 | Keep | -0.117 | [-0.277, 0.035] | [-0.138, -0.081] |
| 0.5 to 0.5 | Fresh | 0.950 | [0.781, 1.122] | [0.930, 0.972] |
| 0.5 to 0.5 | Switch | 0.324 | [0.207, 0.444] | [0.308, 0.345] |
| 0.5 to 0.5 | Half | -0.007 | [-0.076, 0.057] | [-0.012, 0.011] |
| 0.5 to 0.7 | Keep | 7.024 | [6.579, 7.480] | [6.961, 7.057] |
| 0.5 to 0.7 | Fresh | -2.753 | [-2.988, -2.513] | [-2.784, -2.739] |
| 0.5 to 0.7 | Switch | -0.196 | [-0.475, 0.082] | [-0.218, -0.175] |
| 0.5 to 0.7 | Half | 0.929 | [0.753, 1.111] | [0.902, 0.940] |
| 0 to 0 | Keep | -0.006 | [-0.093, 0.074] | [-0.022, 0.021] |
| 0 to 0 | Fresh | 0.312 | [0.180, 0.474] | [0.256, 0.325] |
| 0 to 0 | Switch | 0.128 | [0.032, 0.220] | [0.109, 0.155] |
| 0 to 0 | Half | -0.015 | [-0.042, 0.014] | [-0.022, -0.010] |

## Counterexamples

Fresh had lower squared error than Mix on 810 of the 1,024 rises. Two records show different ways the blend could lose.

- **Too much old information on a rise.** On record 7953 the fresh estimate was 0.6845 when the new correlation was 0.7. Mix gave it 63.66% weight. Keeping part of the old estimate pulled the coefficient down to 0.6123. The Mix forecast of 0.030514 was further from the observed mean of 0.038168 than the Fresh forecast of 0.034504.
- **Too much fresh information on stable noise.** On record 7778 at unchanged 0.5, the old estimate was 0.5325 and the fresh one 0.2637. Mix gave the fresh estimate 76.24% weight. Its forecast of 0.017979 was further from the observed mean of 0.024196 than the Keep forecast of 0.024425.

We counted wins, ties and losses for Mix on each record's mean Net8 squared error. Each row shows the largest disadvantage for Mix against that alternative. Old and new are the estimated correlations. Weight is the share given to the new estimate. Extra MSE is the increase in millionths of a squared score unit.

| Condition | Against | Wins / ties / losses | Record | Pairs | Old | New | Weight | Rival forecast | Mix forecast | Mean observed | Extra MSE |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.5 to 0.3 | Keep | 823 / 0 / 201 | 7701 | 50 | 0.519 | 0.129 | 0.871 | 0.018566 | 0.014366 | 0.018189 | 14.468 |
| 0.5 to 0.3 | Fresh | 488 / 0 / 536 | 8113 | 54 | 0.526 | 0.395 | 0.432 | 0.019387 | 0.021845 | 0.015881 | 23.285 |
| 0.5 to 0.3 | Switch | 621 / 0 / 403 | 7919 | 52 | 0.556 | 0.391 | 0.550 | 0.011665 | 0.013381 | 0.008996 | 12.100 |
| 0.5 to 0.3 | Half | 525 / 0 / 499 | 7778 | 46 | 0.532 | 0.052 | 0.911 | 0.017208 | 0.014199 | 0.018320 | 15.743 |
| 0.5 to 0.5 | Keep | 525 / 0 / 499 | 7778 | 46 | 0.532 | 0.264 | 0.762 | 0.024425 | 0.017979 | 0.024196 | 38.590 |
| 0.5 to 0.5 | Fresh | 637 / 0 / 387 | 8223 | 40 | 0.420 | 0.490 | 0.177 | 0.019699 | 0.018308 | 0.025735 | 18.732 |
| 0.5 to 0.5 | Switch | 569 / 0 / 455 | 7628 | 49 | 0.439 | 0.295 | 0.480 | 0.019579 | 0.017569 | 0.023766 | 20.870 |
| 0.5 to 0.5 | Half | 538 / 0 / 486 | 7778 | 46 | 0.532 | 0.264 | 0.762 | 0.019787 | 0.017979 | 0.024196 | 19.202 |
| 0.5 to 0.7 | Keep | 975 / 0 / 49 | 7927 | 44 | 0.491 | 0.776 | 0.783 | 0.011018 | 0.015184 | 0.011334 | 14.726 |
| 0.5 to 0.7 | Fresh | 214 / 0 / 810 | 7953 | 47 | 0.486 | 0.684 | 0.637 | 0.034504 | 0.030514 | 0.038168 | 45.159 |
| 0.5 to 0.7 | Switch | 563 / 0 / 461 | 7953 | 47 | 0.486 | 0.684 | 0.637 | 0.034504 | 0.030514 | 0.038168 | 45.159 |
| 0.5 to 0.7 | Half | 599 / 0 / 425 | 7628 | 49 | 0.439 | 0.476 | 0.056 | 0.020183 | 0.019646 | 0.033721 | 14.836 |
| 0 to 0 | Keep | 525 / 0 / 499 | 7842 | 48 | -0.079 | -0.224 | 0.485 | 0.029177 | 0.032273 | 0.026094 | 28.679 |
| 0 to 0 | Fresh | 555 / 0 / 469 | 7397 | 44 | 0.073 | -0.096 | 0.558 | 0.025353 | 0.023493 | 0.027901 | 12.937 |
| 0 to 0 | Switch | 549 / 0 / 475 | 7842 | 48 | -0.079 | -0.224 | 0.485 | 0.029177 | 0.032273 | 0.026094 | 28.679 |
| 0 to 0 | Half | 502 / 0 / 522 | 8085 | 42 | -0.019 | -0.226 | 0.657 | 0.016674 | 0.017536 | 0.014444 | 4.589 |

### Numerical check after scoring

In the [first implementation](https://github.com/ivanbaluta/whales2human/blob/e92fa098145587e730c08307bff39e1f6d22eb32/experiments/noise-blend/blend.py) we subtracted the two mean squared errors for the descriptive counts. On white record 7388 the fresh weight was 1.36e-10. Mix predicted 0.008036203896753769 and both Keep and Switch predicted 0.00803620389675377. Subtracting rounded errors gave a Mix win in the first run and a tie in the independent calculation.

For a constant forecast across repeats, rival MSE minus Mix MSE equals `(Mix - rival) * ((mean_y - rival) + (mean_y - Mix))`. We used this equivalent form to calculate the sign. Exact rational arithmetic on the stored forecasts and all 32 observations in each implementation gave a loss of about 1.03e-21 for Mix. It has no practical size.

| White comparison | First run W / T / L | Independent subtraction | Factored W / T / L |
| --- | --- | --- | --- |
| Mix vs Keep | 526 / 0 / 498 | 525 / 1 / 498 | 525 / 0 / 499 |
| Mix vs Switch | 550 / 0 / 474 | 549 / 1 / 474 | 549 / 0 / 475 |

Only the two count lines for this one record changed. The table above uses the factored counts. No estimate, weight, forecast, observation, decision statistic, interval or verdict changed. We also checked all 16,384 win, tie and loss classifications using exact rational arithmetic on the frozen binary64 forecasts and independently regenerated observations. All signs and all 16 worst record IDs agreed with the factored calculation.

## Sample and controls

The simulated background had unit variance and followed a stationary AR(1) process within each segment. Old and fresh calibration used 125 and 50 three-axis samples at 12.5 Hz with independent innovations. We centered each axis within each segment. For adjacent rows p and q we estimated correlation as twice the sum of their products divided by the sum of their squared values, pooling all adjacent pairs and axes. Negative estimates were retained.

We matched marks on the same side within 0.5 ms in nearest gap. R marks touch a gap of three floor indices at 10 and 12.5 Hz. W marks do so only at 10 Hz. We found 49,297 R and 147,311 W, with 2,005 R and 100,019 W unmatched. There were no distance ties. We retained 47,292 pairs (30-66 per record). The original NN, NF, FN and FF groups contained 17,742, 13,767, 8,981 and 6,802 pairs. All records contributed, without replacements or abstentions.

Within each record we held training, rhythms, placements, read positions and normalization fixed. Each of 32 repeats shared the same innovations across conditions. Calibration, training, normalization and observation noise were independent. We averaged signed scores over renderings and pairs before squaring errors, then averaged losses over repeats and equally over records before taking square roots. The 32,768 paired sets of observations represent 1,024 independent records.

### RMSE in score units

| Condition | Score | Baseline | Known | Keep | Fresh | Switch | Mix | Half |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.5 to 0.3 | L | 0.00660530 | 0.00638581 | 0.00680035 | 0.00641982 | 0.00647516 | 0.00644600 | 0.00644689 |
| 0.5 to 0.3 | C8 | 0.00090073 | 0.00089714 | 0.00090080 | 0.00089757 | 0.00089794 | 0.00089781 | 0.00089803 |
| 0.5 to 0.3 | Net8 | 0.00665840 | 0.00644029 | 0.00685330 | 0.00647415 | 0.00652879 | 0.00649995 | 0.00650108 |
| 0.5 to 0.5 | L | 0.00763950 | 0.00671739 | 0.00675150 | 0.00683501 | 0.00678521 | 0.00676068 | 0.00676059 |
| 0.5 to 0.5 | C8 | 0.00087050 | 0.00085615 | 0.00085636 | 0.00085693 | 0.00085649 | 0.00085645 | 0.00085643 |
| 0.5 to 0.5 | Net8 | 0.00767813 | 0.00675969 | 0.00679352 | 0.00687541 | 0.00682737 | 0.00680247 | 0.00680197 |
| 0.5 to 0.7 | L | 0.01134119 | 0.00806213 | 0.00945053 | 0.00833442 | 0.00862775 | 0.00864946 | 0.00875494 |
| 0.5 to 0.7 | C8 | 0.00094452 | 0.00090545 | 0.00091350 | 0.00090666 | 0.00090821 | 0.00090843 | 0.00090914 |
| 0.5 to 0.7 | Net8 | 0.01136561 | 0.00809621 | 0.00947600 | 0.00836477 | 0.00865538 | 0.00867768 | 0.00878328 |
| 0 to 0 | L | 0.00720990 | 0.00720990 | 0.00722208 | 0.00724443 | 0.00723224 | 0.00722223 | 0.00722101 |
| 0 to 0 | C8 | 0.00110736 | 0.00110736 | 0.00110748 | 0.00110731 | 0.00110722 | 0.00110729 | 0.00110728 |
| 0 to 0 | Net8 | 0.00729315 | 0.00729315 | 0.00730521 | 0.00732839 | 0.00731496 | 0.00730564 | 0.00730457 |

### Expected and observed excess squared error

For a fixed forecast, expected excess squared error above the known conditional mean equals the squared distance between the two forecasts. Each entry is expected / observed excess over Known in millionths of a squared score unit.

| Condition | Policy | L | C8 | Net8 |
| --- | --- | ---: | ---: | ---: |
| 0.5 to 0.3 | Keep | 5.6920 / 5.4663 | 0.0053 / 0.0066 | 5.7098 / 5.4904 |
| 0.5 to 0.3 | Fresh | 0.4822 / 0.4356 | 0.0008 / 0.0008 | 0.4819 / 0.4373 |
| 0.5 to 0.3 | Switch | 1.2372 / 1.1492 | 0.0014 / 0.0014 | 1.2306 / 1.1478 |
| 0.5 to 0.3 | Mix | 0.8435 / 0.7724 | 0.0009 / 0.0012 | 0.8401 / 0.7721 |
| 0.5 to 0.3 | Half | 0.8740 / 0.7838 | 0.0009 / 0.0016 | 0.8744 / 0.7867 |
| 0.5 to 0.5 | Keep | 0.5374 / 0.4594 | 0.0004 / 0.0004 | 0.5383 / 0.4585 |
| 0.5 to 0.5 | Fresh | 1.6924 / 1.5940 | 0.0013 / 0.0013 | 1.6871 / 1.5780 |
| 0.5 to 0.5 | Switch | 1.0163 / 0.9157 | 0.0008 / 0.0006 | 1.0196 / 0.9197 |
| 0.5 to 0.5 | Mix | 0.6677 / 0.5834 | 0.0005 / 0.0005 | 0.6677 / 0.5803 |
| 0.5 to 0.5 | Half | 0.6615 / 0.5822 | 0.0005 / 0.0005 | 0.6595 / 0.5734 |
| 0.5 to 0.7 | Keep | 24.4848 / 24.3146 | 0.0145 / 0.0147 | 24.4737 / 24.2461 |
| 0.5 to 0.7 | Fresh | 4.7178 / 4.4646 | 0.0026 / 0.0022 | 4.7105 / 4.4208 |
| 0.5 to 0.7 | Switch | 9.6774 / 9.4401 | 0.0054 / 0.0050 | 9.6689 / 9.3671 |
| 0.5 to 0.7 | Mix | 10.0934 / 9.8153 | 0.0057 / 0.0054 | 10.0846 / 9.7536 |
| 0.5 to 0.7 | Half | 11.8562 / 11.6512 | 0.0067 / 0.0067 | 11.8498 / 11.5974 |
| 0 to 0 | Keep | 0.1749 / 0.1758 | 0.0003 / 0.0003 | 0.1761 / 0.1761 |
| 0 to 0 | Fresh | 0.5629 / 0.4992 | 0.0009 / -0.0001 | 0.5703 / 0.5153 |
| 0 to 0 | Switch | 0.3732 / 0.3227 | 0.0006 / -0.0003 | 0.3750 / 0.3186 |
| 0 to 0 | Mix | 0.2057 / 0.1780 | 0.0003 / -0.0001 | 0.2081 / 0.1823 |
| 0 to 0 | Half | 0.1903 / 0.1604 | 0.0003 / -0.0002 | 0.1929 / 0.1668 |

## Limits and next test

The experiment assumes a step between stationary segments, no pulses in calibration, a known noise family, unit variance and known normalization noise. It tests one scale and one update per record. Equal scenario weights do not estimate how often changes occur in the field. There is no evidence here about callers, listeners, behavior or translation.

The fresh estimate averaged 0.6511 when the actual correlation rose to 0.7. A next test could isolate how much of the shortfall comes from estimating each short segment's mean. Generate new records and compare centering by the sample mean with using the generator's known zero mean. Keep the weight rule and comparisons fixed and hide the correlation in both cases. The known mean would be a diagnostic control for this simulation.

## Replay

Use Python 3.12.10 with NumPy 2.2.6 and SciPy 1.15.3 from the repository root. No other PR needs to merge first. See [sources and credit](../../SOURCES.md).

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/noise-blend/test_blend.py
python3 -I experiments/noise-blend/blend.py --predict
python3 -I experiments/noise-blend/blend.py
```

The [33 tests](../../experiments/noise-blend/test_blend.py) cover geometry, separation of segments, weight symmetry and bounds, coefficient order, the score, paired resampling and decision boundaries. The [script](../../experiments/noise-blend/blend.py) in prediction mode reproduces the [1,025 locked lines](../../experiments/noise-blend/forecast.txt). The default run checks the table's SHA256 with LF endings, reconstructs the coefficients and weights and uses the stored forecasts for the [1,206 lines of results](../../experiments/noise-blend/results.txt).

For a direct check, take columns 20-23 of the forecast table (counting from one) for the four fresh weights. In each record row of the results skip the ID, pair count and 12 mean scores. Each block of 21 mean squared errors corresponds to one condition in order 0.3, 0.5, 0.7 and white. Within a block, positions 3, 6, 9, 12, 15, 18 and 21 are Net8 losses for baseline, Known, Keep, Fresh, Switch, Mix and Half. Average each column over records before taking square roots. Printed means are rounded.

A separate implementation used traces of quadratic forms for prediction. It verified the pairs, group labels, sample shifts, weights and coefficients. The largest absolute forecast difference was below 9e-17. An independent bootstrap using record frequencies matched all 100,000 draws to absolute tolerance 1e-12. The same tolerance held for all omissions. The count correction above reconciled the two output lines affected by rounding. All 1,206 output lines agreed on replay.
