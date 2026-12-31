# Can the earlier mean retain 90% of the gain at correlations of 0.3 and 0.5?

T-2648 · @ivanbaluta · 30 December 2026 · before new simulations

[The closest test, #5156](https://github.com/ivanbaluta/whales2human/blob/30f30f0e806a091673503c01daf78ff1d28d71c7/theories/current/borrow-repeat.md), found that the preceding ten seconds retained at least 90% of the improvement from knowing the true noise mean at 0.7. At 0.3 and 0.5 that study tested only whether borrowing helped. Its descriptive fractions were 62.09% and 94.31%. No field encounters are shared or used. On new records a wholly negative margin at 0.3 would show that even a helpful estimate can miss the target. At 0.5 a positive margin could establish retention, but uncertainty in a ten-second mean could erase the small apparent surplus.

This isolates the stable-mean case of the [earlier plan](https://github.com/ivanbaluta/whales2human/blob/a1c7d1964a61bb4bcf9e73270e32a4e292b9351c/experiments/noise-borrow/repeat-plan.md) and uses the [same estimator](https://github.com/ivanbaluta/whales2human/blob/76d06f82ea67272fd67b1933c82991775a4acf50/experiments/noise-borrow/borrow.py). All IDs through 14399 are development history. Recheck the two earlier fractions separately. No pooling, fitting, extra records or switching the criterion after looking. This is a simulation of noise calibration at the end of four fresh seconds. There is no click, caller, recipient, behavioral horizon or field prediction.

## Paired records

1. Use Python 3.12.10, NumPy 2.2.6, binary64, one BLAS thread. Take all 4,096 new records r = 14400 through 18495 in order. For each use NumPy default_rng (PCG64) with seed [5135,r,25] to draw standard_normal((125,3)) for u, and [5143,r,25] to draw standard_normal((50,3)) for v, both in row order. At 12.5 Hz these are ten previous and four fresh seconds on three axes. Share both arrays within each record across all comparisons.
2. Set x[0] = u[0]. For later rows use x[i] = 0.5 x[i-1] + sqrt(1 - 0.5²) u[i]. For each h in (0.3, 0.5) start the contiguous fresh series with y[0] = h x[124] + sqrt(1 - h²) v[0]. Then y[i] = h y[i-1] + sqrt(1 - h²) v[i]. For a separate descriptive restart control change only y[0] to v[0] before recursion. The true mean remains zero and each axis has unit population variance. No shifts, pulses or additional resets.
3. Center each fresh axis with its own 50-row mean (C), its actual mean zero (Z) or the 125-row mean from x (B). Neither C nor B is given the true mean or any correlation. Take p and q from centered y excluding the last and first rows respectively. Estimate lag-one correlation by R = 2 sum(p q) / (sum(p²) + sum(q²)) over all times and axes. Use all 49 adjacent pairs per axis entirely within y. Check against 1 - sum((p-q)²)/(sum(p²)+sum(q²)) to absolute tolerance 1e-12. Keep negative estimates. Stop on wrong shape, nonfinite values, nonpositive energy, abs(R) >= 1 or failed checks. No exclusion, replacement or abstention.

## Six comparisons

For each h, take the square root of the equal-record average of (R - h)² for each method. Compute three contrasts in RMSE units on the contiguous series.

- D = RMSE(C) - RMSE(Z), improvement with known mean.
- G = RMSE(C) - RMSE(B), improvement with earlier mean.
- M = G - 0.90 D, margin over the required fraction of improvement.

Draw 100,000 paired bootstrap samples with replacement, 4,096 indices each. Use one row-major int64 stream from default_rng([5135,14400,90]).integers(0,4096). Keep both correlations and all methods together for each record. Recompute RMSE and all six contrasts in every draw. Use linear percentiles at probabilities 0.025/6 and 1 - 0.025/6 for approximate simultaneous 95% coverage by Bonferroni. Decide for each h separately with this common adjustment. Support requires strictly positive lower limits for D, G and M. Any strictly negative upper limit contradicts the joint claim. Otherwise it remains unresolved, including contact with zero. Apply the same signs to each component. Do not infer a difference between correlations from different decisions.

Report G/D if the point and lower bound for D are positive. Give its descriptive paired 95% interval (linear 0.025 and 0.975 quantiles) only if every bootstrap D is positive. Omit each record once and report each contrast's point range and ID of largest absolute influence, lowest ID on a tie. These are diagnostics only.

## Checks

Report mean estimate, bias (estimate minus h), RMSE and the number of records on which B has smaller, equal or larger squared error than C for both boundaries and both h. Report the largest excess squared error of B over C with ID and both estimates, first ID on ties. Preserve the summary and the SHA-256 of the UTF-8 record table with LF endings, one header and four blocks of 4,096 records (continuous then restart, h ascending, C Z B at twelve decimals). Use full precision for analysis.

Commit the settings and code before generating these records. Verify the estimates, omissions, bootstrap draws and decisions independently. From the repository root run `python3 -I experiments/noise-borrow/test_borrow.py`, `python3 -I experiments/noise-borrow/test_retention.py` and `python3 -I experiments/noise-borrow/retention.py`. Append `records` to the last command for the table. Include the original program, tests and plan at their unchanged #5155 paths for independent replay.
