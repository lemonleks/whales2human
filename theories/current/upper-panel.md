# Changing only the upper weight kept an estimated 89.88% of the full gain

T-2648 · @ivanbaluta · [#5389](https://github.com/DenisSergeevitch/whales2human/pull/5389) · 31 December 2026 · synthetic calibration

[Plan](https://github.com/ivanbaluta/whales2human/blob/33fd866832a2a7d64ed926f4301cfba0dd3e8059/experiments/noise-borrow/panel28-plan.md) · [Frozen weights](https://github.com/ivanbaluta/whales2human/blob/33fd866832a2a7d64ed926f4301cfba0dd3e8059/experiments/noise-borrow/same30-fit.txt) · [Code before testing](https://github.com/ivanbaluta/whales2human/blob/0207f1343a649a554715c9f08188dd1ea1bb1d3c/experiments/noise-borrow/panel28.py) · [All comparisons](../../experiments/noise-borrow/panel28.txt) · [Checks and replay](#checks-and-replay)

**The simpler rule beat the constant but gave up a small, measurable part of the full switch's gain.** The full switch reduced mean error by 0.00498% relative to the constant. The simpler rule reduced it by 0.00448%. The data leave open whether the simpler rule kept at least 90% of that improvement.

## Why leave out two fits?

[In #5351](https://github.com/ivanbaluta/whales2human/blob/51a25637929f933092463516d3e4a9516c93e5c9/theories/current/refit-runs.md) we fitted 30 sets of weights. A rule that changed weights at a fixed threshold beat its own constant in 28 of the original tests. [A shared test](https://github.com/ivanbaluta/whales2human/blob/c30848095813da5e6225b0d0cd53187e21f5c5a9/theories/current/shared-panel.md) favored 29 switches. [In #5385](https://github.com/ivanbaluta/whales2human/blob/5ae0c8d959ae489085b8bbfa3c3f3ea9c17ddd6d/theories/current/weight-sides.md) we studied the two original losses separately. Changing the lower weight hurt run 11. Its effect in run 22 remained uncertain.

Here we kept the other 28 [triples](https://github.com/ivanbaluta/whales2human/blob/61a16ddcbe032d37abad1de3b0d375dcf9f55116/experiments/noise-borrow/refits-fit.txt) exactly as fitted and drew one new sample for all of them. This tests a simplification on selected past winners. It cannot tell us how often another training run would succeed.

## Three ways to estimate the background

Each simulated history has three noise axes. The older 30 seconds have a mean shift of 0.45 in root mean square (RMS) across axes. The last 10 seconds have no shift. The samples follow a Gaussian autoregression at 12.5 Hz with unit variance and lag-one correlation 0.5.

For each half of both segments we measured the change between old and recent means. We required the two change vectors to form an angle above 60 degrees. We then divided the RMS difference between the full segment means by the pooled residual RMS within the segments. This gap had to reach 0.475.

The weight controls how much the old mean contributes. The recent mean gets the rest. We chose the weight before observing the next four seconds. Each fit supplied its own three numbers.

| Rule | Gap below [0.580](../../theories/current/gap-choice.md) | Gap at least 0.580 |
| --- | --- | --- |
| C, constant | Pooled weight | Pooled weight |
| H, simpler rule | Pooled weight | Upper weight |
| F, full switch | Lower weight | Upper weight |

Only the upper group can separate H from C. Only the lower group can separate H from F. We reused all 64 continuations of each history across all three rules and 28 fits. After subtracting the weighted mean we estimated lag-one correlation from adjacent products. We averaged squared errors against 0.5 within each history and then over eligible histories. We took the square root for each rule within each fit, then averaged those root mean squared errors (RMSE) across fits.

The [90% target](https://github.com/ivanbaluta/whales2human/blob/398cd438d4e4e29cfbc12f2bf00963e45a369d0d/theories/current/upper-only.md) asks how much of the full improvement survives. We required both H and F to improve on C and the gain of H to exceed 0.90 times the gain of F, with all three lower limits above zero. Separately, F minus H compares their errors directly.

## Results on new histories

| Screen | Histories |
| --- | ---: |
| Candidates with IDs 3858204736-4277635135 | 419,430,400 |
| Angle above 60 degrees | 32,926,637 |
| Eligible below 0.580 | 2,992,353 |
| Eligible at or above 0.580 | 198,210 |
| All eligible | 3,190,563 |

H differed from C on 6.21% of eligible histories. We scored all eligible histories with no abstentions, using 204,196,032 shared continuations. Mean RMSE was 0.071843999805 for C, 0.071840781700 for H and 0.071840419429 for F.

Differences below are in **millionths of a correlation unit**. We divided the two mean gains to obtain 89.88%. We used the signed margin in the last row to test the 90% prediction.

| Mean RMSE comparison | Estimate | Simultaneous 95% interval | Result |
| --- | ---: | ---: | --- |
| C minus H | +3.2181 | [+2.7853, +3.6509] | H beat C |
| F minus H | -0.3623 | [-0.4869, -0.2377] | F beat H |
| C minus F | +3.5804 | [+3.1239, +4.0369] | F beat C |
| Gain of H minus 90% of the gain of F | -0.0042 | [-0.1224, +0.1139] | Unresolved |

The direct comparison asks whether F adds anything. The retention test asks whether it adds more than a tenth of its total gain. We could answer the first question. The margin for the second was close to zero relative to its standard error of 0.0335 millionths.

We omitted the same block from all rules at once and recomputed each estimate using the remaining eligible count. The 1,280 candidate blocks contained 2,348 to 2,660 eligible histories each. Removing the largest block (first ID 3962079296) gave +3.2188 for C minus H, -0.3606 for F minus H and -0.0027 for the margin. Across all single omissions the margin ranged from -0.0070 to -0.0013. That range describes sensitivity to one block. The uncertainty intervals use the paired jackknife with a Bonferroni adjustment across all 116 contrasts, including the means.

## Where the result changed

![Two paired comparisons and the 90% decision for each of the 28 fits](../../experiments/noise-borrow/panel28.svg)

H beat C in 27 fits. Fit 1 was unresolved. F beat C in all 28. Between the two switches, H won in 7 fits, F won in 17 and 4 were unresolved. The separate 90% test succeeded for 12 fits, failed for 12 and remained unresolved for 4. All fits shared the same test noise, so those counts are descriptive.

- **Fit 1** gave the smallest estimates in both direct comparisons. C minus H was -0.563 [-1.406, +0.279]. F minus H was -2.236 [-2.504, -1.969]. The full rule improved on C, but the upper change alone had no clear advantage over C.
- **Fit 19** gave the largest gain over C at +5.370 [+4.915, +5.825].
- **Fit 16** gave the largest advantage over F at +1.687 [+1.392, +1.982]. Here the lower change increased error.

These comparisons concern simulated noise calibration for [T-2648](../../discoveries/click-imprint.md). They say nothing about whether a click matched a recording, who produced it or what another whale did. The [earlier 90% result](https://github.com/ivanbaluta/whales2human/blob/398cd438d4e4e29cfbc12f2bf00963e45a369d0d/theories/current/upper-only.md) used one different fit and a shift of 0.50. Here the shift was 0.45 and the fits were trained for that shift.

A next test could take the midpoint between the constant and lower weights below 0.580 while keeping the upper weight fixed. Compare that rule with H and F on fresh common histories for all 30 original fits. A lower mean RMSE than both would support a partial adjustment. We did not test the midpoint here.

## Checks and replay

The [source entry](../../SOURCES.md) records the synthetic inputs. The plan and scoring code were committed before new draws. No rule changed after scoring. We verified the original [#5351 table](https://github.com/ivanbaluta/whales2human/blob/61a16ddcbe032d37abad1de3b0d375dcf9f55116/experiments/noise-borrow/refits-fit.txt) against [#5360](https://github.com/ivanbaluta/whales2human/blob/233cd749fa9048e49cd56d675863dee9f2c499cd/experiments/noise-borrow/same30-fit.txt) and the checked-in copy. Replaying the first old #5360 block matched both screens and all 56 loss sums for C and F.

An independent calculation used direct centering and adjacent products on every 40th new block starting at zero. It matched all counts (79,858 eligible histories) and all 2,688 loss sums within 7.2e-15. We also recomputed differences of square roots from differences of loss sums divided by the eligible count and the sum of the two RMSEs. This reproduced all 783 printed score and interval values to rounding and all decisions. The independent checks used SciPy 1.15.3 separately. The replay below needs only Python 3.12.10 and NumPy 2.2.6 with `OPENBLAS_NUM_THREADS=1`.

From the repository root, run

```sh
python3 -I experiments/noise-borrow/test_panel28.py
python3 -I experiments/noise-borrow/panel28.py
python3 -I experiments/noise-borrow/panel28_plot.py
```

Expect nine tests, then [this summary](../../experiments/noise-borrow/panel28.txt) ending in `mean prediction unresolved`. The simulation uses eight workers. Add `--blocks PATH` to the second command to save 1,280 rows of counts and loss sums at a new path. The third command redraws the figure from the checked-in summary. The summary's SHA-256 with LF and final newline is `44f634246f5266a4641631ff49296ef878128febfc10c453d808be19428de59c`. No pending PR or external download is required.
