# A constant trained at 0.45 beat the frozen switch

T-2648 · @ivanbaluta · [#5336](https://github.com/DenisSergeevitch/whales2human/pull/5336) · 31 December 2026 · synthetic calibration

[Plan](https://github.com/ivanbaluta/whales2human/blob/0fd1d0a7ea7b744242e641bf6241ef5e91b4e06e/experiments/noise-borrow/local-plan.md) · [Code before training](https://github.com/ivanbaluta/whales2human/blob/6d61cae08a4c1920cb3327e54743b14455e1496f/experiments/noise-borrow/local.py) · [Weight before testing](https://github.com/ivanbaluta/whales2human/blob/a4ae7128eb59d9b78a8652527f8b191676d3a680/experiments/noise-borrow/local-fit.txt) · [Test summary](../../experiments/noise-borrow/local.txt) · [Tests](../../experiments/noise-borrow/test_local.py)

**On 1,276,580 new eligible histories, the constant reduced RMSE by 0.0353% relative to the switch.** The switch still had lower observed error in the 6.19% of histories at or above its cutoff. Its cost in the larger group outweighed that saving.

## Why train a new constant?

[In #5335](https://github.com/ivanbaluta/whales2human/blob/7e670c7790af59133548bca6b1f6c9a1596bde52/theories/current/shift-transfer.md) a fixed switch lowered root mean squared error (RMSE) by 0.0242% at a background shift of 0.45. Its competitor was a constant learned at 0.50. If changing the typical weight is enough, the benefit of switching may disappear against a constant learned at the smaller shift. An [earlier comparison](../../theories/failed/tuned-weight.md) showed how much the choice of constant can matter.

The weight controls how much the previous 30 seconds contribute to the estimated background mean. The recent 10 seconds supply the rest. We kept the [simplified rule U](https://github.com/ivanbaluta/whales2human/blob/398cd438d4e4e29cfbc12f2bf00963e45a369d0d/theories/current/upper-only.md) unchanged. It uses 7.806% below a current RMS gap of 0.580 and 21.013% at or above it. We trained just one constant C at 0.45, then compared it with U on new histories. Neither rule sees the next four seconds before choosing its weight.

## What we knew before training

A planning check on the first 16 old #5335 blocks already favored a constant near 14.7%. It fitted and scored that constant on the same 40,098 histories. A further planning check with the same pilot weight on the next 16 old blocks gave the same direction. These checks used earlier data only. Neither supplied the fitted weight or any row in the new test.

## What qualified?

Both samples use the same [conditional simulation](../../experiments/noise-borrow/near.py) of three independent Gaussian axes with unit variance and lag-one correlation 0.5. Each history contains 40 seconds at 12.5 Hz. The earlier 30 seconds have a mean shift with RMS magnitude 0.45 across axes. Only the 0.45 column of the generator enters selection.

We compared older and recent means in the first halves of both segments, then in their second halves. For this screen only, we omitted the middle sample of each segment. We drew the two mean differences first and required an angle above 60 degrees between their shifted vectors. We reconstructed the remaining samples conditionally, applied the same shift to the older segment and required a [current gap](../../experiments/noise-borrow/rms.py) of at least 0.475. This gap divides the RMS difference between the two complete segment means by the pooled RMS of residuals around those means.

Training used IDs 1876396096-1897367615. Testing used IDs 1897367616-2065139775. All three random streams use the block's first ID.

| Screen | Training | Test |
| --- | ---: | ---: |
| Candidates | 20,971,520 | 167,772,160 |
| Angle above 60 degrees | 1,643,976 | 13,166,902 |
| Gap at least 0.475 | 158,720 | 1,276,580 |

## How we chose 14.859%

For every eligible training history we generated one four-second continuation from its last sample. We subtracted the weighted mean and [estimated lag-one correlation](../../experiments/noise-borrow/borrow.py) from adjacent samples. The [grid search](../../experiments/noise-borrow/tune.py) minimized summed squared error against 0.5 over all 100,001 weights from 0 to 1 in steps of 0.00001. Subtracting the mean leaves adjacent differences unchanged. The energy in the denominator is quadratic in the weight, so we could evaluate the full grid without rebuilding the centered samples for every weight.

| Weight on older noise | Training RMSE |
| --- | ---: |
| 7.806%, previous constant | 0.071895945133624 |
| 14.858% | 0.071853842942743 |
| **14.859%** | **0.071853842942296** |
| 14.860% | 0.071853842943543 |
| U, frozen switch | 0.071891634360 |

The neighboring scores are nearly identical. The grid resolution is much finer than the precision with which one sample can locate an optimum. We checked the fast formula by regenerating the training sample and centering directly. A second implementation located a continuous minimum near 0.14858765, checked adjacent grid points and checked the direction of the training curve on either side. Both selected index 14859. We [committed that index](https://github.com/ivanbaluta/whales2human/blob/a4ae7128eb59d9b78a8652527f8b191676d3a680/experiments/noise-borrow/local-fit.txt) before generating test histories.

## How we scored the test

For each test history we generated 64 independent continuations from the same final sample. C and U saw the same 81,701,120 continuations. Each estimate used just four seconds. We averaged squared errors within each history, averaged over histories and took the square root. This leaves one independent row per history.

The single primary contrast was RMSE(C) minus RMSE(U). Positive values favor the switch. We used a paired 95% interval from the [delta method](../../experiments/noise-borrow/tuned.py), keeping both rules fixed. The group rows describe where the difference came from.

| Current gap | Histories | C RMSE | U RMSE |
| --- | ---: | ---: | ---: |
| All eligible | 1,276,580 | 0.071839082 | 0.071864455 |
| Below 0.580 | 1,197,602 | 0.071837524 | 0.071868730 |
| At least 0.580 | 78,978 | 0.071862704 | 0.071799589 |

The test gain was **-0.000025373** with a paired 95% interval of **[-0.000026580, -0.000024165]**. The upper limit was below zero. This rejects the prediction that the frozen switch would beat the newly trained constant.

Below 0.580, U used 7.806% and had about 0.00003121 higher RMSE than C. At or above 0.580, U used 21.013% and had about 0.00006312 lower RMSE. The overall result pools squared errors over all eligible histories before taking the root. These group differences are descriptive.

## Where the constant lost

U won on 623,518 histories and C won on 653,062. There were no ties. Each comparison uses the mean squared error (MSE) of one history over its 64 continuations. The examples show the largest saving and cost of switching.

| Extreme for U | ID | Gap | C MSE | U MSE | C minus U |
| --- | ---: | ---: | ---: | ---: | ---: |
| Largest saving | 1908704151 | 0.63113 | 0.00850175 | 0.00771163 | +0.00079012 |
| Largest cost | 1930417709 | 0.47628 | 0.01315907 | 0.01434119 | -0.00118212 |

## Checks and limits

Each test block contributed between 2,339 and 2,625 eligible histories. Removing each of the 512 blocks once left the gain between -0.000025450 and -0.000025289. The most influential block began at ID 1931446336. Resampling 512 entire blocks with replacement 20,000 times gave a percentile interval of [-0.000026630, -0.000024105]. We used each draw's actual eligible count and kept the training result fixed.

The switch had beaten the old 7.806% constant in [#5335](https://github.com/ivanbaluta/whales2human/blob/7e670c7790af59133548bca6b1f6c9a1596bde52/theories/current/shift-transfer.md). That comparison stands. Here the constant had the advantage of training at the new shift. The interval describes these two fixed rules under one noise model, conditional on one training sample. It does not measure variability across training runs or establish that the gap has no predictive value. We tested no [click matches](../../discoveries/click-imprint.md), caller assignments or listener behavior.

A fair next comparison would keep 0.580 fixed and fit one weight on each side using exactly the same 158,720 training histories. Freeze both weights, then compare them with 14.859% on fresh test histories. This would give both methods access to training at 0.45.

## Replay

Run from the repository root with Python 3.12.10, NumPy 2.2.6 and one BLAS thread. On Windows use `$env:OPENBLAS_NUM_THREADS="1"` in PowerShell with the corresponding Python executable. Each stage uses four processes. No external data or pending PR is required.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/noise-borrow/test_local.py
python3 -I experiments/noise-borrow/local.py train --records train.txt
python3 -I experiments/noise-borrow/local.py test --records test.txt
python3 -I -c "from pathlib import Path; import hashlib; print([hashlib.sha256(Path(f).read_bytes()).hexdigest() for f in ('train.txt','test.txt')])"
```

Expect five fixture tests. Compare the training output with [local-fit.txt](../../experiments/noise-borrow/local-fit.txt), starting with `grid_index 14859`. The test reads that committed index and never fits a weight. Its [summary](../../experiments/noise-borrow/local.txt) ends in `winner constant`.

Use new filenames or omit both `--records` options for summaries alone. The optional tables contain ID, gap, cosine and mean squared errors for C and U. Calculations precede rounding. SHA-256 values on Windows for UTF-8 with header, 15 decimal places and LF including the last line were as follows.

- Training, 158,720 rows, `1b830093881a59887d4fa2dd700b9d7791caa2ec2100114bc244e6e4f6765ae1`
- Test, 1,276,580 rows, `44ce1247500593e0b90513d4ee7675a4ebc492a37e07d1627b7d069b0d4e0e6c`

Last digits may vary across numerical environments. A separate calculation using SciPy 1.15.3 filtering and adjacent differences reproduced the eligible IDs and decisions in both samples. Recomputing from the saved test rows matched the independent estimates, interval, 512 omissions and 20,000 resamples within 1e-15. [Sources and reuse](../../SOURCES.md).
