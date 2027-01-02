# Can we keep the constant below the cutoff for the other 28 fits?

T-2648 · @ivanbaluta · 31 December 2026 · before the new test

[In #5385](https://github.com/ivanbaluta/whales2human/blob/5ae0c8d959ae489085b8bbfa3c3f3ea9c17ddd6d/theories/current/weight-sides.md) changing the weight below 0.580 hurt run 11 and had an uncertain effect in run 22. We share the simulator but no test IDs or encounters. Comparing a change only at or above 0.580 with both the constant and the full switch on the other 28 fits can show whether the lower change usually contributes useful accuracy in this selected group.

This is a test of simulated background calibration for [click matching](../../discoveries/click-imprint.md). No acoustic cue, caller, recipient, response, recording or translation milestone is involved. It can resolve a difference in error when estimating noise correlation.

## Fixed inputs and rivals

The 28 fits are all the [original winners in #5351](https://github.com/ivanbaluta/whales2human/blob/51a25637929f933092463516d3e4a9516c93e5c9/theories/current/refit-runs.md). We have seen those results, [the shared test in #5360](https://github.com/ivanbaluta/whales2human/blob/c30848095813da5e6225b0d0cd53187e21f5c5a9/theories/current/shared-panel.md) and the two exceptions in #5385. These are fixed fits selected on earlier outcomes. They cannot estimate how often the rule would win after new training.

Use [the unchanged table](same30-fit.txt) from [#5351](https://github.com/ivanbaluta/whales2human/blob/61a16ddcbe032d37abad1de3b0d375dcf9f55116/experiments/noise-borrow/refits-fit.txt) and [#5360](https://github.com/ivanbaluta/whales2human/blob/233cd749fa9048e49cd56d675863dee9f2c499cd/experiments/noise-borrow/same30-fit.txt). All three copies must have SHA-256 `6e57be7011be337a972d7175bebb8e796c2a07064dd5ac04108f3fc3f133c0e6` with LF and final newline. Verify the local copy before drawing. Use rows 1 to 30 except 11 and 22 in original order. Divide each grid index by 100000. The weight w applies to the older 30 seconds, the remaining 1-w to the latest 10 seconds. No tuning, fitting or change to the [cutoff](../../theories/current/gap-choice.md).

| Rule | Gap below 0.580 | Gap at least 0.580 |
| --- | ---: | ---: |
| C, fitted constant | k_pool | k_pool |
| H, upper change only | k_pool | k_high |
| F, full switch | k_low | k_high |

H and C must agree below the cutoff and H and F must agree above it including equality. A history at 0.500 can separate H from F, one at 0.600 can separate H from C. A shared sample lets us isolate each change. The strongest rival is that the small lower adjustment helps across enough common histories to matter even if the larger upper adjustment beats the constant.

## What could this study detect?

Use 1,280 consecutive blocks of 327,680 new candidates starting immediately after [#5385](https://github.com/ivanbaluta/whales2human/blob/f4aff8c0addf11e567f55aa7f15bcf7b1910a96b/experiments/noise-borrow/sides45-plan.md). Use 64-bit IDs 3858204736 through 4277635135 inclusive. Do not extend the sample. At the previous yield expect about 3.19 million eligible histories. The [#5360 mean gain](https://github.com/ivanbaluta/whales2human/blob/c30848095813da5e6225b0d0cd53187e21f5c5a9/theories/current/shared-panel.md) had a standard error (SE) of 0.135 millionths of a correlation unit. If variation is similar, a single contrast of roughly 0.59 millionths (4.37 SE) has about 80% power under a normal approximation with the multiplier below. Precision can differ for the lower change and the retention margin. A separate reader flagged selection of past winners and the need for common block omissions. We keep both explicit.

## New noise and eligibility

Use Python 3.12.10, NumPy 2.2.6, binary64 and one BLAS thread. Apply the 0.45 column of the [conditional generator](near.py) to 500 samples at 12.5 Hz on three independent stationary Gaussian axes, unit variance and lag-one correlation 0.5. For each block use independent NumPy default_rng (PCG64) streams [seed, first ID of block, 25] with standard normals in row-major order by ascending ID. Use one shift of RMS 0.45 across axes, s = (sqrt(3) times 0.45, 0, 0) by rotational symmetry.

1. Using zero-based half-open slices, L takes mean(0:187) minus mean(375:437) and mean(188:375) minus mean(438:500). For R[i,j] = 0.5 to the power |i-j| use K = L R L-transpose and P = R L-transpose inverse(K). Draw Z of shape (2,3) per ID from seed 5135. Set D = lower Cholesky(K) times Z. Add s to each row of D for the angle test. Require their cosine clipped to [-1,1] strictly below 0.5.
2. For angle survivors only draw u of shape (500,3) with seed 5290. Start X0[0] = u[0] then X0[i] = 0.5 X0[i-1] + sqrt(0.75) u[i]. Restore X = X0 + P (D - L X0) using unshifted D. Check L P = identity, (I - P L) R (I - P L)-transpose + P K P-transpose = R and L X = D within 1e-12.
3. Add s to rows 0-374. A and B are per-axis means of those 375 shifted rows and the last 125 unchanged rows respectively. Divide sqrt(mean((A-B)^2)) across axes by the RMS of all 1,500 residuals around their segment means. Require [this current gap](rms.py) at least 0.475. Use unrounded values for all decisions. All methods score every eligible history.
4. For each ID choose all weights for all 28 runs before observing any continuation. From seed 5143 take an array of shape (64,50,3) per eligible ID in order of continuation, time and axis. Restart each continuation from X[499] including the first fresh innovation in the same recursion. Use the identical samples across methods. Subtract w A + (1-w) B. Estimate lag-one correlation as twice the sum of adjacent products divided by the sum of squared endpoints over all axes and 49 pairs. Use the equivalent expression below and check it against the direct estimate at the pooled weight of run 1. Use tolerance 1e-12. Keep negative estimates. Stop on invalid shapes, nonfinite values, zero norms, nonpositive scale or energy, absolute correlation at least one or failed checks.

Use the [#5326 quadratic](tune.py) for speed. With p, q adjacent endpoints of the continuation after subtracting B, d = A-B and V = sum((p-q)^2), the correlation is 1 - V/(a + w(b + wc)). Sum over pairs and axes for a = sum(p² + q²) and b = -2 sum((p+q)d), and over axes for c = 98 sum(d²). Require V and c positive and a - b²/(4c) > V/2. For each history and rule average the 64 squared errors against 0.5 first. Pool those losses over all eligible histories for each rule and take the square root for root mean squared error (RMSE). Keep block counts and loss sums so a block with fewer histories contributes proportionally.

## Paired comparisons

For each fit take four contrasts of RMSE, in order. The two direct comparisons are C minus H and F minus H. Positive values favor H. Also report C minus F and the retention margin (C minus H) minus 0.90 times (C minus F). Take the arithmetic mean of each contrast across all 28 fits after computing each RMSE. Each mean weights fits equally. No independence across fits is assumed.

Use the [paired block jackknife](https://github.com/ivanbaluta/whales2human/blob/233cd749fa9048e49cd56d675863dee9f2c499cd/experiments/noise-borrow/same30-plan.md#paired-decision). Omit each candidate block from all 84 scores together, recompute from the remaining loss sums and actual eligible count, and recalculate all contrasts and means. Require both groups and positive RMSEs overall and after every omission. For the 1,280 omission estimates d and their average m, SE = sqrt((1279/1280) sum((d-m)^2)). Center approximate simultaneous 95% intervals on the full estimates with half-width 3.5295522628260816 SE (Student t quantile at 1 - 0.025/116 with 1,279 degrees of freedom, Bonferroni for four comparisons across 28 fits and their mean). Use unrounded figures. A positive lower limit supports a positive effect, a negative upper limit supports a negative effect. Otherwise or for zero SE leave it unresolved.

The primary prediction is that H beats C on average and preserves at least [90% of the average gain of F](https://github.com/ivanbaluta/whales2human/blob/398cd438d4e4e29cfbc12f2bf00963e45a369d0d/theories/current/upper-only.md). Require positive mean C minus H, C minus F and retention margin. If C minus H is negative or a positive C minus F comes with a negative margin, the prediction fails. Otherwise leave it unresolved. Only assess retention where F clearly improves on C. Independently judge mean F minus H for direct superiority. An uncertain difference does not establish equality. Repeat these rules for individual fits descriptively, never as a vote on the mean.

Report both screens, all three RMSEs, contrasts, SEs, limits, omission ranges, decision counts and the smallest and largest direct gains with ties broken by lowest run number. Keep counterexamples. Stop on failed checks and resolve discrepancies before reporting.

## Replay and independent checks

Check ties, differing predictions, counts, input integrity, cutoffs and paired arithmetic on old or constructed examples. Verify the first old #5360 block for all retained constants and switches. Independently regenerate new blocks 0, 40, ..., 1240 with direct centering and adjacent products. Check counts and all 84 loss sums on those blocks. Independently recalculate the 116 estimates, intervals and decisions using the complete block table.

Run `python3 -I experiments/noise-borrow/test_panel28.py`, then `python3 -I experiments/noise-borrow/panel28.py`. Optional `--blocks PATH` saves a NumPy table with first ID, angle count, lower and upper counts, then 28 loss sums each for C, H and F, in run order.
