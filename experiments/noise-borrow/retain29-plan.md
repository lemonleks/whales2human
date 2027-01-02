# Does changing only the upper weight keep at least 90% of the gain?

T-2648 · @ivanbaluta · 31 December 2026 · before generating new histories

[In #5416](https://github.com/ivanbaluta/whales2human/blob/d0e2ba3d0d584766fad1f00796bc48727d9db488/theories/current/matched-constant.md) two averaged weights beat an averaged constant. On 32 control blocks the upper group contributed 96.83% of that difference. We share the fitted weights and noise model, with no shared test histories or encounters. A positive margin above 90% on fresh noise would show that changing only the upper weight retains most of the benefit. The alternative is that small losses below the cutoff accumulate across the much larger lower group.

We have seen the [original fits](../../theories/current/refit-runs.md), [#5360](../../theories/current/shared-panel.md), [#5411](https://github.com/ivanbaluta/whales2human/blob/0e8440ec19fc9d89f8edc0940cee95f26dae138a/theories/current/both-weights.md), #5416 and [#5389](https://github.com/ivanbaluta/whales2human/blob/cf8282de2abf5c8c44a35eb8a9d1b9c92d0e69ca/theories/current/upper-panel.md). The last study estimated 89.88% on 28 selected individual fits and left 90% unresolved. Here all 30 exclusions use averages of the remaining training runs. This tests background calibration for [click matching](../../discoveries/click-imprint.md) on synthetic noise only. No acoustic distinction, caller, recipient, behavior, recording or translation milestone is at issue.

## Frozen rules

Use all 30 rows of [the #5351 table](refits-fit.txt), matching [the original](https://github.com/ivanbaluta/whales2human/blob/61a16ddcbe032d37abad1de3b0d375dcf9f55116/experiments/noise-borrow/refits-fit.txt) with SHA-256 `6e57be7011be337a972d7175bebb8e796c2a07064dd5ac04108f3fc3f133c0e6` after normalizing CRLF to LF, including the last newline. For row i, subtract its integer indices k_low, k_high and k_pool from the respective sums 421128, 680135 and 442560. Divide each result by 2900000. Keep full precision. Each remaining training set has equal weight regardless of count.

| Rule | Gap below [0.580](../../theories/current/gap-choice.md) | Gap at least 0.580 |
| --- | --- | --- |
| P, constant | Mean pooled weight | Mean pooled weight |
| H, upper change only | Mean pooled weight | Mean upper weight |
| B, both changes | Mean lower weight | Mean upper weight |

The table uses the other 29 rows for every column. Each k_pool was trained on all eligible histories in its run and each k_low or k_high on its group. No refitting, rounding, threshold tuning or selection of earlier winners. For example, omitting run 11 gives P = 428380 / 2900000. At 0.500 H equals P and B is 408641 / 2900000. At exactly 0.580 H and B are both 649748 / 2900000. Weight w applies to the older 30 seconds, the remaining weight to the latest 10 seconds.

## What could this study detect?

Use 1,280 consecutive blocks of 327,680 fresh candidates after #5416, IDs 5955356736-6374787135 inclusive, using the full first ID of each block as a Python integer. Expect about 3.19 million eligible histories. Do not extend the sample.

For planning only, take standard errors in millionths of a correlation unit of 0.135172 for the full gain [from #5416](https://github.com/ivanbaluta/whales2human/blob/d0e2ba3d0d584766fad1f00796bc48727d9db488/experiments/noise-borrow/pool29.txt) and 0.033466 for the margin [from #5389](https://github.com/ivanbaluta/whales2human/blob/cf8282de2abf5c8c44a35eb8a9d1b9c92d0e69ca/experiments/noise-borrow/panel28.txt). With the cutoff below, the normal approximation gives about 90% power per comparison at 4.83 standard errors (0.653 and 0.162 millionths respectively), or at least about 80% jointly by the union bound. The populations and rules differ. Actual precision may differ too.

## New noise and eligibility

Reuse the [#5360 generation and loss calculations](same30.py) as in [#5416](https://github.com/ivanbaluta/whales2human/blob/02b1bc92b3d760d219fcf060a702a16aad2ea8ce/experiments/noise-borrow/pool29-plan.md). On each history H takes the loss of P below 0.580 and B otherwise, as in the [individual-fit comparison](https://github.com/ivanbaluta/whales2human/blob/33fd866832a2a7d64ed926f4301cfba0dd3e8059/experiments/noise-borrow/panel28-plan.md).

Use Python 3.12.10, NumPy 2.2.6, binary64 and one BLAS thread. Apply the 0.45 column of the [conditional generator](near.py) to 500 samples at 12.5 Hz on three independent stationary Gaussian axes, unit variance and lag-one correlation 0.5. For each block use independent NumPy default_rng (PCG64) streams [seed, first ID of block, 25] with standard normals in row-major order by ascending ID. Use one shift of RMS 0.45 across axes, s = (sqrt(3) times 0.45, 0, 0) by rotational symmetry.

1. Using zero-based half-open slices, J takes mean(0:187) minus mean(375:437) and mean(188:375) minus mean(438:500). For R[i,j] = 0.5 to the power |i-j| use K = J R J-transpose and A = R J-transpose inverse(K). Draw Z of shape (2,3) per ID from seed 5135. Set D = lower Cholesky(K) times Z. Add s to each row of D for the angle test. Require their cosine clipped to [-1,1] strictly below 0.5.
2. For angle survivors only draw u of shape (500,3) with seed 5290. Start X0[0] = u[0] then X0[i] = 0.5 X0[i-1] + sqrt(0.75) u[i]. Restore X = X0 + A (D - J X0) using unshifted D. Check J A = identity, (I - A J) R (I - A J)-transpose + A K A-transpose = R and J X = D within 1e-12.
3. Add s to rows 0-374. O and T are per-axis means of those 375 shifted rows and the last 125 unchanged rows respectively. Divide sqrt(mean((O-T)^2)) across axes by the RMS of all 1,500 residuals around their segment means. Require [this current gap](rms.py) at least 0.475. Use unrounded values for all decisions. All methods score every eligible history.
4. For each ID choose all weights for all 30 runs before observing any continuation. From seed 5143 take an array of shape (64,50,3) per eligible ID in order of continuation, time and axis. Restart each continuation from X[499] including the first fresh innovation in the same recursion. Use the identical samples across methods. Subtract w O + (1-w) T. Estimate lag-one correlation as twice the sum of adjacent products divided by the sum of squared endpoints over all axes and 49 pairs. Use the equivalent expression below and check it against the direct estimate at the constant weight for exclusion 1. Use tolerance 1e-12. Keep negative estimates. Stop on invalid shapes, nonfinite values, zero norms, nonpositive scale or energy, absolute correlation at least one or failed checks.

Use the [#5326 quadratic](tune.py) for speed. With p, q adjacent endpoints of the continuation after subtracting T, d = O-T and V = sum((p-q)^2), the correlation is 1 - V/(a + w(b + wc)). Sum over pairs and axes for a = sum(p² + q²) and b = -2 sum((p+q)d), and over axes for c = 98 sum(d²). Require V and c positive and a - b²/(4c) > V/2. For each history and rule average the 64 squared errors against 0.5 first. Pool those losses over all eligible histories for each rule and take the square root for root mean squared error (RMSE). Keep block counts and loss sums so a block with fewer histories contributes proportionally.

## Paired decision

For each exclusion calculate four signed differences in RMSE, then average each equally over exclusions.

- D = P minus B, the full gain.
- G = P minus H, the gain from changing only the upper weight.
- H minus B, the cost of leaving the lower weight at the constant.
- M = G minus 0.90 times D, the margin above the target.

The primary prediction requires both mean D and mean M to have lower limits strictly above zero. If mean D clears zero and the upper limit for mean M is below zero, the retention prediction fails. Otherwise leave it unresolved. Without a clearly positive D there is no established full gain to retain. Report the ratio of mean G to mean D only when D clears zero. Never average ratios. A separate reader pointed out that the old group share used the sum of the P and B RMSEs in its denominator. Here H has its own RMSE, so we test the actual gain.

Use the [paired block jackknife](same30-plan.md#paired-decision). Omit each candidate block from all 90 scores at once. Recompute each RMSE using the remaining loss sums and actual eligible count. Recalculate the differences and their means. Require both groups and positive RMSEs overall and after each omission. For 1,280 omission estimates d with average m, SE = sqrt((1279/1280) sum((d-m)^2)).

Center approximate simultaneous 95% intervals on the full estimates with half-width 3.5473335535785795 SE (Student t at 1 - 0.025/124, 1,279 degrees of freedom, Bonferroni over 120 individual and four mean comparisons). Decide before rounding. For each contrast call a lower limit above zero positive, an upper limit below zero negative, otherwise or with zero SE unresolved. Apply the mean rule to individual exclusions descriptively. The overlapping training sets and shared test observations preclude treating rows as independent trials. Inference is conditional on these fitted values.

Report screen counts, scores, limits, SEs, omission ranges, the smallest and largest margin, and counterexamples. Show the effect of omitting the largest eligible block. Break ties by lowest index.

## Checks and replay

Test explicit row deletion, exact cutoff ties, agreeing and differing predictions, large IDs, paired arithmetic and possible verdicts on constructed or old examples. Reproduce the first old #5416 block for all 60 P and B loss sums. Independently regenerate new blocks 0, 40, ..., 1240 with direct centering, adjacent products and explicit row deletion. Check both identities for H at history level, counts and 2,880 block loss sums within 1e-12. Independently recompute all 124 intervals and decisions on the full block table. Resolve discrepancies before reporting.

Run `python3 -I experiments/noise-borrow/test_retain29.py` and `python3 -I experiments/noise-borrow/retain29.py`. Optional `--blocks PATH` saves one NumPy row per block with first ID, angle count, lower and upper counts, then 30 loss sums each for P, H and B in excluded-run order.
