# Can the current RMS gap alone pick a better weight than either constant?

T-2648 · @ivanbaluta · 31 December 2026 · before the independent test

[The matched comparison in #5293](https://github.com/ivanbaluta/whales2human/blob/e8fb013a1203c0b5c5f541a5e6f24e5feeba33d3/theories/current/matched-gap.md) favored dropping older noise in a narrow overlap. In the broader [#5244 test](../../theories/failed/drop-test.md), keeping some older noise helped. No field encounters or test histories are shared. If the current gap carries useful information about which weight to use, one frozen switch should beat **both** constants over the entire eligible sample. If one weight usually suffices, tuning a switch on old examples can create an apparent gain that fails to transfer.

This tests a noise calibration step related to [click matching](../../discoveries/click-imprint.md). No recordings, caller, listener, behavior, date split or translation milestone enter the experiment.

## Development only

Recount the [#5290 table](https://github.com/ivanbaluta/whales2human/blob/d59842ed577a2a8460820f5e7a12b1273e5b28ad/theories/current/rms-entry.md#replay) with its published SHA-256. Use all 140,206 rows and only the current gap g50, cosine c50 and zero and fixed estimates. The old study screened both shifts, but its second angle screen removed no additional eligible rows. No threshold is selected from #5293's matched outcomes.

For t = k/1000 with k from 500 through 650 in steps of 5, take the zero estimate for g50 < t and the fixed estimate otherwise. Rank by root mean squared error (RMSE) against 0.5 over all rows, breaking ties by smaller t. The minimum of these 31 exploratory scores was 0.07181395 at **0.580**. The runner-up at 0.550 had 0.07181595. The two constant scores were 0.07186361 and 0.07218256. Do not treat the selected cutoff or development gains as validated.

Use 134,217,728 untouched candidates, 512 blocks of 262,144, IDs 601327680-735545407 inclusive. At the previous yield of 140,206 in 16,777,216, expect 1,121,648 eligible histories. With the paired standard deviations below (0.0067164 and 0.0178781 in development), a normal approximation at 80% power gives detectable gains of about 0.00001955 and 0.00005204 for each comparison separately. Even half the smaller pilot gain is about 0.00002483. Selection can inflate both gains. Fix the size regardless of yield or score.

## Generate and qualify once

Use Python 3.12.10, NumPy 2.2.6, binary64 and one BLAS thread. Each independent history consists of 500 samples on three independent stationary Gaussian axes at 12.5 Hz, unit variance and lag-one correlation 0.5. Apply only the shift of 0.50. Its vector s = (sqrt(3) times 0.50, 0, 0) has RMS 0.50 across axes. Rotating all samples and the shift together preserves the filters and losses, so by isotropy the direction can be fixed.

Use the [conditional draw from #5293](https://github.com/ivanbaluta/whales2human/blob/6283277b64c166b2becd4813a146c930f11477c8/experiments/noise-borrow/near-plan.md#simulate-both-views-and-filter-before-matching) with a single angle and no matching. For each block start separate NumPy default_rng (PCG64) streams [seed, first ID of block, 25]. Draw standard normals in row-major order by increasing ID.

1. L has two rows that take differences of means. With zero-based half-open slices, use mean(0:187) minus mean(375:437), then mean(188:375) minus mean(438:500). Let R[i,j] = 0.5 to the power |i-j|, K = L R L-transpose and P = R L-transpose inverse(K). With seed 5135, draw Z of shape (2,3) per ID and set D = lower Cholesky(K) times Z.
2. Add s to both rows of D. Keep their cosine clipped to [-1,1] strictly below 0.5 (angle over 60 degrees). For these IDs only, use seed 5290 and u of shape (500,3). Start X0[0] = u[0], then X0[i] = 0.5 X0[i-1] + sqrt(0.75) u[i]. Restore X = X0 + P (D - L X0) using unshifted D. Check L P = identity, (I - P L) R (I - P L)-transpose + P K P-transpose = R and L X = D to 1e-12.
3. Add s to rows 0-374 of X. Take the per-axis means A of the first 375 shifted rows and B of the unchanged last 125. Use every sample here. Divide sqrt(mean((A-B)^2)) across axes by the RMS of all 1,500 residuals from the respective segment means. Keep [this current gap](rms.py) at least 0.475. Use unrounded values for all decisions. The angle and lower gap cutoff define the same study population for all methods. No alternative shift, group label or pairing.
4. Before the next four seconds, use **zero** weight on A below 0.580 and **0.24691** at or above it. The switch sees only the gap. Compare with always zero and always 0.24691. No abstention on eligible histories. With seed 5143 draw a (50,3) array per eligible history and continue the same recursion from the restored final sample including the first fresh innovation. All three methods use the same continuation.
5. Subtract w A + (1-w) B from the continuation. [Estimate lag-one correlation](borrow.py) as twice the sum of adjacent products divided by the sum of squared endpoints across all axes and 49 adjacent pairs. Check against one minus the sum of squared adjacent differences divided by that denominator to 1e-12. Keep negative estimates. Stop on zero vector length, invalid dimensions, nonfinite values, nonpositive energy or scale, absolute correlation at least one or failed checks.

## Require two wins

For each method j let loss be squared error against 0.5, M_j the mean over all eligible IDs and R_j its square root. For each constant j report gain R_j minus R_switch. Use the paired delta method with one independent ID as the unit. For each ID compute (loss_j - M_j)/(2 R_j) minus (loss_switch - M_switch)/(2 R_switch). Divide the sample standard deviation of those values (ddof 1) by sqrt(n). Use gain plus or minus 2.241402727604947 standard errors, two two-sided 97.5% intervals targeting 95% simultaneous coverage by Bonferroni.

Both lower limits must exceed zero. A negative upper limit against either constant contradicts the prediction. Otherwise unresolved. A missing branch or degenerate standard error cannot support superiority. Do not refit, increase the sample or try another switch after scoring.

Report angle and eligibility counts, branch counts and both constant RMSEs in each branch. Show wins, ties and losses against each constant and the largest individual squared error saving and cost with IDs, breaking ties by smaller ID. As a control, report the root of the expected mean squared error when shuffling decisions across eligible IDs, equal to the square root of the mixture of the two constant MSEs in the observed selection proportions.

For sensitivity, omit each block once and report ranges and the most influential first ID per gain. Resample whole blocks 20,000 times with replacement, using default_rng([5135,601327680,90]).integers(512, size=(20000,512), dtype=int64). Keep all methods together. Divide each sum by the eligible count in that draw before taking roots. Report linear quantiles 1/80 and 79/80. These checks cannot replace the primary decision.

Commit code and tests separately before simulation. Test cases on both sides of the switch including a forced tie and a difference against each constant, then independently recount the results. From the root run `python3 -I experiments/noise-borrow/test_choice.py` and `python3 -I experiments/noise-borrow/choice.py`. Append `--records PATH` to save ascending ID, gap, cosine, weight, zero, fixed and selected estimates. Publish SHA-256 with a header, 15 decimals, UTF-8 and LF including the last line.
