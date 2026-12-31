# Repeating fixed forecasts with new observation noise

T-2648 · @ivanbaluta · [#5129](https://github.com/DenisSergeevitch/whales2human/pull/5129) · 30 December 2026

With only the late observation noise redrawn, knowing the normalization noise reduced mean squared error by **3.47 millionths** after subtracting the control rhythms. We predicted 3.68. The mean gain reached 94% of the prediction, and the forecast that knew the noise lost on 76 of 256 synthetic records.

## What changed

In [#5126](https://github.com/ivanbaluta/whales2human/blob/c465145c58c482081210b22c66ce87efcfd479d7/theories/current/noise-average.md) we compared two forecasts of a synthetic interaction score. Both use the same pulse timing and fitted template. One knows the noise Y used in a normalization step. The other averages eight predictions that use independent substitutes for Y. On that one batch, knowing Y was expected to **reduce** adjusted squared error by 3.68 millionths, yet it **increased** it by 1.66 millionths.

We chose this follow-up after seeing that discrepancy. We [specified the test](https://github.com/ivanbaluta/whales2human/blob/37213b199dc141e2517e8e1e03d668647b10b706/experiments/observation-noise/plan.md) and [locked both forecasts and the old outcome](https://github.com/ivanbaluta/whales2human/blob/984f498bc693e2973812fa1a26bf1b57c42c7b55/experiments/observation-noise/frozen.txt) at full precision before drawing fresh noise. The [old predictions](https://github.com/ivanbaluta/whales2human/blob/dfa530dbad560028d27bff4826db3ae3fed6cf8b/experiments/noise-average/forecast.txt) and [old observations](https://github.com/ivanbaluta/whales2human/blob/c465145c58c482081210b22c66ce87efcfd479d7/experiments/noise-average/results.txt) remain available. We verified the complete old prediction table and all 256 original outcomes.

The outcome DY measures the change in a projected interaction when noise in the projection becomes independent of noise in the pulse-noise product. For each of the same 256 records (2880-3135), we drew 32 independent pairs of late noise tracks. In each pair, Z enters both the product and the original projection. J enters only the alternative projection. Every late track stays shared across the nine rhythms and all reads by raw sample index. We kept the early samples used for fitting, masks, positions, Y and all eight substitute tracks unchanged.

The listed score is L. C8 is the average score for eight independent control rhythms. Net8 is L minus C8. Each draw keeps the same 11,895 pairs (30-63 per record) with no distance ties. Of the 12,420 R marks and 36,732 W marks, 525 R and 24,837 W were unmatched. R marks touch a three-sample gap at both rates and W marks only at 10 Hz. The four original groups NN, NF, FN and FF contain 4,555, 3,386, 2,197 and 1,757 pairs. All records and draws were complete.

## What we measured

For an observation y, write a for the forecast that knows Y and e for the eight-track average.

```text
G = (y-e)^2 - (y-a)^2
H = (e-a)^2
R = G - H = 2(a-e)(y-a)
```

Positive G favors knowing Y. If a is the conditional mean given the fixed inputs, averaging over the late noise should give zero for R and a gain of H. We computed squared losses on each draw before averaging within records, then weighted records equally. Only the 32 new draws per record enter the new estimates.

Our [planned test](https://github.com/ivanbaluta/whales2human/blob/37213b199dc141e2517e8e1e03d668647b10b706/experiments/observation-noise/plan.md) asked whether the mean gain was between 50% and 150% of the prediction on both L and Net8. This broad tolerance checks scale. We used paired t intervals for the mean residual across 256 records with a Bonferroni correction for the two streams, giving simultaneous 95% intervals. We added the fixed mean H to both endpoints to express the same uncertainty as a gain. C8 alone is descriptive.

## Results

Gains, residuals, margins and their intervals below are in millionths of a squared score unit. RMSE stays in score units. Signs count positive, zero and negative mean gains across records.

| Score | Predicted H | Observed G | Interval for G | Residual R and interval | Margin for R | Signs |
| --- | ---: | ---: | --- | --- | ---: | --- |
| L | 3.7021 | 3.5075 | [2.6336, 4.3815] | -0.1946 [-1.0685, 0.6793] | +/-1.8511 | 182 / 0 / 74 |
| Net8 | 3.6783 | 3.4663 | [2.5593, 4.3733] | -0.2120 [-1.1190, 0.6951] | +/-1.8391 | 180 / 0 / 76 |
| C8 | 0.0215 | 0.0188 | descriptive only | -0.0027 [-0.0105, 0.0051] | none | 166 / 0 / 90 |

Both primary residual intervals contain zero and lie strictly inside the planned margins. All 256 leave-one-record-out decisions supported the predicted scale with the original margins held fixed. Mean R ranged from -0.3283 to -0.0282 on L and -0.3514 to -0.0159 on Net8 across omissions.

| Score | RMSE knowing Y | RMSE averaging eight substitutes |
| --- | ---: | ---: |
| L | 0.00706747 | 0.00731141 |
| Net8 | 0.00714676 | 0.00738529 |
| C8 | 0.00102177 | 0.00103094 |

Knowing Y lowered Net8 RMSE by 3.23%. In the original batch the order went the other way (0.00652802 versus 0.00639987).

**Counterexample.** Record 3113 had the lowest mean Net8 residual. Over its 37 pairs, a was 0.0123933 and e was 0.0088448. The mean observation across 32 draws was 0.0053176. The predicted gain was 12.5920 and the observed gain was -37.6249, giving R of -50.2169. A positive mean benefit leaves room for substantial losses on individual records.

### Variation across repeats

For a separate check of Monte Carlo precision we averaged across the 256 records for each of the 32 new draws. We used the same two-stream interval rule on these 32 means. Both C8 intervals use unadjusted 95% limits.

| Score | Monte Carlo SE | Interval for mean R | Original R | Repeats with R at or below original |
| --- | ---: | --- | ---: | ---: |
| L | 0.4172 | [-1.1772, 0.7880] | -5.4454 | 0 / 32 |
| Net8 | 0.4284 | [-1.2212, 0.7973] | -5.3349 | 0 / 32 |
| C8 | 0.0047 | [-0.0122, 0.0068] | -0.0204 | 10 / 32 |

Net8 favored knowing Y in 30 of 32 repeats. The lowest residual was -5.2218 on repeat 4, close to the old -5.3349. We picked the old batch because of its shortfall, so the count of more extreme repeats is descriptive and cannot serve as a p-value.

## Limits and next test

Changing only the late noise was enough to reverse the observed comparison on average. Sampling variation is a plausible explanation of the earlier discrepancy. These intervals allow a range of effect sizes and cannot establish exact calibration or identify the cause of any one outcome.

The 8,192 outcomes reuse 256 synthetic setups and the same fitted templates, divisor noise and predictions. This result says nothing about source identity, listeners or whale behavior. The next check would repeat the design on new setups with new timings, fits and divisor tracks, locking the forecasts again before observing the scores.

## Replay

Use Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3 from the repository root. All inputs are synthetic. The replay includes the [locked values](../../experiments/observation-noise/frozen.txt) and regenerates the earlier calculation without a checkout of #5126. See [sources and credit](../../SOURCES.md).

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/observation-noise/test_redraw.py
python3 -I experiments/observation-noise/redraw.py --verify
python3 -I experiments/observation-noise/redraw.py
```

The [18 tests](../../experiments/observation-noise/test_redraw.py) include a check against scoring a single draw at a time. The [script](../../experiments/observation-noise/redraw.py) prints four lines in verification mode. The full run starts with those checks and prints the [323-line output](../../experiments/observation-noise/results.txt), including the means for every record and repeat.

A separate calculation used quadratic forms for the observations and their traces for the matched predictions. It agreed on the pairs, forecasts, all 8,192 outcomes, intervals and decisions within 1e-12. The largest absolute difference across individual pair scores for the new draws was below 4e-14.
