# Can fitting one residual scale cutoff beat both constant choices?

T-2648 · @ivanbaluta · 1 January 2027 · before drawing either sample

[In #5473](https://github.com/ivanbaluta/whales2human/blob/1b7bef8f32f077b90753a47c26dc5b89dd049ae9/theories/current/scale-choice.md) a cutoff of one beat the upper weight, but its gain against the constant was unresolved. We share that model, the two weights and a previously chosen gap range, with no shared training histories for the cutoff, test histories or animal encounters. To distinguish a poorly placed cutoff from a weak signal, fit the cutoff once on new data and require a useful improvement over both fixed choices on a second independent sample.

We have seen [#5471](https://github.com/ivanbaluta/whales2human/blob/e86489444ff32dbd1182b803668ff85ec83a806a/theories/current/scale-paired.md), #5473, [#5336](../../theories/failed/local-constant.md) and their predecessors. No previous evaluation history will enter optimization. The strongest alternative is that searching the tails finds a small apparent training gain by chance. This [click matching](../../discoveries/click-imprint.md) calibration test has no acoustic cue, caller, recipient, behavioral outcome, recording or translation milestone.

## What is fixed?

Use all 30 rows of [refits-fit.txt](refits-fit.txt) from [#5351](https://github.com/ivanbaluta/whales2human/blob/61a16ddcbe032d37abad1de3b0d375dcf9f55116/experiments/noise-borrow/refits-fit.txt). SHA-256 after converting CRLF to LF, including the final newline, is `6e57be7011be337a972d7175bebb8e796c2a07064dd5ac04108f3fc3f133c0e6`. For each exclusion i remove one training run and average the other 29 equally using [the original calculation](retain29.py). With integer grid columns k_pool and k_high use L = (442560 - k_pool[i])/2900000 and B = (680135 - k_high[i])/2900000. For example excluding run 11 gives 428380/2900000 and 649748/2900000. Use full precision.

L is the constant fitted across eligible training histories. B is the weight fitted in the upper group. Both weight the older 30 seconds, with the rest on the recent 10 seconds. Neither is retrained. The new rule A uses L when the observed residual RMS S is strictly below one fitted cutoff and B otherwise. It can also choose always L or always B. Fit one decision across all 30 exclusions. All choices see the same histories, weights and continuation draws. Neither selection nor eligibility uses an alternative shift, partner, true shift value or future samples from a history at prediction time.

## Two disjoint samples

Use blocks of 327,680 candidates, with no extensions or early stopping within a stage. Do not generate the test sample if training chooses a constant.

| Stage | Blocks | Candidates | Inclusive IDs |
| --- | ---: | ---: | --- |
| Fit | 640 | 209,715,200 | 12666243136-12875958335 |
| Test only if a switch wins | 1,280 | 419,430,400 | 12875958336-13295388735 |

Use Python 3.12.10, NumPy 2.2.6, binary64, one BLAS thread and independent PCG64 streams via NumPy default_rng([seed, first ID of block, 25]) for each seed below. Use full integer IDs and draw standard normals in ascending ID order, row-major within ID.

Use [conditional generation](near.py) at one RMS shift of 0.50. The shift is part of the data generator only. Use three independent stationary Gaussian axes with variance one and lag-one correlation 0.5 sampled at 12.5 Hz. By rotational symmetry add s = (sqrt(3) times 0.50, 0, 0) to the older segment.

1. With zero-based half-open slices, J takes mean(0:187) minus mean(375:437) and mean(188:375) minus mean(438:500). Define R[i,j] = 0.5 to the power |i-j|, K = J R J-transpose and P = R J-transpose inverse(K). For each candidate draw Z of shape (2,3) using seed 5135. Put D = lower Cholesky(K) times Z. Compute the cosine between the two rows of D after adding s to both. Clip to [-1,1]. Require cosine strictly below 0.5 (angle above 60 degrees).
2. For angle survivors only, use seed 5290 to draw u of shape (500,3). Set X0[0] = u[0], then X0[i] = 0.5 X0[i-1] + sqrt(0.75) u[i]. Restore X = X0 + P (D - J X0) with unshifted D. Check J P = identity, (I - P J) R (I - P J)-transpose + P K P-transpose = R and J X = D within 1e-12. Add s to rows 0 through 374.
3. Compute per-axis means O of the first 375 samples and T of the last 125. Subtract the respective segment mean on each axis. S is the square root of the sum of all 1,500 squared residuals divided by 1,500. Use the [normalized gap](rms.py) g = sqrt(mean((O-T)^2)) / S over the three axes. Keep 0.60133 <= g <= 0.63386 (rounded range from #5471). This implies the earlier 0.475 screen and 0.580 cutoff. Use unrounded g and S. Count angle failures and each side of the gap range separately. No matching or 0.45 screen. Score every survivor.
4. For each eligible history the observations end at sample 499. From seed 5143 draw (64,50,3) per survivor in continuation, time and axis order. Restart each four-second continuation from X[499] using the same recursion with a fresh innovation on the first step. Use identical samples for all methods and exclusions. For weight w subtract T + w(O-T). Estimate lag-one correlation as twice the sum of products of adjacent centered values divided by the sum of their squared endpoints over all axes and 49 adjacent pairs. Keep negative estimates. Check [the quadratic calculation](same30.py) against direct adjacent products at L for exclusion 1 within 1e-12. Stop on invalid sizes, zero norms, nonpositive scale or energy, nonfinite values, absolute correlation at least one or failed checks.
5. For each history and each fixed weight average the 64 squared errors against 0.5. A takes the loss of the weight it selects. For every candidate rule and exclusion average the losses over histories with equal weight before taking the square root. Use the equal mean of these 30 root mean squared errors (RMSEs) as the score. Stop on any invalid count or loss. A missing population of eligible histories overall or after any single test block omission is insufficient coverage.

## Fit and lock

Sort training histories by increasing S with ID as the secondary key. A split after i histories assigns L to the first i and B to the rest. Include every boundary between distinct observed scales. The cutoff is the first S on the B side, stored exactly as a hexadecimal binary64 value. Also include i = 0 (always B) and i = n (always L). No minimum tail size, interpolation or reversed rule. Calculate the scores by forward cumulative sums of L and reverse cumulative sums of B.

Select the lowest training score. On exact ties prefer L, then B, then the smallest cutoff. Use the same tie rule for the better fixed comparator. Report the winning score, best fixed score, number of distinct choices, runner-up, counts and the two scales and IDs bracketing a winning interior split. Training performance is descriptive. Apply no gain floor in training. Independently recover the winner via cumulative differences and recompute its score directly. Resolve any mismatch before committing the fit.

If a constant wins, stop with that training choice and no test claim. Otherwise commit the fit before generating test histories, apply it unchanged and compare with both fixed choices. Do not fit again after testing. If a selected side has no test cases, report that the switch collapsed to a fixed choice and cannot establish superiority.

## What could this study detect?

We predict that fitting will select a switch and it will reduce mean RMSE by more than **0.01% against each fixed choice** on the test set. This is a decision threshold for the simulation. There is no established minimum useful change for a recorder. A reduction of one part in 10,000 is about 7.18 millionths of a correlation unit near the earlier RMSE of 0.0718, about a third of the 22.58 millionths between fixed choices in #5473. We require this much to justify adding a scale-dependent choice. Do not use this margin to optimize the cutoff.

For the two new margins, if the standard errors stayed near the 1.8 to 2.0 millionths seen for raw gains in #5473, gains of roughly 15.5 millionths against both choices would give about 90% joint power by a normal approximation and a union bound (critical value plus 1.645). The selected tail size can change precision. Failure to resolve the margin does not imply zero effect.

## Paired test decision

For each exclusion compute four quantities on the test set. Report their means, in this order, with the 30 individual values as descriptive checks.

- Raw gain against L and against B, each fixed RMSE minus A's RMSE.
- Practical margin against L and against B, each 0.9999 times the fixed RMSE minus A's RMSE.

Omit one complete test block at a time across methods and exclusions. Retain empty blocks and recompute all four means with the cutoff unchanged. For each vector of omission estimates v with mean m, SE = sqrt((1279/1280) sum((v-m)^2)). Use approximate simultaneous 95% intervals centered on each full mean with half-width 2.5012441662865204 SE (Student t with 1,279 degrees of freedom at 1 - 0.025/4, Bonferroni for four comparisons). The training exclusions share test histories and much of their training. Inference conditions on the fitted cutoff and weights.

Use unrounded limits. An interval with zero SE is unresolved. Support requires both practical intervals strictly above zero. Either practical interval strictly below zero fails the practical prediction. Otherwise it remains unresolved. Report the raw intervals separately, including any small gains. Do not claim equivalence or tune a new threshold after this decision.

Report screen counts, choice frequencies, per-group errors, omission ranges and the result without the largest block (most eligible histories, lowest first ID for ties). Show descriptive block wins, losses and counterexamples. Independently regenerate every twentieth training block and every fortieth test block starting at zero with direct centering and adjacent products. Require identical counts and IDs and agreement on individual S and all 60 losses within 1e-12. Recompute the four intervals independently.

## Replay

Run `python3 -I experiments/noise-borrow/test_cut29.py` and `python3 -I experiments/noise-borrow/cut29.py fit`. Only after locking a switch in `cut29-fit.txt`, run `python3 -I experiments/noise-borrow/cut29.py test`. Optional `--save PREFIX` saves per-history data and block counts locally to new files.
