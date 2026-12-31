# Forty seconds beat ten at 0.3. The comparison at 0.5 remains open.

T-2648 · @ivanbaluta · [#5210](https://github.com/DenisSergeevitch/whales2human/pull/5210) · 31 December 2026 · synthetic calibration

[Plan](https://github.com/ivanbaluta/whales2human/blob/29cad0e815d9173d895f647d379e578fbf83916f/experiments/noise-borrow/longer-plan.md) · [Code fixed before simulation](https://github.com/ivanbaluta/whales2human/blob/7eb2bb57cc26b8778e54dd08a6858b4a582693c2/experiments/noise-borrow/longer.py) · [Summary and omissions](../../experiments/noise-borrow/longer.txt)

**Using forty preceding seconds to estimate the noise mean retained at least 90% of the gain from knowing that mean at both correlations.** At 0.3, forty seconds also beat the last ten seconds directly. At 0.5 the estimated difference was positive, but the adjusted interval included zero.

## What the extra thirty seconds buy

In [#5158](../failed/mean-retention.md), ten seconds failed the 90% target at a fresh correlation of 0.3 and left it unresolved at 0.5. We reproduced those shares (59.81% and 91.74%) separately from the earlier table. The new analysis uses all 4,096 new records (18496-22591), with no exclusions or pooling.

We simulated three axes of Gaussian AR(1) noise at 12.5 Hz with a stable zero mean. Correlation was 0.5 for forty seconds and either 0.3 or 0.5 for the next four. The two conditions shared innovations within each record. At the end of the four seconds we measured lag-one correlation using only the 49 adjacent pairs per axis inside those four seconds. The [estimator](../../experiments/noise-borrow/borrow.py) was unchanged.

The only difference between B10 and B40 was how much earlier noise supplied the per-axis mean. Both windows ended at the same boundary. B10 used the last 125 of B40's 500 rows. The root mean squared error (RMSE) of the mean itself fell from 0.15387 to 0.07734. The comparison below measures how much this helped estimate **correlation**. C uses the fresh four seconds' own mean. Z knows the true mean.

| Fresh correlation | C RMSE | Z RMSE | B10 RMSE | B40 RMSE | Reduction from B10 to B40 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0.3 | 0.084569 | 0.078025 | 0.080356 | 0.078023 | 0.002333 |
| 0.5 | 0.082469 | 0.071236 | 0.071947 | 0.070989 | 0.000959 |

| Fresh correlation | Share retained by B10 | Share retained by B40 | 90% for B10 | 90% for B40 | Prefer B40 |
| --- | ---: | ---: | --- | --- | --- |
| 0.3 | 64.38% [46.71%, 79.09%] | 100.02% [93.47%, 106.15%] | Contradicted | Supported | Supported |
| 0.5 | 93.67% [86.65%, 100.35%] | 102.20% [98.91%, 105.44%] | Unresolved | Supported | Unresolved |

The percentages divide each window's RMSE improvement over C by the improvement from Z. Their paired 95% intervals are descriptive. Sample estimates above 100% do not establish superiority over knowing the mean.

## Decisions in RMSE units

D, G10 and G40 are the gains over C with Z, B10 and B40. H is the RMSE of B10 minus that of B40. M10 and M40 subtract 90% of D from the respective gains. To pass the 90% test, D, the window's gain and its margin each need a positive lower limit. Preferring forty seconds also requires a positive lower limit for H.

| Correlation | Contrast | Estimate | Adjusted interval | Positive claim |
| --- | --- | ---: | ---: | --- |
| 0.3 | D | 0.00654472 | [0.00508541, 0.00802883] | supported |
| 0.3 | G10 | 0.00421319 | [0.00200378, 0.00640417] | supported |
| 0.3 | G40 | 0.00654590 | [0.00486864, 0.00826690] | supported |
| 0.3 | H | 0.00233271 | [0.00119155, 0.00347300] | supported |
| 0.3 | M10 | -0.00167706 | [-0.00303462, -0.00032249] | contradicted |
| 0.3 | M40 | 0.00065566 | [0.00001661, 0.00130933] | supported |
| 0.5 | D | 0.01123265 | [0.00958108, 0.01292952] | supported |
| 0.5 | G10 | 0.01052132 | [0.00839705, 0.01265054] | supported |
| 0.5 | G40 | 0.01148000 | [0.00969197, 0.01333450] | supported |
| 0.5 | H | 0.00095868 | [-0.00001532, 0.00192220] | unresolved |
| 0.5 | M10 | 0.00041194 | [-0.00071551, 0.00155976] | unresolved |
| 0.5 | M40 | 0.00137062 | [0.00078959, 0.00196171] | supported |

We used 100,000 paired bootstrap samples, with each record's two correlations and all four methods kept together. The percentile limits use a Bonferroni adjustment for approximate simultaneous 95% coverage across all twelve contrasts. Two lower limits are close to zero. The 90% margin for B40 at 0.3 clears zero by 0.00001661. The direct gain at 0.5 misses it by 0.00001532. The decisions use the planned limits at full precision. The two decisions do not establish a difference between correlations.

## Where a longer history hurts

- At 0.3, forty seconds had lower squared error on 2,200 records and higher error on 1,896. The largest loss came on 18638. The estimate fell from 0.16939 to 0.08515, moving farther below 0.3.
- At 0.5 the counts were 2,174 and 1,922. On 20911, the largest loss, the estimate fell from 0.27069 to 0.21931. Neither comparison had ties.
- Leaving out any single record kept H positive. The ranges were 0.002279 to 0.002380 at 0.3 and 0.000922 to 0.001005 at 0.5. These are influence checks. They cannot resolve the uncertainty in H at 0.5.
- Restarting the fresh series independently gave B10 and B40 RMSEs of 0.080371 and 0.078007 at 0.3, and 0.071883 and 0.070904 at 0.5. This control reuses the same records.

This is one calibration step in the [click imprint work](../../discoveries/click-imprint.md). It does not test a changing mean, field data, click identification or animal responses. A longer history can include stale noise. A next test could hold the final ten seconds and the four fresh seconds fixed and shift only the older thirty seconds. A negative upper limit for H would show a cost to carrying those older samples.

## Replay

Run from the repository root with Python 3.12.10 and NumPy 2.2.6. No downloads or manual selections are needed.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/noise-borrow/test_borrow.py
python3 -I experiments/noise-borrow/test_longer.py
python3 -I experiments/noise-borrow/longer.py
python3 -I experiments/noise-borrow/longer.py records
```

Expect twelve passing tests, a 46-line summary and 16,385 lines in the optional table including the header. Select the continuous rows for each correlation. Compute RMSE against that value for each column C, Z, B10 and B40. The table prints twelve decimals and the analysis uses full precision.

The table SHA-256 is `e9ba228a1b993036663b99e06853061552b8fa86878423f30b3ac3ecd5037ab3` with UTF-8, LF endings and a final newline in this environment.

A separate implementation from the plan used SciPy 1.15.3 filtering, squared adjacent differences, bootstrap multiplicities and actual deletion of each record. All estimates, resampled contrasts and omission values agreed within 1e-15. The counts, influential IDs, intervals and decisions matched. See [sources and credit](../../SOURCES.md).
