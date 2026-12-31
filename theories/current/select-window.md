# Can observed means choose how much noise history to keep?

T-2648 · @ivanbaluta · [#5212](https://github.com/DenisSergeevitch/whales2human/pull/5212) · 31 December 2026 · synthetic calibration

[Plan](https://github.com/ivanbaluta/whales2human/blob/9e8fc82112d869a8532189e29c5737071ffc69a0/experiments/noise-borrow/selector-plan.md) · [Code before fitting](https://github.com/ivanbaluta/whales2human/blob/19ca5cae6a2fe9e9d4be4b6c0a828fe9b2919113/experiments/noise-borrow/selector.py) · [Training risks and locked threshold](https://github.com/ivanbaluta/whales2human/blob/d20deb79868b95f0549014b5c9f978a555c8d898/experiments/noise-borrow/selection.txt) · [Results by shift, intervals and omissions](../../experiments/noise-borrow/selector.txt)

**Using the gap between two observed means beat both fixed windows at a fresh correlation of 0.3. At 0.5 it beat forty seconds, but the gain over ten seconds remains uncertain.** Five of six planned comparisons passed. The joint claim remains open.

## What the rule sees

[In #5211](https://github.com/ivanbaluta/whales2human/blob/3983814a0bc43f443f5a2ef419bbf78a462354b4/theories/current/stale-mean.md) the last ten seconds beat all forty when the oldest thirty had a mean shift of 0.25 standard deviations per axis. We reproduced its table checksum and both contrasts at that shift on the previous 4,096 records separately. A working detector does not get to see the true shift.

For this [click imprint](../../discoveries/click-imprint.md) calibration test we generated three axes of Gaussian noise at 12.5 Hz. The rule makes its decision before seeing any of the next four seconds.

1. Computes a mean for the first thirty seconds and another for the last ten on each axis.
2. Averages the three signed differences and takes the absolute value. Divides by the root mean square residual after centering each segment and axis separately.
3. Uses the last ten seconds if this ratio is at least **0.14**. Otherwise it uses all forty. The same decision applies to both fresh correlations.

Subtract the chosen per-axis mean from the next four seconds. At the end of those four seconds, [estimate lag-one correlation](../../experiments/noise-borrow/borrow.py) using 49 adjacent pairs per axis. The rule has no access to the true mean, shift, correlation or fresh samples when choosing a window. The threshold is in units of observed residual variation. It is not a cutoff on the true shift.

History had correlation 0.5. Fresh noise continued from its final sample with correlation 0.3 or 0.5. We shifted just the oldest thirty seconds on all three axes together. The last ten and the fresh four seconds remained bitwise identical across shifts. Each simulated record contributes eleven equally weighted magnitudes from 0 to 0.50 in steps of 0.05, averaging both signs for nonzero magnitudes. We use all records.

We trained on IDs 26688-30783, weighting the two correlations equally. Of 62 choices, 0.14 had the lowest mean squared error (0.00583679). The next best, 0.12, was close (0.00583774). We committed the threshold before generating IDs 30784-34879 for evaluation. No tuning on these 4,096 records or in resamples. No changes to the plan after scoring.

## Does the timing of the choice help?

Root mean squared errors (RMSE) use per-record averages of squared errors before taking roots. For the matched control, each ID has the same probability of taking ten seconds as the rule, but independent of the shifted view within that ID. Its expected squared error is exact. This control needs all simulated alternatives and serves only as a diagnostic.

| Fresh correlation | Always 10 s | Always 40 s | Rule | Matched random |
| --- | ---: | ---: | ---: | ---: |
| 0.3 | 0.080491 | 0.089580 | **0.080133** | 0.083233 |
| 0.5 | 0.072093 | 0.076370 | **0.071918** | 0.073355 |

Positive gains favor the rule. We resampled whole IDs 100,000 times, keeping signs, magnitudes and both correlations together. The intervals use paired percentiles with a Bonferroni adjustment for all six comparisons (approximate 95% simultaneous coverage). Every lower limit had to exceed zero.

| Fresh correlation | Comparator | RMSE gain | Adjusted interval | Omitting one ID at a time |
| --- | --- | ---: | ---: | ---: |
| 0.3 | 10 s | 0.000358 | [0.000130, 0.000586] | 0.000347 to 0.000367 |
| 0.3 | 40 s | 0.009447 | [0.008352, 0.010529] | 0.009429 to 0.009521 |
| 0.3 | Matched | 0.003100 | [0.002769, 0.003426] | 0.003095 to 0.003118 |
| 0.5 | 10 s | 0.000175 | **[-0.000021, 0.000371]** | 0.000162 to 0.000185 |
| 0.5 | 40 s | 0.004453 | [0.003535, 0.005357] | 0.004434 to 0.004522 |
| 0.5 | Matched | 0.001437 | [0.001176, 0.001696] | 0.001433 to 0.001451 |

Choosing which views to shorten helped at both correlations. Pooling the two correlations equally gives RMSE 0.076136 for the rule, 0.076407 for ten seconds, 0.083238 for forty and 0.078450 for matched random choice. Random choice at the overall switch rate gives 0.078449. This descriptive average cannot settle the comparison at 0.5.

## What the average hides

- The rule took ten seconds 71.00% of the time under these weights. With zero shift it switched on 717 of 4,096 records (17.50%, Wilson 95% interval 16.37% to 18.70%). At zero, always using forty had lower observed RMSE than the rule at both correlations. At a shift of 0.25 the rule chose ten in 7,054 of 8,192 signed views. At 0.50 it chose ten in all of them.
- Against ten seconds the rule won on **1,914** records and lost on **2,182** at each correlation. The win counts coincide but 414 records changed sides. Larger wins outweighed more frequent losses. On ID 30885 at zero shift, the gap was 0.0172. The rule kept forty and estimated 0.0962 against a target of 0.3. Ten seconds gave 0.1583. Across magnitudes that ID had the largest excess mean squared error over ten (0.006246 at 0.3 and 0.005947 at 0.5).
- Against forty the rule won on 2,990 records and lost on 1,106 at 0.3. At 0.5 it won on 2,856 and lost on 1,240. ID 33404 had the largest excess over forty at both correlations (0.041801 and 0.037346). There were no ties in the four per-record comparisons.

These intervals condition on one fitted threshold, one direction of shift and a mixture with only 1/11 weight on stable noise. Opposite shifts across axes can cancel. The test says nothing about field prevalence, click detection, callers or recipients. No discovery or previous 90% retention decision changes.

**Next test.** Keep 0.14 fixed and repeat the unresolved 0.5 comparison against ten seconds alone on 16,384 new independent records with the same weights. Require a positive lower bound of a two-sided 95% paired interval. An upper bound below zero would reject the advantage in that setting.

## Replay

From the repository root use Python 3.12.10 and NumPy 2.2.6. No field files or pending PRs are needed.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/noise-borrow/test_borrow.py
python3 -I experiments/noise-borrow/test_selector.py
python3 -I experiments/noise-borrow/selector.py train
python3 -I experiments/noise-borrow/selector.py
python3 -I experiments/noise-borrow/selector.py records
```

Expect 15 passing tests. Compare training output with [selection.txt](../../experiments/noise-borrow/selection.txt), ending in `Selected 0.14`. Evaluation reads that committed file. Expect a 34-line summary ending in `All_six unresolved`. The record table contains a header and 86,016 rows. Within each ID count zero once and each signed nonzero view half as much. Scores use full precision before printing estimates to twelve decimals.

Record table SHA-256 with UTF-8, LF endings and final newline in this environment is `fd3e2642f45fdb1cf7c51feb514318374de00b87eb3fba467161c400b1a693fa`.

An independent implementation from the plan used SciPy 1.15.3 filtering, the mean of all 500 samples for forty seconds and squared adjacent differences for correlation. It checked all training risks, all choices, all estimates, 100,000 paired draws and all 4,096 omissions. Maximum absolute differences were below 1e-15. Counts, influential IDs and decisions agreed. [Sources and reuse](../../SOURCES.md).
