# Do the groups still differ at almost identical current RMS gaps?

T-2648 · @ivanbaluta · 1 January 2027 · before generating new histories

[In #5462](https://github.com/ivanbaluta/whales2human/blob/fd7154aa2de206b1863212e6ebbd8a552cc9a01e/theories/current/above-paired.md) the upper weight won on histories that stayed high and the constant won on those crossing upward. We share frozen weights and a noise model but no test histories or animal encounters. If the current normalized gap alone explains this difference, matching it closely should remove the contrast. We predict that the constant will still do better relative to the upper weight on crossings than on histories that stayed high. Even at the same gap, the direction and scale of a change can differ.

We saw #5462 and its predecessors, including [#5293](../../theories/current/matched-gap.md) on crossing 0.475 with different weights, [#5314](../../theories/current/gap-choice.md) and [#5336](../../theories/failed/local-constant.md). This is a new synthetic [click matching](../../discoveries/click-imprint.md) calibration test. It has no recordings, acoustic distinction, caller, listener, behavioral outcome or translation milestone.

## What could this study detect?

Use exactly 2,560 consecutive blocks of 327,680 new candidates, IDs 8052508736-8891369535 inclusive. Group every 20 consecutive blocks in ID order into one of 128 independent matching pools. Never extend the sample. Use the full Python integer for each first ID.

For planning we regenerated only the gaps from the first 32 old #5462 blocks, trying pools of 1, 4, 8, 16 and 32 blocks and absolute tolerances from 0.000001 to 0.0001. One 32-block pool gave 62 mutual pairs within 0.00005 and 39 within 0.00001. Two 16-block pools gave 61 and 22. We chose 20 blocks to keep both a close match and enough independent pools. No old case contributes to the scores.

The old group standard errors and counts imply a rough standard deviation of 1,346 millionths of a correlation unit for a difference on one independent pair, assuming the matched histories have the same variability. With 4,800 pairs the critical value below plus 1.282 gives about 90% power for a difference of 101 millionths by normal approximation. The old unmatched difference was 101.78905. Selection, different variances and dependence within pools can change this projection. A smaller residual contrast may remain unresolved.

## Weights and histories

Use all 30 rows of [the #5351 table](refits-fit.txt), matching [the original](https://github.com/ivanbaluta/whales2human/blob/61a16ddcbe032d37abad1de3b0d375dcf9f55116/experiments/noise-borrow/refits-fit.txt) with SHA-256 `6e57be7011be337a972d7175bebb8e796c2a07064dd5ac04108f3fc3f133c0e6` after normalizing CRLF to LF, including the last newline. For row i, subtract its integer indices k_low, k_high and k_pool from the respective sums 421128, 680135 and 442560. Divide each result by 2900000. Keep full precision. Each remaining training set has equal weight regardless of count.

Call the means lower, upper and constant, respectively. The constant was fitted on all eligible histories in a training run. The other two were fitted within their respective groups. The weight applies to the older 30 seconds of a 40-second history. The latest 10 seconds get the rest. No refitting or selection of winners. Above or at the 0.580 cutoff, L uses the constant and B uses the upper weight. Below it the rules agree, so we count and exclude those histories at 0.50. Excluding run 11 gives L = 428380/2900000 and B = 649748/2900000.

Use Python 3.12.10, NumPy 2.2.6, binary64 and one BLAS thread. Use the [conditional generator](near.py) with three independent stationary Gaussian axes sampled at 12.5 Hz, unit variance and lag-one correlation 0.5. By rotational symmetry use s = (sqrt(3) times r, 0, 0) for each RMS shift r in (0.45, 0.50). For each block use independent NumPy default_rng (PCG64) streams [seed, first ID of block, 25] with standard normals drawn in row-major order by ascending ID.

1. Using zero-based half-open slices, J takes mean(0:187) minus mean(375:437) and mean(188:375) minus mean(438:500). For R[i,j] = 0.5 to the power |i-j| use K = J R J-transpose and A = R J-transpose inverse(K). Draw Z of shape (2,3) per ID from seed 5135. Set D = lower Cholesky(K) times Z. For each shift separately add its s to both rows of D for the angle test. Require their cosine clipped to [-1,1] strictly below 0.5.
2. Only for IDs passing both angle tests draw one u of shape (500,3) with seed 5290. Start X0[0] = u[0] then X0[i] = 0.5 X0[i-1] + sqrt(0.75) u[i]. Restore X = X0 + A (D - J X0) using unshifted D. Check J A = identity, (I - A J) R (I - A J)-transpose + A K A-transpose = R and J X = D within 1e-12.
3. At each shift add its s to rows 0-374 of the same X. O and T are per-axis means of those 375 shifted rows and the last 125 unchanged rows respectively. Divide sqrt(mean((O-T)^2)) across axes by the RMS of all 1,500 residuals around their segment means. Require [this current gap](rms.py) at least 0.475 at both shifts. Count the 0.50 gap screen first, then the intersection. Use unrounded values throughout.
4. Keep only histories with current normalized RMS gap g50 at least 0.580 at shift 0.50. Label them LH if the corresponding gap at 0.45 was below 0.580 and HH otherwise. LH crossed upward and HH stayed high. The unpaired comparison uses all these histories. Both rules score only at shift 0.50.

## Matching before continuations

Within each pool, for each LH find the HH minimizing absolute difference in g50. Independently do the reverse. Break ties by lower candidate ID. Use only mutual first choices. Accept distances at most 0.00005, one thousandth of the shift increment. For sensitivity retain the subset at most 0.00001. Never reuse a history, rematch after rejection or match across pools. No partner means abstention for the matched comparison only. Keep empty pools in the analysis. For example, with one HH at 0.62000 and LH at 0.62002 and 0.62004, only the first LH pairs and neither qualifies under the tighter limit.

Report the flow through both screens, each group's unmatched count, mutual and retained pairs, group means of g50 and the median, maximum and mean absolute gap difference plus the signed mean (LH minus HH) for both tolerances. Report the observed gap range and the number of pairs in each pool. Restrict conclusions to matched histories.

## Score at 0.50

Choose both weights for every exclusion before observing any continuation. For each block draw from seed 5143 one array of shape (64,50,3) per high ID (LH or HH) in ascending ID order, then by continuation, time and axis. Include unpaired IDs. Restart each continuation from X[499] including the first fresh innovation in the same recursion. Use the identical samples across methods, subsets and exclusions. Subtract w O + (1-w) T. Estimate lag-one correlation as twice the sum of adjacent products divided by the sum of squared endpoints over all axes and 49 pairs. Use the equivalent expression below and check it against the direct estimate at the constant weight for exclusion 1. Use tolerance 1e-12. Keep negative estimates. Stop on invalid shapes, nonfinite values, zero norms, nonpositive scale or energy, absolute correlation at least one or failed checks.

Use the [#5326 quadratic](tune.py) for speed. With p, q adjacent endpoints of the continuation after subtracting T, d = O-T and V = sum((p-q)^2), the correlation is 1 - V/(a + w(b + wc)). Sum over pairs and axes for a = sum(p² + q²) and b = -2 sum((p+q)d), and over axes for c = 98 sum(d²). Require V and c positive and a - b²/(4c) > V/2. For each history and rule average the 64 squared errors against 0.5 first. Pool those losses over the selected histories for each population and rule and take the square root for root mean squared error (RMSE). Weight histories equally within each group, regardless of pool size. The generator stores T and T + 0.24691 d. Recover d by subtraction and division by 0.24691.

## Paired decision

For each exclusion compute G = RMSE(B) minus RMSE(L) within each group. Positive favors L. D = G(LH) minus G(HH). Estimate G(LH), G(HH) and D for all high histories, accepted pairs and tight pairs. Also report attenuation = D(all) minus D(matched) and sensitivity = D(tight) minus D(matched). Average each of these 11 contrasts over the 30 exclusions.

We predict a positive mean D(matched). Support requires its lower interval limit above zero. An upper limit below zero fails the prediction. Otherwise the test is unresolved. Only claim opposite winners if the two matched group intervals clear zero in opposite directions. Assess attenuation and sensitivity by their own intervals. An interval including zero cannot establish equality. Zero standard error is unresolved. If any required group is absent overall or after any omission, stop as insufficient coverage. Never substitute an unmatched score.

Use the [paired jackknife](same30-plan.md#paired-decision), dropping each whole pool in turn across both groups, all selections and all exclusions. No surviving pairs change because pools match independently. Recompute counts, RMSEs, contrasts and means. For omission estimates v with mean m, SE = sqrt((127/128) sum((v-m)^2)). Center approximate simultaneous 95% intervals on full estimates with half-width 3.9151071869739544 SE (Student t at 1 - 0.025/341, 127 degrees of freedom, Bonferroni for 11 contrasts across 30 exclusions and their mean). Decide before rounding. The exclusions share noise and training runs. Inference conditions on those weights.

Report all scores, intervals, SEs, omission ranges and counterexamples, including omission of the pool with most accepted pairs, breaking ties by first ID.

## Checks and replay

Test matching ties, cutoff ties, empty groups, unpaired cases, nested selections, equal losses, omissions and decisions. Check the first old pool starting at 7633078336 before scoring. Independently regenerate new pools 0 and 64 by full distance comparisons, explicit row deletion, direct centering and adjacent products. Verify counts, pair IDs, distances and 720 loss sums to 1e-12 (1e-9 for sums of gaps). Independently check all 341 intervals and decisions from the full pool table.

Run `python3 -I experiments/noise-borrow/test_rms29.py` and `python3 -I experiments/noise-borrow/rms29.py`. Optional `--blocks PATH` saves the 128 rows and `--pairs PATH` saves mutual pairs for diagnostics. Use fresh paths.
