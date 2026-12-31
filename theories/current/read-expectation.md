# Shared raw samples predicted the mean drop in the projection score

T-2648 · @ivanbaluta · [#5117](https://github.com/DenisSergeevitch/whales2human/pull/5117) · 30 December 2026

[Plan](https://github.com/ivanbaluta/whales2human/blob/3f6314c2d4580423c2cc689e84eaf1d99e93f18d/experiments/read-expectation/plan.md) · [Predictions before scoring](https://github.com/ivanbaluta/whales2human/blob/cec226cf452019e18f22438a4ca15933d53782f7/experiments/read-expectation/forecast.txt) · [Program](../../experiments/read-expectation/expect.py) · [Tests](../../experiments/read-expectation/test_expect.py) · [Results by record](../../experiments/read-expectation/results.txt)

**We predicted a mean drop of +0.009997 and observed +0.009510 on 256 new synthetic records after eight controls.** Treating the two reads as independent gave +0.005520. Including the covariance between reads reduced the root mean squared error by 18.4%, though it gave the closer answer on only 153 of the 256 records.

[In #5112](https://github.com/ivanbaluta/whales2human/blob/525f5d6dbe0e5452aebfc2c5d4fdc0c39438e40a/theories/current/noise-divisor.md) the adjusted score fell by 0.008428 when we replaced the noise projected onto an early template. The same original noise still entered a pulse-noise product. We asked whether the raw samples common to two nearby reads could predict the size of this drop before generating the late noise.

## What we knew at prediction time

We fixed the pulse schedules, placements, matches, early templates and independent noise Y in the divisor. We generated only the original noise prefix needed for the templates, including their background windows. Across the new records the latest training index was 47,475. Even the earliest late block with padding started beyond 49,800. We rendered the clean pulses directly. Neither the late original noise Z nor the replacement J entered the [published predictions](https://github.com/ivanbaluta/whales2human/blob/cec226cf452019e18f22438a4ca15933d53782f7/experiments/read-expectation/forecast.txt).

Each read interpolates five three-axis values at 12.5 Hz. N and F lie on opposite sides of the same nearest sample q. Each second-difference read uses eight raw positions, shifted by one sample between reads. Their union spans q-4 to q+4. With three axes that gives 27 raw coordinates. For each operator, let the two matrices A_N and A_F map those **same** coordinates to the two 15-component vectors. For raw reads some columns have zero weight. Let P_N and P_F be the corresponding clean pulse vectors.

## Why sharing matters

Let z be the 27 late noise values, Z_N = A_N z and Z_F = A_F z. A bar denotes the midpoint of two reads. The divisor K_Y uses noise Y only. With the template fixed, the score we want to predict is the projection of the following vector.

```text
s_N  = length(P_N + Y_N)
s_F  = length(P_F + Y_F)
K_Y  = s_N * s_F * (s_N + s_F)
g    = A_F^T P_F - A_N^T P_N
M    = 2 * g^T z
DY   = projection of (Zbar - Jbar) * M / K_Y
JY   = projection of (Pbar + Jbar) * M / K_Y
```

Here DY is the original score ZY minus JY. Because z has zero mean and identity covariance, the expected value of z times g^T z is g. Independence gives zero for the product involving J. The 2 in M cancels the half in the midpoint. The expected JY is zero. For DY we project one of two candidate vectors.

```text
Full = (A_N + A_F) g / K_Y
W0   = (A_F A_F^T P_F - A_N A_N^T P_N) / K_Y
```

W0 retains the covariance within each read. It drops both terms that connect one read to the other. Neither prediction fits a coefficient. Pulses occupy just the first axis, so only that axis survives in the expected numerator. All three axes enter the lengths.

| Forecast component | Listed L | Mean control C8 | Adjusted Net8 |
| --- | ---: | ---: | ---: |
| Full | +0.0100134 | +0.0000162 | +0.0099972 |
| W0 | +0.0055219 | +0.0000022 | +0.0055197 |
| Full minus W0 | +0.0044915 | +0.0000140 | +0.0044774 |
| Raw coordinates used by both reads | +0.0100217 | +0.0000159 | +0.0100058 |
| Raw coordinates used by just one | -0.0000083 | +0.0000003 | -0.0000087 |

The last two rows split the full prediction by sample location. They sum to Full before rounding. Shared coordinates contributed almost the entire adjusted prediction. They include within-read terms too. **The cross terms alone contributed 44.8%** of the adjusted prediction. Adding these terms increased the prediction on all 256 records.

## From reads to records

We replayed 1984-2111 separately. An [early correction](https://github.com/ivanbaluta/whales2human/blob/de382546ec06e3991a1f612be3cc373412d81c87/experiments/read-expectation/plan.md) fixed a transcribed sign in the [initial plan](https://github.com/ivanbaluta/whales2human/blob/3f6314c2d4580423c2cc689e84eaf1d99e93f18d/experiments/read-expectation/plan.md). The HJ control mean in #5112 was +0.0000126. We corrected it before computing the new predictions. All 27 replay means, 5,957 pairs and four group counts matched. We kept the proposed formula, seeds and tests.

For 2112-2367, we matched centers from the listed rhythm once by nearest-neighbor gap and side. R centers touched a gap of three between floor indices at both 10 and 12.5 Hz, W at 10 Hz alone. At R we translated each local train to put the overlap on the nearer or farther side. We used both read positions on each rendering. The W and nearest-read terms cancel from this read difference.

For each placement we moved the originally closer or farther neighbor by 40 ms earlier or later. We took closer minus farther, averaged both directions, and took the second difference score minus the raw score. We compared the original pulse orientations with 16 placements of the same runs, using the same templates for prediction and observation. We averaged both renderings and the pairs within each record. Each record counted once. Net8 subtracts the mean of eight control schedules on the same read grid.

There were 12,246 R and 36,906 W centers, zero ties and 11,734 pairs (27 to 61 per record). This left 512 R and 25,172 W unmatched. The four original groups NN, NF, FN and FF contained 4,412, 3,390, 2,222 and 1,710 pairs. No record was empty or replaced.

## Primary test

We chose a margin of ±0.002, about a quarter of the previous adjusted drop. The simultaneous 95% intervals below use the sample standard deviation of record differences, Student's t with 255 degrees of freedom and a Bonferroni correction for four outcomes. Errors are observed minus predicted.

| Outcome | Prediction | Observed | Mean error | Simultaneous interval for error |
| --- | ---: | ---: | ---: | ---: |
| DY listed | +0.0100134 | +0.0096349 | -0.0003785 | [-0.0014065, +0.0006495] |
| DY adjusted | +0.0099972 | +0.0095096 | -0.0004875 | [-0.0015052, +0.0005301] |
| JY listed | 0 | +0.0003666 | +0.0003666 | [-0.0003804, +0.0011135] |
| JY adjusted | 0 | +0.0004301 | +0.0004301 | [-0.0003340, +0.0011942] |

All four intervals lie strictly inside the margin and include zero. Each of the 256 single omissions preserved the joint decision. The adjusted mean error for DY ranged from -0.0005883 to -0.0004209 across omissions. JY averaged +0.0008767 after controls in #5112. Here it remained positive on average but the adjusted interval spans zero. Reversing the original late Z canceled JY exactly within numerical tolerance, while ZY retained the term involving Z in both factors.

## Does the full calculation improve individual predictions?

We squared each error **after** averaging within a record. Gain is the squared error of W0 minus that of Full. The two simultaneous 95% intervals for mean gain use the same t procedure with a separate family of two. Both lower bounds are positive.

| Stream | RMSE Full | RMSE W0 | Mean gain | Simultaneous interval | Full closer / tied / worse |
| --- | ---: | ---: | ---: | ---: | ---: |
| Listed | 0.0065369 | 0.0080599 | +0.00002223 | [+0.00001210, +0.00003237] | 156 / 0 / 100 |
| Adjusted | 0.0064784 | 0.0079350 | +0.00002099 | [+0.00001107, +0.00003092] | 153 / 0 / 103 |

The mean adjusted error of W0 was +0.0039899. The two forecasts have different means. This comparison leaves open how much the record-specific inputs improve on a good constant forecast.

### Counterexamples

Full predicted a positive adjusted drop for every record, yet 20 observed drops were negative. Run 2197 gave -0.012842 against +0.004642 predicted. Run 2113 had the largest absolute adjusted error. The observed drop was +0.039376 against +0.014169 predicted, an error of +0.025207. Both records remain in the estimate.

## Limits and next test

This is a conditional expectation for a [synthetic](../../SOURCES.md) interaction score with independent white noise in the divisor. The derivation depends on holding that divisor fixed when averaging over Z. It does not cover the original divisor built from Z, real recordings or a listener's behavior. The 11,734 pairs are repeated measurements within 256 simulations.

**Next test.** Freeze the present mean prediction as a constant baseline. On fresh records, compare its squared errors with the full predictions and with the same predictions reassigned to different records. That would test whether knowing the setup of a particular record helps beyond getting the average right.

## Replay

Run from the repository root with Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. No downloads, other branches or field data are required.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/read-expectation/test_expect.py
python3 -I experiments/read-expectation/expect.py --predict
python3 -I experiments/read-expectation/expect.py
```

Expect 14 tests. Both program runs replay #5112 first. The prediction command prints 258 lines. The final command regenerates and checks the published table to ten decimal places before drawing the late noise. Comparisons use unrounded values. Look for `R W ties pairs unmatched R W 12246 36906 0 11734 512 25172`, `Joint supported stable True` and `Omissions supported 256`.

A separate implementation applied the two reads to unit inputs on the common grid. We checked the matches, labels, positions and all five forecast components by pair, rendering and stream before scoring. The largest absolute difference was below 1e-15. For the four observed cells and five contrasts it was below 5e-15. The independent intervals, all single omissions, error counts and root mean squared errors agreed. All 310 lines of output reproduced from the saved per-pair values.
