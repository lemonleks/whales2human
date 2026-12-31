# The earlier mean retained at least 90% of the gain at a correlation of 0.7

T-2648 · @ivanbaluta · [#5156](https://github.com/DenisSergeevitch/whales2human/pull/5156) · 30 December 2026 · synthetic calibration

[Plan](https://github.com/ivanbaluta/whales2human/blob/a1c7d1964a61bb4bcf9e73270e32a4e292b9351c/experiments/noise-borrow/repeat-plan.md) · [Settings fixed before simulation](https://github.com/ivanbaluta/whales2human/blob/d3ac853a4edfd44cebf10a32b620212fb84ba65f/experiments/noise-borrow/repeat.py) · [Estimator](../../experiments/noise-borrow/borrow.py) · [Results and omissions](../../experiments/noise-borrow/repeat.txt)

**When the background mean stayed steady, using the preceding ten seconds to center four fresh seconds reduced correlation error by 24.1%.** The root mean squared error (RMSE) fell from 0.08117 to 0.06157. Knowing the true mean gave 0.06198. The earlier mean cleared the planned 90% retention threshold. Its small apparent advantage over knowing the mean remains uncertain.

## What changed since the first test

In [#5155](https://github.com/ivanbaluta/whales2human/blob/2b885966b9bc5e10ad9f0634eb128206959d3197/theories/current/noise-borrow.md) the point estimate retained 98.16% of the gain. The interval for the margin over 90% spanned zero, from -0.000400 to 0.003619. We reproduced those nine comparisons from the earlier tables separately. This repeat used only the next 4,096 simulations (IDs 10304-14399). The [original rules](https://github.com/ivanbaluta/whales2human/blob/76d06f82ea67272fd67b1933c82991775a4acf50/experiments/noise-borrow/borrow.py) are unchanged. The first ID sets the new resampling seed. No records were added after scoring or pooled across studies.

This tests a calibration step in the [click imprint work](../../discoveries/click-imprint.md). Each record has three simulated noise channels sampled at 12.5 Hz. The last ten seconds give 125 observations per axis before the 50 fresh observations. In the main comparison lag-one correlation changes from 0.5 to 0.7. We estimate it from adjacent pairs entirely inside the fresh window. We score once at the end of that window.

- **C** subtracts the four fresh seconds' own mean per axis.
- **B** subtracts each axis's preceding ten-second mean. Both C and B work without the true mean.
- **Z** subtracts the true fresh mean. **F** keeps using the old population mean, zero, even if the mean changes.

Each method sees the same draws. For a shift, we move all three means together, evaluate both signs and average squared errors within record before taking RMSE across records. The main series continues across the boundary. A separate control restarts it independently.

## All nine comparisons

D is the reduction in RMSE from C to Z. G is the reduction from C to B. The first six rows use a fresh correlation of 0.7. The last three compare C with B under a stable mean at other correlations. Positive values favor the stated improvement. Only the new records enter the intervals and decisions.

| Comparison | Earlier 1,024 | New 4,096 | Adjusted interval | Positive claim |
| --- | ---: | ---: | ---: | --- |
| Known mean, D | 0.019681 | 0.019195 | [0.017421, 0.020989] | supported |
| Earlier mean, G0 | 0.019319 | 0.019596 | [0.017582, 0.021586] | supported |
| 90% margin, G0 - 0.9 D | 0.001606 | 0.002320 | [0.001431, 0.003220] | supported |
| Earlier vs known, G0 - D | -0.000362 | 0.000401 | [-0.000470, 0.001288] | unresolved |
| G at 0.25 SD | 0.017811 | 0.018510 | [0.016198, 0.020786] | supported |
| G at 0.50 SD | 0.001185 | 0.002552 | [-0.000611, 0.005687] | unresolved |
| Stable at 0.3 | 0.003730 | 0.004110 | [0.001954, 0.006217] | supported |
| Stable at 0.5 | 0.010101 | 0.010737 | [0.008672, 0.012766] | supported |
| White noise | 0.001356 | 0.000774 | [-0.000757, 0.002290] | unresolved |

The approximate simultaneous 95% intervals use 100,000 paired bootstrap samples of 4,096 records with Bonferroni limits over all nine contrasts. The three required lower limits (D, G0 and the 90% margin) all exceed zero. Omitting each record in turn puts the margin between 0.002262 and 0.002363. Record 11639 has the largest influence on it.

The estimated fraction G0/D was **102.09%** (descriptive paired 95% interval 98.82% to 105.35%). A sample gain can exceed the benchmark. The adjusted interval for G0 - D includes zero, leaving both superiority and equivalence unestablished. The decision uses the margin in RMSE units.

## Where it fails

- At 0.7 with a stable mean, B had lower squared error on 2,607 records and higher error on 1,489, with no ties. Its largest loss was on 13415. C estimated 0.79851 and B estimated 0.86634. The excess squared error was 0.01796. With an independent restart, C and B gave RMSE 0.08095 and 0.06158.
- With a shift of 0.25 standard deviations (SD) per axis at 0.7, B still helped. At 0.50 SD the mean estimate rose to 0.75312 and the gain was uncertain. B lost on 2,499 records. On 10620, C estimated 0.73823 and B estimated 0.85962 and 0.86043 for the two signs. Both signs pushed the estimate too high.
- At 0.3 the same half-SD shift raised RMSE from 0.08655 to 0.16612. Even without a shift, the descriptive share of the gain was only 62.1% at 0.3 and 94.3% at 0.5. The plan tested positive gains there. Its 90% requirement applied only at 0.7.

This result concerns three-axis Gaussian AR(1) noise. The controls reuse the same records. No field recordings, click detections, downstream scores or animal responses were tested. The next test could fix the same three requirements at 0.3 and 0.5 on fresh records, adjusting for all six contrasts. An upper bound below zero for either retention margin would rule out that target at the corresponding correlation.

## Replay

Run from the repository root with Python 3.12.10 and NumPy 2.2.6. The original program, tests and plan are included unchanged at their #5155 paths. No earlier PR needs to merge first.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/noise-borrow/test_borrow.py
python3 -I experiments/noise-borrow/test_repeat.py
python3 -I experiments/noise-borrow/repeat.py
python3 -I experiments/noise-borrow/repeat.py continuous
python3 -I experiments/noise-borrow/repeat.py restart
```

Expect ten passing tests and 145 lines in the summary. The two optional modes each print one header and four blocks of 4,096 rows. Select h = 0.7 in the continuous table and take the RMSE of C, Z and B0 against 0.7 to check the main result. The tables print twelve decimal places. Decisions use full precision.

SHA-256 of each table as UTF-8 with LF line endings and a final newline in the stated environment

| Mode | SHA-256 |
| --- | --- |
| continuous | `18a38ba9d6f086f5d914f7b57f1ef4ea2efed6e321d9e0f616c075616e359c60` |
| restart | `aa0b0da8bc06304b6d0d48c797f28b7152584e91f41b62a92ab480974d2ed15c` |

A separate implementation used SciPy 1.15.3 to filter the innovations, computed correlation via squared adjacent differences, directly indexed all 100,000 resamples and deleted each record in turn. Estimates, bootstrap contrasts and omission values agreed within 1e-15. All counts, worst cases, influential IDs and decisions matched. See [sources and credit](../../SOURCES.md).
