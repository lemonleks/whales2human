# Does the benefit of dropping older noise differ at nearly identical RMS gaps?

T-2648 · @ivanbaluta · 31 December 2026 · before simulation

[In #5290](https://github.com/ivanbaluta/whales2human/blob/d59842ed577a2a8460820f5e7a12b1273e5b28ad/theories/current/rms-entry.md) dropping older noise helped more at a shift of 0.50 among histories newly above the RMS threshold. The median current gaps were 0.49521 and 0.55243. With no shared histories or field encounters, test whether a positive difference persists when each entrant and its closest common history have essentially the same current gap. If proximity to the threshold accounts for the earlier contrast, the two groups may perform similarly after matching.

This concerns noise calibration for [click matching](../../discoveries/click-imprint.md). No recording, caller, recipient, behavior or translation milestone is tested.

## Size and choices made before scoring

A recount matched the [old table checksum](https://github.com/ivanbaluta/whales2human/blob/d59842ed577a2a8460820f5e7a12b1273e5b28ad/theories/current/rms-entry.md#replay), group sizes 84,420 and 55,786 and the previous difference of +0.00040915 in root mean squared error (RMSE) benefits. Using only gaps for matching, there were 1,618 mutual nearest pairs before a distance limit and 1,464 within 0.000001. We did not score those pairs. Using the old full groups' variability as a rough guide, about 46,400 pairs would give 80% power for the previous difference at a two-sided 0.05/3 level under a normal approximation. The effect and variance may change substantially after matching.

Use 536,870,912 fresh independent IDs 64456768-601327679 inclusive in 512 consecutive blocks of 1,048,576. All earlier IDs are spent. Scaling density by 32 suggests roughly 50,000 mutual pairs with distances of order 1e-8. Fix the distance limit at 1e-7 in normalized RMS units. Do not change the sample, match, thresholds or score in response to the counts or results.

## Simulate both views and filter before matching

Use Python 3.12.10, NumPy 2.2.6, binary64 and one BLAS thread. Each history has 500 samples at 12.5 Hz on three independent Gaussian axes with lag-one correlation 0.5 and unit marginal variance. Shift rows 0-374 of the original history by sqrt(3) times 0.45 or 0.50 along the positive first axis. A common rotation of the history and continuation preserves all the norms, dot products, filters and scores. Isotropy therefore lets us fix the direction and sign instead of sampling them.

For the angle only, take two vectors of older minus recent means. In zero-based half-open slices they are mean(0:187) minus mean(375:437) and mean(188:375) minus mean(438:500). Require their cosine, clipped to [-1,1], to be strictly below 0.5 at both shifts. Stop on zero length. Keep the middle samples of both segments for the remaining calculations.

A fresh reader checked the following shortcut for the narrow overlap. Use conditional Gaussian simulation to avoid constructing 500 samples for IDs failing the angle screen.

1. Let L be the 2 by 500 matrix of the two differences of means, R[i,j] = 0.5 to the power |i-j|, K = L R L-transpose and P = R L-transpose inverse(K). For each block use independent NumPy default_rng (PCG64) streams [seed,first ID of block,25]. Use row-major order by ascending ID throughout. With seed 5135 draw a standard normal array Z of shape (2,3) per candidate. Set D = cholesky(K) Z using the lower triangular factor. Add each shift to both rows of D for its angle test.
2. Only for IDs passing both angles, use seed 5290 to draw standard normal arrays u of shape (500,3). Start X0[0] = u[0] and continue X0[i] = 0.5 X0[i-1] + sqrt(0.75) u[i]. Restore X = X0 + P (D - L X0), using unshifted D. The residual X0 - P L X0 is independent of L X0 for Gaussian noise. Check L P = identity, the unconditional covariance (I - P L) R (I - P L)-transpose + P K P-transpose = R, and L X = D to absolute tolerance 1e-12. The continuation must use the restored last row.
3. At each shift let A be the per-axis mean of the first 375 shifted rows and B the mean of the unchanged last 125 rows. Compute [the normalized gap](rms.py) g = sqrt(mean((A-B)^2)) across axes divided by the RMS of all 1,500 residuals from the respective segment means. The residual scale is invariant to a constant shift. Require g50 >= 0.475. Entrants have g45 < 0.475 and common histories have g45 >= 0.475. Use unrounded values. No other covariate enters the match.

## Lock the pairs before generating the outcome

For each eligible ID find the ID in the opposite group with smallest absolute difference in g50 across all blocks. Break exact ties by smaller opposite ID. Keep only reciprocal choices within 1e-7 inclusive. No replacement, second choices or rematching. This prioritizes closeness over the number of pairs. Order by ascending entrant ID. Stop if fewer than two pairs survive.

After matching, use one continuous default_rng([5143,64456768,25]) standard normal stream in row-major order, shape (2,50,3) per pair, entrant then common. Each history has its own four-second continuation. Use the same recursion from X[499], including the first fresh innovation. At shift 0.50 subtract B alone or 0.24691 A + 0.75309 B from the same continuation. [Estimate lag-one correlation](borrow.py) as twice the sum of adjacent products divided by the sum of the squared endpoints across all axes and pairs. Check against one minus the sum of squared adjacent differences over that denominator to 1e-12. Retain negative estimates. Stop on bad dimensions, nonfinite values, nonpositive scale or energy, absolute correlation at least one or failed checks.

## One primary contrast

For each group take the root after averaging squared errors against 0.5 across matched histories. Let D be RMSE with fixed weight minus RMSE with zero. Positive favors dropping. Report D for entrants, D for common histories and the primary contrast, entrant D minus common D. A positive lower limit for the contrast supports a larger relative benefit for entrants. A negative upper limit contradicts it. Otherwise unresolved. To claim a benefit for entrants also require their own lower limit above zero. An interval spanning zero cannot establish equivalence.

Resample n entire matched pairs with replacement 20,000 times, n the retained count. Keep all four estimates together using one row-major int64 stream default_rng([5135,64456768,90]).integers(0,n). Recompute all three differences of roots in every draw. Use linear quantiles 1/120 and 119/120 for each contrast, targeting 95% simultaneous coverage by Bonferroni. These intervals describe variation across the assembled pairs, conditional on the match. They do not incorporate repeating the search in new candidate pools.

Report each angle count and their intersection, eligible and unmatched counts by group, reciprocal choices before the limit, retained pairs, each group's g50 quartiles, mean signed difference (entrant minus common), median, 95th percentile and maximum absolute distance. Report both RMSEs per group, zero wins, ties and losses and the largest squared error saving and cost with IDs (or absence). Omit each pair once, report ranges and the pair with the largest absolute influence per contrast. Break ties by ascending entrant ID. As a descriptive check only, show the pair count and contrast within 5e-8 without rematching or changing the verdict.

Commit code before generation. Verify the covariance, boundaries, tie rule, global matching against exhaustive fixtures, continuation, paired resampling and omissions. Recount independently. Run `python3 -I experiments/noise-borrow/test_near.py` and `python3 -I experiments/noise-borrow/near.py` from the root. Append `--records PATH` for one row per pair, entrant then common, with ID, both gaps, both cosines and estimates at zero and fixed weight. Score at full precision. Publish SHA-256 of the UTF-8 table with a header, 15 decimal measurements, LF and final newline.
