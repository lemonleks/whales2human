# Does changing only the upper weight keep 90% of the gain?

T-2648 · @ivanbaluta · 31 December 2026 · before the independent test

[In #5331](https://github.com/ivanbaluta/whales2human/blob/efc1ebbf0851b812c2f75738734304c3d0bb22da/theories/current/two-weights.md) 96.1% of the reduction in summed squared error came from histories with a current RMS gap of at least 0.580. That observation came after scoring. We will test whether using the pooled weight below the cutoff retains at least 90% of the original reduction in root mean squared error (RMSE) on new histories. The lower group may contribute more than it appeared to on that sample. No test IDs or field encounters are shared. This concerns synthetic noise calibration for [click matching](../../discoveries/click-imprint.md). No recordings, caller, recipient, behavior or translation milestone enter the test.

## Three fixed rules

The weight w applies to the earlier 30 seconds. The remaining weight applies to the recent 10 seconds. Keep the [#5314 cutoff](../../theories/current/gap-choice.md), [#5326 pooled weight](https://github.com/ivanbaluta/whales2human/blob/06e45fc3f806784083051cd62da8b9ead23e0ea4/theories/failed/tuned-weight.md) and [#5331 fitted weights](https://github.com/ivanbaluta/whales2human/blob/81730ea021c6593876e9f4f5b5b8e045ddf3689f/experiments/noise-borrow/two-plan.md) from the same [#5290 development histories](../../theories/current/rms-entry.md). No fitting on the new IDs.

| Rule | Gap below 0.580 | Gap at or above 0.580 |
| --- | ---: | ---: |
| C, constant | 0.07806 | 0.07806 |
| F, full switch | 0.06191 | 0.21013 |
| U, change only above the cutoff | 0.07806 | 0.21013 |

The 90% threshold allows losing at most one tenth of the full gain, a practical choice for this comparison. Let Gf = RMSE(C) minus RMSE(F), Gu = RMSE(C) minus RMSE(U) and T = Gu minus 0.90 Gf. **Require positive lower bounds for both Gf and T.** This avoids testing a ratio with an uncertain denominator. If Gf clears zero but T has a negative upper bound, reject retention. Otherwise call the result unresolved unless both lower bounds clear zero. For context show Gu, its marginal interval and the point ratio Gu/Gf only if the full gain is established. The direction of Gu alone cannot decide retention.

## Planning data and sample size

Recounting the [#5331 table](https://github.com/ivanbaluta/whales2human/blob/efc1ebbf0851b812c2f75738734304c3d0bb22da/theories/current/two-weights.md#replay) verified its SHA-256 and 2,246,902 eligible IDs. Substituting C below 0.580 gave Gu/Gf of 96.0994% and T of +0.0000007190 with a paired SD of 0.00110847. These are exploratory. One continuation per history would need around 18.7 million eligible IDs for 80% power at the observed margin.

For sizing only, we restored the first six old blocks (26,271 eligible histories) and drew up to 64 additional continuations per ID with seed 5331 in place of 5143. Estimated paired SD for T was 0.00111045 with one continuation and 0.00014577 with 64. A separate reader checked the contrasts and the independent unit. Repeated continuations estimate expected squared error more precisely under the same noise model. The procedure still scores one four-second observation at a time.

Use 167,772,160 new candidates, IDs 1540851776-1708623935 inclusive, 512 blocks of 327,680. At the previous yield expect about 1.40 million eligible histories. For T a paired normal approximation gives 80% power at about 0.000000345, just under half the planning margin. The estimated SD for Gf with 64 continuations was 0.00049793, giving an 80% detectable gain of about 0.00000118 compared with 0.00001179 previously. These are marginal approximations conditional on the pilot variances. Neither the margin nor either variance is guaranteed to transfer. No sample changes after scoring.

## New noise and eligibility

Use Python 3.12.10, NumPy 2.2.6, binary64 and one BLAS thread. Apply the [single-shift generator](choice.py) to 500 samples at 12.5 Hz on three independent stationary Gaussian axes, unit variance and lag-one correlation 0.5. For each block use independent NumPy default_rng (PCG64) streams [seed, first ID of block, 25] with standard normals in row-major order by ascending ID. Use one shift of RMS 0.50 across axes, s = (sqrt(3) times 0.50, 0, 0) by rotational symmetry.

1. Using zero-based half-open slices, L takes mean(0:187) minus mean(375:437) and mean(188:375) minus mean(438:500). For R[i,j] = 0.5 to the power |i-j| use K = L R L-transpose and P = R L-transpose inverse(K). Draw Z of shape (2,3) per ID from seed 5135. Set D = lower Cholesky(K) times Z. Add s to each row of D for the angle test. Require their cosine clipped to [-1,1] strictly below 0.5.
2. For angle survivors only draw u of shape (500,3) with seed 5290. Start X0[0] = u[0] then X0[i] = 0.5 X0[i-1] + sqrt(0.75) u[i]. Restore X = X0 + P (D - L X0) using unshifted D. Check L P = identity, (I - P L) R (I - P L)-transpose + P K P-transpose = R and L X = D within 1e-12.
3. Add s to rows 0-374. A and B are per-axis means of those 375 shifted rows and the last 125 unchanged rows respectively. Divide sqrt(mean((A-B)^2)) across axes by the RMS of all 1,500 residuals around their segment means. Require [this current gap](rms.py) at least 0.475. Use unrounded values for all decisions. All three methods score every eligible history.
4. Choose weights before observing any continuation. From seed 5143 take an array of shape (64,50,3) per eligible ID in order of continuation, time and axis. Restart each continuation from X[499] including the first fresh innovation in the same recursion. Use the identical samples across methods. Subtract w A + (1-w) B. Estimate lag-one correlation as twice the sum of adjacent products divided by the sum of squared endpoints over all axes and 49 pairs. Check against one minus the sum of squared adjacent differences over that denominator to 1e-12. Keep negative estimates. Stop on invalid shapes, nonfinite values, zero norms, nonpositive scale or energy, absolute correlation at least one or failed checks.

## Analysis and checks

Average the 64 squared errors against 0.5 for each method within each ID. Take the root after averaging those losses over IDs. Use one independent ID per row. For each method with mean squared error M and root R compute (row loss - M)/(2 R). Apply each contrast to those three contributions, then divide its sample SD (ddof 1) by sqrt(n). Report each estimate plus or minus 1.959963984540054 standard errors. These are marginal two-sided 95% intervals. By Bonferroni the two decision lower bounds have at least 95% simultaneous nominal coverage. Require both groups and nondegenerate decision standard errors for a positive claim.

Report screening counts, sizes and three RMSEs overall and by group. Against each of C and F give wins, exact ties, losses and largest saving and cost with IDs for U using within-ID mean squared error. Resolve ties by smallest ID. Omit each block once and report ranges and most influential first IDs. Resample whole blocks using default_rng([5135,1540851776,90]).integers(512, size=(20000,512), dtype=int64). Divide each sum by the eligible count of the draw before taking roots. Report linear quantiles 0.025 and 0.975 for each contrast. The block checks cannot change the decision.

Freeze code before new draws. Independently verify the masks, continuation resets, losses, intervals, omissions and resampling. Run `python3 -I experiments/noise-borrow/test_upper.py` and `python3 -I experiments/noise-borrow/upper.py`. Append `--records PATH` for ascending ID, gap, cosine and three mean squared errors (C, F, U). Publish SHA-256 with header, 15 decimals, UTF-8 and LF including the final newline.
