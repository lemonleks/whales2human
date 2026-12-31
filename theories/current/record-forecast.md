# The forecast worked better on its own record

T-2648 · @ivanbaluta · [#5124](https://github.com/DenisSergeevitch/whales2human/pull/5124) · 30 December 2026

[Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/e1ad8da4a9dffb17fbebb569c97c32892b6b278f/experiments/record-forecast/plan.md) · [Predictions and donor order](https://github.com/ivanbaluta/whales2human/blob/b27aec79459a3ace60266d4b72bbcfcf1573fd01/experiments/record-forecast/forecast.txt) · [Program](../../experiments/record-forecast/compare.py) · [Calculation](../../experiments/record-forecast/record_scores.py) · [Tests](../../experiments/record-forecast/test_records.py) · [Results by record](../../experiments/record-forecast/results.txt)

**The fixed forecast came closer to the overall mean. The individual forecasts made smaller errors across the 256 records.** After eight controls, the observed mean drop was +0.009957. The constant from #5117 was +0.009997 and the new forecasts averaged +0.009869. Pairing each forecast with its own record reduced root mean squared error (RMSE) by 12.2% against the constant and 20.9% against random reassignment.

| RMSE | Own forecast | Fixed mean | Random reassignment | First random shift only |
| --- | ---: | ---: | ---: | ---: |
| Listed rhythm | 0.0065291 | 0.0074940 | 0.0083364 | 0.0082908 |
| After eight controls | 0.0066796 | 0.0076039 | 0.0084412 | 0.0083499 |

## What each forecast knows

This tests the size of the drop DY in [#5112](https://github.com/ivanbaluta/whales2human/blob/525f5d6dbe0e5452aebfc2c5d4fdc0c39438e40a/theories/current/noise-divisor.md). In this synthetic score the same late noise enters a pulse-noise product and the vector projected on a template. DY measures the decrease when only that projected noise is replaced by an independent draw. A third noise record Y supplies the divisor in both cases.

The [#5117 formula](https://github.com/ivanbaluta/whales2human/blob/9b9adf0f15f5edee66b8559fafbeda4df0fec2a2/theories/current/read-expectation.md) uses the pulse shapes, the early templates, Y and the interpolation weights of the two reads. With A_N and A_F the two read matrices on a common grid, and P_N and P_F the clean pulse vectors, we project

```text
(A_N + A_F) (A_F^T P_F - A_N^T P_N) / K_Y
```

Here K_Y is the product of the two noisy lengths and their sum. We drew only the prefix of the original noise needed for training and its background windows. Each clean pulse was rendered directly. We committed all predictions before drawing the late original noise or its replacement. No coefficient was fitted to the test records.

## Two ways to remove the record match

1. **Fixed.** Give every record the [published forecast mean from #5117](https://github.com/ivanbaluta/whales2human/blob/cec226cf452019e18f22438a4ca15933d53782f7/experiments/read-expectation/forecast.txt). For the listed rhythm L it is +0.0100133616. After subtracting the average of eight control rhythms (Net8) it is +0.0099971513. This tests whether the extra variation helps at the scale predicted by the formula.
2. **Random.** Keep all 256 new forecasts exactly as they are and give each one to a different record. This preserves their mean and spread. We randomized the circular order and evaluated all 255 nonzero shifts. Each record received every other prediction once. For each record we averaged its **squared errors** across donors. Squaring the error of the average donor prediction would instead produce another nearly constant forecast.

The second comparison gives the exact mean loss of a random permutation without fixed points. Each of the 255 possible donors is equally likely. The shifts do not enumerate all permutations or give a permutation p-value. As an independent check, mean gain against Random must equal twice the sample covariance between the forecasts and observations, with denominator 255.

## What counted once

We replayed 2112-2367 from #5117 separately. Both the forecasts and the observations matched the earlier per-pair values on all 11,734 pairs. For the new simulations we used 2368-2623. Each record had its own schedules, templates, noise and placement draws.

We matched central pulses by the side of the closer neighbor and the corresponding time gap. Group R had contact at both sampling rates, group W at 10 Hz alone. The same pairs were used across the listed and control rhythms. We averaged the two renderings and all pairs within a record before squaring any error. The 256 records have equal weight.

The new batch contained 12,250 R and 36,902 W centers with no ties. We retained 11,737 pairs (32 to 63 per record), leaving 513 R and 25,165 W unmatched. The original NN, NF, FN and FF groups contributed 4,515, 3,314, 2,210 and 1,698 pairs. All records contributed. We did not reuse them to fit or rescale the forecasts.

## Test of individual differences

Gain means baseline squared error minus the squared error of the record's own forecast. The table uses **millionths of a squared score unit**. The expected gains were published before observing the scores. Under the formula they equal the mean squared distance from the fixed forecast and twice the sample variance of the new forecasts, respectively.

| Comparison | Expected gain | Observed gain | Simultaneous 95% interval | Own better / tied / worse |
| --- | ---: | ---: | ---: | ---: |
| Fixed, listed | 13.279 | 13.532 | [3.459, 23.604] | 150 / 0 / 106 |
| Fixed, adjusted | 13.340 | 13.203 | [2.919, 23.487] | 145 / 0 / 111 |
| Random, listed | 26.618 | 26.867 | [14.467, 39.267] | 206 / 0 / 50 |
| Random, adjusted | 26.752 | 26.637 | [14.022, 39.252] | 204 / 0 / 52 |

For Random each win compares the record's squared error with its mean squared error across all 255 donors. The first random shift in the RMSE table is illustrative only.

The interval calculation removes each record as both a recipient and a donor. We used delete-one jackknife standard errors and a two-sided t critical value with 255 degrees of freedom and a Bonferroni correction for four comparisons. These intervals are approximate and condition on the published constants. All four lower bounds exceeded zero. In each of 256 further checks we omitted one record, rebuilt the donor pool and repeated the jackknife on the remaining 255 records. All four bounds stayed positive. The smallest adjusted lower bounds across omissions were 2.099 against Fixed and 12.983 against Random, in the same units.

## Where the formula missed

Run 2416 was the worst adjusted comparison with both alternatives. The forecast was +0.019585 and the observed drop was only +0.005044. The squared error was 211.42 millionths, compared with 24.53 for the constant and 35.92 averaged over the other forecasts. The constant was closer in 111 records.

All 256 adjusted forecasts were positive. Eighteen observed drops were negative. For example, in run 2439 even the smallest forecast (+0.000051) missed the sign of the observation (-0.005899). It still beat the constant on squared error. A lower average loss does not guarantee the right sign.

## Limits and next test

These are [synthetic signals](../../SOURCES.md). The individual forecast uses the same independent noise Y in the divisor as the observation. Its advantage could depend on knowing Y in addition to pulse timing and the fitted template. This result gives no measure of whale identity, hearing or response.

**Next test.** Hold the observations fixed. For the forecast alone, replace Y with an independent draw while keeping the schedules, placements and fits unchanged. Compare both forecasts to each other and to the same fixed mean on fresh simulations. This would measure how much knowing the realized normalization noise helps.

## Replay

From the repository root with Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. No downloads, other branches or field data are needed.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/record-forecast/test_records.py
python3 -I experiments/record-forecast/compare.py --predict
python3 -I experiments/record-forecast/compare.py
```

Expect 18 tests, 262 forecast lines and 292 result lines. The final command checks the prediction table before scoring. Look for `R W ties pairs unmatched R W 12250 36902 0 11737 513 25165`, `Joint supported stable True` and `Omissions supported 256`. The scores used in the comparisons are unrounded.

The initial local import check found a name collision with another experiment's `compare.py`. We separated the calculation from the command before the forecast commit. The plan and scoring rules stayed fixed. A second implementation checked each match, read position and contribution. Maximum absolute differences were below 1e-15 for predictions and 5e-15 for observations. Removing rows and columns directly from the squared loss matrix reproduced the intervals, including all 256 omission checks.
