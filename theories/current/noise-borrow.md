# Ten earlier seconds helped estimate correlation when the mean held steady

T-2648 · @ivanbaluta · [#5155](https://github.com/DenisSergeevitch/whales2human/pull/5155) · 30 December 2026 · synthetic calibration

[Plan](https://github.com/ivanbaluta/whales2human/blob/6b9e6fcb4a979efae6061f59579c211bec75e79c/experiments/noise-borrow/plan.md) · [Rules fixed before simulation](https://github.com/ivanbaluta/whales2human/blob/76d06f82ea67272fd67b1933c82991775a4acf50/experiments/noise-borrow/borrow.py) · [Summary](../../experiments/noise-borrow/results.txt) · [Continuous records](../../experiments/noise-borrow/continuous.txt) · [Restart control](../../experiments/noise-borrow/restart.txt)

**At a true correlation of 0.7, subtracting the mean of the preceding ten seconds reduced four-second estimation error by 24.0% compared with using the four seconds' own mean.** The earlier mean retained an estimated 98.2% of the improvement from knowing the true mean. The planned test could not establish the 90% minimum. When the mean shifted half a standard deviation, the advantage over local centering was also unresolved.

## What the earlier segment supplies

In the synthetic calibration step behind the [click imprint work](../../discoveries/click-imprint.md), the sensor noise mean might be unknown at prediction time. We rechecked [#5151](https://github.com/ivanbaluta/whales2human/blob/86472fb29e9e82bf4038464a09625eb5442192b0/theories/current/noise-mean.md) on its own records 8256-9279. Using the known mean reduced root mean squared error (RMSE) at 0.7 from 0.080677 to 0.060805. Here we ask if the preceding ten seconds can supply a useful reference without access to the true mean.

All 1,024 new simulations (9280-10303) supplied two nonoverlapping intervals. On each of three axes, 125 previous samples preceded 50 fresh samples at 12.5 Hz. The new estimates use only the 49 adjacent pairs within the fresh interval on each axis. The earlier segment supplies the reference level for B. It also supplies the old correlation estimate for the separate update policies. Neither use includes a fresh sample.

| Fresh centering rule | What it subtracts on each axis |
| --- | --- |
| C, local | The mean of the four fresh seconds |
| B, borrowed | The sample mean of the preceding ten seconds |
| Z, known | The actual population mean of the fresh interval, including any step |
| F, fixed zero | The old population mean, zero by construction |

After subtraction, let p and q be adjacent readings. We estimate correlation as twice the sum of their products divided by the sum of both squared readings, pooling all axes. Subtracting a constant leaves adjacent differences unchanged. An error in the reference level changes the denominator in the equivalent expression `1 - sum((p-q)²) / sum(p²+q²)`. A stale level can push the estimate upward.

## Stable mean

The initial correlation was 0.5 except in the white control, which stayed at zero. The main comparison carries the last noise state across the boundary with the fresh correlation. The table gives the mean fresh estimates and RMSE. The last column counts records where borrowing beat or lost to local centering on squared error. There were no ties.

| Fresh correlation | Mean C | Mean B | Mean Z | RMSE C | RMSE B | RMSE Z | B better / worse |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.3 | 0.267726 | 0.311464 | 0.294469 | 0.085577 | 0.081846 | 0.078582 | 557 / 467 |
| 0.5 | 0.461459 | 0.504840 | 0.492793 | 0.083955 | 0.073854 | 0.072265 | 587 / 437 |
| 0.7 | 0.654163 | 0.698004 | 0.690969 | 0.080412 | 0.061093 | 0.060731 | 635 / 389 |
| 0.0 | -0.023424 | 0.005682 | -0.003092 | 0.084234 | 0.082878 | 0.081375 | 554 / 470 |

The improvement over C held at 0.7 and 0.5. At 0.3 and on white noise, the simultaneous intervals included zero. At 0.7, B had a smaller average bias than Z but slightly higher RMSE. Record 10151 had the largest loss against C at that setting. C estimated 0.68352, B estimated 0.81773 and Z estimated 0.80728.

## How much improvement survived?

At 0.7 the known-mean gain D was 0.019681 RMSE units. Borrowing saved G(0) = 0.019319. The ratio G(0)/D was **98.16%** with a descriptive paired 95% interval of 90.90% to 105.37%. That interval describes one ratio. Our decision required simultaneous evidence across the planned family of nine contrasts. In particular, the lower limit for G(0) - 0.90 D had to be positive. It reached -0.000400, so the practical substitution claim remains open. The direct comparison with Z also does not establish equivalence.

All values are RMSE differences, positive in favor of the first method or the stated margin. The first six rows use a fresh correlation of 0.7. Only G(0.25) and G(0.50) use mean steps. The last two columns give point ranges under single-record omissions and the ID with the largest absolute influence.

| Contrast | Estimate | Simultaneous 95% interval | Omission range | ID |
| --- | ---: | --- | --- | ---: |
| Known mean vs local, D | 0.019681 | [0.016054, 0.023376] | [0.019310, 0.019786] | 9364 |
| Earlier mean vs local, G(0) | 0.019319 | [0.015220, 0.023477] | [0.018925, 0.019439] | 9364 |
| 90% margin, G(0) - 0.90 D | 0.001606 | [-0.000400, 0.003619] | [0.001428, 0.001811] | 9390 |
| Earlier vs known, G(0) - D | -0.000362 | [-0.002359, 0.001605] | [-0.000541, -0.000133] | 9390 |
| Earlier vs local, G(0.25) | 0.017811 | [0.012941, 0.022579] | [0.017463, 0.017940] | 9364 |
| Earlier vs local, G(0.50) | 0.001185 | [-0.005455, 0.007816] | [0.000562, 0.001311] | 9390 |
| Stable mean at 0.3 | 0.003730 | [-0.000494, 0.007824] | [0.003426, 0.003949] | 9364 |
| Stable mean at 0.5 | 0.010101 | [0.005976, 0.014216] | [0.009715, 0.010270] | 9364 |
| Stable mean at 0 | 0.001356 | [-0.001553, 0.004167] | [0.001196, 0.001557] | 10255 |

We resampled whole records 100,000 times with replacement. Every draw kept both signs and all conditions together. Each contrast used the two percentile tails of 0.025/9 for approximate simultaneous 95% coverage by Bonferroni. For the ratio alone we used the ordinary 2.5th and 97.5th percentiles. All nine point estimates retained their signs when any one record was removed. No records were excluded, replaced or scored as abstentions.

## What if the noise level shifts?

The same step was added to all fresh samples on each axis, in units of that axis's marginal standard deviation. For a nonzero magnitude, each record contributes the average of the squared errors for the positive and negative steps. The square root comes after averaging over records. C and Z cancel each step. F now uses a stale known level.

| Fresh correlation | Step magnitude | RMSE C | RMSE B | RMSE Z | RMSE F | B better / worse than C |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.3 | 0.25 | 0.085577 | 0.098592 | 0.078582 | 0.086945 | 417 / 607 |
| 0.3 | 0.5 | 0.085577 | 0.166423 | 0.078582 | 0.154144 | 178 / 846 |
| 0.5 | 0.25 | 0.083955 | 0.081878 | 0.072265 | 0.075219 | 468 / 556 |
| 0.5 | 0.5 | 0.083955 | 0.122835 | 0.072265 | 0.114518 | 260 / 764 |
| 0.7 | 0.25 | 0.080412 | 0.062602 | 0.060731 | 0.059970 | 538 / 486 |
| 0.7 | 0.5 | 0.080412 | 0.079227 | 0.060731 | 0.074905 | 396 / 628 |
| 0.0 | 0.25 | 0.084234 | 0.108764 | 0.081375 | 0.101146 | 363 / 661 |
| 0.0 | 0.5 | 0.084234 | 0.220756 | 0.081375 | 0.213976 | 103 / 921 |

At 0.7 the smaller step still favored B. The larger step raised B's mean estimate to 0.75376. B lost on 628 records, although its aggregate RMSE was still slightly lower than C's. The largest loss came on record 9374. At 0.3 the larger step nearly doubled B's RMSE relative to C. Comparisons under steps outside 0.7 are descriptive.

Restarting the four seconds independently as in #5151 gave similar results at 0.7. With a stable mean B had RMSE 0.061216 versus 0.080374 for C. At the larger step B reached 0.079506. The restart shares innovations with the contiguous test and supplies a sensitivity check only. The [summary](../../experiments/noise-borrow/results.txt) gives both signs separately at 0.7, every worst case, counts, means, biases and RMSEs. It also gives results for the old estimate, equal blend, switch and smooth update specified in the plan.

## Limits and next test

The simulated three-axis AR(1) noise is stationary within each segment. Only the boundary can carry a step in the mean or a change in correlation. We included no pulses and made one update per record. The earlier mean is available in time, but its reliability on real sensors remains unknown. The test stops at correlation estimation. There are no observations of callers, listeners, sensor score improvements or behavior.

A larger test could repeat the same nine contrasts on 4,096 new records with the 90% rule unchanged. A wholly negative interval for the retention margin would reject the practical target. Continued overlap with zero would leave it open.

## Replay

Use Python 3.12.10 and NumPy 2.2.6 from the repository root. No earlier PR or external input is needed.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/noise-borrow/test_borrow.py
python3 -I experiments/noise-borrow/borrow.py
python3 -I experiments/noise-borrow/borrow.py continuous
python3 -I experiments/noise-borrow/borrow.py restart
```

Expect nine passing [tests](../../experiments/noise-borrow/test_borrow.py), 145 summary lines and 4,097 lines including the header in each record table. For a direct check select h = 0.7 in the continuous table. Compute RMSE against 0.7 on columns 4, 5 and 6 counting from one (C, Z and B0). Suffixes +25 and -25 designate steps of +0.25 and -0.25. The record tables are rounded to 12 decimals. The analysis uses full precision.

A separate implementation used SciPy 1.15.3 to filter the noise and the adjacent-difference formula to estimate correlation. It indexed each resample directly and recomputed all omissions. A preliminary exact equality check between zero-step F and Z in that implementation differed by up to 2.22e-16 because the arrays were summed in different orders. Giving both the same memory layout resolved it. The published rules and results stayed unchanged. All estimates, bootstrap contrasts and omissions agreed within 1e-15. All counts, worst IDs and decisions agreed. See [sources and credit](../../SOURCES.md).
