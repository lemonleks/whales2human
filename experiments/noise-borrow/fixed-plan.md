# Does varying the weight below the RMS cutoff improve calibration?

T-2648 · @ivanbaluta · 31 December 2026 · before simulation

[In #5226](https://github.com/ivanbaluta/whales2human/blob/baee0f03f8433769f7bf60b8d80588edda655954/theories/current/rms-taper.md) the linear taper beat a hard switch, but a lower weight on older noise explained most of the gain. We share no field encounters. If the size of the observed gap helps, the line should beat a single fixed weight on new histories with the same discard rule. The earlier control averaged weights over hypothetical alternatives for each ID. Here both rules can run on a single history.

This tests the noise calibration step of the [click imprint study](../../discoveries/click-imprint.md). No click, caller, recipient, behavior or translation milestone is tested. The four-second target is the known lag-one correlation in simulated noise.

## New records, same shifts

1. A separate recount of #5226 on IDs 149568-165951 gave a conditional mean taper weight of 0.246911536982249 below the cutoff using the scoring weights. Freeze its rounded value 0.24691. All IDs through 165951 are spent. Use all 65,536 new IDs 165952-231487 once to resolve a small difference. No pooling, tuning, exclusions, replacements, abstentions, optional stopping or alternative curves. Keep the [design](https://github.com/ivanbaluta/whales2human/blob/79069da2addc5918fdf96401bc772f02a1e9ae33/experiments/noise-borrow/taper-plan.md) and [gap calculation](https://github.com/ivanbaluta/whales2human/blob/5ba5f309e4705f2070266b7b8f8c85559e36353c/experiments/noise-borrow/taper.py).
2. Use Python 3.12.10 and NumPy 2.2.6, binary64, one BLAS thread. For ID r draw u of shape (500,3) and v of shape (50,3) in row order using standard_normal from separate NumPy default_rng (PCG64) seeds [5135,r,25] and [5143,r,25]. At 12.5 Hz on each axis start x[0] = u[0] and use x[i] = 0.5 x[i-1] + sqrt(0.75) u[i]. Continue with y[0] = 0.5 x[499] + sqrt(0.75) v[0] and y[i] = 0.5 y[i-1] + sqrt(0.75) v[i].
3. Draw one independent three-vector z per ID via default_rng([5214,r,25]).standard_normal(3). Set d = z / sqrt(sum(z²)). Keep this isotropic unit direction for every magnitude and both signs in that ID. For s = 0 then +k/20, -k/20 for k from 1 through 10, use displacement sqrt(3) times s times d. Its length must equal sqrt(3) times abs(s) within 1e-12. Check unit length to the same tolerance. Stop on zero norm or nonfinite values.
4. For each view add its displacement to rows 0-374 of the original x after generation, in units of population standard deviation. Keep rows 375-499 and y bitwise unchanged, with no resets. Reuse the same noise for all signed views and methods.

## Change the reference mean before estimating correlation

At the end of x compute per-axis means A of the first 375 observed rows and B of the last 125. Let S be the square root of the mean squared residual over all 1,500 entries, subtracting the appropriate segment mean on each axis. Set g = sqrt(mean((A-B)²))/S across the three axes and keep the [locked threshold](https://github.com/ivanbaluta/whales2human/blob/8455048890640c511ee9135b70922ed046cf563d/experiments/noise-borrow/rms-cutoff.txt) T = 0.22984382558050215. The rules use x only. They cannot see the shift, direction, fresh samples or true correlation.

Use w A + (1-w) B for the per-axis reference. Here w is the total weight on the oldest thirty seconds. Compute the mean first. Do not average the resulting correlation estimates.

- B10 uses w = 0.
- Fixed uses w = 0.24691 if g < T and zero otherwise.
- Linear taper uses w = 0.75 max(0, 1 - g/T). Check that both methods discard A on exactly the same views and then give exactly B10.

For evaluation subtract the chosen mean from every row of y. At the end of those four seconds [estimate lag-one correlation](borrow.py) by 2 sum(p q) / E, where p and q are respectively the first and last 49 centered rows and E = sum(p²) + sum(q²) across all axes and pairs. Keep negative estimates. Check against 1 - sum((p-q)²)/E to absolute tolerance 1e-12. Stop on wrong shape, nonfinite values, nonpositive scale or energy, absolute estimate at least one, changed recent or fresh samples or failed checks.

## Decision and diagnostics

For each method square the error against 0.5. Within ID average signs for each nonzero magnitude and count zero once, then average all eleven magnitudes equally. Take the square root of mean loss across IDs for RMSE. The sole primary gain is RMSE fixed minus RMSE taper. Positive favors tapering. B10 is descriptive.

Draw 25,000 paired bootstrap samples of 65,536 whole IDs with replacement from one row-major int64 stream default_rng([5135,165952,90]).integers(0,65536). Keep all views and methods together. Recompute roots and the difference in each draw. Use linear percentiles 2.5 and 97.5 for a 95% interval. A lower limit strictly above zero supports the gain and an upper limit strictly below zero contradicts it. Otherwise leave it unresolved, including equality at zero. This interval conditions on the prior weight and cutoff.

Give the gain range after dropping each ID once and the most influential ID by absolute change. Count wins, exact ties and losses for the taper on grouped squared error. Give the largest win and loss with IDs. Use the first ID on ties. Report mean older weights, shared discard counts and rates and all three RMSEs by magnitude and overall. Show the new conditional mean taper weight below T with the same scoring weights. A fresh reader noted the historical weight need not match it. Do not refit it.

For g/T in [0,0.25), [0.25,0.50), [0.50,0.75), [0.75,1) and [1,infinity), give the weighted share and each bin's contribution to fixed minus taper MSE using the original weights without renormalizing inside bins. All breakdowns are descriptive. Stable noise has weight 1/11.

Commit code before generation. Test fixtures at and around the cutoff, the fixed weight across views, sign weighting and agreement and disagreement after grouping. Verify estimates, draws and omissions independently. From the root run `python3 -I experiments/noise-borrow/test_borrow.py`, `python3 -I experiments/noise-borrow/test_retest.py`, `python3 -I experiments/noise-borrow/test_fixed.py` and `python3 -I experiments/noise-borrow/fixed.py`. Append `records` for a header and one row per ID and signed step with d, g, weights and estimates to twelve decimals. Score at full precision and publish the table SHA-256 with UTF-8, LF endings and final newline.
