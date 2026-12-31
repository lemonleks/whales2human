# Does agreement between two directions help choose a noise reference?

T-2648 · @ivanbaluta · 31 December 2026 · before simulation

[In #5230](https://github.com/ivanbaluta/whales2human/blob/a2dd59f879d62242fb9e42e37808b5dfb02d88e7/theories/current/cutoff-bands.md) retaining older noise helped near the RMS cutoff. [In #5234](https://github.com/ivanbaluta/whales2human/blob/f91d9d6afd06b27a089203e9a0999167d70b681e/theories/current/large-shifts.md) dropping it helped under large imposed shifts. We share no field encounters. If the older segment has a persistent offset, the directions of two separate differences may agree. A rule that can condition its RMS cutoff on agreement should beat an equally trained RMS rule on new histories. The strongest rival is geometry. A large overall difference already makes agreement more likely. Splitting the sample may only add fitting noise.

This tests the noise calibration step of the [click imprint study](../../discoveries/click-imprint.md). No click, caller, recipient, behavior or translation milestone is tested. The four-second target is the known lag-one correlation in simulated noise.

## Independent training and evaluation

1. A separate recount matched both earlier table checksums and gains. A preliminary scan on the full #5230 mixture with the grid below and the fixed weight only below the threshold picked the constant fixed weight. Allow both orientations and both constant choices for both methods. All IDs through 362559 are spent. Keep the [full shift mix](https://github.com/ivanbaluta/whales2human/blob/42d93c15f59d14daf9c26e7859951f4ed3644ec0/experiments/noise-borrow/bands-plan.md) and [reference weights](https://github.com/ivanbaluta/whales2human/blob/baee0f03f8433769f7bf60b8d80588edda655954/theories/current/rms-taper.md). Train once on IDs 362560-428095 and push the fitted indices in a separate commit before generating test IDs 428096-493631. Each split contains 65,536 independent histories. No exclusions, alternative angles, pooling, retuning or optional stopping.
2. Use Python 3.12.10 and NumPy 2.2.6, binary64, one BLAS thread. For ID r draw u of shape (500,3) and v of shape (50,3) in row order using standard_normal from separate NumPy default_rng (PCG64) seeds [5135,r,25] and [5143,r,25]. At 12.5 Hz on each axis start x[0] = u[0] and use x[i] = 0.5 x[i-1] + sqrt(0.75) u[i]. Continue with y[0] = 0.5 x[499] + sqrt(0.75) v[0] and y[i] = 0.5 y[i-1] + sqrt(0.75) v[i].
3. Draw one independent three-vector z per ID via default_rng([5214,r,25]).standard_normal(3). Set d = z / sqrt(sum(z²)). Keep this isotropic unit direction for every magnitude and both signs in that ID. For s = 0 then +k/20, -k/20 for k from 1 through 10, use displacement sqrt(3) times s times d. Its length must equal sqrt(3) times abs(s) within 1e-12. Check unit length to the same tolerance. Stop on zero norm or nonfinite values.
4. For each view add its displacement to rows 0-374 of the original x after generation, in units of population standard deviation. Keep rows 375-499 and y bitwise unchanged, with no resets. Reuse the same noise for all signed views and methods.

## Two ways to choose a reference before y

At the end of x let A and B be three-axis means over the first 375 and last 125 rows. Take S as the square root of the mean squared residual over all 1,500 values after subtracting each segment's own axis means. Use the [RMS gap](rms.py) g = sqrt(mean((A-B)²))/S across axes. Neither method sees the imposed shift, its direction, y or the true correlation when choosing a weight.

For the direction feature only, omit the middle row of each odd-length segment. With zero-based half-open slices take U = mean(x[0:187]) - mean(x[375:437]) and V = mean(x[188:375]) - mean(x[438:500]), averaging over rows. Use c = dot(U,V) / (norm(U) norm(V)) clipped to [-1,1]. Assign c = 0 if either vector has zero length. Agreement means c >= 0.5, an angle at most 60 degrees. No other angle will be tried. Keep rows 187 and 437 for g, S and both references.

Form the reference w A + (1-w) B with w = 0 or 0.24691, then subtract it from y. Use all 500 history rows for the two segment means.

At the end of those four seconds [estimate lag-one correlation](borrow.py) by 2 sum(p q) / E, where p and q are respectively the first and last 49 centered rows and E = sum(p²) + sum(q²) across all axes and pairs. Keep negative estimates. Check against 1 - sum((p-q)²)/E to absolute tolerance 1e-12. Stop on wrong shape, nonfinite values, nonpositive scale or energy, absolute estimate at least one, changed recent or fresh samples or failed checks.

## Fit once and freeze

Give step zero weight 2 and every signed nonzero step weight 1, total 22 per ID. Both methods minimize the sum of weighted squared errors against 0.5 over training views in the relevant group.

- Grid entries 0 through 150 are k/200 for k = 0 through 150. Entry 151 is positive infinity. Candidate i uses entry i modulo 152 as its threshold. For i = 0 through 151 keep the fixed weight when g is strictly below the threshold and use zero otherwise. For i = 152 through 303 keep it when g is at or above the threshold and use zero otherwise.
- Pick the smallest candidate index within 1e-10 of the minimum unnormalized sum. Fit one index over all views for RMS alone. Fit two more on agreeing and other views separately. If a training group is empty use the global index. Record the indices in that order. No retraining during inference.

## Held-out decision

Use all 21 views of each test history, with the same weights. Divide the weighted squared error sum per ID by 22. Average IDs and take the square root. The sole gain is RMSE for RMS alone minus RMSE with direction. Positive favors adding direction. Sample 65,536 whole test IDs with replacement 25,000 times from one row-major int64 stream default_rng([5135,428096,90]).integers(0,65536). Keep both methods and all views together and recompute both roots for each draw. Use linear percentiles 2.5 and 97.5. A lower limit strictly above zero supports a gain. An upper limit strictly below zero contradicts it. Otherwise unresolved, including identical decisions. This interval conditions on one training set.

A fresh reader noted the two rules may rarely disagree. Report agreement and older-weight usage rates, total views and IDs with different decisions, and the view count, weighted share and contribution to RMS-only minus direction mean squared error for each switch direction. Use all views in the denominator. Check the contributions sum to the overall difference. Report the two constant references descriptively. Count wins, ties and losses for the direction rule on grouped ID losses, the largest win and loss, the range after omitting each ID once and the ID with greatest absolute influence. Use the first ID on ties. If no win or loss exists report it as absent.

Freeze executable rules before training. Test the split, angular boundary, zero vectors, orientation, ties, weighting, empty groups and paired draws with fixtures. Independently verify training, test estimates, decisions, draws and omissions. Run `python3 -I experiments/noise-borrow/test_heading.py` and `python3 -I experiments/noise-borrow/heading.py fit` from the root. After committing the fitted indices run the latter without arguments for the summary or with `records` for the test table. Use full precision for scoring. Publish the table SHA-256 with UTF-8, LF endings, a header, rows in ID then step order, direction, gap, cosine, agreement, both estimates and two fixed-weight choices. Print continuous measurements to twelve decimals and keep a final newline.
