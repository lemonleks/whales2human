# Does the upper weight still win on histories above the cutoff twice?

T-2648 · @ivanbaluta · 1 January 2027 · before generating new histories

[In #5461](https://github.com/ivanbaluta/whales2human/blob/78a19ca8ac73ba84ae6b5caf0fedacb22fc2af8f/theories/current/lower-transfer.md) changing both weights beat changing only the lower weight at 0.45 and lost at 0.50 on the same eligible IDs. We share the weights and noise model but no test histories or animal encounters. We predict that the upper weight still wins among histories above the cutoff at both shifts. Histories entering the upper group may favor the constant strongly enough to reverse the pooled result. The rival is a reversal within the group that stayed above the cutoff.

We saw #5461, [#5250](../../theories/current/shared-histories.md) on paired histories, [#5290](../../theories/current/rms-entry.md) on crossing a different threshold, [#5336](../../theories/failed/local-constant.md) and their predecessors. Old observations are for planning and code checks only. This synthetic [click matching](../../discoveries/click-imprint.md) calibration test has no recordings, caller, recipient, behavior, acoustic cue or translation milestone.

## Two frozen rules

Use all 30 rows of [the #5351 table](refits-fit.txt), matching [the original](https://github.com/ivanbaluta/whales2human/blob/61a16ddcbe032d37abad1de3b0d375dcf9f55116/experiments/noise-borrow/refits-fit.txt) with SHA-256 `6e57be7011be337a972d7175bebb8e796c2a07064dd5ac04108f3fc3f133c0e6` after normalizing CRLF to LF, including the last newline. For row i, subtract its integer indices k_low, k_high and k_pool from the respective sums 421128, 680135 and 442560. Divide each result by 2900000. Keep full precision. Each remaining training set has equal weight regardless of count.

Call the means lower, upper and constant, respectively. The constant was fitted on all eligible histories in a training run. The other two were fitted within their respective groups. The weight applies to the older 30 seconds of a 40-second history. The latest 10 seconds get the rest. No refitting or selection of winners.

| Rule | Gap below [0.580](../../theories/current/gap-choice.md) | Gap at least 0.580 |
| --- | --- | --- |
| L | Lower | Constant |
| B | Lower | Upper |

For example, excluding run 11 gives lower, upper and constant numerators 408641, 649748 and 428380. At gap 0.500 L agrees with B. At 0.580 L uses the constant and B uses the upper weight. Recalculate the gap and group at each shift even on shared histories.

## What could this study detect?

Use 1,280 consecutive new blocks of 327,680 candidates, IDs 7633078336-8052508735 inclusive. Pass each first ID as a full Python integer. Do not extend the sample. Based on #5461 expect roughly 1.40 million common histories, including 73,000 above the cutoff twice and 260,000 crossing upward.

A separate reader checked sensitivity using the [previous standard errors](https://github.com/ivanbaluta/whales2human/blob/78a19ca8ac73ba84ae6b5caf0fedacb22fc2af8f/experiments/noise-borrow/lower29.txt). If the pooled standard errors remain 0.17949 and 0.37741 millionths of a correlation unit, the critical value below plus 1.282 gives about 90% power per comparison at around 0.921 and 1.937 millionths respectively by normal approximation. This scenario gives no guarantee about subgroup precision or joint power.

## One history and one set of continuations per ID

Use Python 3.12.10, NumPy 2.2.6, binary64 and one BLAS thread. Use the [conditional generator](near.py) with three independent stationary Gaussian axes sampled at 12.5 Hz, unit variance and lag-one correlation 0.5. By rotational symmetry use s = (sqrt(3) times r, 0, 0) for each RMS shift r in (0.45, 0.50). For each block use independent NumPy default_rng (PCG64) streams [seed, first ID of block, 25] with standard normals drawn in row-major order by ascending ID.

1. Using zero-based half-open slices, J takes mean(0:187) minus mean(375:437) and mean(188:375) minus mean(438:500). For R[i,j] = 0.5 to the power |i-j| use K = J R J-transpose and A = R J-transpose inverse(K). Draw Z of shape (2,3) per ID from seed 5135. Set D = lower Cholesky(K) times Z. For each shift separately add its s to both rows of D for the angle test. Require their cosine clipped to [-1,1] strictly below 0.5.
2. Only for IDs passing both angle tests draw one u of shape (500,3) with seed 5290. Start X0[0] = u[0] then X0[i] = 0.5 X0[i-1] + sqrt(0.75) u[i]. Restore X = X0 + A (D - J X0) using unshifted D. Check J A = identity, (I - A J) R (I - A J)-transpose + A K A-transpose = R and J X = D within 1e-12.
3. At each shift add its s to rows 0-374 of the same X. O and T are per-axis means of those 375 shifted rows and the last 125 unchanged rows respectively. Divide sqrt(mean((O-T)^2)) across axes by the RMS of all 1,500 residuals around their segment means. Require [this current gap](rms.py) at least 0.475 at both shifts. Record the counts passing each gap screen among those passing both angles. Use unrounded values for all decisions. All methods score every eligible history.
4. For each ID choose all weights for both shifts and all 30 runs before observing any continuation. From seed 5143 take an array of shape (64,50,3) once per ID eligible at both shifts, in order of continuation, time and axis. Restart each continuation from X[499] including the first fresh innovation in the same recursion. Use the identical samples across shifts, methods and exclusions. Subtract w O + (1-w) T. Estimate lag-one correlation as twice the sum of adjacent products divided by the sum of squared endpoints over all axes and 49 pairs. Use the equivalent expression below and check it against the direct estimate at the constant weight for exclusion 1. Use tolerance 1e-12. Keep negative estimates. Stop on invalid shapes, nonfinite values, zero norms, nonpositive scale or energy, absolute correlation at least one or failed checks.

Use the [#5326 quadratic](tune.py) for speed. With p, q adjacent endpoints of the continuation after subtracting T, d = O-T and V = sum((p-q)^2), the correlation is 1 - V/(a + w(b + wc)). Sum over pairs and axes for a = sum(p² + q²) and b = -2 sum((p+q)d), and over axes for c = 98 sum(d²). Require V and c positive and a - b²/(4c) > V/2. For each history and rule average the 64 squared errors against 0.5 first. Pool those losses over the selected histories for each population and rule and take the square root for root mean squared error (RMSE). Keep block counts and loss sums so a block with fewer histories contributes proportionally.

## Groups and contributions

Label an eligible ID by two letters, first at 0.45 then at 0.50. A gap below 0.580 is low (L), otherwise high (H). HH stays high, LH crosses upward, HL crosses downward and LL stays low. Keep all four groups including any downward transitions. These labels describe both conditions for analysis. Rule L uses only the current gap.

For each exclusion and shift report RMSEs of L and B over HH, LH and all eligible histories. Define gain as RMSE(B) minus RMSE(L). Positive favors L, negative favors B. Below the cutoff their scores agree exactly. Require HH, LH and the pooled sample to have positive counts and positive RMSEs overall and after every block omission.

For group g, let S_g(B) and S_g(L) be sums of the history losses. Its contribution to the overall gain at a shift is

```
(S_g(B) - S_g(L)) / (N * (RMSE_all(B) + RMSE_all(L)))
```

N counts all common IDs. An empty group contributes zero. Sum contributions to reproduce the overall gain within 1e-12 for every exclusion and shift. Compute within exclusions before taking equal averages over the 30 exclusions. Never add subgroup RMSEs weighted by counts.

## Paired decision

Report these 13 contrasts per exclusion and for their means. The suffix 45 or 50 indicates the shift.

1. HH45, HH50, LH50, ALL45 and ALL50 are the respective within-group or pooled gains. LH45 is identically zero.
2. HHchange = HH50 minus HH45, Difference50 = LH50 minus HH50, ALLchange = ALL50 minus ALL45.
3. partHH45 and partHL45 are the two potentially nonzero contributions at 0.45. partHH50 and partLH50 are the two at 0.50. partHHchange = partHH50 minus partHH45. The overall change equals partHHchange plus partLH50 minus partHL45.

Require mean signs (-, -, +, -, +) in the first five intervals for support. Any clearly opposite sign fails the joint prediction. Otherwise a missing sign leaves it unresolved. Require opposite clear signs of HH45 and HH50 to claim a reversal within HH. A significant HHchange alone cannot establish that. An uncertain HH50 cannot show that arrivals alone tipped the balance. Compare the groups directly via Difference50. No selection on results.

Use the [paired block jackknife](same30-plan.md#paired-decision). Drop each of the 1,280 candidate blocks in turn across all shifts, groups, rules and exclusions. Recompute counts, RMSEs, contributions, differences and means. For omission estimates d with mean m, SE = sqrt((1279/1280) sum((d-m)^2)). Center approximate simultaneous 95% intervals on full estimates with half-width 3.8497752522317668 SE (Student t at 1 - 0.025/403, 1,279 degrees of freedom, Bonferroni correction for 13 contrasts across 30 exclusions and their mean). A lower limit above zero is positive, an upper limit below zero negative, otherwise or with zero SE unresolved. Decide before rounding. The exclusions share training and test data. Inference conditions on these weights.

Report counts, scores, intervals, SEs, omission ranges and counterexamples. Show what happens when omitting the block with the most common histories, breaking ties by lowest ID.

## Checks and replay

Use constructed or old cases to test row deletion, cutoff ties, group assignment, equal losses, the additive identity, paired omissions and decisions. Check the first old block against #5461 with its original sampling. Verify the new intersection screen on that same old block. Independently regenerate blocks 0, 40, ..., 1240 with explicit row deletion, direct centering and adjacent products. Check counts, rule ties and all 15,360 loss sums within 1e-12. Independently recalculate the 403 intervals and decisions from the entire block table. Resolve discrepancies before reporting.

Run `python3 -I experiments/noise-borrow/test_above29.py` and `python3 -I experiments/noise-borrow/above29.py`. Optional `--blocks PATH` saves rows with first ID, three angle counts (0.45, 0.50, both), two gap counts among those passing both angles, four group counts and loss sums in order of group (LL, LH, HL, HH), shift (0.45, 0.50), rule (L, B) and excluded run (1-30).
