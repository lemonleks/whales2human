# Do the 30 frozen switches still help on one shared sample?

T-2648 · @ivanbaluta · 31 December 2026 · before drawing new histories

[In #5351](https://github.com/ivanbaluta/whales2human/blob/51a25637929f933092463516d3e4a9516c93e5c9/theories/current/refit-runs.md) the switch won 28 of 30 times. We share the 30 fitted triples but no test histories or field encounters. If the apparent advantage generalizes, the average gain should remain positive on a large, common test sample. If differences in the old test sets account for the two losses, switches 11 and 22 could now beat their own constants. Alternatively those weights could still hurt. These are tests of synthetic background calibration for [click matching](../../discoveries/click-imprint.md). No calls, listeners, behavior or translation milestones enter this test.

## Inputs and predictions

Use [all 30 rows](same30-fit.txt) of the [#5351 training table](https://github.com/ivanbaluta/whales2human/blob/61a16ddcbe032d37abad1de3b0d375dcf9f55116/experiments/noise-borrow/refits-fit.txt), SHA-256 `6e57be7011be337a972d7175bebb8e796c2a07064dd5ac04108f3fc3f133c0e6` in UTF-8 with LF and final newline. Check that digest before use. It matched the published file before this plan. Do not refit, rank to select a subset, or change any cutoff. Divide each grid index by 100000. Within each triple the constant C uses k_pool and the switch U uses k_low for current RMS gaps below [0.580](../../theories/current/gap-choice.md) and k_high otherwise. Each weight w applies to the older 30 seconds with 1-w on the recent 10 seconds.

We have seen the [earlier results](https://github.com/ivanbaluta/whales2human/blob/51a25637929f933092463516d3e4a9516c93e5c9/experiments/noise-borrow/refits.txt). Runs 11 and 22 were the only losses. They are named in advance for the new test. Give all triples exactly the same histories and continuations. Use 1,280 consecutive blocks of 327,680 candidates with 64-bit IDs 3019343936-3438774335 inclusive. Earlier IDs through 3019343935 are for planning and code checks only.

## What could this study detect?

The [previous protocol](https://github.com/ivanbaluta/whales2human/blob/3acee9e70dba78c8e3283e28a77d160ec057bece/experiments/noise-borrow/refits-plan.md) retained 1,196,148 histories in 480 test blocks. At this yield expect 3,189,728 histories. A separate reader flagged weak sensitivity to run 11 with 512 blocks. We increased the planned size to 1,280 before drawing any new histories. Do not extend the sample after scoring.

For planning only, on each previous test set let L be a history's mean squared error and M its mean across histories for one rule. Estimate the standard error (SE) of the new gain from the sample SD of (L_C-M_C)/(2 sqrt(M_C)) minus (L_U-M_U)/(2 sqrt(M_U)), divided by the square root of the expected new count. Assume similar variability. Using the mean of those 30 SEs as a conservative scenario for a perfectly correlated average gives 0.134 millionths of a correlation unit. A normal approximation gives 80% power at a mean gain of about 0.536 millionths, using (3.160323 + 0.841621) SE.

For 11 and 22 the projected SEs are 0.284 and 0.219 millionths. If their true losses are the previously observed 1.167 and 1.647 millionths, the chances of clearing the negative threshold are about 83% and above 99.9%. The 512-block alternative gave about 28% for 11. The old losses were selected after scoring. These are sensitivity scenarios, not expected true losses.

## New noise and eligibility

Use Python 3.12.10, NumPy 2.2.6, binary64 and one BLAS thread. Apply the 0.45 column of the [conditional generator](near.py) to 500 samples at 12.5 Hz on three independent stationary Gaussian axes, unit variance and lag-one correlation 0.5. For each block use independent NumPy default_rng (PCG64) streams [seed, first ID of block, 25] with standard normals in row-major order by ascending ID. Use one shift of RMS 0.45 across axes, s = (sqrt(3) times 0.45, 0, 0) by rotational symmetry.

1. Using zero-based half-open slices, L takes mean(0:187) minus mean(375:437) and mean(188:375) minus mean(438:500). For R[i,j] = 0.5 to the power |i-j| use K = L R L-transpose and P = R L-transpose inverse(K). Draw Z of shape (2,3) per ID from seed 5135. Set D = lower Cholesky(K) times Z. Add s to each row of D for the angle test. Require their cosine clipped to [-1,1] strictly below 0.5.
2. For angle survivors only draw u of shape (500,3) with seed 5290. Start X0[0] = u[0] then X0[i] = 0.5 X0[i-1] + sqrt(0.75) u[i]. Restore X = X0 + P (D - L X0) using unshifted D. Check L P = identity, (I - P L) R (I - P L)-transpose + P K P-transpose = R and L X = D within 1e-12.
3. Add s to rows 0-374. A and B are per-axis means of those 375 shifted rows and the last 125 unchanged rows respectively. Divide sqrt(mean((A-B)^2)) across axes by the RMS of all 1,500 residuals around their segment means. Require [this current gap](rms.py) at least 0.475. Use unrounded values for all decisions. Both methods score every eligible history.
4. For each ID select all 60 weights before observing any continuation. From seed 5143 take an array of shape (64,50,3) per eligible ID in order of continuation, time and axis. Restart each continuation from X[499] including the first fresh innovation in the same recursion. Use the identical samples across methods. Subtract w A + (1-w) B. Estimate lag-one correlation as twice the sum of adjacent products divided by the sum of squared endpoints over all axes and 49 pairs. Use the equivalent expression below and check it against the direct estimate at the pooled weight of run 1. Use tolerance 1e-12. Keep negative estimates. Stop on invalid shapes, nonfinite values, zero norms, nonpositive scale or energy, absolute correlation at least one or failed checks.

Use the [#5326 quadratic](tune.py) for speed. With p, q adjacent endpoints of the continuation after subtracting B, d = A-B and V = sum((p-q)^2), the correlation is 1 - V/(a + w(b + wc)). Sum over pairs and axes for a = sum(p² + q²) and b = -2 sum((p+q)d), and over axes for c = 98 sum(d²). Require V and c positive and a - b²/(4c) > V/2. For each history and rule average the 64 squared errors against 0.5 first. Pool those losses over all eligible histories before taking the square root. Keep block counts and loss sums so a block with fewer histories contributes proportionally.

## Paired decision

For triple j define G_j = RMSE(C_j) minus RMSE(U_j). The primary quantity is the arithmetic mean of all 30 G_j. This tests a fixed set of fits and includes no uncertainty about training them again. An average of RMSEs differs from pooling squared errors across triples.

Drop one candidate block at a time from all methods together, recomputing all 30 contrasts and their mean from the remaining loss sums and actual eligible count. For each of the 31 quantities let D_b be the resulting estimate without block b and Dbar the average of those estimates. Use jackknife SE = sqrt((1279/1280) sum((D_b-Dbar)^2)). This retains the covariance induced by the shared data. Require both groups overall and after each exclusion, finite estimates and positive RMSEs. Stop for a failed check. Declare a zero SE unresolved.

Use approximate simultaneous 95% intervals centered on the full estimates with half-width 3.160322968320392 SE, the Student t quantile at 1 - 0.025/31 with 1,279 degrees of freedom. This Bonferroni adjustment covers the primary mean and all 30 individual contrasts. A strictly positive lower bound supports the switch, a strictly negative upper bound favors the constant, otherwise the contrast is unresolved. Only the mean decides the primary prediction. Apply the same individual rule to 11 and 22. A negative interval repeats that loss, a positive interval reverses it, and crossing zero settles neither. A reversal cannot by itself explain the earlier loss.

Report counts through both screens, group counts, RMSEs, gains, SEs, limits and omission ranges. Show the largest cost and gain, using lower run numbers for ties. Count signs descriptively. Do not use the #5351 binomial test on correlated outcomes. No decision uses rounded values.

## Verification and replay

Test equal and different weights, shared continuations, group boundaries and the paired calculation on old fixtures. Cross-check one earlier test block against the saved rows from #5351. Independently regenerate the 32 new blocks with zero-based index 0, 40, ..., 1240 and verify counts and all 60 loss sums there. Independently recalculate all decisions from the complete block table. Resolve any disagreement before reporting.

Run `python3 -I experiments/noise-borrow/test_same30.py` then `python3 -I experiments/noise-borrow/same30.py`. Use `--blocks PATH` for the optional NumPy table containing the first ID, angle count, lower and upper eligible counts, 30 C sums and 30 U sums in run order.
