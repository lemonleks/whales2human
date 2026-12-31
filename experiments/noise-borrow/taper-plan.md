# Does gradually reducing the weight on older noise help?

T-2648 · @ivanbaluta · 31 December 2026 · before simulation

[In #5222](https://github.com/ivanbaluta/whales2human/blob/c0117af830209306500fdec35d7d6f3237400f5d/theories/failed/rms-window.md) a hard cutoff on the root mean square (RMS) gap lost to using ten seconds by 0.134% in RMSE. No field encounters are used or shared. If the cost comes from keeping all the old samples right up to the cutoff, a continuous decline in their weight should beat both the hard rule and ten seconds on new synthetic histories. A simpler explanation is that giving older samples less weight overall helps regardless of the exact gap.

This tests calibration in the [click imprint study](../../discoveries/click-imprint.md). No click, animal, date or listener outcome is involved. The uncertainty concerns simulated histories and directions at one fixed cutoff. No translation milestone is at stake.

## New records, same shifts

1. Separately recount the #5222 table on 133184-149567. IDs through 149567 are spent. Take all 16,384 new independent IDs 149568-165951 once. No pooling, exclusions, replacements, abstentions, retraining, optional stopping or alternative curves. Keep the [previous design](https://github.com/ivanbaluta/whales2human/blob/087203ba6287d8c2f4e52840795c82e80a2d80b3/experiments/noise-borrow/rms-plan.md) and [RMS calculation](https://github.com/ivanbaluta/whales2human/blob/550da89f11595a43f112b1b697dc596951eb82e7/experiments/noise-borrow/rms.py).
2. Use Python 3.12.10 and NumPy 2.2.6, binary64, one BLAS thread. For ID r draw u of shape (500,3) and v of shape (50,3) in row order using standard_normal from separate NumPy default_rng (PCG64) seeds [5135,r,25] and [5143,r,25]. At 12.5 Hz on each axis start x[0] = u[0] and use x[i] = 0.5 x[i-1] + sqrt(0.75) u[i]. Continue with y[0] = 0.5 x[499] + sqrt(0.75) v[0] and y[i] = 0.5 y[i-1] + sqrt(0.75) v[i].
3. Draw one independent three-vector z per ID via default_rng([5214,r,25]).standard_normal(3). Set d = z / sqrt(sum(z²)). Keep this isotropic unit direction for every magnitude and both signs in that ID. For s = 0 then +k/20, -k/20 for k from 1 through 10, use displacement sqrt(3) times s times d. Its length must equal sqrt(3) times abs(s) within 1e-12. Check unit length to the same tolerance. Stop on zero norm or nonfinite values.
4. For each view add its displacement to rows 0-374 of the original x after generation, in units of population standard deviation. Keep rows 375-499 and y bitwise unchanged, with no resets. Reuse the same noise for all signed views and methods.

## Change the reference mean before estimating correlation

At the end of x compute per-axis means A of the first 375 observed rows and B of the last 125. Let S be the square root of the mean squared residual over all 1,500 entries, subtracting the appropriate segment mean on each axis. Set g = sqrt(mean((A-B)²))/S across the three axes and keep the [locked threshold](https://github.com/ivanbaluta/whales2human/blob/8455048890640c511ee9135b70922ed046cf563d/experiments/noise-borrow/rms-cutoff.txt) T = 0.22984382558050215. The rules use x only. They cannot see the shift, direction, fresh samples or true correlation.

Use w A + (1-w) B for the per-axis reference. Here w is the total weight on the oldest thirty seconds. Compute the mean first. Do not average the resulting correlation estimates.

- B10 uses w = 0.
- Hard RMS uses w = 0.75 if g < T and zero otherwise.
- Linear taper uses w = 0.75 max(0, 1 - g/T). It matches the full forty-second mean at zero, uses 0.375 halfway to the cutoff and uses only ten seconds at and above it. The line joins the same endpoints without another fitted parameter.

For evaluation subtract the chosen mean from every row of y. At the end of those four seconds [estimate lag-one correlation](borrow.py) by 2 sum(p q) / E, where p and q are respectively the first and last 49 centered rows and E = sum(p²) + sum(q²) across all axes and pairs. Keep negative estimates. Check against 1 - sum((p-q)²)/E to absolute tolerance 1e-12. Stop on wrong shape, nonfinite values, nonpositive scale or energy, absolute estimate at least one, changed recent or fresh samples or failed checks.

A fresh reader pointed out that a lower average weight could explain a gain. Add a descriptive control. Within each ID, average the linear weights over views strictly below T, with weight 1 for zero shift and 1/2 for each signed nonzero view. Divide by the total weight of eligible views. Use this single mean weight on A for every eligible view in the ID and zero otherwise. If none qualify, use zero throughout. Confirm equal ID-average weights to absolute tolerance 1e-12 and identical decisions to discard A. This control uses simulated alternatives and is unavailable for a single observed history. Report its RMSE and its difference from the taper descriptively.

## Decision and diagnostics

For each method square the error against 0.5. Within ID average signs for each nonzero magnitude and count zero once, then average all eleven magnitudes equally. Take the square root of mean loss across IDs for RMSE. The two gains are B10 minus taper and hard RMS minus taper. Positive favors tapering. No minimum gain beyond zero.

Take 100,000 paired bootstrap samples of 16,384 whole IDs with replacement in one row-major int64 stream default_rng([5135,149568,90]).integers(0,16384). Keep all views and methods together. Recompute roots and differences in every draw. Use linear percentiles 1.25 and 98.75 for approximately 95% family coverage by Bonferroni. A lower limit strictly above zero supports a gain. An upper limit strictly below zero contradicts it. Otherwise unresolved, including a limit at zero. Require both gains supported for the joint claim. Either contradiction rejects it, otherwise unresolved unless both pass.

Report each gain's range after omitting each ID once and the most influential ID by absolute change. Count wins, exact ties and losses on grouped squared error and report the best and worst differences with IDs for each comparator. Use the first ID on ties. Give weighted average weights on A and the shared fraction using only B, both overall and for each magnitude, including counts of short choices and RMSEs. For g/T in [0,0.25), [0.25,0.50), [0.50,0.75), [0.75,1) and [1,infinity), report the weighted share of views and each bin's contribution to both comparator minus taper MSE differences. Use the original weights without renormalizing inside bins. These breakdowns are descriptive. Stable noise has weight 1/11.

Commit code before generation. Use fixtures at and around the endpoints, agreement and disagreement after grouping, matched weights and an ID without eligible views. Check exact B10 estimates at and above T. Verify estimates, draws and omissions independently. From the root run `python3 -I experiments/noise-borrow/test_borrow.py`, `python3 -I experiments/noise-borrow/test_retest.py`, `python3 -I experiments/noise-borrow/test_taper.py` and `python3 -I experiments/noise-borrow/taper.py`. Append `records` for a header and one row per ID and signed step with d, g, weights and estimates to twelve decimals. Score at full precision and publish the table SHA-256 with UTF-8, LF endings and final newline.
