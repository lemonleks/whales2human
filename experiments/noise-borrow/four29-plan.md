# Does averaging the upper weights add to the lower-weight gain?

T-2648 · @ivanbaluta · 31 December 2026 · before drawing new histories

[In #5407](https://github.com/ivanbaluta/whales2human/blob/f90ccaa8af68c5204cbe6919594533e727b7f4ff/theories/current/other-lower.md) averaging the other 29 lower weights helped on average, but all methods kept each fit's upper weight. We share the fitted weights and simulator, with no shared test histories or encounters. On fresh noise, gains from replacing the upper weight under both lower choices would favor averaging in the rarer group too. A common bias in the upper fits or little variation in their losses could leave little to gain.

This concerns synthetic noise calibration for [click matching](../../discoveries/click-imprint.md). The outcome is accuracy in estimating background correlation. No acoustic cue, whale, recipient, behavior, recording or translation milestone enters this test.

## Four frozen combinations

Use all 30 rows of [the original #5351 table](refits-fit.txt). It matched [the version before testing](https://github.com/ivanbaluta/whales2human/blob/61a16ddcbe032d37abad1de3b0d375dcf9f55116/experiments/noise-borrow/refits-fit.txt) and the [#5407 copy](https://github.com/ivanbaluta/whales2human/blob/36fcd00b71bcea9c1d88ac9d588a47c32c20e3e2/experiments/noise-borrow/same30-fit.txt). Require SHA-256 `6e57be7011be337a972d7175bebb8e796c2a07064dd5ac04108f3fc3f133c0e6` with LF and final newline. We have seen the [#5351 results](../../theories/current/refit-runs.md), [#5393](https://github.com/ivanbaluta/whales2human/blob/786f651746afd6716c5bf6f9cbfe6a6019943444/theories/current/midpoint-panel.md) and the earlier comparisons linked by #5407. Use earlier histories for planning and checks only. No refitting or threshold selection.

For row i divide each own integer index k_low or k_high by 100000. For each column separately, the other weight is its column sum minus that row's index, divided by 2900000. Give the other 29 fits equal weight regardless of training counts. Keep full precision. Ignore k_pool. The weight w applies to the older 30 seconds and 1-w to the latest 10 seconds.

| Rule | Gap below [0.580](../../theories/current/gap-choice.md) | Gap at least 0.580 |
| --- | --- | --- |
| F, own | Own lower | Own upper |
| L, lower only | Other lower | Own upper |
| U, upper only | Own lower | Other upper |
| B, both | Other lower | Other upper |

The column sums are 421128 and 680135. At gap 0.500, fit 11 uses 0.12487 for F and U and 408641 / 2900000 for L and B. At 0.580 it uses 0.30387 for F and L and 649748 / 2900000 for U and B. Only two distinct predictions per fit are needed on any history. Retain ties in all scores.

## What could this study detect?

Use 1,280 consecutive blocks of 327,680 candidates immediately after [#5407](https://github.com/ivanbaluta/whales2human/blob/36fcd00b71bcea9c1d88ac9d588a47c32c20e3e2/experiments/noise-borrow/other29-plan.md), 64-bit IDs 5116495936-5535926335 inclusive. Use the full first ID as a Python integer for each block seed. Expect about 3.19 million eligible histories at the earlier yield, about 196,000 of them in the upper group. Do not extend the sample.

For planning only, [the different upper change in #5389](https://github.com/ivanbaluta/whales2human/blob/cf8282de2abf5c8c44a35eb8a9d1b9c92d0e69ca/experiments/noise-borrow/panel28.txt) had a mean standard error (SE) of 0.122618 millionths of a correlation unit. With that SE a normal approximation gives about 80% power for one contrast of 0.551 millionths (4.50 SE). A gain of 0.606 millionths (4.94 SE) in each upper comparison would give about 90% power per contrast and at least about 80% jointly by the union bound. This is a scenario. The earlier change moved the mean weight while this one preserves it. The actual SEs may differ. We test direction without claiming practical relevance.

## New noise and eligibility

Use Python 3.12.10, NumPy 2.2.6, binary64 and one BLAS thread. Apply the 0.45 column of the [conditional generator](near.py) to 500 samples at 12.5 Hz on three independent stationary Gaussian axes, unit variance and lag-one correlation 0.5. For each block use independent NumPy default_rng (PCG64) streams [seed, first ID of block, 25] with standard normals in row-major order by ascending ID. Use one shift of RMS 0.45 across axes, s = (sqrt(3) times 0.45, 0, 0) by rotational symmetry.

1. Using zero-based half-open slices, J takes mean(0:187) minus mean(375:437) and mean(188:375) minus mean(438:500). For R[i,j] = 0.5 to the power |i-j| use K = J R J-transpose and P = R J-transpose inverse(K). Draw Z of shape (2,3) per ID from seed 5135. Set D = lower Cholesky(K) times Z. Add s to each row of D for the angle test. Require their cosine clipped to [-1,1] strictly below 0.5.
2. For angle survivors only draw u of shape (500,3) with seed 5290. Start X0[0] = u[0] then X0[i] = 0.5 X0[i-1] + sqrt(0.75) u[i]. Restore X = X0 + P (D - J X0) using unshifted D. Check J P = identity, (I - P J) R (I - P J)-transpose + P K P-transpose = R and J X = D within 1e-12.
3. Add s to rows 0-374. O and T are per-axis means of those 375 shifted rows and the last 125 unchanged rows respectively. Divide sqrt(mean((O-T)^2)) across axes by the RMS of all 1,500 residuals around their segment means. Require [this current gap](rms.py) at least 0.475. Use unrounded values for all decisions. All methods score every eligible history.
4. For each ID choose all weights for all 30 runs before observing any continuation. From seed 5143 take an array of shape (64,50,3) per eligible ID in order of continuation, time and axis. Restart each continuation from X[499] including the first fresh innovation in the same recursion. Use the identical samples across methods. Subtract w O + (1-w) T. Estimate lag-one correlation as twice the sum of adjacent products divided by the sum of squared endpoints over all axes and 49 pairs. Use the equivalent expression below and check it against the direct estimate at the chosen F weight of run 1. Use tolerance 1e-12. Keep negative estimates. Stop on invalid shapes, nonfinite values, zero norms, nonpositive scale or energy, absolute correlation at least one or failed checks.

Use the [#5326 quadratic](tune.py) for speed. With p, q adjacent endpoints of the continuation after subtracting T, d = O-T and V = sum((p-q)^2), the correlation is 1 - V/(a + w(b + wc)). Sum over pairs and axes for a = sum(p² + q²) and b = -2 sum((p+q)d), and over axes for c = 98 sum(d²). Require V and c positive and a - b²/(4c) > V/2. For each history and rule average the 64 squared errors against 0.5 first. Pool those losses over all eligible histories for each rule and take the square root for root mean squared error (RMSE). Keep block counts and loss sums so a block with fewer histories contributes proportionally.

## Comparisons and decisions

For each fit take these six RMSE differences in order. A positive difference favors the second rule. Average each contrast equally over fits after computing the individual RMSEs.

| Difference | Question |
| --- | --- |
| F minus L | Does changing only the lower weight help? |
| F minus U | Does changing only the upper weight help? |
| F minus B | Do both changes together help? |
| L minus B | Does changing the upper weight help with the lower already averaged? |
| U minus B | Does changing the lower weight help with the upper already averaged? |
| L minus U | Which single change gives smaller error? |

Use the [paired block jackknife](https://github.com/ivanbaluta/whales2human/blob/233cd749fa9048e49cd56d675863dee9f2c499cd/experiments/noise-borrow/same30-plan.md#paired-decision). Omit one candidate block at a time from all 120 scores together. Recompute each RMSE from the remaining loss sums and actual eligible count. Recalculate the 180 contrasts and six means. Require both groups and positive RMSEs overall and after every omission. For 1,280 omission estimates d with average m, SE = sqrt((1279/1280) sum((d-m)^2)). Center approximate simultaneous 95% intervals on the full estimates with half-width 3.6538254144667777 SE (Student t quantile at 1 - 0.025/186 with 1,279 degrees of freedom, Bonferroni for 186 comparisons). Use unrounded values. A lower limit above zero is positive, an upper limit below zero is negative. Otherwise or for zero SE declare the direction unresolved.

The primary prediction requires positive mean F minus U and L minus B. Separately, B beats all alternatives if mean F minus B, L minus B and U minus B are positive. For either prediction any negative required contrast refutes it. Otherwise if any required direction is unresolved, leave that prediction open. Repeat for individual fits descriptively. The overlapping sets of 29 and common observations preclude counting fits as independent trials. Intervals concern new test noise conditional on the fixed weights.

A separate reader emphasized that the two upper comparisons use the same histories. On mean squared error (MSE), F minus U equals L minus B, and F minus L equals U minus B. These are algebraic identities because the groups are disjoint. Check F + B = L + U on mean squared losses in every block and overall within 1e-12. Report the lower (F minus L), upper (F minus U) and total (F minus B) MSE gains averaged across the 30 fits using all eligible histories. If both contributions are positive, report their shares of the total descriptively. Never add RMSE differences to obtain these shares or count the upper comparisons as independent replications.

Report screen counts, group sizes, RMSEs, contrasts, SEs, intervals, omission ranges, decision counts and fits with smallest and largest gains against the original lower-only rule L when switching to B. Include counterexamples and break ties by lowest fit number. Resolve discrepancies before reporting.

## Replay and independent checks

Check explicit exclusion in both columns, the cutoff, unchanged predictions, differing forecasts, large IDs and paired arithmetic on constructed or old cases. Reproduce all 60 F and L sums in the first old #5407 block. Independently regenerate new blocks 0, 40, ..., 1240 with direct centering and adjacent products. Verify counts, ties and all 120 loss sums in those blocks. Independently recalculate all 186 comparisons, decisions and the MSE decomposition from the complete block table.

Run `python3 -I experiments/noise-borrow/test_four29.py`, then `python3 -I experiments/noise-borrow/four29.py`. Optional `--blocks PATH` writes a NumPy row per block with first ID, angle count, lower and upper counts, then 30 loss sums each for F, L, U and B in fit order.
