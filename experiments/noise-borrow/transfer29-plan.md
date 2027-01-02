# Does the midpoint retain 90% of the full gain after a shift from 0.45 to 0.50?

T-2648 · @ivanbaluta · 1 January 2027 · before generating new histories

[In #5458](https://github.com/ivanbaluta/whales2human/blob/5129cf2eab3bcc8d38ca7dce00951559ecb197d0/theories/current/half-retention.md) the midpoint retained 97.37% of the full gain at a shift of 0.45. We share its weights, model and rules, with no shared test histories or animal encounters. We predict that the full gain stays positive and the midpoint retains at least 90% on fresh histories at 0.50 without refitting. A larger shift may make the lower weight more important. A positive full gain but a margin clearly below zero would distinguish that failure from losing the full gain itself.

We saw [#5335](../../theories/current/shift-transfer.md) on transfer in the opposite direction using a different set of weights, [#5336](../../theories/failed/local-constant.md) on a locally fitted constant, [#5420](../../theories/current/retain-split.md), #5458 and their predecessors. The shift changes eligibility as well as the errors. We test transfer to the new eligible population. We cannot attribute the difference between two studies to the shift on identical histories. Old outcomes are for planning and checks only. This synthetic [click matching](../../discoveries/click-imprint.md) calibration study has no acoustic cue, caller, recipient, behavior, recording or translation milestone.

## Four fixed rules

Use all 30 rows of [the #5351 table](refits-fit.txt), matching [the original](https://github.com/ivanbaluta/whales2human/blob/61a16ddcbe032d37abad1de3b0d375dcf9f55116/experiments/noise-borrow/refits-fit.txt) with SHA-256 `6e57be7011be337a972d7175bebb8e796c2a07064dd5ac04108f3fc3f133c0e6` after normalizing CRLF to LF, including the last newline. For row i, subtract its integer indices k_low, k_high and k_pool from the respective sums 421128, 680135 and 442560. Divide each result by 2900000. Keep full precision. Each remaining training set has equal weight regardless of count.

For each exclusion call the three means L, U and C, respectively. C was fitted on all eligible histories of each training run. L and U were fitted within the corresponding groups. Weight w applies to the older 30 seconds of a 40-second history. The latest 10 seconds get the remaining weight.

| Rule | Gap below [0.580](../../theories/current/gap-choice.md) | Gap at least 0.580 |
| --- | --- | --- |
| P, constant | C | C |
| H, upper change only | C | U |
| M, halfway below the cutoff | (C + L) / 2 | U |
| B, full change | L | U |

For M add the two remaining integer sums and divide by 5800000 below the cutoff. Average weights before making predictions. Never average scores to form M. Excluding run 11, at gap 0.500 P and H use 428380 / 2900000, M uses 837021 / 5800000 and B uses 408641 / 2900000. At exactly 0.580 H, M and B all use 649748 / 2900000 and P stays fixed. No refitting, tuning or selection of earlier winners.

## What could this study detect?

Use 1,280 consecutive new blocks of 327,680 candidates after [#5458](https://github.com/ivanbaluta/whales2human/blob/5129cf2eab3bcc8d38ca7dce00951559ecb197d0/experiments/noise-borrow/half29-plan.md), IDs 6794217536-7213647935 inclusive. Pass each first ID as a full Python integer. From [earlier screens at 0.50](upper.txt) expect about 3.51 million eligible histories. Do not extend the sample.

A separate reader checked sensitivity using [the previous standard errors](https://github.com/ivanbaluta/whales2human/blob/5129cf2eab3bcc8d38ca7dce00951559ecb197d0/experiments/noise-borrow/half29.txt). At 0.135537 and 0.019570 millionths of a correlation unit for the full gain and the margin, respectively, a normal approximation with the critical value below gives about 90% power per comparison at 4.89 standard errors (0.663 and 0.096 millionths), hence at least about 80% jointly by the union bound. This planning scenario assumes unchanged standard errors. The shift and the new group mix could change them.

## New noise and eligibility

Adapt [the #5458 code](https://github.com/ivanbaluta/whales2human/blob/81fc50ce881b713a8aee7991a095c123f947f19b/experiments/noise-borrow/half29.py) using the [#5420 generator](retain29.py) with [the #5393 loss calculation](mid30.py) for P, M and B. H takes the loss of P below the cutoff and B otherwise.

Use Python 3.12.10, NumPy 2.2.6, binary64 and one BLAS thread. Apply the 0.50 column for both the angle and mean shift in the [conditional generator](near.py) to 500 samples at 12.5 Hz on three independent stationary Gaussian axes, unit variance and lag-one correlation 0.5. For each block use independent NumPy default_rng (PCG64) streams [seed, first ID of block, 25] with standard normals in row-major order by ascending ID. Use one shift of RMS 0.50 across axes, s = (sqrt(3) times 0.50, 0, 0) by rotational symmetry.

1. Using zero-based half-open slices, J takes mean(0:187) minus mean(375:437) and mean(188:375) minus mean(438:500). For R[i,j] = 0.5 to the power |i-j| use K = J R J-transpose and A = R J-transpose inverse(K). Draw Z of shape (2,3) per ID from seed 5135. Set D = lower Cholesky(K) times Z. Add s to each row of D for the angle test. Require their cosine clipped to [-1,1] strictly below 0.5.
2. For angle survivors only draw u of shape (500,3) with seed 5290. Start X0[0] = u[0] then X0[i] = 0.5 X0[i-1] + sqrt(0.75) u[i]. Restore X = X0 + A (D - J X0) using unshifted D. Check J A = identity, (I - A J) R (I - A J)-transpose + A K A-transpose = R and J X = D within 1e-12.
3. Add s to rows 0-374. O and T are per-axis means of those 375 shifted rows and the last 125 unchanged rows respectively. Divide sqrt(mean((O-T)^2)) across axes by the RMS of all 1,500 residuals around their segment means. Require [this current gap](rms.py) at least 0.475. Use unrounded values for all decisions. All methods score every eligible history.
4. For each ID choose all weights for all 30 runs before observing any continuation. From seed 5143 take an array of shape (64,50,3) per eligible ID in order of continuation, time and axis. Restart each continuation from X[499] including the first fresh innovation in the same recursion. Use the identical samples across methods. Subtract w O + (1-w) T. Estimate lag-one correlation as twice the sum of adjacent products divided by the sum of squared endpoints over all axes and 49 pairs. Use the equivalent expression below and check it against the direct estimate at the constant weight for exclusion 1. Use tolerance 1e-12. Keep negative estimates. Stop on invalid shapes, nonfinite values, zero norms, nonpositive scale or energy, absolute correlation at least one or failed checks.

Use the [#5326 quadratic](tune.py) for speed. With p, q adjacent endpoints of the continuation after subtracting T, d = O-T and V = sum((p-q)^2), the correlation is 1 - V/(a + w(b + wc)). Sum over pairs and axes for a = sum(p² + q²) and b = -2 sum((p+q)d), and over axes for c = 98 sum(d²). Require V and c positive and a - b²/(4c) > V/2. For each history and rule average the 64 squared errors against 0.5 first. Pool those losses over all eligible histories for each rule and take the square root for root mean squared error (RMSE). Keep block counts and loss sums so a block with fewer histories contributes proportionally.

## Paired decision

For each exclusion calculate five signed differences in RMSE, then give each exclusion equal weight.

- D = P minus B, the full gain.
- G = P minus M, the midpoint gain.
- H minus M, the benefit of taking half the lower adjustment over leaving it at the constant.
- M minus B, the cost of stopping halfway.
- G minus 0.90 times D, the margin above the target.

The primary prediction requires both mean D and mean margin to have lower limits strictly above zero. If mean D clears zero and the upper limit for mean margin is below zero, the retention prediction fails. Otherwise leave it unresolved. Without a clearly positive D there is no established full gain to retain. Report the ratio of mean G to mean D only when D clears zero. Never average ratios. The two direct comparisons with H and B are secondary and do not determine retention.

Use the [paired block jackknife](same30-plan.md#paired-decision). Omit each candidate block from all 120 scores at once. Recompute each RMSE using the remaining loss sums and actual eligible count. Recalculate the differences and their means. Require both groups and positive RMSEs overall and after each omission. For 1,280 omission estimates d with average m, SE = sqrt((1279/1280) sum((d-m)^2)).

Center approximate simultaneous 95% intervals on the full estimates with half-width 3.6062769068484504 SE (Student t at 1 - 0.025/155, 1,279 degrees of freedom, Bonferroni over 150 individual and five mean comparisons). Decide before rounding. For each contrast call a lower limit above zero positive, an upper limit below zero negative, otherwise or with zero SE unresolved. Apply the mean rule to individual exclusions descriptively. The overlapping training sets and shared test observations preclude treating rows as independent trials. Inference is conditional on these fitted values.

For interpretation also report the point estimate P minus H by subtracting H minus M from P minus M. This measures the upper change alone. H minus M and M minus B measure two steps in the lower group. These differences telescope on the overall RMSE scale. No extra interval or decision for P minus H.

Report screen counts, scores, limits, SEs, omission ranges, the smallest and largest margin, and counterexamples. Show the effect of omitting the largest eligible block. Break ties by lowest index.

## Checks and replay

Test explicit row deletion, cutoff ties, midpoint arithmetic, agreeing and differing predictions, large IDs, paired calculations and possible verdicts using constructed and old examples. Reproduce all 120 P, H, M and B loss sums in the first old #5458 block with the original shift of 0.45. Independently regenerate new blocks 0, 40, ..., 1240 with explicit row deletion, direct centering and adjacent products. Check the required ties at history level, counts and all 3,840 loss sums on those blocks within 1e-12. Recalculate the 155 intervals and decisions independently from the complete block table. Resolve discrepancies before reporting.

Run `python3 -I experiments/noise-borrow/test_transfer29.py` and `python3 -I experiments/noise-borrow/transfer29.py`. Optional `--blocks PATH` saves a NumPy row per block with first ID, angle count, lower and upper counts, then 30 loss sums each for P, H, M and B in excluded-run order.
