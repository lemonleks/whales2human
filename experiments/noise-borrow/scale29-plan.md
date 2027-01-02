# Does within-segment noise scale mask the difference at matched RMS gaps?

T-2648 · @ivanbaluta · 1 January 2027 · before generating new histories

[In #5468](https://github.com/ivanbaluta/whales2human/blob/c7e14147796ca9e0ecf3b8c768654d88cf148bb8/theories/current/tight-paired.md) the relative advantage of a constant over an upper weight differed by +135.194 millionths of a correlation unit between crossings and histories that stayed high, even within 0.00001 on current normalized gap. We share the model and weights but no new test histories or animal encounters. We will give both partners the same distribution of residual noise scales while preserving each normalized gap. If scale accounts for the previous positive difference, balancing scale should shrink it. We predict the reverse.

We have seen the results of [#5464](https://github.com/ivanbaluta/whales2human/blob/f97c7ce587ff03afd693aad0a77fdc264e8a65be/theories/current/rms-paired.md), #5468, [#5293](../../theories/current/matched-gap.md), [#5314](../../theories/current/gap-choice.md), [#5336](../../theories/failed/local-constant.md) and their predecessors. We use the [unchanged pairing code](https://github.com/ivanbaluta/whales2human/blob/26349bac538ef9bc52d2473ee4922555c35e7efd/experiments/noise-borrow/rms29.py) (Git blob `0c7471e5707ab5fb89a189ff28bbe017ec9d2c83`). This synthetic [click matching](../../discoveries/click-imprint.md) calibration test has no recordings, acoustic cue, caller, recipient, behavioral outcome or translation milestone.

## What could this study detect?

As an exploratory check before the new run, reuse the four [#5468 control pools](https://github.com/ivanbaluta/whales2human/blob/7cb1fa5fbc42260b882812a632f168c9ad2a1f7a/experiments/noise-borrow/tight29-plan.md) at zero-based indices 0, 64, 128 and 192, starting the old range at 8891369536. Check all 103 tight pairs, original losses and labels. Report old point estimates only. Do not alter the method or sample size in response.

Use exactly 5,120 consecutive blocks of 327,680 new candidates, IDs 10569091136-12246812735 inclusive. Pool every 20 consecutive blocks in ID order into one of 256 independent matching pools. Use the full Python integer for each first ID. No extensions or early stopping.

We expect about 6,361 tight pairs. With the previous SE of 17.043 millionths, the critical value below plus 1.282 would give about 90% power at 89.2 millionths for the original between-group contrast by normal approximation. The primary change uses identical pairs and innovations. Its SE is unknown. If it is 1, 5 or 10 millionths, the corresponding approximate 90% thresholds are 5.2, 26.2 or 52.3 millionths. These are sensitivity scenarios, not evidence of a scale effect.

## Weights and histories

Use all 30 rows of [the #5351 table](refits-fit.txt), matching [the original](https://github.com/ivanbaluta/whales2human/blob/61a16ddcbe032d37abad1de3b0d375dcf9f55116/experiments/noise-borrow/refits-fit.txt) with SHA-256 `6e57be7011be337a972d7175bebb8e796c2a07064dd5ac04108f3fc3f133c0e6` after normalizing CRLF to LF, including the last newline. For row i, subtract its integer indices k_low, k_high and k_pool from the respective sums 421128, 680135 and 442560. Divide each result by 2900000. Keep full precision. Each remaining training set has equal weight regardless of count.

Call the means lower, upper and constant, respectively. The constant was fitted on all eligible histories in a training run. The other two were fitted within their respective groups. The weight applies to the older 30 seconds of a 40-second history. The latest 10 seconds get the rest. No refitting or selection of winners. Above or at the 0.580 cutoff, L uses the constant and B uses the upper weight. Below it the rules agree, so we count and exclude those histories at 0.50. Excluding run 11 gives L = 428380/2900000 and B = 649748/2900000.

Use Python 3.12.10, NumPy 2.2.6, binary64 and one BLAS thread. Use the [conditional generator](near.py) with three independent stationary Gaussian axes sampled at 12.5 Hz, unit variance and lag-one correlation 0.5. By rotational symmetry use s = (sqrt(3) times r, 0, 0) for each RMS shift r in (0.45, 0.50). For each block use independent NumPy default_rng (PCG64) streams [seed, first ID of block, 25] with standard normals drawn in row-major order by ascending ID.

1. Using zero-based half-open slices, J takes mean(0:187) minus mean(375:437) and mean(188:375) minus mean(438:500). For R[i,j] = 0.5 to the power |i-j| use K = J R J-transpose and A = R J-transpose inverse(K). Draw Z of shape (2,3) per ID from seed 5135. Set D = lower Cholesky(K) times Z. For each shift separately add its s to both rows of D for the angle test. Require their cosine clipped to [-1,1] strictly below 0.5.
2. Only for IDs passing both angle tests draw one u of shape (500,3) with seed 5290. Start X0[0] = u[0] then X0[i] = 0.5 X0[i-1] + sqrt(0.75) u[i]. Restore X = X0 + A (D - J X0) using unshifted D. Check J A = identity, (I - A J) R (I - A J)-transpose + A K A-transpose = R and J X = D within 1e-12.
3. At each shift add its s to rows 0-374 of the same X. O and T are per-axis means of those 375 shifted rows and the last 125 unchanged rows respectively. Divide sqrt(mean((O-T)^2)) across axes by the RMS of all 1,500 residuals around their segment means. Require [this current gap](rms.py) at least 0.475 at both shifts. Count the 0.50 gap screen first, then the intersection. Use unrounded values throughout.
4. Keep only histories with current normalized RMS gap g50 at least 0.580 at shift 0.50. Label them LH if the corresponding gap at 0.45 was below 0.580 and HH otherwise. LH crossed upward and HH stayed high. The unpaired comparison uses all these histories. Both rules score only at shift 0.50.

## Matching before continuations

Within each pool find the HH with the smallest absolute difference in g50 for each LH and independently do the reverse. Break ties by lower candidate ID. Retain only mutual first choices at distance at most 0.00001. No reuse, second choices or matching across pools. Count unmatched histories and abstain on them. Keep empty pools. Freeze IDs, LH/HH labels and weights before any manipulation or continuation. Do not reapply the 0.45 screen to modified histories.

## Exchange the scales

At 0.50 write d = O - T. Let S denote the pooled within-segment RMS of the original 1,500 residuals, with no correction for degrees of freedom. The generator stores T and T + 0.24691 d. Recover d by subtraction and division by 0.24691, then S = sqrt(mean(d²))/g50. Check this reconstruction against raw residuals in the independent calculation.

With c the cosine between d and the imposed shift, g45² = g50² - 0.1 g50 c / S + 0.0025 / S². Thus at fixed g50 and a sufficiently aligned shift, smaller S favors crossing. We predict smaller S on average for LH. A smaller S also reduces the distance the larger weight moves the center. It may protect that weight on LH and mask some of the original contrast. This is a hypothesis about the scorer, not an identity for its errors.

For each history put a = S_partner / S_self. Compare these conditions at shift 0.50.

1. **Own** keeps the history X after applying the 0.50 shift, center T + w d and last sample X[499].
2. **Swap** replaces all 500 samples by T + a (X - T). The recent mean stays T. Residual scale becomes S_partner and d becomes a d. Current g50, direction and angle stay fixed. Use center T + w a d and restart from T + a (X[499] - T).
3. **Center** uses the swapped center but the original last sample and continuation. This isolates the centering calculation. Swap minus center gives the additional effect of the changed starting state at that center.
4. **Mix** averages each history's own and swap squared losses with equal weight before taking any square roots. Within every pair each side now sees both observed scales once. This is the primary balanced comparison.

For instance if S is 0.98 versus 1.02, the two ratios are 1.02/0.98 and its reciprocal. With equal S all four conditions agree. A unit control must also verify that transforming the entire continuation about T by the same factor would leave correlation unchanged. Our actual swap keeps the fresh innovations in the original units. At fixed normalized gap we necessarily change raw mean distance with S. The comparison cannot separate those two quantities.

## Scoring

For each block draw shape (64,50,3) from seed 5143 per high ID (LH or HH), including unmatched histories, in ascending ID order then continuation, time and axis. Use the same innovations for both weights, all training exclusions and all conditions for that ID. For each of the 64 four-second continuations, start from the specified last sample, applying the same recursion as above including a fresh innovation at the first step. Subtract the condition's center. Estimate lag-one correlation as twice the sum of adjacent products divided by the sum of squared endpoints over all axes and 49 pairs. Check against the direct estimate at the constant weight for exclusion 1 within 1e-12. Keep negative estimates. Stop on nonfinite values, invalid shapes, nonpositive scale or energy, zero norms, absolute correlation at least one or failed checks.

Use the [#5326 quadratic](tune.py) for speed. With p, q adjacent endpoints of the continuation after subtracting T, d the applicable mean difference (original or scaled) and V = sum((p-q)^2), the correlation is 1 - V/(a + w(b + wc)). Sum over pairs and axes for a = sum(p² + q²) and b = -2 sum((p+q)d), and over axes for c = 98 sum(d²). Require V and c positive and a - b²/(4c) > V/2. For each history and rule average the 64 squared errors against 0.5 first. Pool those losses over the selected histories for each population and rule and take the square root for root mean squared error (RMSE). Weight histories equally within each group, regardless of pool size.

## Paired decision

G = RMSE(B) minus RMSE(L) within each group, positive favoring the constant L. D = G(LH) minus G(HH). For each training exclusion and their equal mean report G(LH), G(HH) and D for each of own, mix, swap and center. Also report the four differences of D below.

- **Effect (primary)** = mix minus own. We predict a positive mean. Support requires an interval above zero. An interval below zero fails the prediction and indicates attenuation. Otherwise the result is unresolved. Check D(mix) separately for a remaining group difference.
- Exchange = swap minus own.
- Centers = center minus own.
- Endpoint = swap minus center. Require centers plus endpoint to equal exchange to 1e-12.

Two further comparisons use one observation per pair. Scale is the mean S(LH) minus S(HH), predicted negative. Rank is the fraction with S(LH) below S(HH), ties worth half, minus 0.5. Report both independently of the primary verdict. Zero SE is unresolved. Stop for insufficient coverage if no pair remains overall or after any pool omission.

Use the [paired jackknife](same30-plan.md#paired-decision), dropping each whole pool in turn across both groups, all selections and all exclusions. No surviving pairs change because pools match independently. Recompute counts, RMSEs, contrasts and means. For omission estimates v with mean m, SE = sqrt((255/256) sum((v-m)^2)). Center approximate simultaneous 95% intervals on full estimates with half-width 3.952000404000467 SE (Student t at 1 - 0.025/498, 255 degrees of freedom, Bonferroni for 16 contrasts across 30 exclusions and their mean plus two scale contrasts). Decide before rounding. The exclusions share noise and training runs. Inference conditions on those weights.

Report screen counts, matched and unmatched counts, gap distances and range, group means of S and gap, counts per pool, scores, intervals, omission ranges and counterexamples. Show omission of the largest pool by tight pair count, breaking ties by lowest ID.

## Checks and replay

Test ties, no partner, invariance, loss mixing, pairing of omissions and the decision rule. Independently reconstruct old pool 0 and new pools 0, 64, 128 and 192 using exhaustive distances, raw residuals, explicit training row deletion and direct adjacent products. Check counts and IDs exactly, individual gaps, scales and each of 1,440 new loss sums within 1e-12 (1e-9 for sums of gaps and scales). Recompute all 498 intervals and decisions independently from the complete pool table.

Run `python3 -I experiments/noise-borrow/test_scale29.py`, `python3 -I experiments/noise-borrow/scale29.py --old` for the four old pools and `python3 -I experiments/noise-borrow/scale29.py` for the fresh test. Optional `--blocks PATH` and `--pairs OTHER_PATH` save the totals and tight pairs to new NumPy files.
