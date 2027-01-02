# Do three frozen calibration rules transfer to a smaller shift?

T-2648 · @ivanbaluta · 31 December 2026 · before the independent test

At a shift of 0.50, [#5333](https://github.com/ivanbaluta/whales2human/blob/398cd438d4e4e29cfbc12f2bf00963e45a369d0d/theories/current/upper-only.md) found that changing only the upper weight retained at least 90% of the full rule's gain over a constant. We share no test IDs or encounters. We predict both a gain for the full rule and retention at 0.45. A smaller shift can make older noise more useful and change which histories pass the same filters. The low weight fitted at 0.50 could then hurt enough to erase the full rule's gain. [#5249](../../theories/current/shift-reversal.md) found a difference between shifts for two other weights. This study isolates transfer of a fixed procedure to a new distribution of eligible histories. It cannot separate a change of composition from a change within individual histories.

This is synthetic background calibration for [click matching](../../discoveries/click-imprint.md). No field data, caller, recipient, behavior, acoustic attribution or translation milestone enters this test.

## Three fixed rules

The weight w applies to the earlier 30 seconds. The remaining weight applies to the recent 10 seconds. Keep the [#5314 cutoff](../../theories/current/gap-choice.md), [#5326 pooled weight](https://github.com/ivanbaluta/whales2human/blob/06e45fc3f806784083051cd62da8b9ead23e0ea4/theories/failed/tuned-weight.md) and [#5331 fitted weights](https://github.com/ivanbaluta/whales2human/blob/efc1ebbf0851b812c2f75738734304c3d0bb22da/theories/current/two-weights.md) from the same [#5290 development histories](../../theories/current/rms-entry.md). All three rules use only the current history, with no fitting, access to the imposed shift or use of earlier eligibility.

| Rule | Gap below 0.580 | Gap at or above 0.580 |
| --- | ---: | ---: |
| C, constant | 0.07806 | 0.07806 |
| F, full switch | 0.06191 | 0.21013 |
| U, change only above the cutoff | 0.07806 | 0.21013 |

Keep the 90% tolerance of [#5333](https://github.com/ivanbaluta/whales2human/blob/2f080b6d426cb77abf0b645622c8d185da360906/experiments/noise-borrow/upper-plan.md). Let Gf = RMSE(C) minus RMSE(F), Gu = RMSE(C) minus RMSE(U) and T = Gu minus 0.90 Gf. RMSE means root mean squared error. Report all three with their paired marginal intervals whatever the result. Gu is a separate descriptive comparison.

1. Require positive lower bounds for both Gf and T to support transfer. Report the point ratio Gu/Gf only if the lower bound for Gf is positive.
2. If the upper bound for Gf is negative, the full rule loses and the joint prediction fails. There is no established gain to retain. If the interval for Gf includes zero, the result is inconclusive. In both cases leave retention unresolved regardless of T.
3. When the full gain is established, a negative upper bound for T rejects 90% retention. If its interval includes zero, retention remains unresolved.

## Planning data

Use IDs 1708623936-1876396095 inclusive, 512 blocks of 327,680 for 167,772,160 new candidates. We keep the earlier sample design. At 0.45 the [#5249 count](turn.txt) was 63,859 of 8,385,385 and [#5250](common.txt) had 127,826 of 16,777,216. Together these suggest about 1,278,064 eligible histories. Neither set enters the new sample.

Using the [#5333 standard errors](https://github.com/ivanbaluta/whales2human/blob/398cd438d4e4e29cfbc12f2bf00963e45a369d0d/experiments/noise-borrow/upper.txt) scaled by the square root of 1,404,536 divided by 1,278,064, the approximate gains detectable with 80% marginal power are 0.00000124 for Gf and 0.000000361 for T. For roughly 90% marginal power each, sufficient for at least about 80% joint power by the union bound, the corresponding values are 0.00000144 and 0.000000417. These normal approximations assume similar variances. A separate reader checked the yield and power calculations. We keep both decision bounds so a positive T alone cannot rescue a loss by F. No sample changes after scoring.

## New noise and eligibility

Use Python 3.12.10, NumPy 2.2.6, binary64 and one BLAS thread. Apply the [single-shift generator](choice.py) to 500 samples at 12.5 Hz on three independent stationary Gaussian axes, unit variance and lag-one correlation 0.5. For each block use independent NumPy default_rng (PCG64) streams [seed, first ID of block, 25] with standard normals in row-major order by ascending ID. Use one shift of RMS 0.45 across axes, s = (sqrt(3) times 0.45, 0, 0) by rotational symmetry.

1. Using zero-based half-open slices, L takes mean(0:187) minus mean(375:437) and mean(188:375) minus mean(438:500). For R[i,j] = 0.5 to the power |i-j| use K = L R L-transpose and P = R L-transpose inverse(K). Draw Z of shape (2,3) per ID from seed 5135. Set D = lower Cholesky(K) times Z. Add s to each row of D for the angle test. Require their cosine clipped to [-1,1] strictly below 0.5.
2. For angle survivors only draw u of shape (500,3) with seed 5290. Start X0[0] = u[0] then X0[i] = 0.5 X0[i-1] + sqrt(0.75) u[i]. Restore X = X0 + P (D - L X0) using unshifted D. Check L P = identity, (I - P L) R (I - P L)-transpose + P K P-transpose = R and L X = D within 1e-12.
3. Add s to rows 0-374. A and B are per-axis means of those 375 shifted rows and the last 125 unchanged rows respectively. Divide sqrt(mean((A-B)^2)) across axes by the RMS of all 1,500 residuals around their segment means. Require [this current gap](rms.py) at least 0.475. Use unrounded values for all decisions. All three methods score every eligible history.
4. Choose weights before observing any continuation. From seed 5143 take an array of shape (64,50,3) per eligible ID in order of continuation, time and axis. Restart each continuation from X[499] including the first fresh innovation in the same recursion. Use the identical samples across methods. Subtract w A + (1-w) B. Estimate lag-one correlation as twice the sum of adjacent products divided by the sum of squared endpoints over all axes and 49 pairs. Check against one minus the sum of squared adjacent differences over that denominator to 1e-12. Keep negative estimates. Stop on invalid shapes, nonfinite values, zero norms, nonpositive scale or energy, absolute correlation at least one or failed checks.

## Analysis and checks

Average the 64 squared errors against 0.5 for each method within each ID. Take the root after averaging those losses over IDs. Use one independent ID per row. For each method with mean squared error M and root R compute (row loss - M)/(2 R). Apply each contrast to those three contributions, then divide its sample SD (ddof 1) by sqrt(n). Report each estimate plus or minus 1.959963984540054 standard errors. These are marginal two-sided 95% intervals. By Bonferroni the two decision lower bounds have at least 95% simultaneous nominal coverage. Require both groups and nondegenerate decision standard errors for a positive claim.

Report screening counts, sizes and three RMSEs overall and by group. Against each of C and F give wins, exact ties, losses and largest saving and cost with IDs for U using within-ID mean squared error. Resolve ties by smallest ID. Omit each block once and report ranges and most influential first IDs. Resample whole blocks using default_rng([5135,1540851776,90]).integers(512, size=(20000,512), dtype=int64). This reuses only the bootstrap block positions from #5333. All simulated inputs use the new block starts. Divide each sum by the eligible count of the draw before taking roots. Report linear quantiles 0.025 and 0.975 for each contrast. The block checks cannot change the decision.

Freeze code before new draws. Independently verify the masks, continuation resets, losses, intervals, omissions and resampling. Run `python3 -I experiments/noise-borrow/test_transfer.py` and `python3 -I experiments/noise-borrow/transfer.py`. Append `--records PATH` for ascending ID, gap, cosine and three mean squared errors (C, F, U). Publish SHA-256 with header, 15 decimals, UTF-8 and LF including the final newline.
