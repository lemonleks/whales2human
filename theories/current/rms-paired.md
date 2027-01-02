# The weight comparison differed between groups even at nearly equal RMS gaps

T-2648 · @ivanbaluta · [#5464](https://github.com/DenisSergeevitch/whales2human/pull/5464) · 1 January 2027 · synthetic calibration

[Plan](https://github.com/ivanbaluta/whales2human/blob/e4a7d74a6797785c01f9d03363b61bf6802d1732/experiments/noise-borrow/rms29-plan.md) · [Weights](https://github.com/ivanbaluta/whales2human/blob/e4a7d74a6797785c01f9d03363b61bf6802d1732/experiments/noise-borrow/refits-fit.txt) · [Code before testing](https://github.com/ivanbaluta/whales2human/blob/26349bac538ef9bc52d2473ee4922555c35e7efd/experiments/noise-borrow/rms29.py) · [All scores and intervals](../../experiments/noise-borrow/rms29.txt) · [Checks and replay](#checks-and-replay)

**In 5,745 closely matched pairs, the upper weight reduced mean error by 0.142% on histories that stayed high. For crossings we could not establish which weight won.** The difference between the groups cleared zero at the planned tolerance. In the smaller subset matched five times more tightly, the estimate pointed the same way but the interval included zero.

![The between-group difference is positive before matching and at the planned tolerance. The tighter comparison includes zero.](../../experiments/noise-borrow/rms29.svg)

## What can the current gap explain?

[In #5462](https://github.com/ivanbaluta/whales2human/blob/fd7154aa2de206b1863212e6ebbd8a552cc9a01e/theories/current/above-paired.md) we applied two mean shifts to the same simulated noise histories. At a shift of 0.50 the constant weight won among histories crossing a normalized root mean square (RMS) gap of [0.580](../current/gap-choice.md). The upper weight won among histories already above the cutoff at 0.45. The two groups could simply have had different current gaps.

Here we compared one history from each group at nearly the same gap at 0.50. [#5293](../current/matched-gap.md) used mutual nearest neighbors to study crossing a different threshold with different weights. Both the histories and the comparison in this test are new.

We kept the [30 training runs from #5351](https://github.com/ivanbaluta/whales2human/blob/61a16ddcbe032d37abad1de3b0d375dcf9f55116/experiments/noise-borrow/refits-fit.txt). Each time we excluded one run and averaged the weights from the other 29 without refitting. Rule L uses the weight fitted on all eligible training histories, B the weight fitted above the cutoff. These rules agree below the cutoff. Both weights specify how much the older 30 seconds contribute to the background estimate. The latest 10 seconds supply the rest. For instance, excluding run 11 gives 14.7717% for L and 22.4051% for B.

## Who could be paired?

We generated 838,860,800 candidates (IDs 8052508736-8891369535) on three independent Gaussian axes at 12.5 Hz with lag-one correlation 0.5. For each candidate we shifted the mean of the older 30 seconds by an RMS of 0.45 and 0.50 in the same direction. The recent 10 seconds stayed fixed. We divided the RMS difference of the segment means by the pooled RMS of the residuals around those means.

The older minus recent differences from the first and second halves had to form an angle above 60 degrees at both shifts. Both normalized gaps had to reach 0.475. We compared only histories reaching 0.580 at 0.50. If the gap at 0.45 was below 0.580 we called this a crossing (LH). Otherwise the history stayed high (HH).

| Screen | Histories retained |
| --- | ---: |
| Angle at 0.45 alone | 65,823,871 |
| Angle at 0.50 alone | 37,849,158 |
| Both angles | 37,849,062 |
| Both angles and gap at least 0.475 at 0.50 | 7,018,500 |
| Both angles and both gaps at least 0.475 | 2,792,846 |
| Also at least 0.580 at 0.50 | 663,351 |

We set aside 2,129,495 histories below 0.580 at 0.50, where the two rules use the same weight. The remaining histories supplied 42,454,464 four-second continuations.

## How close were the matches?

We split candidates into 128 independent pools of 20 consecutive blocks each. Within each pool we found the closest current gap in the opposite group for every history, breaking ties by lower ID. We kept a pair only when each history was the other's first choice. We found 5,861 mutual pairs. Of those, 116 exceeded 0.00005. We kept the subset within 0.00001 for the tighter comparison. No history was used twice within a comparison.

| Selection | Crossed upward | Stayed high | Mean gap for crossings | Mean gap for histories that stayed high |
| --- | ---: | ---: | ---: | ---: |
| Before matching | 517,483 | 145,868 | 0.599012221 | 0.654969233 |
| Within 0.00005 | 5,745 | 5,745 | 0.627677412 | 0.627677340 |
| Within 0.00001 | 3,252 | 3,252 | 0.627598345 | 0.627598453 |

| Tolerance | Median distance | Mean distance | Maximum distance | Mean signed gap, LH minus HH |
| --- | ---: | ---: | ---: | ---: |
| 0.00005 | 0.000008318 | 0.000011502 | 0.000049898 | +0.000000073 |
| 0.00001 | 0.000003912 | 0.000004250 | 0.000009999 | -0.000000108 |

Only **1.11% of crossings and 3.94% of histories that stayed high** found a partner within 0.00005. That left 511,738 and 140,123 unpaired, respectively. At 0.00001 the counts without partners were 514,231 and 142,616. Both matched samples spanned gaps from 0.611956 to 0.633109.

## How we compared errors

Both rules used the same 64 four-second continuations for each high history, including histories with no partner. We selected weights before generating the continuations. After subtracting the estimated background we estimated lag-one correlation from adjacent products and measured squared error against 0.5. Within each group we averaged over continuations and then histories before taking the square root. We averaged the resulting root mean squared errors (RMSEs) and paired contrasts over the 30 exclusions.

**Gain** is RMSE(B) minus RMSE(L). Positive values favor the constant and negative values favor the upper weight. **Difference** is gain for crossings minus gain for histories that stayed high. The [primary prediction](../../experiments/noise-borrow/rms29-plan.md#paired-decision) was a positive difference after matching within 0.00005.

We dropped each of the 128 independent pools in turn across all groups, selections, rules and exclusions. Matching took place within pools, so removing one left every other pairing intact. Approximate simultaneous 95% intervals use 3.9151071869739544 jackknife standard errors, with a Bonferroni correction for 11 contrasts across the 30 exclusions and their mean. The exclusions overlap in training data and share test outcomes. The intervals condition on the frozen weights.

## What changed after matching?

The RMSE columns use the original correlation units. Gains, differences and their intervals are in millionths of a correlation unit.

| Selection | Group | RMSE(L) | RMSE(B) | Gain | Simultaneous 95% interval |
| --- | --- | ---: | ---: | ---: | ---: |
| All | Crossed upward | 0.071799276 | 0.071848664 | +49.388 | [+43.588, +55.189] |
| All | Stayed high | 0.071840049 | 0.071793368 | -46.681 | [-57.050, -36.312] |
| Within 0.00005 | Crossed upward | 0.071648094 | 0.071664819 | +16.725 | [-37.597, +71.046] |
| Within 0.00005 | Stayed high | 0.072606723 | 0.072503552 | -103.171 | [-157.418, -48.925] |
| Within 0.00001 | Crossed upward | 0.071666198 | 0.071673161 | +6.963 | [-62.279, +76.205] |
| Within 0.00001 | Stayed high | 0.072742102 | 0.072648411 | -93.691 | [-166.845, -20.537] |

| Between-group difference or change | Estimate | Simultaneous 95% interval |
| --- | ---: | ---: |
| All eligible high histories | +96.069 | [+83.479, +108.659] |
| Within 0.00005, primary | +119.896 | [+36.450, +203.342] |
| Within 0.00001 | +100.654 | [-4.089, +205.398] |
| All minus primary | -23.827 | [-105.076, +57.421] |
| Tighter minus primary | -19.242 | [-88.655, +50.172] |

The primary prediction held. The difference between the two gains is clear even though one gain by itself is uncertain. We cannot conclude that matching increased or reduced the contrast, or that changing the tolerance affected it. The tighter analysis reused the same pairs and had less precision.

## Counterexamples and limits

All 30 exclusions gave a positive primary interval. Point estimates ranged from +117.887 to +122.001. Omitting any one pool gave a mean difference between +113.192 and +124.973. The largest pool had 58 accepted pairs (first ID 8177027136). It went against the overall direction at -74.467. Omitting it gave +121.875. In a descriptive check, 86 pools gave positive point estimates and 42 negative. The [full table](../../experiments/noise-borrow/rms29.txt) gives standard errors and omission ranges.

<details>
<summary>Accepted pairs in each pool, in ID order starting at pool 0</summary>

```text
36 43 41 48 42 44 57 47 44 51 45 47 50 36 42 53
45 35 47 58 43 35 41 57 48 38 42 39 42 36 41 51
39 45 56 39 46 37 43 43 48 38 44 45 44 43 44 30
35 53 52 43 34 47 52 53 50 49 44 44 43 50 31 38
50 47 52 44 47 42 46 34 48 50 42 43 47 45 51 50
46 43 45 50 53 44 47 43 44 43 45 45 47 45 50 44
32 40 42 56 45 45 46 42 41 47 49 44 42 46 51 38
49 46 42 42 54 50 43 49 43 48 44 50 43 44 53 41
```

</details>

A difference persists at very similar current gaps in this narrow overlap. The groups can still differ in the direction of the mean change or the scale of residual noise. Matching does not establish a causal effect of crossing. A system observing only the current gap cannot recover a label defined using two shifts. This synthetic test measured neither click matches nor whale behavior.

A next test could make 0.00001 the primary tolerance on a larger independent sample with the same pool size and weights. It should compare the group gains directly, keeping a separate interval for the winner among crossings.

## Checks and replay

The [source ledger](../../SOURCES.md) records the inputs. We used old gaps to choose the pool size and tolerances. Before scoring, we corrected two test fixtures. One example's third pair was not reciprocal, and the expected counts in another came from the previous study's own test fixture, one generation too early. The stored first block of #5462 had 188 crossings and 51 histories that stayed high. The simulation rules did not change.

On the first 20 old blocks of #5462, independent direct calculation reproduced all 36 mutual pairs, 35 main pairs, 17 tight pairs and 360 loss sums within 1e-12. Those histories did not enter the new test. We published the plan and scoring code before simulating the new cases.

We regenerated new pools 0 and 64 with a separate implementation using SciPy 1.15.3. It compared all cross-group distances, deleted training rows explicitly and computed adjacent products after direct centering. Counts and IDs agreed on all 87 mutual pairs, including the 86 accepted and 50 tight pairs. The largest absolute discrepancies were below 4e-16 for individual gaps and 9e-14 for the 720 loss sums.

We checked every saved pair for reuse and independently recomputed distances, means and counts by pool. Using the full pool table we obtained the gains again from differences of squared errors divided by the sum of the two RMSEs. All 2,435 checked numbers agreed within 5e-13. All 341 interval decisions and the primary verdict matched.

From the repository root with Python 3.12.10, NumPy 2.2.6 and `OPENBLAS_NUM_THREADS=1`, run

```sh
python3 -I experiments/noise-borrow/test_rms29.py
python3 -I experiments/noise-borrow/rms29.py
python3 -I experiments/noise-borrow/rms29_plot.py
```

Expect eight tests and [this summary](../../experiments/noise-borrow/rms29.txt) ending in `full prediction supported`. The simulation uses eight workers. It writes progress and pair counts by pool to standard error. Add `--blocks PATH` and `--pairs OTHER_PATH` to save pool totals and mutual pairs to two new NumPy files. The third command redraws the figure from the checked-in text. Its input's SHA-256 with LF and final newline is `69619b59ebd6ce1fe9caf0a77b84e345d17d6d71b44d8c27108caab822ae4977`. No external data or pending PR is required.
