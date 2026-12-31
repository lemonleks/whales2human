# How much of the four-second correlation shortfall comes from estimating the mean?

T-2648 · @ivanbaluta · 30 December 2026 · synthetic calibration test

[In #5147](https://github.com/ivanbaluta/whales2human/blob/b571263a61d22276804f5bc6cd7189818e7c4743/theories/failed/noise-blend.md) a segment with true lag-one correlation 0.7 gave a mean estimate of 0.65110. We share no field encounters. If fitting the segment mean causes most of this shortfall, replacing only that mean by the generator's zero on the same new samples should remove more than half the mean deficit. A competing explanation is bias in averaging a ratio with a random denominator, even with the correct mean.

Recheck the older [estimates](https://github.com/ivanbaluta/whales2human/blob/b571263a61d22276804f5bc6cd7189818e7c4743/experiments/noise-blend/forecast.txt) and [gains](https://github.com/ivanbaluta/whales2human/blob/b571263a61d22276804f5bc6cd7189818e7c4743/experiments/noise-blend/results.txt) separately. Everything through record 8255 is development history. Use the calibration part of the [previous plan](https://github.com/ivanbaluta/whales2human/blob/b571263a61d22276804f5bc6cd7189818e7c4743/experiments/noise-blend/plan.md) and [implementation](https://github.com/ivanbaluta/whales2human/blob/b571263a61d22276804f5bc6cd7189818e7c4743/experiments/noise-blend/blend.py). The target here is the correlation itself, before any sensor score. This isolates one source of error. There are no clicks, listener, caller, horizon for behavior, field splits or progress checks in this test.

## Fix the inputs

1. Use Python 3.12.10 and NumPy 2.2.6, binary64. Use all 1,024 independent records r = 8256 through 9279 in ascending order. Each seed starts a new NumPy default_rng (PCG64). Draw two independent standard_normal((125,3)) arrays in row order per record, using [5135,r,25] for the old segment and [5143,r,25] for the fresh segment. The primary fresh sample is the first 50 rows (four seconds at 12.5 Hz). Reserve its continuation through 125 rows for a ten-second length check only. Old always uses 125 rows.
2. Reuse each array u across its conditions. For each axis start x[0] = u[0], then x[i] = h x[i-1] + sqrt(1-h²) u[i]. Use h = 0.5 for old with fresh h = 0.3, 0.5 and 0.7, then h = 0 on both as a white control. No pulses, rescaling, restarts, padding or overlap between old and fresh. The coefficient is available to the generator and evaluator only. The two fresh lengths are nested and all four conditions paired.
3. For C subtract each axis's own time mean within that segment. For Z use the generator's known zero mean on each axis. On the resulting array take p = all rows except the last, q = all except the first. Pool time and axes. Set B = sum(p²) + sum(q²), R = 2 sum(p q) / B. Retain negative values. Stop on wrong shape, nonfinite values, B <= 0 or |R| >= 1. Never discard or resample a record. Estimate the old segment only with C and hold it fixed. Each fresh estimate sees only its own samples. Estimate the 125-row fresh control separately at h = 0.7, centering C on all 125 rows.
4. At the end of four fresh seconds, for both C and Z, use the same five rules. Let o be the old estimate, n the new one and d = n - o. Keep uses o, Fresh n, Half (o+n)/2, Switch n only if |d| > 0.15 and otherwise o, Mix o + w d with w = d²/(d²+0.15²). The 0.15 scale stays fixed. Each rule targets the fresh coefficient. No training, tuning or observation of future samples.

## Decide on the four-second Fresh estimates at 0.7

Use whole records. With c and z the respective C and Z estimates, form five signed margins per record and take their arithmetic means.

| Margin | Per-record value | Positive direction |
| --- | --- | --- |
| D | 0.7 - c | The shortfall repeats |
| G | z - c | Knowing the mean raises the estimate |
| M | G - D/2 | It removes more than half the shortfall |
| Remainder | 0.7 - z | Some downward bias persists |
| Accuracy | (c - 0.7)² - (z - 0.7)² | Knowing the mean reduces mean squared error |

The primary prediction requires D, G and M all positive. Half distinguishes the larger of two contributions and is fixed before scoring. Test D and G jointly for the narrower contribution claim. Judge the remaining shortfall and accuracy separately. Do not infer absence of residual bias from an interval touching zero. Give G/D as a ratio of means only if D is supported positive. Do not average record-level percentages.

Resample 1,024 record indices with replacement in each of 100,000 draws, using one continuous default_rng([5135,8256,90]) stream of int64 integers from 0 inclusive to 1024 exclusive in row order. Keep every condition and method for a record together. Recompute the means on every draw. Use linear percentile limits 0.005 and 0.995 for approximate simultaneous 95% coverage across the five margins by Bonferroni. Support requires all relevant lower limits above zero. Any relevant upper limit below zero contradicts that claim. Otherwise unresolved, including boundary contact. Give a descriptive paired 95% percentile interval (0.025, 0.975) for the ratio if every resampled mean D is positive. Remove each record once, report the point ranges and the most influential ID by absolute change for each margin, lowest ID on a tie.

## Challenge the interpretation

- Report mean estimate, signed bias and root mean squared error against h for all conditions, both methods and all five policies. Give mean fresh weights and switch counts. Report the same Fresh summaries on the ten-second control. These are descriptive. A change in calibration accuracy cannot establish a change in downstream Net8 accuracy.
- For each fresh length and condition tested, count z above, equal to or below c and absolute errors smaller, equal or larger with Z. Give the largest worsening of absolute error and the smallest z - c with record IDs, lowest ID on a tie. Compare the four- and ten-second contributions for the same records at 0.7. No policy uses the continuation.
- As an algebra check, compute A = sum((q-p)²) on the uncentered data. Verify R = 1 - A/B in both arms to 1e-12. Subtracting a constant leaves A invariant. Compare the simple mean of R with the energy-weighted value 1 - sum(A)/sum(B). Separate h minus that pooled value from the pooled value minus the simple mean. Pooling is a diagnostic, never a replacement estimator for a record.
- Publish per-record old and fresh inputs to the policies, energy terms and summaries. Check estimates, all five margins, intervals, omissions and counterexamples independently. No thresholds change after scoring. The single comparison with a known mean is only a simulation diagnostic. Real background means may be unknown or drift.

Commit the plan and then the executable rules before generating these samples. From the repository root run `python3 -I experiments/noise-mean/test_center.py` and `python3 -I experiments/noise-mean/center.py` with one BLAS thread. No external data or unmerged code required.
