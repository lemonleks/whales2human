# The groups still differed in 6,361 pairs matched within 0.00001

T-2648 · @ivanbaluta · [#5468](https://github.com/DenisSergeevitch/whales2human/pull/5468) · 1 January 2027 · synthetic calibration

[Plan](https://github.com/ivanbaluta/whales2human/blob/7cb1fa5fbc42260b882812a632f168c9ad2a1f7a/experiments/noise-borrow/tight29-plan.md) · [Frozen weights](https://github.com/ivanbaluta/whales2human/blob/7cb1fa5fbc42260b882812a632f168c9ad2a1f7a/experiments/noise-borrow/refits-fit.txt) · [Code before testing](https://github.com/ivanbaluta/whales2human/blob/f91b8e8e5e6b56524f3b5a1e94b492de3d5e7f0d/experiments/noise-borrow/tight29.py) · [Scores and intervals](../../experiments/noise-borrow/tight29.txt) · [Checks and replay](#checks-and-replay)

**The upper weight reduced mean RMSE by 0.146% for histories that stayed above the cutoff. For histories crossing upward, the constant had a small estimated lead of 0.041%, with no clear winner.** The difference between these gains was positive in the planned test. The comparison covers a narrow range of simulated noise histories.

![Gains for crossings and histories that stayed high differ at both tolerances. Only the latter group has a clear winner after matching.](../../experiments/noise-borrow/tight29.svg)

## Why repeat this test?

[In #5464](https://github.com/ivanbaluta/whales2human/blob/f97c7ce587ff03afd693aad0a77fdc264e8a65be/theories/current/rms-paired.md) the relative performance of two weights differed between groups matched within 0.00005 on the current normalized RMS gap. When we restricted the comparison to 3,252 pairs within 0.00001, the estimated difference was +100.654 millionths of a correlation unit, with a simultaneous 95% interval of [-4.089, +205.398]. That interval left the sign unresolved.

We made **0.00001 the primary tolerance** and doubled the number of independent pools from 128 to 256. We kept the pool size, pairing method, weights and number of continuations fixed. The old results informed sample planning. We used only new histories for every score below. The wider comparison uses the same histories and includes all the tight pairs.

## Which histories are we comparing?

We simulated 1,677,721,600 candidates (IDs 8891369536-10569091135). Each history had 40 seconds of noise on three independent Gaussian axes sampled at 12.5 Hz, with variance one and lag-one correlation 0.5. We shifted the mean of the older 30 seconds by a root mean square (RMS) of 0.45 and 0.50 in the same direction. Each history kept the same underlying noise and recent 10 seconds.

At both shifts the angle between the older minus recent differences from the first and second halves had to exceed 60 degrees. The RMS difference between the older and recent means, divided by the pooled RMS of residuals around those means, had to reach 0.475. This normalized difference is the gap.

At shift 0.50 we scored histories reaching the [0.580 cutoff](../current/gap-choice.md). We call those below 0.580 at 0.45 **crossings** (LH) and the others **histories that stayed high** (HH). We counted and set aside histories below 0.580 at 0.50 because the rules agree there.

| Screen | Histories retained |
| --- | ---: |
| Angle at 0.45 alone | 131,670,714 |
| Angle at 0.50 alone | 75,697,477 |
| Both angles | 75,697,270 |
| Both angles and gap at least 0.475 at 0.50 | 14,046,112 |
| Both angles and both gaps at least 0.475 | 5,596,602 |
| Also at least 0.580 at 0.50 | 1,330,081 |

We set aside 4,266,521 histories below the cutoff at 0.50. The 1,330,081 high histories supplied 85,125,184 continuations.

## How much overlap was there?

We formed 256 pools of 20 consecutive blocks of 327,680 candidates each. Within each pool we found the nearest current gap in the opposite group for every history, breaking ties by lower ID. We kept only mutual first choices. Of 11,548 reciprocal pairs, 11,321 met the wider tolerance and 6,361 met the primary tolerance. We verified that no history appeared twice within a selection.

| Selection | Crossed upward | Stayed high | Mean gap for crossings | Mean gap for histories that stayed high |
| --- | ---: | ---: | ---: | ---: |
| Before matching | 1,037,010 | 293,071 | 0.599035731 | 0.655053889 |
| Within 0.00005 | 11,321 | 11,321 | 0.627647136 | 0.627647267 |
| Within 0.00001 | 6,361 | 6,361 | 0.627540598 | 0.627540557 |

| Tolerance | Median distance | Mean distance | Maximum distance | Mean signed gap (LH minus HH) | Gap range |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0.00005 | 0.000008371 | 0.000011434 | 0.000049927 | -0.000000131 | 0.608663 to 0.634011 |
| 0.00001 | 0.000003983 | 0.000004287 | 0.000009992 | +0.000000042 | 0.608663 to 0.634011 |

The primary comparison retained **0.61% of crossings and 2.17% of histories that stayed high**. It left 1,030,649 and 286,710 without a partner, respectively. At 0.00005 the unpaired counts were 1,025,689 and 281,750. All unpaired histories contributed to the baseline before matching.

## How to read the scores

The two weights specify how much of the background estimate comes from the older 30 seconds. The last 10 seconds supply the rest. Rule L uses the constant fitted on all eligible training histories. Rule B uses the weight fitted on the upper group. We omitted each of the [30 training runs from #5351](https://github.com/ivanbaluta/whales2human/blob/61a16ddcbe032d37abad1de3b0d375dcf9f55116/experiments/noise-borrow/refits-fit.txt) once and averaged the weights of the remaining 29 without refitting. For instance, excluding run 11 gives 14.7717% for L and 22.4051% for B.

At shift 0.50 both rules used the same 64 four-second continuations per eligible high history. We chose weights and partners before observing continuations. After subtracting the estimated background we estimated lag-one correlation using adjacent products. We averaged squared errors against 0.5 over continuations and then histories, took the square root for each rule and group, and averaged the resulting root mean squared errors (RMSEs) and contrasts across exclusions.

- **Gain** is RMSE(B) minus RMSE(L). Positive favors the constant and negative favors the upper weight.
- **Difference** is gain for crossings minus gain for histories that stayed high. The [primary prediction](../../experiments/noise-borrow/tight29-plan.md#paired-decision) requires the interval for this difference at 0.00001 to lie above zero. The two gains have their own intervals for deciding who won within each group.

We omitted each of the 256 independent pools in turn across groups, selections, rules and exclusions. This preserved every pairing in the remaining pools. Approximate simultaneous 95% intervals use 3.854873462052828 paired jackknife standard errors with a Bonferroni correction over 11 contrasts for 30 exclusions and their mean. The exclusions share training runs and test noise. The intervals condition on these weights.

## Results

The RMSE columns use the original correlation units. Gains, differences and their intervals are in millionths of a correlation unit.

| Selection | Group | RMSE(L) | RMSE(B) | Gain | Simultaneous 95% interval |
| --- | --- | ---: | ---: | ---: | ---: |
| Before matching | Crossed upward | 0.071815446 | 0.071866089 | +50.643 | [+47.170, +54.117] |
| Before matching | Stayed high | 0.071865467 | 0.071823212 | -42.256 | [-49.410, -35.102] |
| Within 0.00005 | Crossed upward | 0.071624754 | 0.071654242 | +29.488 | [-3.972, +62.947] |
| Within 0.00005 | Stayed high | 0.072325946 | 0.072228438 | -97.508 | [-131.786, -63.229] |
| Within 0.00001 | Crossed upward | 0.071681808 | 0.071711321 | +29.513 | [-16.596, +75.623] |
| Within 0.00001 | Stayed high | 0.072427303 | 0.072321622 | -105.681 | [-148.393, -62.968] |

| Between-group difference or change | Estimate | Simultaneous 95% interval |
| --- | ---: | ---: |
| Before matching | +92.899 | [+84.929, +100.869] |
| Within 0.00005 | +126.995 | [+77.048, +176.943] |
| Within 0.00001, primary | +135.194 | [+69.496, +200.892] |
| Before matching minus wider comparison | -34.096 | [-83.121, +14.928] |
| Primary minus wider comparison | +8.199 | [-34.537, +50.935] |

The primary difference was +135.194 [+69.496, +200.892]. Its standard error fell from 26.754 in #5464 to 17.043 here. The new interval resolves the direction of the group difference. It still allows a loss as well as a gain for the constant among crossings. Neither the change from all histories to the wider selection nor the change from the wider to the tighter selection cleared zero.

## Counterexamples and robustness

All 30 training exclusions gave positive intervals for the primary difference, with point estimates from +132.835 to +137.629. For each exclusion, the upper weight won for histories that stayed high and the winner for crossings was unresolved.

In a descriptive check, the difference was positive in 177 individual pools and negative in 79. For example, the pool starting at ID 9271478336 went against the prediction at -644.799 across its 13 tight pairs. The largest pool (first ID 9848195136, 42 tight pairs) favored it. Omitting that pool gave +132.791. Dropping any single pool gave estimates between +132.187 and +137.921. The [full table](../../experiments/noise-borrow/tight29.txt) includes every standard error and omission range.

<details>
<summary>Tight pairs per pool in ID order, starting at pool 0</summary>

```text
28 26 21 24 35 29 27 24 26 23 30 22 33 25 21 22
22 22 33 31 32 19 26 23 25 20 19 28 22 23 31 22
19 25 25 22 22 19 23 28 17 21 25 33 25 28 14 30
27 24 28 18 19 26 37 23 19 19 13 28 28 32 21 35
26 20 17 30 29 23 20 20 26 26 19 21 23 26 32 22
23 23 18 22 26 22 20 28 22 39 24 15 21 19 27 32
29 30 27 17 21 33 15 23 25 33 23 20 29 17 27 32
27 23 26 34 21 25 23 31 29 24 26 22 25 28 32 31
23 29 29 17 26 16 25 26 27 25 18 20 20 17 21 21
21 16 42 25 32 27 21 23 33 24 32 28 24 25 28 24
22 22 23 23 25 27 25 26 25 26 38 24 27 26 26 20
25 29 22 24 26 26 27 19 22 34 32 39 23 22 27 19
26 30 28 26 20 18 30 24 18 25 23 29 25 14 21 14
33 31 19 21 31 33 19 30 31 22 30 26 27 36 22 23
22 25 32 22 28 25 20 27 21 18 13 24 22 21 20 23
26 25 21 31 22 34 24 29 22 28 25 28 19 24 25 28
```

</details>

## Limits and next test

The groups differed even at very similar current gaps, but fewer than 1% of all high histories contributed to the primary comparison. We cannot assume the contrast extends outside this overlap. The labels require both shifts. A system observing only one shift cannot see whether the same history would cross the cutoff. Matching also leaves differences in residual noise scale and the direction of the mean change possible. This synthetic [click matching](../../discoveries/click-imprint.md) calibration test measures neither click matches nor whale behavior.

The next test could compare the two histories in each pair on the residual RMS used to normalize the gap. That quantity is observable before the continuation. A systematic difference would give a concrete alternative to a rule that relies on knowing both shifts. Check that difference on independent data before testing a new weight rule.

## Checks and replay

We published the plan and scoring code before generating new histories. The [source ledger](../../SOURCES.md) lists the inputs. This branch includes the [unchanged scorer from #5464](https://github.com/ivanbaluta/whales2human/blob/26349bac538ef9bc52d2473ee4922555c35e7efd/experiments/noise-borrow/rms29.py) so the new test can run on its own. The identifier range starts immediately after #5464. The previous sample contributes no outcomes.

On the first old pool of #5464 we recovered all 37 mutual pairs, 36 wide and 21 tight. All 360 loss sums agreed with a direct calculation within 1e-12. We also tested constructed cases in which the two tolerances would lead to different decisions. Only the tight comparison determines the verdict.

We independently regenerated pools 0, 64, 128 and 192 using SciPy 1.15.3, exhaustive cross-group distances, explicit training row deletion and adjacent products after direct centering. Both calculations found the same 180 mutual pairs, including 175 wide and 103 tight pairs. The largest absolute discrepancies were below 4e-16 for individual gaps and 1.71e-13 for 1,440 loss sums.

We also verified every mutual pair for unique IDs, membership in one pool, distances and tolerance counts. A separate calculation obtained gains from differences of squared errors divided by the sum of the two RMSEs. Across the entire pool table all 2,435 checked numbers agreed within 5e-13. All 341 interval decisions and the primary verdict matched.

From the repository root with Python 3.12.10, NumPy 2.2.6 and `OPENBLAS_NUM_THREADS=1`, run

```sh
python3 -I experiments/noise-borrow/test_tight29.py
python3 -I experiments/noise-borrow/tight29.py
python3 -I experiments/noise-borrow/tight29_plot.py
```

Expect nine tests and [this summary](../../experiments/noise-borrow/tight29.txt) ending in `full prediction supported`. The second command uses eight workers and writes progress and tight pair counts to standard error. Add `--blocks PATH` and `--pairs OTHER_PATH` to save pool totals and mutual pairs to two new NumPy files. The third command draws the figure from the checked-in text. The summary's SHA-256 with LF and final newline is `9652ca0ff77fd61ca53393ec38226a6bc016380400a86752838fae509c8969ed`. No external data or pending PR is required.
