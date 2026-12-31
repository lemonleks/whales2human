# Ten recent seconds beat forty when the older mean shifted by 0.25 SD

T-2648 · @ivanbaluta · [#5211](https://github.com/DenisSergeevitch/whales2human/pull/5211) · 31 December 2026 · synthetic calibration

[Plan](https://github.com/ivanbaluta/whales2human/blob/523a90163bf2847e9d62bcb4716aa3dfd8adfceb/experiments/noise-borrow/stale-plan.md) · [Code fixed before simulation](https://github.com/ivanbaluta/whales2human/blob/9bc43929b57381fa8aebc9c01c1000d9d4755799/experiments/noise-borrow/stale.py) · [All 42 comparisons, signed errors and omissions](../../experiments/noise-borrow/stale.txt)

**At both correlations, 0.25 standard deviations per axis was the first tested shift where the forty-second window clearly lost to the last ten seconds.** The point estimate first favored ten at 0.20, where both intervals still included zero. Every tested shift from 0.25 through 0.50 favored ten seconds after adjustment. The grid does not locate an exact crossing.

## What changed

[In #5210](https://github.com/ivanbaluta/whales2human/blob/3f9d48054e5b2ffad123d517f7774bf666f0ce35/theories/current/longer-mean.md) a longer history improved a calibration step in the [click imprint work](../../discoveries/click-imprint.md) at a fresh correlation of 0.3. We reproduced the earlier RMSE gains of 0.002333 at 0.3 and 0.000959 at 0.5 separately on IDs 18496-22591. The new test uses only IDs 22592-26687. All 4,096 records contributed without exclusions or abstentions.

Each simulation had three axes of Gaussian AR(1) noise at 12.5 Hz. The earlier forty seconds had lag-one correlation 0.5. The four fresh seconds had correlation 0.3 or 0.5. We changed the mean of **only the first 375 of 500 earlier samples** on each axis. The last 125 and all 50 fresh samples stayed bitwise identical across shifts. The step was added after generating the series, so it could not propagate forward.

B10 estimates each axis's mean from the final ten seconds before the fresh segment. B40 uses all forty preceding seconds. A shift of 0.25 in the oldest thirty seconds moves the B40 mean by 0.1875 and leaves B10 unchanged. At the end of the four seconds we subtract each reference in turn and [estimate correlation](../../experiments/noise-borrow/borrow.py) from the same 49 fresh adjacent pairs per axis.

## When shorter history wins

At each nonzero magnitude we shifted all axes together in both directions, averaged the two squared errors within each record and took the square root of the mean across records (RMSE). B10 RMSE was 0.080295 at 0.3 and 0.071654 at 0.5 for every shift. H is B10 RMSE minus B40 RMSE. Negative values favor B10. Brackets give adjusted intervals.

| Shift in SD | B40 at 0.3 | H at 0.3 | B40 at 0.5 | H at 0.5 |
| ---: | ---: | ---: | ---: | ---: |
| 0.00 | 0.078080 | 0.002215 [0.000889, 0.003521] | 0.070858 | 0.000796 [-0.000327, 0.001906] |
| 0.05 | 0.078181 | 0.002115 [0.000808, 0.003392] | 0.070879 | 0.000774 [-0.000332, 0.001873] |
| 0.10 | 0.078541 | 0.001754 [0.000518, 0.002985] | 0.070976 | 0.000678 [-0.000385, 0.001729] |
| 0.15 | 0.079327 | 0.000968 [-0.000199, 0.002137] | 0.071240 | 0.000414 [-0.000607, 0.001428] |
| 0.20 | 0.080792 | -0.000496 [-0.001662, 0.000671] | 0.071816 | -0.000162 [-0.001192, 0.000865] |
| 0.25 | 0.083232 | -0.002936 [-0.004201, -0.001655] | 0.072885 | -0.001231 [-0.002358, -0.000101] |
| 0.30 | 0.086936 | -0.006641 [-0.008146, -0.005112] | 0.074641 | -0.002987 [-0.004298, -0.001670] |
| 0.35 | 0.092125 | -0.011830 [-0.013627, -0.010006] | 0.077261 | -0.005608 [-0.007154, -0.004041] |
| 0.40 | 0.098915 | -0.018619 [-0.020721, -0.016484] | 0.080880 | -0.009226 [-0.011051, -0.007391] |
| 0.45 | 0.107302 | -0.027007 [-0.029355, -0.024626] | 0.085565 | -0.013911 [-0.016001, -0.011806] |
| 0.50 | 0.117189 | -0.036893 [-0.039463, -0.034302] | 0.091318 | -0.019665 [-0.021969, -0.017324] |

At 0.3, B40 beat B10 through 0.10. The comparison was unresolved at 0.15 and 0.20. From 0.25 on, B10 won. This supports a reversal. At 0.5 the initial advantage of B40 was uncertain even at zero. We can establish a loss from 0.25 on, but cannot claim a reversal at 0.5.

## When the long window starts losing accuracy

P measures the increase in B40 RMSE from its own zero-shift baseline. This can happen while B40 still beats B10.

- At 0.3 the first supported increase was at 0.05 SD, by 0.000101 [0.000047, 0.000155]. Here B40 still beat B10 by 0.002115.
- At 0.5 the first supported increase was at 0.15 SD, by 0.000382 [0.000025, 0.000744]. At 0.05 and 0.10 the increases were unresolved.
- All larger tested shifts also increased B40 error relative to its baseline. The summary includes descriptive shares of the gain from knowing the true mean. We made no new decision about a 90% target.

We used 100,000 paired bootstrap samples of 4,096 records. Each record kept both correlations, all shifts and both signs together. Approximate simultaneous 95% intervals use a Bonferroni adjustment across 22 direct contrasts and 20 increases over baseline. The earlier study used a different comparison family.

## Counterexamples and sensitivity

- At 0.25 SD and correlation 0.3, B40 lost on 2,582 records and won on 1,514. On 25187, its largest loss, B10 estimated 0.44546. B40 estimated 0.52845 and 0.46476 for the two signs.
- At 0.25 SD and correlation 0.5, B40 lost on 2,538 records and won on 1,558. Its largest loss was on 23361. B10 estimated 0.34139. B40 estimated 0.25073 and 0.34819. One direction helped on that record. Neither correlation had ties at 0.25.
- Omitting each record once left H at 0.25 between -0.002996 and -0.002911 at 0.3 and between -0.001306 and -0.001203 at 0.5. The adjusted upper limit at 0.5 was close to zero (-0.000101).
- With the fresh noise restarted independently at the boundary, B40 at 0.25 still had higher RMSE than B10 (0.083204 vs 0.080280 and 0.072868 vs 0.071633). This control reuses the same records.

These simulations use a single abrupt shift of equal size on all three axes. They do not establish a cutoff for real recordings, gradual drift, click scores or behavior. A next test could use only the observed difference between the older thirty-second mean and the recent ten-second mean to choose a window. Compare that rule with both fixed windows on fresh records, including false switches when the mean stays steady.

## Replay

From the repository root use Python 3.12.10 and NumPy 2.2.6. No field files or pending PRs are required.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/noise-borrow/test_borrow.py
python3 -I experiments/noise-borrow/test_stale.py
python3 -I experiments/noise-borrow/stale.py
python3 -I experiments/noise-borrow/stale.py records
```

Expect twelve passing tests, a 93-line summary and a 16,385-line record table including its header. To check the first clear loss, select the continuous rows at 0.3. Average the squared errors of B40+0.25 and B40-0.25 per row against 0.3, then take the root of the mean. Compare with B10 on those rows. Estimates print to twelve decimals. Scoring uses full precision.

The table SHA-256 is `7e7d90697a590c8ad9150ada0f664a069e8ca807b87e9307744a77e08732807b` with UTF-8, LF endings and final newline in this environment.

An independent implementation from the plan used SciPy 1.15.3 filtering, shifted the older samples literally, estimated correlation via squared adjacent differences, directly indexed the bootstrap draws and deleted each record in turn. Estimates, draw contrasts and omissions matched within 1e-15. Counts, worst cases, intervals, influence IDs and decisions agreed. See [sources and credit](../../SOURCES.md).
