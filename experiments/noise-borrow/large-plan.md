# Does dropping older noise help when the imposed shift is large?

T-2648 · @ivanbaluta · 31 December 2026 · before simulation

[In #5230](https://github.com/ivanbaluta/whales2human/blob/a2dd59f879d62242fb9e42e37808b5dfb02d88e7/theories/current/cutoff-bands.md) keeping 24.691% of the older mean reduced error in both bands over the full mix of shifts, but each of the five largest magnitudes favored dropping it in a descriptive breakdown. No field encounters are shared. If those shifts make the older mean misleading, using only the recent ten seconds should reduce error in both bands on new histories restricted to those magnitudes. The rival explanation is selection by observed gap. Random noise can partly cancel a large shift and leave the older mean useful in the selected views.

This tests the noise calibration step of the [click imprint study](../../discoveries/click-imprint.md). No click, caller, recipient, behavior or translation milestone is tested. The four-second target is the known lag-one correlation in simulated noise.

## New histories with five imposed magnitudes

1. A separate recount of IDs 231488-297023 matched the #5230 table checksum and all ten descriptive signs. All IDs through 297023 are spent. Keep the [design](https://github.com/ivanbaluta/whales2human/blob/42d93c15f59d14daf9c26e7859951f4ed3644ec0/experiments/noise-borrow/bands-plan.md), [gap calculation](https://github.com/ivanbaluta/whales2human/blob/67d28ffda3fcf3e34d5e217e7de48dfa39a54463/experiments/noise-borrow/bands.py) and [weight](https://github.com/ivanbaluta/whales2human/blob/baee0f03f8433769f7bf60b8d80588edda655954/theories/current/rms-taper.md). Change the shift mix and orient the gain toward dropping older noise. Use all 65,536 new independent IDs 297024-362559 once. No pooling, substitutions, retraining, alternative bands or optional stopping.
2. Use Python 3.12.10 and NumPy 2.2.6, binary64, one BLAS thread. For ID r draw u of shape (500,3) and v of shape (50,3) in row order using standard_normal from separate NumPy default_rng (PCG64) seeds [5135,r,25] and [5143,r,25]. At 12.5 Hz on each axis start x[0] = u[0] and use x[i] = 0.5 x[i-1] + sqrt(0.75) u[i]. Continue with y[0] = 0.5 x[499] + sqrt(0.75) v[0] and y[i] = 0.5 y[i-1] + sqrt(0.75) v[i].
3. Draw one independent three-vector z per ID via default_rng([5214,r,25]).standard_normal(3). Set d = z / sqrt(sum(z²)). Keep this isotropic unit direction for every magnitude and both signs in that ID. For s = +k/20, -k/20 for k from 6 through 10, use displacement sqrt(3) times s times d. Its length must equal sqrt(3) times abs(s) within 1e-12. Check unit length to the same tolerance. Stop on zero norm or nonfinite values.
4. For each view add its displacement to rows 0-374 of the original x after generation, in units of population standard deviation. Keep rows 375-499 and y bitwise unchanged, with no resets. Reuse the same noise for all signed views and methods.

## Same observations for both weights

At the end of x compute per-axis means A of the first 375 observed rows and B of the last 125. Let S be the square root of the mean squared residual over all 1,500 entries, subtracting the appropriate segment mean on each axis. Set g = sqrt(mean((A-B)²))/S across the three axes and keep the [locked threshold](https://github.com/ivanbaluta/whales2human/blob/8455048890640c511ee9135b70922ed046cf563d/experiments/noise-borrow/rms-cutoff.txt) T = 0.22984382558050215. The rules use x only. They cannot see the shift, direction, fresh samples or true correlation.

Use two disjoint bands of observed g, lower [0.75 T, T) and upper [T, 1.25 T). Compare g directly to the three boundaries before rounding. Include each left endpoint and exclude each right endpoint. No other selection. Compute both estimates on every view for audit, including outside the bands. Only views in a band enter its score.

Form each reference as w A + (1-w) B, with w = 0 for the last ten seconds alone and w = 0.24691 for the fixed weight, even above T. Neither rule switches at T.

For evaluation subtract the chosen mean from every row of y. At the end of those four seconds [estimate lag-one correlation](borrow.py) by 2 sum(p q) / E, where p and q are respectively the first and last 49 centered rows and E = sum(p²) + sum(q²) across all axes and pairs. Keep negative estimates. Check against 1 - sum((p-q)²)/E to absolute tolerance 1e-12. Stop on wrong shape, nonfinite values, nonpositive scale or energy, absolute estimate at least one, changed recent or fresh samples or failed checks.

## Two conditional comparisons

Each of the ten signed views has weight 1. There is no unshifted view. For each ID and band collect the eligible count and both sums of squared error against 0.5. For each band and method sum over IDs, divide total squared error by total eligible count and take the square root. More eligible views give a history more weight. Keep histories with no eligible views as zero counts and zero sums. Stop on a zero pooled denominator.

In each band use RMSE fixed minus RMSE zero. Positive favors dropping the older segment. Draw 25,000 samples with replacement of 65,536 whole IDs, including empty ones, from one row-major int64 stream default_rng([5135,297024,90]).integers(0,65536). Keep both methods, both bands and all views together. Recompute denominators, roots and gains in each draw. Use linear percentiles 1.25 and 98.75 in each band to target 95% family coverage by Bonferroni. A lower limit strictly above zero supports a gain, an upper limit strictly below zero contradicts it and anything else is unresolved. The joint prediction requires two supported gains. Either contradiction rejects it. Otherwise leave it unresolved. No test of a discontinuity or an optimal cutoff.

## Checks and diagnostic counts

Report view and ID counts by band, shared IDs, IDs in neither, views outside both and each band's share of all views. Within each band count wins, exact ties and losses for zero by eligible ID using the sums of squared errors. Give the largest win and loss on that scale with IDs. Report the range after omitting each ID once and the most influential ID by absolute change. Use first ID on ties.

A fresh reader flagged the risk that selection concentrates the score on the smallest eligible shift. For each band and magnitude show the number of distinct eligible IDs, view count, share and contribution to fixed minus zero mean squared error using the band's full denominator. Check that contributions add to the difference. These splits are descriptive. Neither a test of the change between studies nor an operational detector of large shifts is planned.

Commit code before generation. Test all edges, the ten signed steps, unequal support, empty histories, paired resampling and the fixed reference above T. Check the estimates, bootstrap draws and omissions independently. From the root run `python3 -I experiments/noise-borrow/test_borrow.py`, `python3 -I experiments/noise-borrow/test_direction.py`, `python3 -I experiments/noise-borrow/test_large.py` and `python3 -I experiments/noise-borrow/large.py`. Append `records` for a header and one row for every ID and signed step with direction, gap, band and both estimates to twelve decimals. Score at full precision. Publish the UTF-8 SHA-256 with LF endings and final newline.
