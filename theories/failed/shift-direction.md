# The window rule lost its advantage when shifts changed direction

T-2648 · @ivanbaluta · [#5219](https://github.com/DenisSergeevitch/whales2human/pull/5219) · 31 December 2026 · synthetic calibration

[Plan](https://github.com/ivanbaluta/whales2human/blob/3600e2360866b3d702ac0a9b4fdbb9a2dc2c3fe2/experiments/noise-borrow/direction-plan.md) · [Code fixed before simulation](https://github.com/ivanbaluta/whales2human/blob/435b6527191784c04bf8ae9e60f9f5e123bff948/experiments/noise-borrow/direction.py) · [Full results by shift and direction](../../experiments/noise-borrow/direction.txt)

**With random directions, the rule raised RMSE by 2.07% compared with always using ten seconds.** On the same 16,384 records it reduced RMSE by 0.166% when all three axes shifted together. The tested advantage did not transfer. The [earlier result](https://github.com/ivanbaluta/whales2human/blob/8e421bc2df55b03c6bbbb25318993090223a7d0e/theories/current/window-retest.md) still applies to equal shifts across axes.

## Same length, different decisions

The rule picks how much background to use before estimating lag-one correlation over the next four seconds. Compare the mean on each axis during the oldest thirty seconds with its mean during the last ten. Average the three signed differences, take the absolute value and divide by the residual noise scale. At or above the [locked cutoff of 0.14](https://github.com/ivanbaluta/whales2human/blob/d20deb79868b95f0549014b5c9f978a555c8d898/experiments/noise-borrow/selection.txt), take ten seconds. Below it, take forty. The rule sees only observed history.

If one axis shifts up and another shifts down, those differences can cancel. In the aligned case the shift is (s, s, s). For the random case we drew one uniform direction on the unit sphere per record and scaled it by sqrt(3) times s, preserving length. Both cases used the same simulated noise, with correlation 0.5 throughout. Only the first thirty seconds changed. The last ten and the fresh four stayed bitwise identical.

At the largest tested step (absolute s = 0.50), the rule kept forty seconds on **7 of 32,768** aligned views and **9,116 of 32,768** random views. Across all steps the weighted share using ten seconds fell from 70.98% to 45.39%. At zero shift both chose ten on the same 2,874 of 16,384 records (17.54%).

## Test on new records

| Reference mean | Root mean squared error (RMSE) |
| --- | ---: |
| Last ten seconds (B10) | 0.07215123 |
| Rule with aligned shifts | 0.07203142 |
| Rule with random directions | 0.07364593 |
| Random shifts with the aligned window choices | 0.07200735 |

| Difference in RMSE | Estimate | Paired 95% interval | Role |
| --- | ---: | ---: | --- |
| B10 minus random | -0.00149470 | [-0.00170016, -0.00129067] | Primary, transfer contradicted |
| B10 minus aligned | +0.00011981 | [0.00004680, 0.00019234] | Descriptive |
| Aligned minus random | -0.00161451 | [-0.00179290, -0.00143796] | Descriptive |

Only the first comparison decided the outcome. Its upper bound was below zero. Omitting each ID once left that gain between -0.00150563 and -0.00148545. The most influential ID was 65321.

We separately reproduced the [#5214 table](https://github.com/ivanbaluta/whales2human/blob/8e421bc2df55b03c6bbbb25318993090223a7d0e/theories/current/window-retest.md#replay), its checksum and prior gain of 0.00011991 on 34880-51263. The new test used all IDs 51264-67647. No refitting, exclusions, pooling or changes after scoring. The cutoff came from IDs 26688-30783.

For each ID we subtracted the chosen per-axis means from the four fresh seconds and [estimated correlation](../../experiments/noise-borrow/borrow.py) from 49 adjacent pairs per axis. We averaged squared errors over the two signs at each positive step and then over eleven equally weighted magnitudes from zero to 0.50 in steps of 0.05. Zero appeared once. RMSE takes the root after averaging these losses across IDs. We resampled whole IDs with replacement 100,000 times, keeping both directions and all steps together. The intervals use the 2.5th and 97.5th percentiles of the paired differences.

## What changed when the rule kept forty seconds?

The control took the window chosen in the aligned case and used that length on the random-direction data. It requires an alternative history and serves only to separate two changes in the simulation. Using mean squared error (MSE) makes the changes additive.

- With the window choices fixed, changing direction **reduced** MSE by 0.00000347.
- Allowing the choices to change on those same random-direction data **increased** MSE by 0.00023867.
- The net increase from aligned to random was 0.00023520. This split depends on the order in which the two changes are applied.

For unit direction d, let q = abs(sum(d))/sqrt(3). The displacement contributes abs(s) times q in magnitude to the signed axis average before taking the absolute value of the full observed gap. Small q means stronger cancellation. Each row below uses all steps, including zero. Changes run from the aligned choice to the random choice. The final two columns give the MSE changes above in millionths.

| q | IDs | B10 minus random RMSE | 10 to 40 s | 40 to 10 s | Fixed choices | Changed choices |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 to <0.25 | 4,094 | -0.003597 | 54.63% | 4.31% | +3.64 | +532.71 |
| 0.25 to <0.50 | 4,100 | -0.001975 | 37.80% | 4.64% | +2.41 | +307.35 |
| 0.50 to <0.75 | 4,066 | -0.000370 | 20.66% | 5.50% | -12.82 | +96.27 |
| 0.75 to 1 | 4,124 | -0.000017 | 10.11% | 6.31% | -7.14 | +18.87 |

All ten-second choices exactly reproduced B10. The rule with random directions beat B10 on 6,308 records, tied on 268 and lost on 9,808. The ties were exactly the records taking ten seconds throughout. Two examples show why cancellation does not determine an individual outcome.

- ID 67261 (q = 0.0160) kept forty seconds throughout and had the largest MSE increase, 0.022687. At s = -0.50 it estimated 0.30488 against a target of 0.5. B10 gave 0.38667. At +0.50 the rule did better, estimating 0.46646.
- ID 65321 (q = 0.0358) also kept forty throughout and had the largest MSE reduction, 0.024526. At -0.50 it estimated 0.35380, closer to 0.5 than B10 at 0.21050.

These are simulated backgrounds with one abrupt shift and stable noise weighted 1/11. The results do not establish the frequency of shifts in field data, [click identification](../../discoveries/click-imprint.md) or a listener response.

**Next test.** Replace the absolute signed average with the root mean square of the three mean differences, keeping the same residual scale. Calibrate the cutoff on separate stable records to match the old false switch rate. Then test it against B10 and the old rule on new random directions. This would check whether avoiding cancellation helps without simply shortening the window more often on stable noise.

## Replay

From the repository root use Python 3.12.10 and NumPy 2.2.6. No pending PRs or recordings are required.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/noise-borrow/test_borrow.py
python3 -I experiments/noise-borrow/test_direction.py
python3 -I experiments/noise-borrow/direction.py
python3 -I experiments/noise-borrow/direction.py records
```

Expect 16 passing tests, a 29-line summary with primary gain -0.0014947016 and a table with a header plus 344,064 rows. To check the largest step, select rows with absolute step 0.50 and count zeros in ten_A and ten_R. These views are paired within ID. Scores use full precision. The table prints estimates to twelve decimals. SHA-256 with UTF-8, LF endings and a final newline is `e6a056aabc02a52b946923a2611c479c2740c43942c175978057a70e679216f5`.

A second implementation used SciPy 1.15.3 filtering, the direct mean of all 500 observed samples and correlation via squared adjacent differences. It matched all choices. Estimates including the control, grouped losses, 100,000 paired bootstrap draws and 16,384 omissions agreed within 1e-15. [Sources and reuse](../../SOURCES.md).
