# Can observed noise scale choose between two frozen weights?

T-2648 · @ivanbaluta · 1 January 2027 · before generating test histories

[In #5471](https://github.com/ivanbaluta/whales2human/blob/e86489444ff32dbd1182b803668ff85ec83a806a/theories/current/scale-paired.md) we saw smaller residual noise scale in 75.45% of matched crossings and a larger contrast after balancing scales. We share its model and training table, with no shared test histories or animal encounters. Only lower error than **both** fixed choices on new histories would show that scale alone can guide selection. One fixed choice may instead dominate because matching and the two-shift screen changed the population.

We have seen #5471 and its predecessors, including [#5468](https://github.com/ivanbaluta/whales2human/blob/c7e14147796ca9e0ecf3b8c768654d88cf148bb8/theories/current/tight-paired.md), [#5336](../../theories/failed/local-constant.md) and [#5222](../../theories/failed/rms-window.md). The gap range below comes from #5471. We use new simulations for every estimate. This [click matching](../../discoveries/click-imprint.md) calibration test has no acoustic cue, caller, recipient, recording, behavioral outcome or translation milestone.

## Fixed choices and prediction

Use all 30 rows of [refits-fit.txt](refits-fit.txt) from [#5351](https://github.com/ivanbaluta/whales2human/blob/61a16ddcbe032d37abad1de3b0d375dcf9f55116/experiments/noise-borrow/refits-fit.txt). SHA-256 after converting CRLF to LF, including the final newline, is `6e57be7011be337a972d7175bebb8e796c2a07064dd5ac04108f3fc3f133c0e6`. For each exclusion i remove one training run and average the other 29 equally using [the original calculation](retain29.py). With integer grid columns k_pool and k_high use L = (442560 - k_pool[i])/2900000 and B = (680135 - k_high[i])/2900000. For example excluding run 11 gives 428380/2900000 and 649748/2900000. Use full precision.

L is the constant trained across all eligible histories. B is the weight trained in the upper group. Both apply to the older 30 seconds, with the remaining weight on the recent 10 seconds. There is no additional training, search or adjustment.

At the end of the observed 40 seconds, **A chooses L if the pooled residual RMS S is strictly below 1 and B otherwise**. One is the fixed reference in the simulation's units, equal to the model's background standard deviation. It would require a stable reference scale on a recorder. No shift value, alternative shift, transition label, partner, future sample or true correlation enters the choice. We predict A will reduce root mean squared error (RMSE) relative to each fixed choice.

## Independent test

Use 1,280 consecutive blocks of 327,680 candidates, IDs 12246812736-12666243135 inclusive (419,430,400 candidates). No early stopping or extensions. Use Python 3.12.10, NumPy 2.2.6, binary64, one BLAS thread and independent PCG64 streams via NumPy default_rng([seed, first ID of block, 25]) for each seed below. Use full integer IDs and draw standard normals in ascending ID order, row-major within ID.

Use [conditional generation](near.py) at one RMS shift of 0.50. The shift is part of the data generator only. Use three independent stationary Gaussian axes with variance one and lag-one correlation 0.5 sampled at 12.5 Hz. By rotational symmetry add s = (sqrt(3) times 0.50, 0, 0) to the older segment.

1. With zero-based half-open slices, J takes mean(0:187) minus mean(375:437) and mean(188:375) minus mean(438:500). Define R[i,j] = 0.5 to the power |i-j|, K = J R J-transpose and P = R J-transpose inverse(K). For each candidate draw Z of shape (2,3) using seed 5135. Put D = lower Cholesky(K) times Z. Compute the cosine between the two rows of D after adding s to both. Clip to [-1,1]. Require cosine strictly below 0.5 (angle above 60 degrees).
2. For angle survivors only, use seed 5290 to draw u of shape (500,3). Set X0[0] = u[0], then X0[i] = 0.5 X0[i-1] + sqrt(0.75) u[i]. Restore X = X0 + P (D - J X0) with unshifted D. Check J P = identity, (I - P J) R (I - P J)-transpose + P K P-transpose = R and J X = D within 1e-12. Add s to rows 0 through 374.
3. Compute per-axis means O of the first 375 samples and T of the last 125. Subtract the respective segment mean on each axis. S is the square root of the sum of all 1,500 squared residuals divided by 1,500. Use the [normalized gap](rms.py) g = sqrt(mean((O-T)^2)) / S over the three axes. Keep 0.60133 <= g <= 0.63386 (rounded range from #5471). This implies the earlier 0.475 screen and 0.580 cutoff. Use unrounded g and S. Count angle failures and each side of the gap range separately. No matching or 0.45 screen. Score every survivor.
4. Freeze all decisions. From seed 5143 draw (64,50,3) per survivor in continuation, time and axis order. Restart each four-second continuation from X[499] using the same recursion with a fresh innovation on the first step. Use identical samples for all methods and exclusions. For weight w subtract T + w(O-T). Estimate lag-one correlation as twice the sum of products of adjacent centered values divided by the sum of their squared endpoints over all axes and 49 adjacent pairs. Keep negative estimates. Check [the quadratic calculation](same30.py) against direct adjacent products at L for exclusion 1 within 1e-12. Stop on invalid sizes, zero norms, nonpositive scale or energy, nonfinite values, absolute correlation at least one or failed checks.
5. For each weight and history average the 64 squared errors against 0.5. A takes exactly the loss of the chosen weight. Average over histories with equal weight, then take the square root for each method and exclusion. Report RMSE for all survivors and descriptively within S < 1 and S >= 1. Require both groups overall and after any block omission. Otherwise report insufficient coverage.

## Paired decision

For each of the 30 exclusions and their equal mean report RMSE(L) minus RMSE(A) and RMSE(B) minus RMSE(A) on all survivors. Positive favors A. The two means decide. Exclusions share training and test data. Inference is conditional on these weights.

Omit one complete block at a time from all counts and scores together, retaining empty blocks. Recompute the contrasts including the means. For each vector of 1,280 omission estimates v with mean m, SE = sqrt((1279/1280) sum((v-m)^2)). Center approximate simultaneous 95% intervals on the full estimates with half-width 3.3585955362650095 SE (Student t with 1,279 degrees of freedom at 1 - 0.025/62, Bonferroni for 62 comparisons). A zero SE leaves that comparison unresolved. Use unrounded limits.

- Support requires **both** mean intervals strictly above zero.
- If either mean interval is strictly below zero, the prediction fails.
- All other cases are unresolved.

Report screen counts, scores, all intervals and omission ranges, and the result after omitting the largest eligible block (lowest first ID for ties). Show losses as well as wins with descriptive block counts and examples in both directions where present. Independently reconstruct blocks 0, 40, ..., 1240 using direct adjacent products and explicit training row deletion. Verify counts exactly and 3,840 loss sums within 1e-12. Recompute all 62 intervals from the block totals independently.

## What could this study detect?

We test the sign of each gain. No practical threshold for a field recording is known. The selection and score differ from #5471, so we do not transfer its standard error. For an SE of 1, 2 or 5 millionths of a correlation unit per comparison, approximate gains of 5.0, 10.0 or 25.0 millionths on both comparisons would give about 90% joint power or better by a normal approximation and a union bound (critical value plus 1.645). These are sensitivity scenarios. Failing to clear zero cannot demonstrate equal accuracy.

## Replay

Run `python3 -I experiments/noise-borrow/test_select29.py` then `python3 -I experiments/noise-borrow/select29.py`. Optional `--blocks PATH` saves the 1,280 block totals to a new NumPy file.
