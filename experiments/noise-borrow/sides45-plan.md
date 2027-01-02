# Do the two weight changes offset each other in run 11?

T-2648 · @ivanbaluta · 31 December 2026 · before drawing new histories

[In #5360](https://github.com/ivanbaluta/whales2human/blob/c30848095813da5e6225b0d0cd53187e21f5c5a9/theories/current/shared-panel.md) the switch in run 22 beat its fitted constant and the result for run 11 was unresolved. We share the two fixed triples but no test histories or field encounters. Changing one weight at a time on fresh noise can distinguish two opposing effects in run 11 from a switch with little effect on either side. Compare the same changes in run 22. This concerns synthetic background calibration for [click matching](../../discoveries/click-imprint.md) only. There are no calls, recipients, behavior or translation milestones.

## Frozen rules and prior exposure

We have seen the two [earlier losses in #5351](https://github.com/ivanbaluta/whales2human/blob/51a25637929f933092463516d3e4a9516c93e5c9/theories/current/refit-runs.md) and the [shared test](https://github.com/ivanbaluta/whales2human/blob/c30848095813da5e6225b0d0cd53187e21f5c5a9/experiments/noise-borrow/same30.txt). We selected these two runs because both initially lost. For planning we also split their old #5351 losses at 0.580. In billionths of mean squared error (MSE), the old contributions below and at or above the cutoff were -315 and +148 for 11, and -63 and -173 for 22. These are exploratory. The old samples were separate. The new sample is common to both runs and all rules.

Use the [#5351 weights](https://github.com/ivanbaluta/whales2human/blob/61a16ddcbe032d37abad1de3b0d375dcf9f55116/experiments/noise-borrow/refits-fit.txt) verified against the [#5360 copy](https://github.com/ivanbaluta/whales2human/blob/233cd749fa9048e49cd56d675863dee9f2c499cd/experiments/noise-borrow/same30-fit.txt), SHA-256 `6e57be7011be337a972d7175bebb8e796c2a07064dd5ac04108f3fc3f133c0e6` with LF and final newline. Divide the following indices by 100000. Do not refit, change the [0.580 cutoff](../../theories/current/gap-choice.md) or use the other 28 triples.

| Run | Low | High | Constant |
| --- | ---: | ---: | ---: |
| 11 | 12487 | 30387 | 14180 |
| 22 | 13512 | 28204 | 14413 |

Each weight w applies to the older 30 seconds, with 1-w on the latest 10 seconds. C always uses that run's constant. L uses Low below the cutoff and the constant otherwise. H uses High at or above the cutoff and the constant otherwise. U uses both fitted weights. Use unrounded gaps. Decide from the history before generating the next four seconds. All rules score every eligible history.

## What could this study detect?

Use 1,280 consecutive blocks of 327,680 candidates, 64-bit IDs 3438774336-3858204735 inclusive. No earlier ID enters the estimate. At the [#5360 yield](https://github.com/ivanbaluta/whales2human/blob/c30848095813da5e6225b0d0cd53187e21f5c5a9/theories/current/shared-panel.md) expect 3,189,253 eligible histories. No extension after scoring.

For planning only, take each old #5351 history's mean squared loss for C minus that for U, setting the difference to zero outside the relevant group. Divide the sample standard deviation (ddof 1) by the square root of the expected new count. Assuming similar variation, the projected standard errors (SE) in billionths of MSE are 13.0 and 38.7 for the lower and upper contributions in 11 and 6.9 and 30.7 for 22. With the simultaneous multiplier below, a normal approximation gives 80% power for individual effects near 48, 141, 25 and 112 billionths respectively (3.654 SE). A small net effect may stay unresolved even if its components are clear. A separate reader checked these scenarios and the need to preserve pairing for the direct comparison between runs.

## New noise and eligibility

Use Python 3.12.10, NumPy 2.2.6, binary64 and one BLAS thread. Apply the 0.45 column of the [conditional generator](near.py) to 500 samples at 12.5 Hz on three independent stationary Gaussian axes, unit variance and lag-one correlation 0.5. For each block use independent NumPy default_rng (PCG64) streams [seed, first ID of block, 25] with standard normals in row-major order by ascending ID. Use one shift of RMS 0.45 across axes, s = (sqrt(3) times 0.45, 0, 0) by rotational symmetry.

1. Using zero-based half-open slices, L takes mean(0:187) minus mean(375:437) and mean(188:375) minus mean(438:500). For R[i,j] = 0.5 to the power |i-j| use K = L R L-transpose and P = R L-transpose inverse(K). Draw Z of shape (2,3) per ID from seed 5135. Set D = lower Cholesky(K) times Z. Add s to each row of D for the angle test. Require their cosine clipped to [-1,1] strictly below 0.5.
2. For angle survivors only draw u of shape (500,3) with seed 5290. Start X0[0] = u[0] then X0[i] = 0.5 X0[i-1] + sqrt(0.75) u[i]. Restore X = X0 + P (D - L X0) using unshifted D. Check L P = identity, (I - P L) R (I - P L)-transpose + P K P-transpose = R and L X = D within 1e-12.
3. Add s to rows 0-374. A and B are per-axis means of those 375 shifted rows and the last 125 unchanged rows respectively. Divide sqrt(mean((A-B)^2)) across axes by the RMS of all 1,500 residuals around their segment means. Require [this current gap](rms.py) at least 0.475. Use unrounded values for all decisions. Both methods score every eligible history.
4. For each ID choose all weights for both runs before observing any continuation. From seed 5143 take an array of shape (64,50,3) per eligible ID in order of continuation, time and axis. Restart each continuation from X[499] including the first fresh innovation in the same recursion. Use the identical samples across methods. Subtract w A + (1-w) B. Estimate lag-one correlation as twice the sum of adjacent products divided by the sum of squared endpoints over all axes and 49 pairs. Use the equivalent expression below and check it against the direct estimate at the pooled weight of run 11. Use tolerance 1e-12. Keep negative estimates. Stop on invalid shapes, nonfinite values, zero norms, nonpositive scale or energy, absolute correlation at least one or failed checks.

Use the [#5326 quadratic](tune.py) for speed. With p, q adjacent endpoints of the continuation after subtracting B, d = A-B and V = sum((p-q)^2), the correlation is 1 - V/(a + w(b + wc)). Sum over pairs and axes for a = sum(p² + q²) and b = -2 sum((p+q)d), and over axes for c = 98 sum(d²). Require V and c positive and a - b²/(4c) > V/2. For each history and rule average the 64 squared errors against 0.5 first. Pool those losses over all eligible histories for each rule. Keep block counts and loss sums so a block with fewer histories contributes proportionally.

## Contributions and decision

Let L_j denote MSE(C) minus MSE(L) in run j. Similarly H_j is MSE(C) minus MSE(H) and D_j is MSE(C) minus MSE(U). For each quantity divide by the total eligible count N, including histories where the rules agree. L_j and H_j are contributions to the full-sample difference. Their sum must equal D_j because the weights change on disjoint groups. Check agreement on the unaffected side and additivity of mean losses in each block and overall within 1e-12. Report MSE for all eight rules. Do not add differences of root mean squared errors.

Estimate ten contrasts, in order. Take L, H, D for 11 then for 22. Then take the three paired differences in these gains (22 minus 11), called delta L, delta H and delta D. Finally compute delta L minus delta H to compare the two signed contributions to the difference in gains. Each comparison uses the appropriate constant for each run. The differences between gains do not compare the absolute errors of the switches.

Use the [#5360 paired block jackknife](https://github.com/ivanbaluta/whales2human/blob/233cd749fa9048e49cd56d675863dee9f2c499cd/experiments/noise-borrow/same30-plan.md#paired-decision). Drop the same block from every estimate and recompute with actual remaining counts. For the 1,280 omission values d and their mean m, SE = sqrt((1279/1280) sum((d-m)^2)). Require both groups overall and after every omission. Keep a zero SE unresolved. Center approximate simultaneous 95% intervals on the full estimates with half-width 2.8119135814648994 SE (Student t quantile at 1 - 0.025/10 with 1,279 degrees of freedom, Bonferroni across all ten). Declare positive only if the lower bound exceeds zero, negative only if the upper bound is below zero, otherwise unresolved. Decisions precede rounding.

The primary prediction is that changing the lower weight hurts run 11 and changing the upper weight helps it. Require L_11 negative and H_11 positive under that interval rule. A clearly positive L_11 or clearly negative H_11 refutes this direction. Otherwise the result is unresolved. Judge run 22 and the between-run contrasts individually under the same interval rule. Neither a similar net score nor a larger point estimate alone establishes the mechanism.

Report both screen counts, group counts, all estimates, SEs, intervals and omission ranges. For each run give the blocks with smallest and largest D_j, using the lowest starting ID on ties. They illustrate variation, not extra tests. Independently regenerate blocks with zero-based indices 0, 40, ..., 1240 and compare counts and all eight loss sums. Recompute the ten decisions from the complete block table. Stop on invalid data, missing groups or a failed check and resolve any disagreement before reporting.

## Replay

Use `python3 -I experiments/noise-borrow/test_sides45.py` on old fixtures, including ties and cases that must differ. Check the first earlier test block of each selected run against #5351. Run `python3 -I experiments/noise-borrow/sides45.py`. Optional `--blocks PATH` writes one NumPy row per block with first ID, angle count, low and high counts, then loss sums for C, L, H, U in run 11 and the same four for run 22.
