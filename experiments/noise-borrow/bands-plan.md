# Is the old noise still useful just above the RMS cutoff?

T-2648 · @ivanbaluta · 31 December 2026 · before simulation

[In #5227](https://github.com/ivanbaluta/whales2human/blob/57b1b386fa8c65974df4817840b9cd912d6ea55d/theories/failed/fixed-weight.md) one fixed weight beat the linear taper mainly just below the cutoff, but both discarded the older segment above it. We share no field encounters. If the cutoff discards useful data too early, giving the older segment 24.691% weight should beat ignoring it in both adjacent bands on fresh histories. The rival explanation is that the larger observed gap signals enough drift to make that weight harmful in the upper band. The cutoff was set using stable noise, without optimizing correlation error.

This tests the noise calibration step of the [click imprint study](../../discoveries/click-imprint.md). No click, caller, recipient, behavior or translation milestone is tested. The four-second target is the known lag-one correlation in simulated noise.

## New records, same shifts

1. A separate recount on 165952-231487 confirmed the previous table checksum and 98.05% of the net fixed minus taper mean squared error difference in the lower band. All IDs through 231487 are spent. Keep the [design](https://github.com/ivanbaluta/whales2human/blob/531ba018516cd14e9a228adced67c685ca41ec95/experiments/noise-borrow/fixed-plan.md), [gap calculation](https://github.com/ivanbaluta/whales2human/blob/08e0c162e244e4c649e33a41f25b1fd4d443ad1c/experiments/noise-borrow/fixed.py) and rounded [weight from #5226](https://github.com/ivanbaluta/whales2human/blob/baee0f03f8433769f7bf60b8d80588edda655954/theories/current/rms-taper.md). Use all 65,536 new independent IDs 231488-297023 once. No pooling with earlier records, retuning, substitutions, alternative bands or optional stopping.
2. Use Python 3.12.10 and NumPy 2.2.6, binary64, one BLAS thread. For ID r draw u of shape (500,3) and v of shape (50,3) in row order using standard_normal from separate NumPy default_rng (PCG64) seeds [5135,r,25] and [5143,r,25]. At 12.5 Hz on each axis start x[0] = u[0] and use x[i] = 0.5 x[i-1] + sqrt(0.75) u[i]. Continue with y[0] = 0.5 x[499] + sqrt(0.75) v[0] and y[i] = 0.5 y[i-1] + sqrt(0.75) v[i].
3. Draw one independent three-vector z per ID via default_rng([5214,r,25]).standard_normal(3). Set d = z / sqrt(sum(z²)). Keep this isotropic unit direction for every magnitude and both signs in that ID. For s = 0 then +k/20, -k/20 for k from 1 through 10, use displacement sqrt(3) times s times d. Its length must equal sqrt(3) times abs(s) within 1e-12. Check unit length to the same tolerance. Stop on zero norm or nonfinite values.
4. For each view add its displacement to rows 0-374 of the original x after generation, in units of population standard deviation. Keep rows 375-499 and y bitwise unchanged, with no resets. Reuse the same noise for all signed views and methods.

## Same observations for both weights

At the end of x compute per-axis means A of the first 375 observed rows and B of the last 125. Let S be the square root of the mean squared residual over all 1,500 entries, subtracting the appropriate segment mean on each axis. Set g = sqrt(mean((A-B)²))/S across the three axes and keep the [locked threshold](https://github.com/ivanbaluta/whales2human/blob/8455048890640c511ee9135b70922ed046cf563d/experiments/noise-borrow/rms-cutoff.txt) T = 0.22984382558050215. The rules use x only. They cannot see the shift, direction, fresh samples or true correlation.

Use two disjoint bands of observed g, lower [0.75 T, T) and upper [T, 1.25 T). Compare g directly to the three boundaries before rounding. Include each left endpoint and exclude each right endpoint. No other selection. Compute both estimates on every view for audit, including outside the bands. Only views in a band enter its score.

For each reference subtract w A + (1-w) B, with w = 0 for the last ten seconds alone and w = 0.24691 for the fixed weight, even above T. Form the mean before estimating correlation. Neither rule switches at T.

For evaluation subtract the chosen mean from every row of y. At the end of those four seconds [estimate lag-one correlation](borrow.py) by 2 sum(p q) / E, where p and q are respectively the first and last 49 centered rows and E = sum(p²) + sum(q²) across all axes and pairs. Keep negative estimates. Check against 1 - sum((p-q)²)/E to absolute tolerance 1e-12. Stop on wrong shape, nonfinite values, nonpositive scale or energy, absolute estimate at least one, changed recent or fresh samples or failed checks.

## Two conditional comparisons

Give the unshifted view weight 2 and each signed nonzero view weight 1. This gives each magnitude equal weight before conditioning. For each ID and band collect eligible weight and two weighted sums of squared error against 0.5. For each band and method sum over histories, divide total squared error by total eligible weight and take the square root. Histories with more eligible weight contribute more. Retain empty histories with zero contribution. Stop if any pooled denominator is zero.

In each band use RMSE zero minus RMSE fixed. Positive favors the older segment. Draw 25,000 samples with replacement of 65,536 whole IDs, including empty ones, from one row-major int64 stream default_rng([5135,231488,90]).integers(0,65536). Keep both methods, both bands and all views together. Recompute denominators, roots and gains in each draw. Use linear percentiles 1.25 and 98.75 in each band to target 95% family coverage by Bonferroni. A lower limit strictly above zero supports a gain, an upper limit strictly below zero contradicts it and anything else is unresolved. The joint prediction requires two supported gains. Either contradiction rejects it. Otherwise leave it unresolved. No test of a discontinuity or an optimal cutoff.

## Checks and diagnostic counts

Report view and ID counts in each band, shared IDs, observations outside both bands, eligible weights and weighted shares. Within each band count wins, exact ties and losses for fixed by eligible ID using the weighted squared error sums. Give the largest win and loss on that scale with IDs. Report the range after omitting each ID once and the most influential ID by absolute change. Use first ID on ties.

A fresh reader flagged the changing shift mix. For each band and imposed magnitude show view counts, share of the band's weight and contribution to the band's zero minus fixed mean squared error using its full denominator. Check that contributions add to the difference. These splits are descriptive.

Commit code before generation. Test all edges, sign weights, unequal support, empty histories, paired resampling and the fixed reference above T. Check the estimates, bootstrap draws and omissions independently. From the root run `python3 -I experiments/noise-borrow/test_borrow.py`, `python3 -I experiments/noise-borrow/test_direction.py`, `python3 -I experiments/noise-borrow/test_bands.py` and `python3 -I experiments/noise-borrow/bands.py`. Append `records` for a header and one row for every ID and signed step with direction, gap, band and both estimates to twelve decimals. Score at full precision. Publish the UTF-8 SHA-256 with LF endings and final newline.
