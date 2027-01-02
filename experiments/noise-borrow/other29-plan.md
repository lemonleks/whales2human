# Does the mean of the other 29 lower weights improve calibration?

T-2648 · @ivanbaluta · 31 December 2026 · before drawing new histories

[In #5393](https://github.com/ivanbaluta/whales2human/blob/786f651746afd6716c5bf6f9cbfe6a6019943444/theories/current/midpoint-panel.md) a half step beat the simpler rule on average but left the comparison with the full switch open. We share those 30 fixed fits and the noise model but no test histories or field encounters. If the lower weights vary too much from fit to fit, using the other 29 may beat both the halfway and full adjustments on new histories. An individual lower weight may instead be closer to the best value, or a bias common to all fits may survive averaging.

This is a synthetic background calibration test for [click matching](../../discoveries/click-imprint.md). It measures error in estimating noise correlation. No acoustic cue, caller, recipient, behavior, recording or translation milestone enters this test.

## One change below the cutoff

Use all 30 rows of [this unchanged table](same30-fit.txt) from [#5351](https://github.com/ivanbaluta/whales2human/blob/61a16ddcbe032d37abad1de3b0d375dcf9f55116/experiments/noise-borrow/refits-fit.txt). The copies in [#5360](https://github.com/ivanbaluta/whales2human/blob/c30848095813da5e6225b0d0cd53187e21f5c5a9/theories/current/shared-panel.md), [#5389](https://github.com/ivanbaluta/whales2human/blob/cf8282de2abf5c8c44a35eb8a9d1b9c92d0e69ca/theories/current/upper-panel.md) and [#5393](https://github.com/ivanbaluta/whales2human/blob/ecb5ae7a5745e288a40b04f405bfd3d1dd6175e7/experiments/noise-borrow/same30-fit.txt) matched the original. Require SHA-256 `6e57be7011be337a972d7175bebb8e796c2a07064dd5ac04108f3fc3f133c0e6` with LF and final newline. We have seen those evaluations and the [test of fits 11 and 22](https://github.com/ivanbaluta/whales2human/blob/5ae0c8d959ae489085b8bbfa3c3f3ea9c17ddd6d/theories/current/weight-sides.md). They inform this proposal and the code checks only. Use no new fitting, ranking or threshold selection.

For fit i use its own integer indices k_low, k_pool and k_high. Set S to the sum of all 30 k_low values. The chosen weight w applies to the older 30 seconds and 1-w to the latest 10 seconds. Keep the [0.580 cutoff](../../theories/current/gap-choice.md).

| Rule | Gap below 0.580 | Gap at least 0.580 |
| --- | ---: | ---: |
| M, halfway | (k_pool + k_low) / 200000 | k_high / 100000 |
| A, other 29 | (S - k_low) / 2900000 | k_high / 100000 |
| F, full switch | k_low / 100000 | k_high / 100000 |

A excludes the current row exactly once. Give each remaining fit equal weight regardless of training counts. Average the lower weights before predicting and keep full precision. For example, S = 421128. At a gap of 0.500 fit 11 uses 0.133335 for M, 408641 / 2900000 for A and 0.12487 for F. At 0.580 all three use 0.30387. Keep ties in every score.

A separate reader highlighted a useful check. The average of the 30 new lower weights must equal that of F (0.140376). Each deviation from that average changes sign and shrinks by a factor of 29. The rules thus change the dispersion and ordering of weights, while keeping their average fixed. The overlapping sets of 29 and the shared test panel induce dependence across fits. This experiment conditions on these fits and makes no claim about a new round of training.

## What could this study detect?

Use 1,280 consecutive blocks of 327,680 candidates starting immediately after [#5393](https://github.com/ivanbaluta/whales2human/blob/ecb5ae7a5745e288a40b04f405bfd3d1dd6175e7/experiments/noise-borrow/mid30-plan.md). Use 64-bit IDs 4697065536-5116495935 inclusive. Pass the full first ID as a Python integer in every block seed. Expect about 3.19 million eligible histories at the prior yield. No extension after scoring.

For planning only, the [#5393 mean F minus M comparison](https://github.com/ivanbaluta/whales2human/blob/786f651746afd6716c5bf6f9cbfe6a6019943444/experiments/noise-borrow/mid30.txt) had standard error (SE) 0.018109 millionths of a correlation unit. If an individual mean contrast has similar precision here, a normal approximation gives about 80% power at 4.20 SE (0.0761 millionths) with the simultaneous multiplier below. A gain of 4.64 SE on both would give about 90% power for each and at least about 80% jointly by the union bound. Actual SEs may differ, especially because averaging changes the distribution of weights. The test concerns direction, without a claim of practical relevance.

## New noise and eligibility

Use Python 3.12.10, NumPy 2.2.6, binary64 and one BLAS thread. Apply the 0.45 column of the [conditional generator](near.py) to 500 samples at 12.5 Hz on three independent stationary Gaussian axes, unit variance and lag-one correlation 0.5. For each block use independent NumPy default_rng (PCG64) streams [seed, first ID of block, 25] with standard normals in row-major order by ascending ID. Use one shift of RMS 0.45 across axes, s = (sqrt(3) times 0.45, 0, 0) by rotational symmetry.

1. Using zero-based half-open slices, L takes mean(0:187) minus mean(375:437) and mean(188:375) minus mean(438:500). For R[i,j] = 0.5 to the power |i-j| use K = L R L-transpose and P = R L-transpose inverse(K). Draw Z of shape (2,3) per ID from seed 5135. Set D = lower Cholesky(K) times Z. Add s to each row of D for the angle test. Require their cosine clipped to [-1,1] strictly below 0.5.
2. For angle survivors only draw u of shape (500,3) with seed 5290. Start X0[0] = u[0] then X0[i] = 0.5 X0[i-1] + sqrt(0.75) u[i]. Restore X = X0 + P (D - L X0) using unshifted D. Check L P = identity, (I - P L) R (I - P L)-transpose + P K P-transpose = R and L X = D within 1e-12.
3. Add s to rows 0-374. O and B are per-axis means of those 375 shifted rows and the last 125 unchanged rows respectively. Divide sqrt(mean((O-B)^2)) across axes by the RMS of all 1,500 residuals around their segment means. Require [this current gap](rms.py) at least 0.475. Use unrounded values for all decisions. All methods score every eligible history.
4. For each ID choose all weights for all 30 runs before observing any continuation. From seed 5143 take an array of shape (64,50,3) per eligible ID in order of continuation, time and axis. Restart each continuation from X[499] including the first fresh innovation in the same recursion. Use the identical samples across methods. Subtract w O + (1-w) B. Estimate lag-one correlation as twice the sum of adjacent products divided by the sum of squared endpoints over all axes and 49 pairs. Use the equivalent expression below and check it against the direct estimate at the chosen M weight of run 1. Use tolerance 1e-12. Keep negative estimates. Stop on invalid shapes, nonfinite values, zero norms, nonpositive scale or energy, absolute correlation at least one or failed checks.

Use the [#5326 quadratic](tune.py) for speed. With p, q adjacent endpoints of the continuation after subtracting B, d = O-B and V = sum((p-q)^2), the correlation is 1 - V/(a + w(b + wc)). Sum over pairs and axes for a = sum(p² + q²) and b = -2 sum((p+q)d), and over axes for c = 98 sum(d²). Require V and c positive and a - b²/(4c) > V/2. For each history and rule average the 64 squared errors against 0.5 first. Pool those losses over all eligible histories for each rule and take the square root for root mean squared error (RMSE). Keep block counts and loss sums so a block with fewer histories contributes proportionally.

## Two paired contrasts

For each fit take M minus A and F minus A in RMSE units. A positive difference favors A. Take each arithmetic mean over the 30 fits after computing the individual RMSEs. Each fit gets equal weight. The question is whether the mean error of A is below the mean for each alternative. There is no requirement to beat both in every fit.

Use the [paired block jackknife](https://github.com/ivanbaluta/whales2human/blob/233cd749fa9048e49cd56d675863dee9f2c499cd/experiments/noise-borrow/same30-plan.md#paired-decision). Omit one candidate block at a time from all 90 scores together. Recompute every RMSE using the remaining loss sums and actual remaining eligible count. Recalculate the 60 contrasts and two means. Require both groups and positive RMSEs overall and after every omission. For 1,280 omission estimates d with average m, SE = sqrt((1279/1280) sum((d-m)^2)). Center approximate simultaneous 95% intervals on the full estimates with half-width 3.3585955362650326 SE (Student t quantile at 1 - 0.025/62 with 1,279 degrees of freedom, Bonferroni over 62 comparisons). Use unrounded numbers. A lower limit above zero is positive, an upper limit below zero is negative. Otherwise or with zero SE declare the direction unresolved.

Both mean contrasts must be positive to support the primary prediction. Either negative refutes it. Otherwise the prediction remains unresolved. Apply this same rule separately to each fit for description. Do not treat the 30 outcomes as independent trials. Report both screens, group counts, all three RMSEs, estimates, SEs, intervals, omission ranges, decision counts and the fits with smallest and largest gains against each rule. Break ties by lowest fit number. Keep counterexamples. Stop on failed checks and resolve disagreements before reporting.

## Replay and independent checks

Test direct exclusion, no self-influence, ties at 0.580, differing predictions below it, screening, input integrity, large IDs and paired arithmetic on old or constructed cases. Reproduce all 30 M and 30 F loss sums in the first old #5393 block. Independently regenerate new blocks 0, 40, ..., 1240 with direct centering and adjacent products. Compare counts and all 90 loss sums there. Use all 1,280 blocks for an independent recalculation of the 62 contrasts, intervals and decisions.

Run `python3 -I experiments/noise-borrow/test_other29.py`, then `python3 -I experiments/noise-borrow/other29.py`. Optional `--blocks PATH` saves first ID, angle count, lower and upper counts and 30 loss sums each for M, A and F in fit order, one NumPy row per block.
