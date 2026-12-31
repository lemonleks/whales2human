# The earlier mean helped at 0.3 but fell short of 90% of the gain

T-2648 · @ivanbaluta · [#5158](https://github.com/DenisSergeevitch/whales2human/pull/5158) · 30 December 2026 · synthetic calibration

[Plan](https://github.com/ivanbaluta/whales2human/blob/646ec9812f6c02492788cec75ea7268a2987a8ba/experiments/noise-borrow/retention-plan.md) · [Rules fixed before simulation](https://github.com/ivanbaluta/whales2human/blob/cfcff11cbe9b5b61e541da8db730b6aaf1c40117/experiments/noise-borrow/retention.py) · [Full summary](../../experiments/noise-borrow/retention.txt)

**The previous ten seconds' mean reduced estimation error at both correlations. It retained 59.81% of the known-mean gain at 0.3, below the planned 90% minimum. At 0.5 the point estimate was 91.74%, with too much uncertainty to decide.**

## What changed

In the [click imprint work](../../discoveries/click-imprint.md), a four-second background segment gives little data to estimate both the noise mean and the correlation of neighboring samples. A longer, immediately preceding segment can supply a reference mean. [#5156](https://github.com/ivanbaluta/whales2human/blob/30f30f0e806a091673503c01daf78ff1d28d71c7/theories/current/borrow-repeat.md) established the 90% result at a fresh correlation of 0.7. At 0.3 and 0.5 that study asked only whether this reference helped. We separately reproduced its descriptive shares of 62.09% and 94.31% on IDs 10304-14399.

Here the 90% test was fixed in advance for both lower correlations. All 4,096 new simulations (14400-18495) contributed, with no exclusions or abstentions. Each supplied three axes of Gaussian AR(1) noise at 12.5 Hz. The mean stayed zero. The first ten seconds had correlation 0.5. The next four seconds had correlation 0.3 or 0.5. Both conditions used the same innovations within each record. No data from the earlier study entered the new estimates.

At the end of the four seconds, we measured lag-one correlation from the 49 adjacent pairs per axis entirely within that segment. Each axis was centered using its four-second mean (C), the known population mean (Z), or its preceding ten-second mean (B). Only Z requires knowing the true mean.

## Results

Root mean squared error (RMSE) on continuous noise. Each gain is the reduction in RMSE relative to C.

| Fresh correlation | C, local | Z, known | B, earlier | Share of gain | Descriptive 95% interval | 90% claim |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 0.3 | 0.085624 | 0.079008 | 0.081667 | 59.81% | 42.25% to 74.36% | Contradicted |
| 0.5 | 0.083387 | 0.072070 | 0.073005 | 91.74% | 84.94% to 98.17% | Unresolved |

D is the gain with the known mean. G is the gain with the earlier mean. The share is G/D. The decision requires three positive lower limits at the given correlation, including the margin G - 0.90 D in RMSE units. A negative upper limit rules out that target.

| Fresh correlation | Contrast | Estimate | Adjusted interval | Positive claim |
| --- | --- | ---: | ---: | --- |
| 0.3 | D | 0.006616 | [0.005280, 0.007947] | Supported |
| 0.3 | G | 0.003957 | [0.001972, 0.005967] | Supported |
| 0.3 | Margin | -0.001997 | [-0.003195, -0.000780] | Contradicted |
| 0.5 | D | 0.011317 | [0.009821, 0.012813] | Supported |
| 0.5 | G | 0.010382 | [0.008461, 0.012306] | Supported |
| 0.5 | Margin | 0.000197 | [-0.000801, 0.001215] | Unresolved |

The intervals use 100,000 paired bootstrap samples of 4,096 records and a Bonferroni adjustment for approximate simultaneous 95% coverage across six contrasts. Both correlations stayed together in every draw. We tested each against the target separately. A direct difference between correlations would require its own test.

## Counterexamples and controls

- At 0.3, B had smaller squared error than C in 2,225 records and larger error in 1,871. At 0.5 the counts were 2,368 and 1,728. There were no ties. B changed the average signed error from -0.02982 to +0.01301 at 0.3 and from -0.03758 to +0.00539 at 0.5.
- The largest loss at both correlations came from record 16765. At 0.3 the estimate rose from 0.42048 to 0.55641. At 0.5 it rose from 0.59781 to 0.71341. In both cases the local estimate was already high.
- Leaving each record out in turn put the margin at 0.3 between -0.002051 and -0.001942. At 0.5 it ranged from 0.000151 to 0.000240. These omissions check individual influence. The bootstrap interval at 0.5 still spans zero.
- Restarting the fresh noise independently gave RMSE of 0.08557 for C and 0.08165 for B at 0.3, and 0.08335 and 0.07303 at 0.5. The restart reuses the same records and is descriptive.

This tests calibration under a stable mean. It says nothing about mean drift, field recordings, downstream click scores or animal responses. One possible explanation for the shortfall is sampling error in the earlier mean. A next test could compare the last ten seconds with a full forty seconds of the same earlier noise, holding the four fresh seconds fixed on new records. A longer history should reduce that source of error. Test both the gain over ten seconds and the 90% margin before recommending it.

## Replay

Use Python 3.12.10 and NumPy 2.2.6 from the repository root. The original program, tests and [plan](../../experiments/noise-borrow/plan.md) from #5155 are included unchanged. No other PR or external input is needed.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/noise-borrow/test_borrow.py
python3 -I experiments/noise-borrow/test_retention.py
python3 -I experiments/noise-borrow/retention.py
python3 -I experiments/noise-borrow/retention.py records
```

Expect twelve passing tests, a 31-line summary and a record table with one header and four blocks of 4,096 rows. Select continuous rows at each correlation and compute RMSE for C, Z and B against that correlation. The table prints twelve decimals. The analysis uses full precision.

The record table SHA-256 in this environment is `43f83cf5d05f26965cf4853ed0495dde70ccc5d52c73a98c7a79e3d3628f5c83` (UTF-8 with LF endings and final newline).

A separate implementation from the plan used SciPy 1.15.3 for the noise filter, estimated correlation with squared adjacent differences, directly indexed the resampled rows and deleted each record in turn. The estimates, bootstrap contrasts and omission values agreed within 1e-15. Counts, influential IDs, worst cases, intervals and decisions matched. See [sources and credit](../../SOURCES.md).
