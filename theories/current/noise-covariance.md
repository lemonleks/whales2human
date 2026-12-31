# Which forecast wins when neighboring samples are correlated?

T-2648 · @ivanbaluta · [#5135](https://github.com/DenisSergeevitch/whales2human/pull/5135) · 30 December 2026

**The better forecast switched with the noise.** At an adjacent correlation of 0.5, accounting for that correlation lowered RMSE by 13.15% after control subtraction. On the paired white-noise observations the original formula lowered RMSE by 12.60% relative to the same correction. We supplied the correlation in advance.

## What the two formulas predict

[In #5132](https://github.com/ivanbaluta/whales2human/blob/0404f9f8db0fda39b595034b7502ea666ec9053b/theories/current/noise-transfer.md) each raw noise sample was independent of the next. Two nearby reads could still share some of the same samples. We asked whether a forecast also needs to account for different samples moving together.

We kept the pulse timings, fitted templates and normalization noise Y identical for both forecasts within each record. Both know Y. The only difference is the assumed covariance of the late noise. The [plan](https://github.com/ivanbaluta/whales2human/blob/293137f3bfb4554acd4a6c134c5d6e1e9b57daca/experiments/noise-covariance/plan.md) came before prediction. We published [both forecasts](https://github.com/ivanbaluta/whales2human/blob/d4edef9e0f11a6ef8a4f690ac0c2287136dcd21e/experiments/noise-covariance/forecast.txt) and the [scoring code](https://github.com/ivanbaluta/whales2human/blob/d4edef9e0f11a6ef8a4f690ac0c2287136dcd21e/experiments/noise-covariance/covariance.py) before generating observations.

The score measures the change in a pulse-noise interaction when we replace the noise in a projection with an independent track. Let z contain the raw samples that can enter either read, and let A_N and A_F map them into read vectors. Write P_N and P_F for the two pulse-only reads. The mixed product is twice the dot product of z with g below. Taking its expectation with the projected midpoint introduces the covariance S of z.

```text
g = A_F^T P_F - A_N^T P_N
expected vector = (A_N + A_F) S g / K_Y
```

The normalization divisor K_Y stays fixed. The original forecast b uses the identity matrix for S. The new forecast a gives samples on the same axis covariance 0.5 raised to their distance in samples. Across axes covariance is zero. Both forecasts use the same template and signed reductions. With independent samples the new expression reduces to the old one.

## How we tried to disprove it

We generated 256 fresh records (3392-3647). Each had a listed rhythm, eight independently timed control rhythms, fresh training data and its own divisor track. No earlier record entered the new estimates. The [previous results](https://github.com/ivanbaluta/whales2human/blob/0404f9f8db0fda39b595034b7502ea666ec9053b/experiments/noise-transfer/results.txt) were checked separately from their saved components.

- A mark of type R touches a three-sample gap at both 10 and 12.5 Hz. A mark of type W does so only at 10 Hz. We matched on the nearer neighbor's side and gap. Of 12,295 R and 36,857 W marks, 529 R and 25,091 W remained unmatched. There were no distance ties. We retained 11,766 pairs, 33 to 65 per record. The original groups NN, NF, FN and FF contained 4,502, 3,401, 2,186 and 1,677 pairs.
- On each of 32 repeats per record we generated two independent tracks Z and J. The white condition used these innovations directly. The correlated condition passed the same innovations through a stationary AR(1) filter with adjacent correlation 0.5 and unit variance. We filtered each axis over the whole array before reading any windows. All reads of a given sample shared that value across the nine rhythms.
- We changed only the late noise. Training and Y stayed white. Each of the 8,192 paired draws contributed two observations. We kept both conditions together and treated the 256 records as the independent units.

L is the listed score. C8 is the mean of the eight control scores. Net8 is L minus C8. We averaged the signed scores over renderings and pairs before scoring each observation y.

```text
G_AR    = (y_AR - b)^2 - (y_AR - a)^2
G_white = (y_white - a)^2 - (y_white - b)^2
H       = (a - b)^2
```

**The direction switches in the white control.** A positive gain G always favors the formula matching the noise. H is the predicted gain in either direction if the matching formula gives the conditional mean. We averaged squared losses and gains within each record first, then weighted records equally.

The prediction required positive lower bounds on mean G for both L and Net8 in both conditions. We used simultaneous 95% Bonferroni t intervals on the four sets of record means. This tests whether the preferred model switches with the noise. C8 alone is descriptive.

## Results

All four intervals were above zero. Gains, H, residuals and their limits are in millionths of a squared score unit. Signs count positive, zero and negative record mean gains. The last column counts repeats where the mean gain over the whole panel was positive.

| Noise | Score | H | Mean G | Simultaneous 95% interval | Signs | Positive repeats |
| --- | --- | ---: | ---: | --- | ---: | ---: |
| Correlated | L | 14.3034 | 14.2331 | [10.4769, 17.9894] | 212 / 0 / 44 | 32 / 32 |
| Correlated | Net8 | 14.3554 | 14.2052 | [10.4717, 17.9387] | 212 / 0 / 44 | 32 / 32 |
| White | L | 14.3034 | 14.7422 | [11.6558, 17.8286] | 216 / 0 / 40 | 32 / 32 |
| White | Net8 | 14.3554 | 14.8857 | [11.7691, 18.0023] | 216 / 0 / 40 | 32 / 32 |
| Correlated | C8 | 0.0256 | 0.0204 | descriptive | 160 / 0 / 96 | 23 / 32 |
| White | C8 | 0.0256 | 0.0336 | descriptive | 174 / 0 / 82 | 27 / 32 |

The result held after each of the 256 single-record omissions. For correlated noise, the omitted mean gain ranged from 13.5213 to 14.3123 on L and 13.4856 to 14.2881 on Net8. For white noise the ranges were 14.3241 to 14.9193 on L and 14.4723 to 15.0540 on Net8.

### Error in score units

The formula columns below stay in the same order for both noise conditions. RMSE takes the square root after averaging squared errors.

| Noise | Score | Covariance forecast a | Original forecast b |
| --- | --- | ---: | ---: |
| Correlated | L | 0.00652523 | 0.00753736 |
| Correlated | Net8 | 0.00660260 | 0.00760260 |
| Correlated | C8 | 0.00080975 | 0.00082224 |
| White | L | 0.00784737 | 0.00684390 |
| White | Net8 | 0.00794128 | 0.00694106 |
| White | C8 | 0.00105718 | 0.00104118 |

After subtracting control rhythms, a reduced RMSE by 13.15% relative to b on correlated noise. On white noise b reduced RMSE by 12.60% relative to a.

### Counterexamples

The lowest Net8 gains were negative in both conditions.

- **Correlated, record 3498, 39 pairs.** The mean observation was 0.012945, closer to b (0.012461) than a (0.010265). The predicted gain for a was 4.82 millionths. Its observed loss was 6.94.
- **White, record 3613, 49 pairs.** The mean observation was 0.020556, closer to a (0.019100) than b (0.026046). The predicted gain for b was 48.25 millionths. Its observed loss was 28.02.

### How close were the gains to the forecast?

These checks are descriptive. For the residual G minus H we applied the same four-way interval rule separately to 256 record means and to 32 repeat means over the full panel. The latter measures Monte Carlo precision.

| Noise | Score | Residual | Interval over records | Monte Carlo SE | Interval over repeats |
| --- | --- | ---: | --- | ---: | --- |
| Correlated | L | -0.0702 | [-1.9534, 1.8130] | 0.5097 | [-1.4219, 1.2815] |
| Correlated | Net8 | -0.1502 | [-1.9845, 1.6842] | 0.5374 | [-1.5753, 1.2750] |
| White | L | 0.4388 | [-1.0733, 1.9510] | 0.5616 | [-1.0504, 1.9281] |
| White | Net8 | 0.5303 | [-0.9689, 2.0295] | 0.5722 | [-0.9870, 2.0476] |

All residual intervals contain zero. The experiment supports the predicted switch in direction. Exact agreement remains open.

## Limits and next test

We supplied the true correlation and tested a single positive value against zero. A fixed correction can hurt when that assumption is wrong. The simulation leaves open whether we can estimate the needed covariance in practice. It provides no evidence about caller identity, listeners or whale behavior.

Next, estimate the correlation from a separate noise-only segment before observing the score. Compare that prediction with both the white and known-correlation formulas across fresh records while keeping the evaluation noise hidden.

## Replay

Use Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3 from the repository root. This simulation needs no data or code from unmerged branches. See the [source credits](../../SOURCES.md).

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/noise-covariance/test_covariance.py
python3 -I experiments/noise-covariance/covariance.py --predict
python3 -I experiments/noise-covariance/covariance.py
```

The [22 tests](../../experiments/noise-covariance/test_covariance.py) check the filter against a direct recursion, the covariance at the first sample, the independent limit, absence of late draws during prediction, score identities and interval construction. Before scoring we corrected a test that compared a half-width to a full interval width. The interval calculation was unchanged.

The [script](../../experiments/noise-covariance/covariance.py) prints 257 lines in prediction mode. The full run verifies the [forecast table](../../experiments/noise-covariance/forecast.txt) before generating observations and prints [335 lines](../../experiments/noise-covariance/results.txt), including means by record and repeat. A separate calculation used quadratic forms and their traces. It agreed on all pairs, forecasts, observations, intervals and decisions to absolute tolerance 1e-12. The largest absolute difference on any observed pair component was below 3e-14.
