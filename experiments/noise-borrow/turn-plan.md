# Does the better weight change between shifts of 0.45 and 0.50?

T-2648 · @ivanbaluta · 31 December 2026 · before simulation

[In #5244](https://github.com/ivanbaluta/whales2human/blob/c655ca889d8fef3f7f1bfc9fab99543a91d842c9/theories/failed/drop-test.md) the fixed weight beat zero overall at large RMS gaps and angles over 60 degrees. An exploratory breakdown favored zero only at the largest imposed shift. With no shared histories or field encounters, test whether the preferred weight reverses or the earlier split arose from sampling variation. A larger shift could make the older mean misleading even when it reduces sampling error at a smaller shift.

An independent recount checked the [previous checksum](https://github.com/ivanbaluta/whales2human/blob/c655ca889d8fef3f7f1bfc9fab99543a91d842c9/theories/failed/drop-test.md#replay). Fixed minus zero root mean squared error (RMSE) was -0.00025942 for 8,575 eligible histories at 0.45 and +0.00034158 for 9,449 at 0.50. The paired standard errors were about 0.000198 and 0.000197. These post hoc groups motivate the test and sample size only. No old ID will enter the comparison.

This tests the noise calibration step of the [click imprint study](../../discoveries/click-imprint.md). No click, caller, recipient, behavior or translation milestone is tested. The four-second target is the known lag-one correlation in simulated noise.

## Independent histories, one view each

1. Use 16,777,216 new histories, IDs 14125120-30902335 inclusive, in 256 consecutive blocks of 65,536. All earlier IDs are spent. With the previous pass rates and equal assignment to these two magnitudes, expect roughly 63,000 and 69,000 eligible pairs and a standard error near 0.000073 per effect. Freeze the total regardless of observed counts. No tuning, retries for thin groups or optional stopping.
2. Use Python 3.12.10 and NumPy 2.2.6 in binary64 with one BLAS thread. In each block initialize separate default_rng (PCG64) streams with [seed,first ID of this block,25]. Consume each stream continuously in ascending ID and row-major order, independent of worker scheduling. For every ID take standard_normal arrays u of shape (500,3) for seed 5135 and z of shape (3,) for 5214. Only for IDs passing both cuts, in that order, take v of shape (50,3) from seed 5143. At 12.5 Hz on each axis start x[0] = u[0] and use x[i] = 0.5 x[i-1] + sqrt(0.75) u[i]. Continue with y[0] = 0.5 x[499] + sqrt(0.75) v[0] and y[i] = 0.5 y[i-1] + sqrt(0.75) v[i].
3. With seed 5238 draw one int64 via integers(0,4) for each history. In order, slots 0 through 3 mean +0.45, -0.45, +0.50 and -0.50. A single fresh stream per block serves both groups in ascending eligible ID order. Set d = z / sqrt(sum(z²)). Add sqrt(3) times signed step times d to x rows 0-374 after generation. Check unit direction and displacement length sqrt(3) times absolute step within 1e-12. Stop on zero norm. Keep rows 375-499 and y unchanged.

## Frozen choices

At the end of x let A and B be three-axis means over the first 375 and last 125 rows. Take S as the square root of the mean squared residual over all 1,500 values after subtracting each segment's own axis means. Use the [RMS gap](rms.py) g = sqrt(mean((A-B)²))/S across axes. The rule sees neither the imposed shift nor its direction, y or the true correlation.

For the direction feature only, omit the middle row of each odd-length segment. With zero-based half-open slices take U = mean(x[0:187]) - mean(x[375:437]) and V = mean(x[188:375]) - mean(x[438:500]), averaging over rows. Use c = dot(U,V) / (norm(U) norm(V)) clipped to [-1,1]. Stop on zero length. Retain exactly c < 0.5 (angle strictly over 60 degrees) and g >= 0.475. Use unrounded values. Abstain elsewhere. No other angle will be tried. Keep rows 187 and 437 for g, S and both references.

For each eligible ID score both w = 0 and w = 0.24691. Form w A + (1-w) B from all segment rows and subtract it from every row of y. Use the same y for both. At the end of those four seconds [estimate lag-one correlation](borrow.py) by 2 sum(p q) / E, where p and q are respectively the first and last 49 centered rows and E = sum(p²) + sum(q²) across all axes and pairs. Keep negative estimates. Check against 1 - sum((p-q)²)/E to absolute tolerance 1e-12. Stop on wrong shape, nonfinite values, nonpositive scale or energy, absolute estimate at least one, changed recent or fresh samples or failed checks.

## Require opposite signs and a direct comparison

For each absolute shift s, pool the two signs and give each eligible ID equal weight. Compute each weight's RMSE against 0.5 by taking the root after averaging squared errors. Let D45 and D50 be RMSE(0.24691) minus RMSE(0) at the respective shifts. Positive favors dropping. Compute I = D50 - D45 directly. Predict D45 < 0, D50 > 0 and I > 0.

Use 24,000 stratified bootstrap draws. For each magnitude with n eligible histories, resample n IDs with replacement from its ascending IDs, keeping both weights together. Stop if either n is below two. Use independent row-major int64 streams default_rng([5135,14125120,k]).integers(0,n) with k = 90 for 0.45 and 91 for 0.50. Within every draw recompute both differences of roots and subtract the first difference from the second.

Use linear quantiles 1/120 and 119/120 for each of the three contrasts. The two-sided Bonferroni intervals target 95% simultaneous coverage. Support a reversal only if the upper limit for D45 is below zero and both lower limits for D50 and I exceed zero. A strictly positive lower limit for D45 or strictly negative upper limit for D50 or I contradicts the prediction. Otherwise unresolved. A positive I alone cannot establish a reversal.

A fresh reader noted that the imposed shift can change eligibility. This test estimates effects in two separately selected groups under the same filters. We cannot infer a switch within the same history, a threshold between these values or how to observe the hidden shift on a recording.

## Checks and replay

Report counts at each filter by magnitude, both RMSEs, wins, ties and losses for zero and the largest squared error saving and cost with IDs (or explicit absence). For each contrast report the range omitting one eligible ID at a time and the ID causing the largest absolute change. Break ties by ascending ID. No further tests.

Commit code before generation. Check thresholds, all slots, segment membership, stream order, paired resampling within strata, direct subtraction, verdicts and omissions on fixtures. Verify independently. Run `python3 -I experiments/noise-borrow/test_turn.py` and `python3 -I experiments/noise-borrow/turn.py` from the root. Append `--records PATH` to save eligible IDs, steps, directions, gaps, cosines and both estimates to a new file. Score at full precision. Publish SHA-256 with header, ascending IDs, twelve decimal measurements except signed two-decimal steps, UTF-8, LF endings and a final newline.
