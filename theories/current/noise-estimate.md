# How much of the forecast gain can ten seconds of background recover?

T-2648 · @ivanbaluta · [#5136](https://github.com/DenisSergeevitch/whales2human/pull/5136) · 30 December 2026

On 256 synthetic records, estimating correlation from ten seconds of independent background noise lowered RMSE by **11.08%** after subtracting control rhythms. Knowing the true correlation lowered it by **11.74%**. The estimate retained **94.4%** of the improvement. On paired white noise the estimated model raised RMSE by 0.12%.

## Why use a new benchmark?

[In #5135](https://github.com/ivanbaluta/whales2human/blob/7067b8e52f5d4de147df4ee736e4b2a6fb261f56/theories/current/noise-covariance.md) knowing the adjacent correlation of the noise reduced forecast RMSE by 13.15% after subtracting control rhythms. That number came from different records. We measured the benefit of knowing the parameter again on the same new records used to test the estimate. Dividing the two gains on this panel keeps changes in the mix of records out of the comparison.

We published the [plan](https://github.com/ivanbaluta/whales2human/blob/4442c3be9d1a69e8fcd936d0eba337b6c087669c/experiments/noise-estimate/plan.md) before estimating correlation. We then locked the [estimates and forecasts](https://github.com/ivanbaluta/whales2human/blob/2297b210be4a8b60c321de1addea9edc240ef6b5/experiments/noise-estimate/forecast.txt) and the [scoring code](https://github.com/ivanbaluta/whales2human/blob/2297b210be4a8b60c321de1addea9edc240ef6b5/experiments/noise-estimate/estimate.py) before drawing late observations. A separate replay checked the [previous results](https://github.com/ivanbaluta/whales2human/blob/7067b8e52f5d4de147df4ee736e4b2a6fb261f56/experiments/noise-covariance/results.txt) on their original records. None of those records contributed to this test.

## What the estimator saw

Each of the 256 fresh records (3648-3903) had a separate noise-only segment for each condition. Ten seconds at 12.5 Hz gave 125 samples on each of three axes. We centered each axis and pooled its 124 adjacent products with those from the other axes. For consecutive rows p and q of the centered segment we used

```text
estimated correlation = 2 sum(p q) / (sum(p squared) + sum(q squared))
```

The estimator received just one segment, with no condition label, pulses, other segment or evaluation samples. We kept negative estimates. Each estimate stayed fixed for all nine rhythms and all 32 observations in its condition.

| Noise | True correlation | Mean estimate | Sample SD | Bias | RMSE | Range |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Correlated | 0.5 | 0.4879 | 0.0463 | -0.0121 | 0.0477 | [0.3636, 0.6017] |
| White | 0 | -0.0059 | 0.0494 | -0.0059 | 0.0496 | [-0.1334, 0.1285] |

The forecast predicts how a pulse-noise interaction changes when its projection uses an independent noise track. As in #5135, the covariance between samples on the same axis is the correlation raised to the number of sample steps between them. The three axes are independent. All models know the same normalization noise Y. We changed only the correlation used in that calculation.

| Model | Correlated observations | White observations |
| --- | --- | --- |
| Baseline | Zero (b) | Zero (b) |
| Known | 0.5 (a) | Zero (b) |
| Estimated | Estimate for this segment (c) | Estimate for this segment (d) |

## Paired design

A mark of type R touches a three-sample gap at both 10 and 12.5 Hz. A mark of type W does so only at 10 Hz. We matched on the nearer neighbor's side and gap. Of 12,293 R and 36,859 W marks, 503 R and 25,069 W remained unmatched. There were no distance ties. All 256 records contributed pairs, 11,790 in total (30-61 per record). The original groups NN, NF, FN and FF contained 4,378, 3,446, 2,258 and 1,708 pairs.

We drew 32 fresh pairs of late noise tracks per record. Each draw supplied both a white observation and a correlated one using the same innovations, filtering each axis over its full length for the latter. The calibration segment used a separate seed. Training, timings and normalization remained fixed within records. The 8,192 pairs of observations are grouped in 256 independent setups.

L is the listed score, C8 the average over eight independently timed control rhythms and Net8 their difference L minus C8. We averaged signed scores over renderings and pairs before computing errors. We squared each error before averaging within records, then weighted records equally and took the square root. Only Net8 entered the primary decision.

## What counted as success

On correlated noise, K and U are the proportional reductions in RMSE relative to the baseline for the known and estimated models. We required positive gains for both and U above 90% of K. On white noise we required an increase in RMSE below 1%. We tested the difference U minus 0.90 K so that the decision would not depend on a potentially unstable ratio.

We resampled the 256 records with replacement 20,000 times, keeping both conditions, all models and all repeats together. We recomputed RMSE on every draw. The four percentile intervals use Bonferroni limits for approximate simultaneous 95% coverage.

## Results

**The ten-second estimate retained 94.4% of the gain.** The descriptive 95% interval for the retained share was 91.5% to 96.7%. The known-parameter gain was positive throughout its simultaneous interval and all 20,000 resampled values were positive. We used every draw for the ratio.

| Net8 statistic | Estimate | Simultaneous interval | Range after omitting one record |
| --- | ---: | --- | --- |
| K, gain with known correlation | 11.738% | [9.778%, 13.795%] | [11.366%, 11.929%] |
| U, gain with estimated correlation | 11.081% | [9.171%, 13.144%] | [10.693%, 11.265%] |
| U minus 90% of K, percentage points | 0.516 | [0.073, 0.884] | [0.463, 0.624] |
| W, white-noise overhead | 0.120% | [-0.108%, 0.349%] | [0.073%, 0.158%] |

All four intervals cleared their planned limits. The point estimates passed all four tests in each of 256 single-record omissions. We did not repeat the bootstrap for those omissions.

The loss from estimating the correlation on this panel was 0.658 percentage points of RMSE improvement. The known-parameter gain itself moved from 13.15% on the earlier records to 11.74% here. Attributing that change to estimation would overstate the cost. The white-noise interval includes zero, so the small observed cost could also reflect sampling variation.

### Error in score units

| Noise | Score | Baseline | Known | Estimated |
| --- | --- | ---: | ---: | ---: |
| Correlated | L | 0.00778958 | 0.00688160 | 0.00693421 |
| Correlated | Net8 | 0.00784689 | 0.00692579 | 0.00697741 |
| Correlated | C8 | 0.00088433 | 0.00086698 | 0.00086704 |
| White | L | 0.00734559 | 0.00734559 | 0.00735585 |
| White | Net8 | 0.00747867 | 0.00747867 | 0.00748767 |
| White | C8 | 0.00114662 | 0.00114662 | 0.00114654 |

If the known forecast is the conditional mean, the expected extra squared error of using an estimate equals the squared difference between the two predictions. In millionths of a squared score unit, we obtained the following means.

| Noise | Score | Predicted excess | Observed excess |
| --- | --- | ---: | ---: |
| Correlated | L | 0.561883 | 0.726846 |
| Correlated | Net8 | 0.562054 | 0.717686 |
| Correlated | C8 | 0.000420 | 0.000109 |
| White | L | 0.153095 | 0.150807 |
| White | Net8 | 0.154120 | 0.134757 |
| White | C8 | 0.000183 | -0.000165 |

### Counterexamples

On Net8 the estimated model beat the baseline on 208 records with correlated noise and lost on 48. On white noise it won on 124 and lost on 132. Neither condition had ties. The largest losses were on two records with 44 pairs each.

- **Correlated, record 3754.** The estimated correlation was 0.484, close to 0.5. Even so, the observed mean score of 0.028433 was closer to the baseline (0.029907) than to the estimated forecast (0.024874). Mean squared error increased by 10.49 millionths.
- **White, record 3841.** The segment gave a correlation of -0.123. The estimated forecast rose to 0.014772 from a baseline of 0.012565, while the mean score was 0.010577. Mean squared error increased by 13.65 millionths.

## Scope and next test

The generator gave calibration and evaluation the same correlation. The estimator had a clean segment, the correct model family, unit variance and access to the same normalization track as the benchmark. We tested adjacent correlations of zero and 0.5. This tells us about a synthetic score. It does not establish performance on whale recordings or identify callers or listeners.

A next test could vary the length of the independent segment on new records, keeping the white control and the same retention and cost criteria. We could then ask how little background is enough.

## Replay

Use Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3 from the repository root. No files from unmerged branches are required. See [sources and credit](../../SOURCES.md).

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/noise-estimate/test_estimate.py
python3 -I experiments/noise-estimate/estimate.py --predict
python3 -I experiments/noise-estimate/estimate.py
```

The [26 tests](../../experiments/noise-estimate/test_estimate.py) cover the calibration inputs and signs, covariance and scoring, bootstrap sampling, strict decision boundaries and the unstable denominator case. The [script](../../experiments/noise-estimate/estimate.py) prints 257 lines in prediction mode. A full run checks the [locked estimates and forecasts](../../experiments/noise-estimate/forecast.txt) before drawing observations and prints [318 lines](../../experiments/noise-estimate/results.txt) including record and repeat means.

A separate implementation checked the estimates, pairs, forecasts, observations, losses, bootstrap draws, intervals and omissions. It computed the forecasts from traces of quadratic forms and the bootstrap averages from record frequencies. The checks agreed to absolute tolerance 1e-12.
