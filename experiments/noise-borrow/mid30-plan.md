# Does halfway beat both endpoints below 0.580?

T-2648 · @ivanbaluta · 31 December 2026 · before drawing test histories

[In #5389](https://github.com/ivanbaluta/whales2human/blob/cf8282de2abf5c8c44a35eb8a9d1b9c92d0e69ca/theories/current/upper-panel.md) the full lower adjustment beat leaving the pooled weight alone on average, but lost in seven of the 28 fits. We share those fits and the simulator but no evaluation histories or encounters. A halfway adjustment could reduce the cost of overshooting while preserving some of the benefit. A lower mean error than **both** endpoints on fresh histories would distinguish that prediction from an adjustment that simply gives up accuracy relative to one of them.

This tests simulated noise calibration for [click matching](../../discoveries/click-imprint.md). It measures precision in estimating background correlation. There is no acoustic cue, caller, recipient, listener response, recording or translation milestone.

## Fixed inputs and predictions

Use all 30 rows of [this unchanged table](same30-fit.txt) from [#5351](https://github.com/ivanbaluta/whales2human/blob/61a16ddcbe032d37abad1de3b0d375dcf9f55116/experiments/noise-borrow/refits-fit.txt). The [#5360 copy](https://github.com/ivanbaluta/whales2human/blob/233cd749fa9048e49cd56d675863dee9f2c499cd/experiments/noise-borrow/same30-fit.txt) and [#5389 copy](https://github.com/ivanbaluta/whales2human/blob/33fd866832a2a7d64ed926f4301cfba0dd3e8059/experiments/noise-borrow/same30-fit.txt) matched the original. Require SHA-256 `6e57be7011be337a972d7175bebb8e796c2a07064dd5ac04108f3fc3f133c0e6` with LF and final newline before use. We have seen the [shared test of all fits](https://github.com/ivanbaluta/whales2human/blob/c30848095813da5e6225b0d0cd53187e21f5c5a9/theories/current/shared-panel.md), the [separate evaluation of 11 and 22](https://github.com/ivanbaluta/whales2human/blob/5ae0c8d959ae489085b8bbfa3c3f3ea9c17ddd6d/theories/current/weight-sides.md) and the [other 28 results](https://github.com/ivanbaluta/whales2human/blob/cf8282de2abf5c8c44a35eb8a9d1b9c92d0e69ca/theories/current/upper-panel.md). Include 11 and 22 here to avoid selecting only the original winners. Treat the fits as fixed. No training, ranking or threshold selection.

The weight w applies to the older 30 seconds, with 1-w on the latest 10 seconds. Use each row's own integer grid indices and the [existing cutoff](../../theories/current/gap-choice.md).

| Rule | Current gap below 0.580 | Gap at least 0.580 |
| --- | ---: | ---: |
| H, change only the upper weight | k_pool / 100000 | k_high / 100000 |
| M, halfway | (k_pool + k_low) / 200000 | k_high / 100000 |
| F, full switch | k_low / 100000 | k_high / 100000 |

For example, at a gap of 0.500 fit 11 uses 0.14180, 0.133335 and 0.12487. At 0.580 all three use 0.30387. Do not round the 16 half steps back to the training grid. Average the two weights before estimating correlation. Averaging errors would force M to lie between the endpoints. Include histories where all three rules agree.

## What could this study detect?

Start immediately after [#5389](https://github.com/ivanbaluta/whales2human/blob/33fd866832a2a7d64ed926f4301cfba0dd3e8059/experiments/noise-borrow/panel28-plan.md). Use 1,280 blocks of 327,680 candidates with consecutive IDs 4277635136-4697065535 inclusive. Expect about 3.19 million eligible histories at the earlier yield. Do not extend the sample. A separate reader flagged the half steps and the crossing of 2^32 within zero-based block 52. Keep 64-bit IDs and pass the full first ID as a Python integer in each seed. The next block starts at 4295002176.

For planning only, the [#5389 F minus H mean](https://github.com/ivanbaluta/whales2human/blob/cf8282de2abf5c8c44a35eb8a9d1b9c92d0e69ca/experiments/noise-borrow/panel28.txt) had standard error (SE) 0.0353 millionths of a correlation unit. If an individual mean comparison here has the same SE, a normal approximation gives 80% power at about 0.148 millionths (4.20 SE) with the multiplier below. The two new SEs can differ from that estimate. Detecting both improvements may require larger effects. We test direction, without a claim of practical relevance.

## New noise and eligibility

Use Python 3.12.10, NumPy 2.2.6, binary64 and one BLAS thread. Apply the 0.45 column of the [conditional generator](near.py) to 500 samples at 12.5 Hz on three independent stationary Gaussian axes, unit variance and lag-one correlation 0.5. For each block use independent NumPy default_rng (PCG64) streams [seed, first ID of block, 25] with standard normals in row-major order by ascending ID. Use one shift of RMS 0.45 across axes, s = (sqrt(3) times 0.45, 0, 0) by rotational symmetry.

1. Using zero-based half-open slices, L takes mean(0:187) minus mean(375:437) and mean(188:375) minus mean(438:500). For R[i,j] = 0.5 to the power |i-j| use K = L R L-transpose and P = R L-transpose inverse(K). Draw Z of shape (2,3) per ID from seed 5135. Set D = lower Cholesky(K) times Z. Add s to each row of D for the angle test. Require their cosine clipped to [-1,1] strictly below 0.5.
2. For angle survivors only draw u of shape (500,3) with seed 5290. Start X0[0] = u[0] then X0[i] = 0.5 X0[i-1] + sqrt(0.75) u[i]. Restore X = X0 + P (D - L X0) using unshifted D. Check L P = identity, (I - P L) R (I - P L)-transpose + P K P-transpose = R and L X = D within 1e-12.
3. Add s to rows 0-374. A and B are per-axis means of those 375 shifted rows and the last 125 unchanged rows respectively. Divide sqrt(mean((A-B)^2)) across axes by the RMS of all 1,500 residuals around their segment means. Require [this current gap](rms.py) at least 0.475. Use unrounded values for all decisions. All methods score every eligible history.
4. For each ID choose all weights for all 30 runs before observing any continuation. From seed 5143 take an array of shape (64,50,3) per eligible ID in order of continuation, time and axis. Restart each continuation from X[499] including the first fresh innovation in the same recursion. Use the identical samples across methods. Subtract w A + (1-w) B. Estimate lag-one correlation as twice the sum of adjacent products divided by the sum of squared endpoints over all axes and 49 pairs. Use the equivalent expression below and check it against the direct estimate at the chosen H weight of run 1. Use tolerance 1e-12. Keep negative estimates. Stop on invalid shapes, nonfinite values, zero norms, nonpositive scale or energy, absolute correlation at least one or failed checks.

Use the [#5326 quadratic](tune.py) for speed. With p, q adjacent endpoints of the continuation after subtracting B, d = A-B and V = sum((p-q)^2), the correlation is 1 - V/(a + w(b + wc)). Sum over pairs and axes for a = sum(p² + q²) and b = -2 sum((p+q)d), and over axes for c = 98 sum(d²). Require V and c positive and a - b²/(4c) > V/2. For each history and rule average the 64 squared errors against 0.5 first. Pool those losses over all eligible histories for each rule and take the square root for root mean squared error (RMSE). Keep block counts and loss sums so a block with fewer histories contributes proportionally.

## Two paired contrasts

For each fit take H minus M and F minus M in RMSE units. A positive difference favors M. Take each arithmetic mean over the 30 fits after computing the individual RMSEs. Each fit gets equal weight. The question is whether the mean error of M is below the mean for each endpoint. There is no requirement to beat both in every fit.

Use the [paired block jackknife](https://github.com/ivanbaluta/whales2human/blob/233cd749fa9048e49cd56d675863dee9f2c499cd/experiments/noise-borrow/same30-plan.md#paired-decision). Omit one candidate block at a time from all 90 scores together. Recompute every RMSE using the remaining loss sums and actual remaining eligible count. Recalculate the 60 contrasts and two means. Require both groups and positive RMSEs overall and after every omission. For 1,280 omission estimates d with average m, SE = sqrt((1279/1280) sum((d-m)^2)). Center approximate simultaneous 95% intervals on the full estimates with half-width 3.3585955362650326 SE (Student t quantile at 1 - 0.025/62 with 1,279 degrees of freedom, Bonferroni over 62 comparisons). Use unrounded numbers. A lower limit above zero is positive, an upper limit below zero is negative. Otherwise or with zero SE declare the direction unresolved.

Both mean contrasts must be positive to support the primary prediction. Either negative refutes it. Otherwise the prediction remains unresolved. Apply this same rule separately to each fit for description. Do not treat the 30 outcomes as independent trials. Report both screens, group counts, all three RMSEs, estimates, SEs, intervals, omission ranges, decision counts and the fits with smallest and largest gains against each rule. Break ties by lowest fit number. Keep counterexamples. Stop on failed checks and resolve disagreements before reporting.

## Replay and independent checks

Test the exact halfway weights, ties, different forecasts, screening, input integrity, the ID boundary and paired arithmetic on old or constructed cases. Reproduce all 30 F sums in the first old #5360 block and 28 H and 28 F sums in the first #5389 block. Independently regenerate new blocks 0, 40, ..., 1240 with direct centering and adjacent products. Compare counts and all 90 loss sums there. Use all 1,280 blocks for an independent recalculation of the 62 contrasts, intervals and decisions.

Run `python3 -I experiments/noise-borrow/test_mid30.py`, then `python3 -I experiments/noise-borrow/mid30.py`. Optional `--blocks PATH` saves first ID, angle count, lower and upper counts and 30 loss sums each for H, M and F in fit order, one NumPy row per block.
