# The fixed window rule slightly reduced correlation error at 0.5

T-2648 · @ivanbaluta · [#5214](https://github.com/DenisSergeevitch/whales2human/pull/5214) · 31 December 2026 · synthetic calibration

[Plan](https://github.com/ivanbaluta/whales2human/blob/fa29a7812d81da935118344d0cba88097e5ecc9a/experiments/noise-borrow/retest-plan.md) · [Code fixed before simulation](https://github.com/ivanbaluta/whales2human/blob/ca209fb6ad0ab09eb078be70e23aaa2b1005f6ff/experiments/noise-borrow/retest.py) · [Results by shift and record omissions](../../experiments/noise-borrow/retest.txt)

**On 16,384 new records the rule reduced root mean squared error (RMSE) by 0.168% compared with always using ten seconds.** The gain cleared the planned zero threshold. The rule still lost on more records than it won.

| History used to estimate the mean | RMSE at correlation 0.5 |
| --- | ---: |
| Last ten seconds (B10) | 0.07150331 |
| Ten or forty seconds at the locked cutoff | 0.07138341 |

B10 minus rule RMSE was **0.00011991**, with a paired 95% interval of **[0.00004455, 0.00019493]**. The estimate stayed between 0.00011675 and 0.00012453 when dropping each record once. Record 40022 had the largest influence.

## Why repeat this comparison?

[In #5212](https://github.com/ivanbaluta/whales2human/blob/442f2805879c84302d48a6574a9b95d0ab00e870/theories/current/select-window.md) five of six comparisons passed. The exception was the gain over B10 at 0.5. A separate recount of the earlier 4,096 records reproduced the table checksum, gain of 0.00017525 and 717 zero-shift switches. The previous interval adjusted for six comparisons included zero [-0.00002113, 0.00037080]. That decision stands.

The [threshold of 0.14](https://github.com/ivanbaluta/whales2human/blob/d20deb79868b95f0549014b5c9f978a555c8d898/experiments/noise-borrow/selection.txt) was fitted once on IDs 26688-30783. The earlier evaluation used 30784-34879. We took only the unresolved comparison into a new test on IDs 34880-51263. No refitting, exclusions, pooling with earlier records or changes after scoring. We used a single two-sided interval because the new plan had one endpoint.

## What changed the error?

Each record contains forty seconds of history and four fresh seconds of simulated noise at 12.5 Hz. The correlation between consecutive samples is 0.5 throughout. We added the same shift on three axes to the oldest thirty seconds only. The recent ten seconds and fresh four seconds stayed bitwise identical across shifts.

Before the four seconds begin, compare the per-axis means of the oldest thirty and most recent ten seconds. Average the three signed differences, take the absolute value and divide by the residual noise scale after centering the two segments separately. At a ratio of 0.14 or more, use the last ten seconds. Below that, use all forty. Subtract the chosen per-axis mean from the fresh samples and [estimate lag-one correlation](../../experiments/noise-borrow/borrow.py) at the end of the four seconds.

The rule chose ten seconds 70.95% of the time under the planned weights. Every such choice gave exactly the B10 estimate. Only forty-second choices can change the score. Even without a shift, the rule shortened the window on 2,855 of 16,384 records (17.43%).

| Shift per axis in standard deviations | Forty-second choices / views | Rule RMSE | Contribution to B10 minus rule MSE, in millionths |
| ---: | ---: | ---: | ---: |
| 0.00 | 13,529 / 16,384 | 0.07112001 | +4.9699 |
| 0.05 | 25,355 / 32,768 | 0.07105844 | +5.7657 |
| 0.10 | 20,824 / 32,768 | 0.07112801 | +4.8663 |
| 0.15 | 14,922 / 32,768 | 0.07126362 | +3.1110 |
| 0.20 | 9,116 / 32,768 | 0.07142946 | +0.9596 |
| 0.25 | 4,591 / 32,768 | 0.07150383 | -0.0067 |
| 0.30 | 1,896 / 32,768 | 0.07158220 | -1.0262 |
| 0.35 | 695 / 32,768 | 0.07156553 | -0.8092 |
| 0.40 | 191 / 32,768 | 0.07154107 | -0.4910 |
| 0.45 | 46 / 32,768 | 0.07151841 | -0.1963 |
| 0.50 | 6 / 32,768 | 0.07150409 | -0.0101 |

Each row contributes one eleventh of its mean squared error difference. Shifts through 0.20 together gained 19.67 millionths of MSE. Larger shifts cost 2.54 millionths, leaving a net gain of 17.13 millionths. These descriptive rows do not establish a precise shift at which the rule starts losing. The threshold of 0.14 applies to the observed gap. The true shift is unknown to the rule.

For each record we averaged squared errors over signs at each nonzero magnitude, then over all eleven magnitudes including zero. RMSE takes the root after averaging these losses over records. We resampled 16,384 whole records with replacement 100,000 times, recomputing both roots and taking the 2.5th and 97.5th percentiles of their difference. The 344,064 signed views are dependent within each record.

## Counterexamples and limits

The rule won on 7,819 records, tied on none and lost on 8,565. Its wins were larger on average. Two examples show how a small gap can help or hurt even with zero shift.

- On 47170 the zero-shift gap was 0.1098. Using forty seconds moved the estimate from 0.29264 to 0.37571, closer to 0.5. Across magnitudes this ID gave the largest MSE reduction (0.007452).
- On 40022 the gap was 0.0869. The estimate moved from 0.35604 to 0.27295, farther from 0.5. Across magnitudes this ID gave the largest MSE increase (0.010762).

This is a small average gain under one artificial mixture with stable noise weighted 1/11 and a common shift on all axes. It does not establish a field benefit for [click identification](../../discoveries/click-imprint.md) or a listener response. It does not retest the [90% retention target](../failed/mean-retention.md).

**Next test.** Shifts in different directions can cancel when averaging axes. On new IDs, keep the cutoff, weights and shift length but randomize the direction in three dimensions independently per ID. Test the same gain over B10. A wholly negative interval would rule out extending the advantage to that mixture.

## Replay

From the repository root use Python 3.12.10 and NumPy 2.2.6. No field files or pending PRs are required.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/noise-borrow/test_borrow.py
python3 -I experiments/noise-borrow/test_retest.py
python3 -I experiments/noise-borrow/retest.py
python3 -I experiments/noise-borrow/retest.py records
```

Expect 14 passing tests, a 21-line summary with gain 0.0001199069 and a 344,065-line table including its header. To recount the decisions, filter on the signed shift, then count rows with use10 equal to zero for the forty-second column. The script scores at full precision and prints gaps and estimates to twelve decimals. Table SHA-256 for UTF-8, LF endings and a final newline in this environment is `9a4b7f66cabd931a09f0be6d8eae88f66024e1a9b4b6a566a96915ef44a717f7`.

An independent implementation used SciPy 1.15.3 filtering, the direct mean of all 500 observed samples, correlation via adjacent differences and direct indexing for the paired draws. All decisions matched. Gaps, estimates, grouped losses, bootstrap gains and all single-record omissions agreed within 1e-15. [Sources and reuse](../../SOURCES.md).
