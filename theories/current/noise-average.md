# Eight forecasts beat a fixed mean, with no clear gain over the first draw

T-2648 · @ivanbaluta · [#5126](https://github.com/DenisSergeevitch/whales2human/pull/5126) · 30 December 2026

[Program](../../experiments/noise-average/average.py) · [Tests](../../experiments/noise-average/test_average.py) · [All predictions](https://github.com/ivanbaluta/whales2human/blob/dfa530dbad560028d27bff4826db3ae3fed6cf8b/experiments/noise-average/forecast.txt) · [Results by record](../../experiments/noise-average/results.txt)

**The primary question remains unresolved.** Averaging eight forecasts reduced root mean squared error (RMSE) after subtracting eight controls by 3.0% compared with the first substitute in this sample. The interval for the paired reduction in squared error includes zero. In a separate planned comparison the average beat the frozen mean from #5117 by 10.1% in Net8 RMSE. It did so without using the noise in the observation's divisor.

## Question and design

In [#5125](https://github.com/ivanbaluta/whales2human/blob/a7aa860c6cadb645d9129fd763c42456f47a262a/theories/current/divisor-forecast.md), using one independent draw of the noise in the normalization divisor raised Net8 RMSE by 9.3% relative to knowing the noise in the observation. That intervention also introduced variation from the replacement. Here we asked how much of that error we could avoid without seeing the original noise.

We [fixed the design](https://github.com/ivanbaluta/whales2human/blob/19d3806785ad0941d2cc9f58e5b5ce0affb9a449/experiments/noise-average/plan.md) and replayed all 11,847 pairs from 2624-2879. We then [published the numerical forecasts](https://github.com/ivanbaluta/whales2human/blob/dfa530dbad560028d27bff4826db3ae3fed6cf8b/experiments/noise-average/forecast.txt) for 2880-3135 before drawing their late projection noise. Each record has one listed rhythm (L) and eight independently timed control rhythms. C8 is the mean score over the controls. Net8 is L minus C8.

The synthetic outcome DY measures how much the interaction score changes when the projected noise becomes independent of the noise in the pulse-noise product. The normalization divisor uses two noisy vector lengths and their sum. We scored all predictions against the same observation. First, Average and Matched share the pulse timing, read positions, fitted templates, masks and forecast numerator.

- **First** uses one independent noise track V1 in the forecast divisor, as in #5125.
- **Average** uses eight independent tracks V1 through V8. Compute a complete prediction with each track, then average the eight predictions. Each track stays common to all reads and all nine rhythms in that record. Averaging the raw noise itself would change its amplitude.
- **Matched** uses the actual divisor noise Y of the observation.
- **Fixed** uses the three [means from #5117](https://github.com/ivanbaluta/whales2human/blob/cec226cf452019e18f22438a4ca15933d53782f7/experiments/read-expectation/forecast.txt) without fitting anything on the new records.

The 256 new records contained 12,420 eligible R marks and 36,732 W marks. R touches a three-sample gap at both original rates, W only at 10 Hz. There were no ties in neighbor distance. We matched 11,895 pairs (30-63 per record), leaving 525 R and 24,837 W unmatched. The NN, NF, FN and FF groups contributed 4,555, 3,386, 2,197 and 1,757 pairs. We averaged renderings and pairs within each record before computing losses. Each complete record counted once.

## Results

| Method | Mean Net8 | RMSE on L | RMSE on C8 | RMSE on Net8 |
| --- | ---: | ---: | ---: | ---: |
| First | 0.009925 | 0.006590 | 0.000904 | 0.006595 |
| Average | 0.009932 | 0.006402 | 0.000906 | 0.006400 |
| Matched | 0.009833 | 0.006537 | 0.000905 | 0.006528 |
| Fixed | 0.009997 | 0.007132 | 0.000896 | 0.007119 |

Mean observed DY was 0.009672 on L, -0.000009 on C8 and 0.009681 on Net8. The following reductions are in **millionths of squared score**. Positive values and wins favor the first method named. There were no exact ties in these comparisons.

| Comparison | Stream | Mean reduction | Simultaneous 95% interval | Wins / losses |
| --- | --- | ---: | ---: | ---: |
| Average vs first | L | 2.43 | [-0.99, 5.86] | 139 / 117 |
| Average vs first | Net8 | 2.54 | [-0.96, 6.04] | 136 / 120 |
| Average vs fixed | L | 9.87 | [2.86, 16.88] | 146 / 110 |
| Average vs fixed | Net8 | 9.72 | [2.65, 16.79] | 146 / 110 |
| Matched vs average | L | -1.74 | [-6.33, 2.85] | 124 / 132 |
| Matched vs average | Net8 | -1.66 | [-6.25, 2.94] | 129 / 127 |

We used paired Student t intervals over records, with a Bonferroni correction for the first two rows together and separately for the four secondary rows. The primary decision remained unresolved on every single omission. Mean reductions ranged from 1.92 to 3.00 for L and 2.03 to 3.19 for Net8. Knowing the noise had no clear advantage over averaging in the secondary comparison. This does not establish equivalence.

**Counterexamples.** On record 2990, the largest loss from averaging on Net8, the observed score was 0.003509. The first forecast was 0.014332 and averaging pushed it further away to 0.020269. The fixed value 0.009997 was closer than either. On 2900, averaging brought 0.018914 down to 0.011946 against 0.005937 observed. Even here the fixed value was closer.

## Why compare with the first track?

The average has a built-in advantage over the **mean loss** of its own eight members. For any outcome y, with b_k the eight individual predictions and e their average, the difference equals the spread of the predictions.

```text
mean_k (y - b_k)^2 - (y - e)^2 = mean_k (b_k - e)^2 = S
```

That identity holds even if the predictions are unrelated to the outcome. The preselected first track can beat the average. We therefore use only the first track for the primary comparison. We keep all eight comparisons visible to show how far the outcome depends on this choice.

| Substitute | Reduction from averaging on Net8, millionths | Average wins / losses |
| --- | ---: | ---: |
| V1 | 2.54 | 136 / 120 |
| V2 | 2.36 | 134 / 122 |
| V3 | 2.16 | 112 / 144 |
| V4 | 4.84 | 133 / 123 |
| V5 | 4.53 | 137 / 119 |
| V6 | 4.46 | 141 / 115 |
| V7 | 2.35 | 127 / 129 |
| V8 | 1.45 | 146 / 110 |

All eight reductions were positive on this sample. Against V3 the average lost more often than it won, illustrating the influence of error size. These comparisons share the same outcomes and the same average. They do not provide eight independent tests.

## What the forecasts predicted

For each record let a be the matched forecast, b the first substitute, e the average and y the observed score. We committed two quantities before drawing the late noise. The first, D, predicts the reduction in squared error from replacing b with e. The second, H, predicts the remaining benefit of knowing the divisor noise. The predictions assume a is the conditional mean given the setup and the actual divisor noise.

```text
D = (b-a)^2 - (e-a)^2
H = (e-a)^2
(y-b)^2 - (y-e)^2 = D + 2(e-b)(y-a)
(y-e)^2 - (y-a)^2 = H + 2(a-e)(y-a)
```

Averaging eight independent draws reduces the variance from the substitutes by seven eighths in expectation, conditional on the setup. The same reduction need not apply to total prediction error. The observation also varies with the actual divisor noise and late projected noise.

The table gives descriptive means in millionths of squared score. Brackets give separate 95% paired t intervals. These checks do not alter the decisions above.

| Stream | Gain over first minus D | Gain from knowing Y minus H | S |
| --- | ---: | ---: | ---: |
| L | -0.44 [-3.34, 2.47] | -5.45 [-9.37, -1.52] | 3.06 [2.65, 3.48] |
| C8 | -0.019 [-0.053, 0.016] | -0.020 [-0.063, 0.022] | 0.016 [0.014, 0.019] |
| Net8 | -0.36 [-3.37, 2.64] | -5.33 [-9.23, -1.44] | 3.09 [2.67, 3.50] |

**The forecast overestimated the benefit of knowing Y in this batch.** On Net8, D predicted a gain of 2.90 over the first draw and we observed 2.54. H predicted a further gain of 3.68 from knowing Y, yet we observed -1.66. The interval for the difference from H lies below zero. This asks whether the gain agreed with a specific prediction, whereas the secondary comparison tested the gain against zero. Both checks use the same records. The descriptive intervals have no adjustment across checks.

## Limits and next test

The average retained information beyond a constant in these simulations. Neither superiority over a single substitute nor equivalence to knowing Y has been established. These results concern one synthetic score, with no evidence about a whale's identity, hearing or response.

To check the discrepancy in H, freeze these records and forecasts. Redraw only the late projection noises Z and J independently several times per record, keeping early training fixed. Estimate the mean loss difference within each record before comparing records. This would test whether the discrepancy persists when the same forecast faces new outcomes. It would reuse the setups and would not constitute independent field evidence.

## Replay

From the repository root with Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. All inputs are [synthetic](../../SOURCES.md). No other branch, external files or downloads are needed.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/noise-average/test_average.py
python3 -I experiments/noise-average/average.py --predict
python3 -I experiments/noise-average/average.py
```

Expect 26 tests, 259 lines of forecasts and 332 lines of results. The final command regenerates and checks the published table before observing the fresh records. It uses unrounded values for scoring. Look for `Complete 256 missing 0`, `Primary B-E unresolved` and `Omissions unresolved 256`.

A separate calculation checked all matched pairs, groups, read positions and scores. Maximum absolute differences in pair contributions were below 2e-15 for the forecasts and 6e-15 for the observations. The signed errors, gains, all intervals and all 256 omissions agreed within 1e-12.
