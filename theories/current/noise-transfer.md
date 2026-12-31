# Does the predicted gain transfer to new synthetic records?

T-2648 · @ivanbaluta · [#5132](https://github.com/DenisSergeevitch/whales2human/pull/5132) · 30 December 2026

In 256 fresh simulations, knowing the normalization noise lowered mean squared error by **3.60 millionths** after subtracting the control rhythms. We predicted 3.60. The gain met the planned test. It varied widely across those records, with 179 wins and 77 losses.

## Why repeat this?

[In #5129](https://github.com/ivanbaluta/whales2human/blob/9a565145f4b53e552a84783043dfd6dfccad3023/theories/current/observation-noise.md) we held the forecasts fixed and repeatedly changed the late noise. The drop in mean squared error after subtracting control rhythms reached 94.2% of its prediction. But the rhythms and training came from #5126, a panel we chose because the first result was surprising. We asked whether a gain of the predicted scale would also appear on fresh setups.

The [plan](https://github.com/ivanbaluta/whales2human/blob/3be04529c1cd2105bd57b86ef78c15987f46b81b/experiments/noise-transfer/plan.md) came before prediction. We then [saved the forecasts](https://github.com/ivanbaluta/whales2human/blob/03cfcf64246abe10129585cd8f2a3dcfe0813a93/experiments/noise-transfer/forecast.txt) and the [scoring code](https://github.com/ivanbaluta/whales2human/blob/03cfcf64246abe10129585cd8f2a3dcfe0813a93/experiments/noise-transfer/transfer.py) before drawing any observations. We recreated the estimates from [the previous run](https://github.com/ivanbaluta/whales2human/blob/9a565145f4b53e552a84783043dfd6dfccad3023/experiments/observation-noise/results.txt) using its saved component scores. All 319 comparable lines matched. Those records stay outside the new estimates.

## What changed and what stayed fixed

- Records 3136-3391 have new listed rhythms, eight new control rhythms each, new early training samples, masks, fitted templates and noise for normalization. The simulation rules stayed the same.
- A mark of type R touches a three-sample gap at both 10 and 12.5 Hz. A mark of type W does so only at 10 Hz. We matched on the nearer neighbor's side and gap. Of 12,233 R and 36,919 W marks, 516 R and 25,202 W remained unmatched. There were no distance ties. The 11,717 pairs ranged from 30 to 59 per record. The four original groups NN, NF, FN and FF had 4,440, 3,349, 2,262 and 1,666 pairs.
- The score measures how much the projection of a pulse-noise interaction changes when the projection switches to independent noise. The normalization uses a third track Y. One forecast a knows Y. The alternative e averages eight complete predictions with independent substitutes for Y.
- We kept the pairs, trained weights, normalization and predictions fixed within each record. Each of 32 new observations changed just the late noise in the interaction and the independent projection. Within a draw, every read of the same raw index shared the same noise across all nine rhythms. All 256 records and 8,192 observations were complete.

The listed score is L, the mean control score is C8, and Net8 is L minus C8. We reduced each score over renderings and pairs before computing losses. For each observed score y we used

```text
G = (y-e)^2 - (y-a)^2
H = (e-a)^2
R = G - H = 2(a-e)(y-a)
```

Positive G favors knowing Y. If a is the conditional mean of y, the expected gain is H. We averaged losses and residuals over repeats within a record, then weighted the records equally.

As in #5129, we tested a broad range of 50% to 150% of the predicted mean gain. We fixed each margin at half the mean H on the **new** records. Both simultaneous 95% intervals for the mean residual must fall strictly inside their respective margins. We used paired t intervals on 256 record means with a Bonferroni correction for L and Net8. Adding the fixed mean H translates each residual interval into a gain interval conditional on this panel. C8 is descriptive.

## Results

Gains, residuals, margins and their intervals are in millionths of a squared score unit. The signs count records with positive, zero or negative mean gain.

| Score | Predicted H | Observed G | Interval for G | Residual R and interval | Margin for R | Signs |
| --- | ---: | ---: | --- | --- | ---: | --- |
| L | 3.4888 | 3.4836 | [2.7886, 4.1785] | -0.0052 [-0.7002, 0.6898] | +/-1.7444 | 179 / 0 / 77 |
| Net8 | 3.6033 | 3.6034 | [2.9059, 4.3009] | 0.0001 [-0.6974, 0.6976] | +/-1.8016 | 179 / 0 / 77 |
| C8 | 0.0217 | 0.0177 | descriptive only | -0.0040 [-0.0135, 0.0055] | none | 150 / 0 / 106 |

Both primary residual intervals include zero and fall strictly inside the planned margins. On Net8 the interval allows gains from about 81% to 119% of the prediction. The tiny difference between the two point estimates is far smaller than the Monte Carlo error.

All 256 leave-one-record-out decisions supported the predicted scale using the original full-panel margins. The mean residual ranged from -0.1165 to 0.0780 on L and -0.0984 to 0.0870 on Net8.

| Score | RMSE knowing Y | RMSE averaging eight substitutes |
| --- | ---: | ---: |
| L | 0.00720771 | 0.00744544 |
| Net8 | 0.00726452 | 0.00750844 |
| C8 | 0.00110958 | 0.00111754 |

Net8 RMSE fell by 3.25% compared with 3.23% on the earlier panel. RMSE here takes the square root after averaging squared errors over observations.

**Counterexample.** Record 3192 had the lowest mean Net8 residual. Across its 49 pairs, the forecast knowing Y was 0.0164814 and the average of the substitutes was 0.0135241. The observed mean was 0.0127345. We expected a gain of 8.7457 millionths and saw a loss of 13.4155, a residual of -22.1611.

### Variation across draws

We also estimated the Monte Carlo error from the 32 repeat means over the full panel. These intervals use the same two-stream adjustment with 31 degrees of freedom. Both C8 intervals are unadjusted 95% intervals.

| Score | Monte Carlo SE | Interval for mean R | Repeats with positive G |
| --- | ---: | --- | ---: |
| L | 0.3815 | [-0.9039, 0.8935] | 31 / 32 |
| Net8 | 0.3881 | [-0.9140, 0.9142] | 31 / 32 |
| C8 | 0.0054 | [-0.0151, 0.0071] | 24 / 32 |

On repeat 12, knowing Y increased Net8 squared error by 1.0625 millionths. A single batch can still reverse the ranking.

## What remains open

The predicted scale held when rhythms, fits and noise changed together within this generator. The test cannot establish exact calibration, guarantee a gain on a particular record or identify a caller or listener. We used synthetic inputs only. No field progress check changed.

A next test could introduce correlation between adjacent late samples while preserving unit variance. We could compare the current forecast, which assumes independent raw samples, with one that uses the known covariance. Both predictions would need to be fixed before drawing the correlated noise.

## Replay

Use Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3 from the repository root. This run needs no files from unmerged branches. See the [source credits](../../SOURCES.md).

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/noise-transfer/test_transfer.py
python3 -I experiments/noise-transfer/transfer.py --predict
python3 -I experiments/noise-transfer/transfer.py
```

The [21 tests](../../experiments/noise-transfer/test_transfer.py) include a check that prediction never draws late observation noise. The prediction command prints 257 lines, including the header. The [script](../../experiments/noise-transfer/transfer.py) checks the [saved table](../../experiments/noise-transfer/forecast.txt) and recomputes all predictions before scoring. The [320 result lines](../../experiments/noise-transfer/results.txt) include each record and each repeat.

A separate calculation used quadratic forms for the observed scores and their traces for the matched predictions. It agreed on the pairs, forecasts, all 8,192 outcomes, intervals and decisions to absolute tolerance 1e-12. The largest absolute difference between the two methods on any new pair component was below 3e-14.
