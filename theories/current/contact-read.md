# Only the comparisons sharing the far-far group cleared both checks

T-2648 · @ivanbaluta · [#5103](https://github.com/DenisSergeevitch/whales2human/pull/5103) · 30 December 2026

[Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/c9f99199411fd4abd79a2a4f1d9ce5bea67d8076/experiments/contact-read/plan.md) · [Program](../../experiments/contact-read/cross.py) · [Tests](../../experiments/contact-read/test_cross.py) · [Results by run](../../experiments/contact-read/results.txt)

**Neither feature predicted the score difference consistently at both levels of the other.** All four comparisons pointed in the predicted direction on the listed train. After subtracting the independently timed train, only two intervals still excluded zero. Both comparisons used the same 842 pairs.

[In #5101](https://github.com/ivanbaluta/whales2human/blob/f6a5f424f1cd0fdc2bc2b345fdf8059e00c9a7d0/theories/current/short-triplets.md) the mean changed sign in two separate splits. Here we crossed those splits on 128 fresh synthetic records. Each pair has two different central marks, matched by the side of the closer neighbor and its time gap.

- At the first mark (R), exactly one neighbor overlaps the center after taking second differences at 12.5 Hz. Both neighbors reach the seven raw samples used by the nearest read. The first letter identifies the overlapping neighbor.
- At the second mark (W), neither neighbor overlaps the center. Only one reaches those seven samples. The second letter identifies that neighbor.
- N means the closer neighbor and F the farther one, measured before moving anything. The original eight-sample window reaches both neighbors at both marks. For example, NF means closer at R and farther at W.

## What changed when we moved a pulse?

We moved one adjacent pulse 40 ms earlier or later, keeping training, other pulses and read positions fixed. We averaged over the two directions. D compares how much the score fell under linear interpolation versus nearest sampling, first moving the closer pulse, then subtracting the same contrast for the farther pulse. Negative D means a more negative method contrast for the closer pulse. The [score definition](../../experiments/contact-read/plan.md#signed-score-and-replay) gives the sign and cancellations.

The control moves the same ordinal in a train with independently drawn times. It uses the original read positions, labels and noise. Net means listed minus control within each record.

| R contact | W read | Pairs | Listed D | Control D | Net D |
| --- | --- | ---: | ---: | ---: | ---: |
| Closer | Closer | 2,267 | -0.013897 | -0.004719 | -0.009177 |
| Closer | Farther | 1,697 | -0.003465 | +0.004876 | -0.008341 |
| Farther | Closer | 1,082 | +0.002807 | +0.004090 | -0.001284 |
| Farther | Farther | 842 | +0.019386 | -0.009453 | +0.028839 |

## Compare each feature with the other held fixed

Every row below subtracts the mean for F from the mean for N at the indicated mark. We used the same 128 complete records throughout. The eight intervals use a Bonferroni correction for 95% family coverage. Each prediction required all four of its upper bounds to be below zero.

| Comparison | Listed difference and interval | Net difference and interval |
| --- | ---: | ---: |
| R with W closer, NN - FN | -0.01670 (-0.02433 to -0.00908) | -0.00789 (-0.02149 to +0.00571) |
| R with W farther, NF - FF | -0.02285 (-0.03300 to -0.01270) | -0.03718 (-0.05666 to -0.01770) |
| W with R closer, NN - NF | -0.01043 (-0.01716 to -0.00370) | -0.00084 (-0.01483 to +0.01315) |
| W with R farther, FN - FF | -0.01658 (-0.02701 to -0.00615) | -0.03012 (-0.04970 to -0.01054) |

Both predictions stayed unresolved in all 128 single omissions. Run 1257 went against both predictions on all four net differences (+0.01996, +0.03044, +0.01360, +0.02408). Run 1223 favored both on all four. The two intervals below zero after control share FF and cannot count as independent confirmations.

## Where did the difference come from?

We can split D into the contribution of R and the signed contribution of W. Averaging each feature's two comparisons equally gave the following descriptive estimates after control.

| Feature varied | From R | From W | Sum |
| --- | ---: | ---: | ---: |
| R contact | -0.01914 | -0.00339 | -0.02254 |
| W read | +0.00014 | -0.01562 | -0.01548 |

Most of each average came from the mark whose feature varied. The averages hide how much the result changed with the partner. Giving all four cells equal weight within each record gave mean net D +0.00251 (95% interval -0.00165 to +0.00667). Giving all pairs equal weight within each record gave -0.00186 (-0.00537 to +0.00166). Neither weighting settled the sign.

The interaction NN - NF - FN + FF was +0.00615 on the listed train (-0.00302 to +0.01531), **-0.02314 on the control** (-0.03751 to -0.00877) and +0.02929 after subtraction (+0.01167 to +0.04690). These are descriptive 95% intervals. Most of the net interaction came from subtracting the control. The two labels describe different marks, and matching can change their mix. This does not establish a physical interaction between pulses.

**Next test.** On fresh records, hold each listed train, its pairs and its noise fixed while drawing several independently timed controls. Average those controls within each record before computing the four differences. If the control interaction shrinks, check whether the two comparisons involving FF still stand out.

## Sample and limits

Of 24,576 designated centers, 6,148 qualified as R and 18,428 as W. No gaps tied. The [matching rule](gap-match.md) allowed at most 0.5 ms difference, without replacement. We retained 5,888 pairs and left 260 R and 12,540 W unmatched. Records contributed 31 to 62 pairs with at least two in each cell. All qualified. Only records, equally weighted, enter the uncertainty estimates.

We reused the [template](../../experiments/click-imprint/score.py) and [pulse rendering](../../experiments/rate-groups/compare_rates.py) on [synthetic inputs](../../SOURCES.md). No field recordings or independent listeners were involved. These estimates concern the processing of artificial signals. They cannot identify a caller, predict a response or change a progress check.

## Replay

Run from the repository root with Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. No downloads or other branches are needed.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/contact-read/test_cross.py
python3 -I experiments/contact-read/cross.py
```

Expect ten tests. The program first reproduces five counts and ten estimates from #5101 on 1088-1215. For 1216-1343 look for `NN NF FN FF pairs, all 2267 1697 1082 842`, `R omissions unresolved 128` and `W omissions unresolved 128`. The [output](../../experiments/contact-read/results.txt) includes every record and the intervals for each contribution.

A separate implementation rebuilt the pulse trains and matched pairs. It agreed on every pair, cell and signed contribution (largest discrepancy below 9.1e-15), all interval estimates and all omission decisions. The replay reproduced all 195 output lines. No selection or scoring rule changed after seeing the outcomes.
