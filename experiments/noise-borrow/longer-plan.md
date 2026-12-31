# Does a forty-second reference improve on the last ten seconds?

T-2648 · @ivanbaluta · 31 December 2026 · before new simulations

[The closest result, #5158](https://github.com/ivanbaluta/whales2human/blob/f8526fd06b0d4a4136215b1eed09b3329b72f0cf/theories/failed/mean-retention.md), found that a ten-second reference retained 59.81% of the known-mean gain at 0.3 and 91.74% at 0.5. The 90% target failed at 0.3 and remained unresolved at 0.5. The earlier mean itself may be too noisy. A more precise mean might also fail to improve correlation estimates if a small offset compensates for bias in the short-window estimator. No field encounters are shared or used. Compare forty seconds with their final ten on the very same four fresh seconds. A smaller mean error alone cannot establish a gain in correlation accuracy.

This is a synthetic calibration test for [T-2648](../../discoveries/click-imprint.md). At the end of the fresh segment estimate its lag-one correlation. There are no clicks, callers, recipients, behavior or forecast horizon. Recompute the old shares on IDs 14400-18495 separately. Treat all IDs through 18495 as development history. Use [the earlier estimator](https://github.com/ivanbaluta/whales2human/blob/76d06f82ea67272fd67b1933c82991775a4acf50/experiments/noise-borrow/borrow.py) and [the previous 90% rule](https://github.com/ivanbaluta/whales2human/blob/646ec9812f6c02492788cec75ea7268a2987a8ba/experiments/noise-borrow/retention-plan.md). Fix this one sample size now. No pooling, fitting, extensions or window selection after scoring.

## Paired design

1. Python 3.12.10, NumPy 2.2.6, binary64, one BLAS thread. Include all 4,096 new records r = 18496 through 22591 in order. Draw u = standard_normal((500,3)) from NumPy default_rng([5135,r,25]) and v = standard_normal((50,3)) from default_rng([5143,r,25]), PCG64 in row order. Reuse the draws across all views of the record. Three axes at 12.5 Hz, population mean zero and variance one throughout. No pulses, shifts or other data.
2. Start x[0] = u[0], then x[i] = 0.5 x[i-1] + sqrt(1 - 0.5²) u[i]. For fresh correlation h in (0.3, 0.5) set y[0] = h x[499] + sqrt(1 - h²) v[0]. Then y[i] = h y[i-1] + sqrt(1 - h²) v[i]. For a separate descriptive restart control change only the starting value to y[0] = v[0] before recursion.
3. Subtract a mean per axis from y. C uses its 50 fresh rows, Z the known zero, B10 the final 125 rows of x (indices 375-499) and B40 all 500 rows of x. No estimator receives h. Only Z knows the population mean. Never use a pair crossing the boundary. For each centered y let p exclude the last row and q exclude the first. R = 2 sum(p q) / (sum(p²) + sum(q²)), pooled over 49 pairs and three axes. Retain negative values. Check against 1 - sum((p-q)²)/(sum(p²) + sum(q²)) to 1e-12 absolute tolerance. Stop for incorrect shapes, nonfinite values, nonpositive energy, abs(R) >= 1 or failed checks. No exclusions, replacements or abstentions.

## Decisions

For each h and method take RMSE as the square root of the equal-record mean of (R - h)². Use the continuous boundary for decisions. Call the four RMSEs c, z, b10 and b40. Test these six contrasts per h as one family of twelve.

- D = c - z, G10 = c - b10 and G40 = c - b40 measure improvement over local centering.
- H = b10 - b40 directly tests whether forty seconds beat ten.
- M10 = G10 - 0.90 D and M40 = G40 - 0.90 D test the margins over the target.

Use 100,000 paired bootstrap samples with replacement, 4,096 indices each from a single row-major int64 stream default_rng([5135,18496,90]).integers(0,4096). Keep both correlations and all methods together. Recompute RMSE and contrasts per draw. Use linear percentiles at probabilities 0.025/12 and 1 - 0.025/12 for approximate simultaneous 95% coverage by Bonferroni.

For each h, support a positive contrast only if its lower bound exceeds zero. An upper bound below zero contradicts it. Otherwise unresolved, including contact with zero. Retention for a length needs D, its G and its M all supported, and is contradicted if any is contradicted. Otherwise unresolved. Prefer forty seconds under the practical criterion only if H and retention for forty seconds are both supported. Do not infer differences between correlations from separate decisions.

## Diagnostics and replay

- Give G10/D and G40/D where D and its lower limit are positive. Only if all sampled D are positive give descriptive paired 95% intervals for the ratios (linear 0.025 and 0.975 quantiles). Omit each record once and report every contrast's range and the ID with largest absolute influence, lowest ID on ties.
- Report RMS error of the two earlier means about zero over records and axes. For each boundary and h report mean estimate, signed bias (estimate minus h) and RMSE per method. Count smaller, equal and larger squared errors for B40 against B10. Give the largest B40 minus B10 squared loss with record ID and estimates, first ID on ties.
- Commit code before simulation. Verify the estimates and decisions independently. Publish the summary and SHA-256 of a UTF-8 record table with LF endings and a final newline, one header and four blocks of 4,096 records (continuous then restart, ascending h, C Z B10 B40 at twelve decimals). Use full precision to score.
- Run `python3 -I experiments/noise-borrow/test_borrow.py`, `python3 -I experiments/noise-borrow/test_longer.py` and `python3 -I experiments/noise-borrow/longer.py` from the repository root. Append `records` to the last command to regenerate the table.
