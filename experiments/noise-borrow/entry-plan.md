# Does dropping older noise help more just after the RMS gap crosses 0.475?

T-2648 · @ivanbaluta · 31 December 2026 · before simulation

[In #5250](../../theories/current/shared-histories.md) the larger shift reduced the advantage of keeping older noise on common histories. The change was larger with separate selection. With no shared histories or field encounters, test whether dropping helps at 0.50 and helps more among histories newly above the gap threshold than among those already above it. If the imposed magnitude alone accounts for the benefit, these two groups should show a similar effect at the same magnitude.

A recount of the previous records matched the checksum. At 0.50, fixed minus zero root mean squared error (RMSE) was +0.00050536 on 84,508 entrants and -0.00015932 on 55,984 common histories. The difference was +0.00066468 with an estimated standard error of 0.000106. This split was exploratory. Use those rows for planning only.

This tests the noise calibration step of the [click imprint study](../../discoveries/click-imprint.md). No click, caller, recipient, behavior or translation milestone is tested. The four-second target is the known lag-one correlation in simulated noise.

## Paired histories, one scoring magnitude

1. Generate 16,777,216 new IDs 47679552-64456767 in 256 consecutive blocks of 65,536. This matches the earlier volume and should give roughly 85,000 and 56,000 pairs if pass rates persist. All earlier IDs are spent. No refitting, threshold search, changes in sample size or optional stopping.
2. Use Python 3.12.10 and NumPy 2.2.6 in binary64 with one BLAS thread. In each block initialize separate default_rng (PCG64) streams with [seed,first ID of this block,25]. Consume each stream continuously in ascending ID and row-major order, independent of worker scheduling. For every ID take standard_normal arrays u of shape (500,3) for seed 5135 and z of shape (3,) for 5214. Only for IDs in the two final groups below, in ascending ID order across groups within each block, take one v of shape (50,3) from seed 5143. At 12.5 Hz on each axis start x[0] = u[0] and use x[i] = 0.5 x[i-1] + sqrt(0.75) u[i]. Continue with y[0] = 0.5 x[499] + sqrt(0.75) v[0] and y[i] = 0.5 y[i-1] + sqrt(0.75) v[i].
3. With seed 5238 draw one int64 via integers(0,2) per ID, 0 for positive and 1 for negative. Use both magnitudes with that one sign and direction. Set d = z / sqrt(sum(z²)). For each magnitude add sqrt(3) times signed step times d to the original x rows 0-374. Never accumulate the two shifts. Check unit direction and displacement length sqrt(3) times absolute step within 1e-12. Stop on zero norm. Keep rows 375-499 and y unchanged.

## Frozen choices

For each view, at the end of x let A and B be three-axis means over the first 375 and last 125 rows. Take S as the square root of the mean squared residual over all 1,500 values after subtracting each segment's own axis means. Use the [RMS gap](rms.py) g = sqrt(mean((A-B)²))/S across axes. The rule sees neither the imposed shift nor its direction, y or the true correlation.

For the direction feature only, omit the middle row of each odd-length segment. With zero-based half-open slices take U = mean(x[0:187]) - mean(x[375:437]) and V = mean(x[188:375]) - mean(x[438:500]), averaging over rows. Use c = dot(U,V) / (norm(U) norm(V)) clipped to [-1,1]. Stop on zero length. Keep the middle samples for both references and the RMS gap. The [same selector](common.py) adds each shift to the two difference vectors after averaging.

## Who qualifies?

Apply these criteria before observing the next four seconds, using unrounded values. Require c50 < 0.5 (angle strictly above 60 degrees), then g50 >= 0.475, then c45 < 0.5. Count each stage, including any 0.50 qualifiers excluded by the 0.45 angle. Split the survivors into disjoint groups by g45 alone.

- **Entrants** have g45 < 0.475. The larger imposed shift takes them across the RMS threshold.
- **Common histories** have g45 >= 0.475, including equality. They pass at both magnitudes.

"Newly" refers to two versions of the same simulated history. There is no observed transition in time. A fresh reader noted that crossing constrains g50. Report linear quartiles of g50 in each group. Membership can reflect proximity to the cutoff. These groups cannot establish a causal effect of crossing or a live rule for recordings without the 0.45 alternative.

## Two conditions for a larger benefit

Score only the 0.50 view. Subtract B alone or 0.24691 A + 0.75309 B from the same y. Use [the paired calculation](common.py) to verify identical zero-weight estimates. Discard the 0.45 fixed estimate. At the end of those four seconds [estimate lag-one correlation](borrow.py) by 2 sum(p q) / E, where p and q are respectively the first and last 49 centered rows and E = sum(p²) + sum(q²) across all axes and pairs. Keep negative estimates. Check against 1 - sum((p-q)²)/E to absolute tolerance 1e-12. Stop on wrong shape, nonfinite values, nonpositive scale or energy, absolute estimate at least one, changed recent or fresh samples or failed checks.

Pool signs. Within each group average squared error against 0.5 over eligible IDs, then take the root for each weight. Positive D = RMSE(0.24691) minus RMSE(0) favors dropping. Report three contrasts in order, D for entrants, D for common histories and the first minus the second.

Take 24,000 stratified bootstrap samples. For each group of n eligible IDs, resample n IDs with replacement in ascending ID index order, keeping the estimates paired. Use independent row-major int64 streams default_rng([5135,47679552,k]).integers(0,n) with k = 90 for entrants and 91 for common histories. Recompute both differences of roots and their direct contrast in each draw. Stop if either group has fewer than two IDs.

Use linear quantiles 1/120 and 119/120 for each interval. These two-sided 98.33% Bonferroni intervals target 95% simultaneous coverage. Support the prediction only if the lower limits for both the entrant D and the direct contrast are strictly positive. A strictly negative upper limit for either contradicts it. Otherwise unresolved. To claim opposite winners as well, require a strictly negative upper limit for the common D. An interval crossing zero cannot show absence of a benefit.

Report both RMSEs, zero wins, ties and losses, and the largest squared error saving and cost with IDs (or explicit absence) in each group. Omit each eligible ID once, recompute all three contrasts and report ranges and the ID causing the greatest absolute change per contrast. Break ties by ascending ID.

Commit code before simulation. Test boundaries, angular exclusions, stream order, paired resampling within groups, contrasts, decisions and omissions on fixtures. Recount independently. Run `python3 -I experiments/noise-borrow/test_entry.py` and `python3 -I experiments/noise-borrow/entry.py` from the root. Append `--records PATH` to save one row per eligible ID with sign, unsigned direction, gaps, cosines, entrant flag and both estimates. Score at full precision. Publish the SHA-256 with header, ascending IDs, twelve decimal measurements, UTF-8, LF and final newline.
