# Does changing only the lower weight beat the full rule at 0.50 but lose at 0.45?

T-2648 · @ivanbaluta · 1 January 2027 · before generating new histories

[At 0.50 in #5460](https://github.com/ivanbaluta/whales2human/blob/85158f47847eb76c74499988ba4ce824d0512c63/theories/failed/half-transfer.md) changing the upper weight alone raised mean error. [At 0.45 in #5458](https://github.com/ivanbaluta/whales2human/blob/5129cf2eab3bcc8d38ca7dce00951559ecb197d0/theories/current/half-retention.md) it lowered error. We share their fitted weights and noise model, with no shared test histories or animal encounters. We predict that changing only the lower weight will beat the constant at both shifts and beat the full rule only at 0.50. A change in which histories qualify might explain the reversal. If the reversal persists on exactly the same histories and continuations, selection alone cannot explain it.

We saw those results, [#5250](../../theories/current/shared-histories.md) on paired shifts with other weights, [#5336](../../theories/failed/local-constant.md) and their predecessors. The prediction comes from the old scores. Those histories are for planning and code checks only. This is a synthetic [click matching](../../discoveries/click-imprint.md) calibration test. It has no recordings, callers, recipients, sounds, behavior or translation milestone.

## Three frozen rules

Use all 30 rows of [the #5351 table](refits-fit.txt), matching [the original](https://github.com/ivanbaluta/whales2human/blob/61a16ddcbe032d37abad1de3b0d375dcf9f55116/experiments/noise-borrow/refits-fit.txt) with SHA-256 `6e57be7011be337a972d7175bebb8e796c2a07064dd5ac04108f3fc3f133c0e6` after normalizing CRLF to LF, including the last newline. For row i, subtract its integer indices k_low, k_high and k_pool from the respective sums 421128, 680135 and 442560. Divide each result by 2900000. Keep full precision. Each remaining training set has equal weight regardless of count.

Call the means lower, upper and constant, respectively. The constant was fitted on all eligible histories in a training run. The other two were fitted within their respective groups. The weight applies to the older 30 seconds of a 40-second history. The latest 10 seconds get the rest. No refitting or selection of winners.

| Rule | Gap below [0.580](../../theories/current/gap-choice.md) | Gap at least 0.580 |
| --- | --- | --- |
| P | Constant | Constant |
| L | Lower | Constant |
| B | Lower | Upper |

For example, excluding run 11 gives lower, upper and constant numerators 408641, 649748 and 428380. At gap 0.500 L agrees with B. At 0.580 L agrees with P. Recalculate the gap and group at each shift even on shared histories.

## What could this study detect?

Use 1,280 new consecutive blocks of 327,680 candidates, IDs 7213647936-7633078335 inclusive. Pass each first ID as a full Python integer. Do not extend the sample. From #5250 expect about 1.4 million eligible at both shifts.

For planning we reconstructed the old loss sums for L as P plus B minus the loss of the old upper-only rule, before taking square roots. A separate reader estimated jackknife standard errors for the two mean gains P minus L and B minus L at 0.0373 and 0.1296 millionths of a correlation unit at 0.45, and 0.0367 and 0.1556 at 0.50. At unchanged precision a normal approximation with the cutoff below gives about 90% power per contrast at 5.15 standard errors (0.192, 0.667, 0.189 and 0.801 millionths respectively). This scenario gives no guarantee for a joint decision or the intersection.

## One history and one set of continuations per ID

Use Python 3.12.10, NumPy 2.2.6, binary64 and one BLAS thread. Use the [conditional generator](near.py) with three independent stationary Gaussian axes sampled at 12.5 Hz, unit variance and lag-one correlation 0.5. By rotational symmetry use s = (sqrt(3) times r, 0, 0) for each RMS shift r in (0.45, 0.50). For each block use independent NumPy default_rng (PCG64) streams [seed, first ID of block, 25] with standard normals drawn in row-major order by ascending ID.

1. Using zero-based half-open slices, J takes mean(0:187) minus mean(375:437) and mean(188:375) minus mean(438:500). For R[i,j] = 0.5 to the power |i-j| use K = J R J-transpose and A = R J-transpose inverse(K). Draw Z of shape (2,3) per ID from seed 5135. Set D = lower Cholesky(K) times Z. For each shift separately add its s to both rows of D for the angle test. Require their cosine clipped to [-1,1] strictly below 0.5.
2. For IDs passing either angle test draw one u of shape (500,3) with seed 5290. Start X0[0] = u[0] then X0[i] = 0.5 X0[i-1] + sqrt(0.75) u[i]. Restore X = X0 + A (D - J X0) using unshifted D. Check J A = identity, (I - A J) R (I - A J)-transpose + A K A-transpose = R and J X = D within 1e-12.
3. At each shift add its s to rows 0-374 of the same X. O and T are per-axis means of those 375 shifted rows and the last 125 unchanged rows respectively. Divide sqrt(mean((O-T)^2)) across axes by the RMS of all 1,500 residuals around their segment means. Require both the angle test and [this current gap](rms.py) at least 0.475 at that shift. Use unrounded values for all decisions. All methods score every eligible history.
4. For each ID choose all weights for both shifts and all 30 runs before observing any continuation. From seed 5143 take an array of shape (64,50,3) per ID eligible at either shift, once for the union, in order of continuation, time and axis. Restart each continuation from X[499] including the first fresh innovation in the same recursion. Use the identical samples across shifts, methods and exclusions. Subtract w O + (1-w) T. Estimate lag-one correlation as twice the sum of adjacent products divided by the sum of squared endpoints over all axes and 49 pairs. Use the equivalent expression below and check it against the direct estimate at the constant weight for exclusion 1. Use tolerance 1e-12. Keep negative estimates. Stop on invalid shapes, nonfinite values, zero norms, nonpositive scale or energy, absolute correlation at least one or failed checks.

Use the [#5326 quadratic](tune.py) for speed. With p, q adjacent endpoints of the continuation after subtracting T, d = O-T and V = sum((p-q)^2), the correlation is 1 - V/(a + w(b + wc)). Sum over pairs and axes for a = sum(p² + q²) and b = -2 sum((p+q)d), and over axes for c = 98 sum(d²). Require V and c positive and a - b²/(4c) > V/2. For each history and rule average the 64 squared errors against 0.5 first. Pool those losses over the selected histories for each population and rule and take the square root for root mean squared error (RMSE). Keep block counts and loss sums so a block with fewer histories contributes proportionally.

## Paired decision

Let E45 and E50 include everyone eligible at the respective shift. Let M45 and M50 score the intersection at each shift. For both P minus L and B minus L use differences in RMSE, positive favoring L. Calculate separately for each exclusion, then give the 30 exclusions equal weight. For each comparison also calculate S = E50 minus E45, C = M50 minus M45 and R = S minus C. These are differences of gains. C holds membership fixed but allows histories to cross 0.580. R measures how much the change differs under separate eligibility and common membership.

The primary prediction requires the four mean signs for (P minus L, B minus L) at E45 and then E50 to be (+, -, +, +) with simultaneous intervals clearing zero. Any clearly opposite result fails the prediction. Otherwise missing support leaves it unresolved. Separately, require a negative B minus L at 0.45 and a positive one at 0.50 to claim that reversal in either population. A significant C by itself does not establish a reversal. Test S, C and R directly. A nonzero R shows sensitivity to selection. Avoid interpreting an interval spanning zero as equality.

Use the [paired block jackknife](same30-plan.md#paired-decision). Omit each candidate block from all 360 scores at once. Recompute each RMSE from the remaining loss sums and actual eligible count, then the gains, changes and their means. Require both gap groups and positive RMSEs in every population overall and after each omission. For the 1,280 omission estimates d with average m, SE = sqrt((1279/1280) sum((d-m)^2)).

Center approximate simultaneous 95% intervals on the full estimates with half-width 3.8681009327044356 SE (Student t at 1 - 0.025/434 with 1,279 degrees of freedom, Bonferroni across 14 contrasts for 30 exclusions and their mean). A lower limit above zero is positive, an upper limit below zero negative, otherwise or with zero SE unresolved. Decide before rounding. Exclusions overlap and use the same noise. Inference is conditional on the frozen weights.

Report the angle counts and the 3 by 3 transitions between out, lower and upper groups. Include scores, limits, SEs, omission ranges and counterexamples. Show the effect of dropping the block with the most distinct eligible IDs in the union, breaking ties by lowest ID.

## Checks and replay

Test paired membership, boundary ties, rule agreement, row deletion, large IDs, paired omissions and possible verdicts using constructed or old examples. Check the first old block of each predecessor with its original single-shift sampling and the loss identity above. Independently regenerate blocks 0, 40, ..., 1240 with explicit row deletion and direct centering and adjacent products. Require matching counts, expected rule ties per history and agreement within 1e-12 on all 11,520 loss sums. Independently recalculate all 434 intervals and decisions on the full table. Resolve discrepancies before reporting.

Run `python3 -I experiments/noise-borrow/test_lower29.py` and `python3 -I experiments/noise-borrow/lower29.py`. Optional `--blocks PATH` saves rows containing the first ID, angle counts at 0.45, 0.50 and both, then the transition matrix in row order (0.45 rows, 0.50 columns), then loss sums in order of population (E45, E50, M45, M50), rule (P, L, B) and excluded run (1-30).
