# Does the effect change when the same histories pass both shifts?

T-2648 · @ivanbaluta · 31 December 2026 · before simulation

[In #5249](https://github.com/ivanbaluta/whales2human/blob/c27b62fdb90d7f779a898d83ca204031aac15807/theories/current/shift-reversal.md) the effect of dropping older noise increased between shifts of 0.45 and 0.50, but the winner at 0.45 was uncertain. With no shared histories or field encounters, test whether the increase persists on the same histories or can be explained by which histories pass the two filters. The larger shift could make the older mean less useful even at fixed membership. Alternatively, it could simply admit a different set of histories.

A recount matched the earlier checksum, 24,000 paired draws and fixed minus zero RMSE of -0.00010382 at 0.45 and +0.00027667 at 0.50. To size the overlap we applied both filters at both magnitudes with a shared sign on the first 262,144 old IDs. No new outcomes were scored in that pilot. Of those IDs, 876 passed at both shifts, 1,095 only at 0.45 and 1,306 only at 0.50. This planning sample and all earlier IDs are spent.

This tests the noise calibration step of the [click imprint study](../../discoveries/click-imprint.md). No click, caller, recipient, behavior or translation milestone is tested. The four-second target is the known lag-one correlation in simulated noise.

## Two views per new history

1. Generate 16,777,216 histories, IDs 30902336-47679551, in 256 consecutive blocks of 65,536. At the pilot rates we expect about 56,000 common histories and 210,000 passing at least once. Freeze the total regardless of observed counts. No refitting or optional stopping.
2. Use Python 3.12.10 and NumPy 2.2.6 in binary64 with one BLAS thread. In each block initialize separate default_rng (PCG64) streams with [seed,first ID of this block,25]. Consume each stream continuously in ascending ID and row-major order, independent of worker scheduling. For every ID take standard_normal arrays u of shape (500,3) for seed 5135 and z of shape (3,) for 5214. Only for IDs passing both filters at either or both shifts, in that order, take one v of shape (50,3) from seed 5143. At 12.5 Hz on each axis start x[0] = u[0] and use x[i] = 0.5 x[i-1] + sqrt(0.75) u[i]. Continue with y[0] = 0.5 x[499] + sqrt(0.75) v[0] and y[i] = 0.5 y[i-1] + sqrt(0.75) v[i].
3. With seed 5238 draw one int64 via integers(0,2) per ID, 0 for positive and 1 for negative. Use both magnitudes with that one sign and direction. Set d = z / sqrt(sum(z²)). For each magnitude add sqrt(3) times signed step times d to the original x rows 0-374. Never accumulate the two shifts. Check unit direction and displacement length sqrt(3) times absolute step within 1e-12. Stop on zero norm. Keep rows 375-499 and y unchanged.

## Frozen choices

For each view, at the end of x let A and B be three-axis means over the first 375 and last 125 rows. Take S as the square root of the mean squared residual over all 1,500 values after subtracting each segment's own axis means. Use the [RMS gap](rms.py) g = sqrt(mean((A-B)²))/S across axes. The rule sees neither the imposed shift nor its direction, y or the true correlation.

For the direction feature only, omit the middle row of each odd-length segment. With zero-based half-open slices take U = mean(x[0:187]) - mean(x[375:437]) and V = mean(x[188:375]) - mean(x[438:500]), averaging over rows. Use c = dot(U,V) / (norm(U) norm(V)) clipped to [-1,1]. Stop on zero length. Retain exactly c < 0.5 (angle strictly over 60 degrees) and g >= 0.475. Use unrounded values. A constant shift can be added to each difference vector after averaging. Test eligibility separately in the two views. No other angle will be tried. Keep rows 187 and 437 for g, S and both references.

For each ID in the union compute both references at both magnitudes. The zero weight uses B alone and must give exactly the same estimate at both shifts. The fixed weight uses 0.24691 A + 0.75309 B. Use one shared y and store the zero estimate once. Estimates from ineligible views are for audit only and never enter a score. At the end of those four seconds [estimate lag-one correlation](borrow.py) by 2 sum(p q) / E, where p and q are respectively the first and last 49 centered rows and E = sum(p²) + sum(q²) across all axes and pairs. Keep negative estimates. Check against 1 - sum((p-q)²)/E to absolute tolerance 1e-12. Stop on wrong shape, nonfinite values, nonpositive scale or energy, absolute estimate at least one, changed recent or fresh samples or failed checks.

## Hold membership fixed, then let it vary

For shift s and a specified set of IDs, D is root mean squared error (RMSE) with the fixed weight minus RMSE with zero. Average squared errors against 0.5 over IDs before taking each root. Positive favors dropping. Pool signs. Let E45 and E50 be eligible IDs at each magnitude and M their intersection. Use five contrasts in this order.

1. D45 and D50 on M. A reversal in the predicted direction requires an upper limit below zero for D45, a lower limit above zero for D50 and a positive lower limit for C.
2. **C = D50(M) - D45(M)** is the primary change at fixed membership. A positive lower limit supports an increase, a negative upper limit contradicts it. Otherwise unresolved. A fresh reader suggested checking the identity C = fixed RMSE at 0.50 minus fixed RMSE at 0.45 on M, including in every resample, to absolute tolerance 1e-12.
3. **S = D50(E50) - D45(E45)** repeats separate selection in this same simulation. A positive lower limit supports the earlier direction, a negative upper limit contradicts it.
4. **R = S - C** measures sensitivity to membership relative to M. A positive lower limit means separate selection raises the contrast. A negative upper limit means it lowers the contrast. An interval touching zero leaves that comparison unresolved. Report the two changes D45(E45) - D45(M) and D50(E50) - D50(M) descriptively to expose cancellation. R is specific to this choice of reference population and is not a unique causal attribution.

Draw 20,000 bootstrap samples of n whole IDs with replacement, n the size of the union. Index ascending IDs by a single row-major int64 stream default_rng([5135,30902336,90]).integers(0,n). Keep all views, eligibility flags and estimates together. Recompute all group counts, RMSEs and contrasts in each sample. Use linear percentiles 0.5 and 99.5 per contrast (two-sided Bonferroni intervals targeting 95% simultaneous coverage for five). Stop if fewer than two IDs qualify for M or a required group is empty in any draw. No inference from a difference in significance alone.

## Checks and replay

Report counts after each filter, both, either, each exclusive group and neither. Show both RMSEs for each set, zero wins, ties and losses in M at each shift and the largest squared error improvement and deterioration for the fixed weight between shifts on M, with IDs or explicit absence. Omit each union ID once, recompute all five contrasts and report ranges and the ID causing the largest absolute change per contrast. Use ascending ID to break ties.

Commit code before generation. Test both boundaries, shared sign and direction, identical zero estimates, membership changes, weighted resampling and omissions on fixtures. Recount independently. Run `python3 -I experiments/noise-borrow/test_common.py` and `python3 -I experiments/noise-borrow/common.py` from the root. Append `--records PATH` to save one row per union ID with sign, unit direction before applying the sign, gaps, cosines, flags and estimates. Publish SHA-256 with header, ascending IDs, twelve decimal measurements, UTF-8, LF and final newline. Score at full precision.
