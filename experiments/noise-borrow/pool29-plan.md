# Do two averaged weights beat one averaged constant?

T-2648 · @ivanbaluta · 31 December 2026 · before drawing the test sample

[In #5411](https://github.com/ivanbaluta/whales2human/blob/0e8440ec19fc9d89f8edc0940cee95f26dae138a/theories/current/both-weights.md) the two averaged weights beat the original pair, but only the averaged rule drew on 29 training sets. We reuse the same fits and simulator, with no shared test histories or animal encounters. A reduction in mean error relative to a constant averaged over the same 29 fits would indicate that the split still helps with equal access to training data. The alternative is that a stable constant suffices and the rare upper group adds estimation error.

This tests synthetic noise calibration for [click matching](../../discoveries/click-imprint.md). The estimate concerns background correlation. No acoustic distinction, caller, listener, behavior, recording or translation milestone enters the test. We have seen the [original refits](../../theories/current/refit-runs.md), [#5360 shared test](../../theories/current/shared-panel.md) and the earlier outcomes linked by #5411. Old simulations are for planning and implementation checks only.

## Two rules fixed before testing

Use all 30 rows of [the #5351 table](refits-fit.txt), matching [the original](https://github.com/ivanbaluta/whales2human/blob/61a16ddcbe032d37abad1de3b0d375dcf9f55116/experiments/noise-borrow/refits-fit.txt) with SHA-256 `6e57be7011be337a972d7175bebb8e796c2a07064dd5ac04108f3fc3f133c0e6` after normalizing CRLF to LF, including the last newline. For row i, subtract its integer indices k_low, k_high and k_pool from the respective sums 421128, 680135 and 442560. Divide each result by 2900000. Keep full precision. Each remaining training set has equal weight regardless of count.

- P, constant. Always use the mean based on k_pool, which each training run fitted to all its eligible histories.
- B, switch. Use the mean based on k_low below the [fixed gap of 0.580](../../theories/current/gap-choice.md) and k_high at or above it. Each training run fitted these on separate groups.

Both rules use the same 29 runs in each comparison. No refitting, tuning, averaging of forecasts or pooling of training observations. For example, omitting run 11 gives P = 428380 / 2900000, B = 408641 / 2900000 at 0.500 and B = 649748 / 2900000 at 0.580. The weight w applies to the older 30 seconds, with the remaining weight on the latest 10 seconds.

## What could this study detect?

Fix 1,280 new consecutive blocks of 327,680 candidates immediately after [#5411](https://github.com/ivanbaluta/whales2human/blob/ebf2e33cbd2fd46fae0048bc96d6943ae7bb7b06/experiments/noise-borrow/four29-plan.md), IDs 5535926336-5955356735 inclusive. Use each block's first ID as a full Python integer. Expect about 3.19 million eligible histories. Never extend the sample. With the [#5360 mean standard error](same30.txt) of 0.134561 millionths of a correlation unit as a planning scenario, the normal approximation gives about 80% power at a gain of 0.539 millionths (about 4.00 standard errors with the cutoff below). The new weights can have a different standard error. Test direction without assuming practical value.

## New noise and eligibility

Use [the #5360 scorer](same30.py) and [its method](same30-plan.md) with only the weights and IDs changed.

Use Python 3.12.10, NumPy 2.2.6, binary64 and one BLAS thread. Apply the 0.45 column of the [conditional generator](near.py) to 500 samples at 12.5 Hz on three independent stationary Gaussian axes, unit variance and lag-one correlation 0.5. For each block use independent NumPy default_rng (PCG64) streams [seed, first ID of block, 25] with standard normals in row-major order by ascending ID. Use one shift of RMS 0.45 across axes, s = (sqrt(3) times 0.45, 0, 0) by rotational symmetry.

1. Using zero-based half-open slices, J takes mean(0:187) minus mean(375:437) and mean(188:375) minus mean(438:500). For R[i,j] = 0.5 to the power |i-j| use K = J R J-transpose and A = R J-transpose inverse(K). Draw Z of shape (2,3) per ID from seed 5135. Set D = lower Cholesky(K) times Z. Add s to each row of D for the angle test. Require their cosine clipped to [-1,1] strictly below 0.5.
2. For angle survivors only draw u of shape (500,3) with seed 5290. Start X0[0] = u[0] then X0[i] = 0.5 X0[i-1] + sqrt(0.75) u[i]. Restore X = X0 + A (D - J X0) using unshifted D. Check J A = identity, (I - A J) R (I - A J)-transpose + A K A-transpose = R and J X = D within 1e-12.
3. Add s to rows 0-374. O and T are per-axis means of those 375 shifted rows and the last 125 unchanged rows respectively. Divide sqrt(mean((O-T)^2)) across axes by the RMS of all 1,500 residuals around their segment means. Require [this current gap](rms.py) at least 0.475. Use unrounded values for all decisions. All methods score every eligible history.
4. For each ID choose all weights for all 30 runs before observing any continuation. From seed 5143 take an array of shape (64,50,3) per eligible ID in order of continuation, time and axis. Restart each continuation from X[499] including the first fresh innovation in the same recursion. Use the identical samples across methods. Subtract w O + (1-w) T. Estimate lag-one correlation as twice the sum of adjacent products divided by the sum of squared endpoints over all axes and 49 pairs. Use the equivalent expression below and check it against the direct estimate at the constant weight of run 1. Use tolerance 1e-12. Keep negative estimates. Stop on invalid shapes, nonfinite values, zero norms, nonpositive scale or energy, absolute correlation at least one or failed checks.

Use the [#5326 quadratic](tune.py) for speed. With p, q adjacent endpoints of the continuation after subtracting T, d = O-T and V = sum((p-q)^2), the correlation is 1 - V/(a + w(b + wc)). Sum over pairs and axes for a = sum(p² + q²) and b = -2 sum((p+q)d), and over axes for c = 98 sum(d²). Require V and c positive and a - b²/(4c) > V/2. For each history and rule average the 64 squared errors against 0.5 first. Pool those losses over all eligible histories for each rule and take the square root for root mean squared error (RMSE). Keep block counts and loss sums so a block with fewer histories contributes proportionally.

## Paired decision

For each omitted training run compute RMSE(P) minus RMSE(B). The primary estimate is the equal-weight mean of the 30 differences. Report both scores, gains, individual counterexamples and the smallest and largest gain (first row breaks ties). Keep all eligible histories including ties. No other splits, exclusions or stopping rules.

Use the [paired block jackknife](same30-plan.md#paired-decision). Omit the same candidate block across all 60 scores at once. Recompute each RMSE using remaining loss sums and eligible count, then each difference and the mean. Require both groups and positive RMSE overall and after every omission. For 1,280 omission estimates d with average m, SE = sqrt((1279/1280) sum((d-m)^2)). Record the ranges and the effect of omitting the largest eligible block, first in ID order for ties.

Use approximate simultaneous 95% intervals centered on each full estimate with half-width 3.160322968320392 SE (Student t at 1 - 0.025/31 with 1,279 degrees of freedom, Bonferroni over the 30 differences and their mean). Decide before rounding. The primary prediction holds if the mean lower limit exceeds zero and fails if its upper limit is below zero. Otherwise or with zero SE it remains unresolved. Apply the same signs descriptively to individual rows. The overlapping sets of 29 and shared test noise preclude treating rows as independent replicates. Inference conditions on the fixed training outputs.

## Independent checks and replay

A separate reader pointed out that the same training sets supply different numbers of observations per weight. Keep the equal-run comparison. It cannot establish that 0.580 is optimal or compare with refitting a single constant on the union of 29 datasets.

Before testing, check explicit row deletion, cutoff ties, integer IDs and an old block with identical columns (all losses must tie). On the first #5411 block check all 30 B loss sums. On new blocks 0, 40, ..., 1240 independently generate the data, delete each row, center directly and sum adjacent products. Check all counts and 1,920 loss sums within 1e-12. On all 1,280 blocks independently recompute the 31 paired intervals and decisions.

On those 32 direct blocks only, describe each gap group's contribution. For each row sum per-history losses P minus B in that group. Divide by the total eligible count across both groups times the sum of the two whole-subset RMSEs for that row. Average contributions across rows. Check that they sum to the subset mean gain within 1e-12. This check has no separate decision and cannot change the primary verdict.

Run `python3 -I experiments/noise-borrow/test_pool29.py` and `python3 -I experiments/noise-borrow/pool29.py`. Optional `--blocks PATH` saves one NumPy row per block with first ID, angle count, lower and upper counts, then 30 loss sums for P followed by 30 for B in omitted-run order.
