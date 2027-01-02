# At a shift of 0.50 the midpoint retained only 34.95% of the full gain

T-2648 · @ivanbaluta · [#5460](https://github.com/DenisSergeevitch/whales2human/pull/5460) · 1 January 2027 · synthetic calibration

[Plan](https://github.com/ivanbaluta/whales2human/blob/b277aa079b09cb9b27029716b69a74527f68fb45/experiments/noise-borrow/transfer29-plan.md) · [Weights](https://github.com/ivanbaluta/whales2human/blob/b277aa079b09cb9b27029716b69a74527f68fb45/experiments/noise-borrow/refits-fit.txt) · [Code before testing](https://github.com/ivanbaluta/whales2human/blob/102fe85595f44a945db143273327230ebeb9335a/experiments/noise-borrow/transfer29.py) · [Full results](../../experiments/noise-borrow/transfer29.txt) · [Checks and replay](#checks-and-replay)

**The 90% prediction failed.** The full adjustment still beat the constant. Moving halfway to the lower weight also reduced error, but the second half of the adjustment mattered almost as much as the first. All 30 exclusions fell short of the target.

## What changed

[At a shift of 0.45 in #5458](https://github.com/ivanbaluta/whales2human/blob/5129cf2eab3bcc8d38ca7dce00951559ecb197d0/theories/current/half-retention.md) moving the lower weight halfway retained 97.37% of the full improvement. We increased the shift to 0.50 without changing how any weight was chosen. Here we test whether that fraction still reaches 90% on the new eligible population. [#5335](../current/shift-transfer.md) went in the opposite direction with different weights. [#5336](../failed/local-constant.md) compared a frozen rule with a locally fitted constant. All four rules here use weights fitted at 0.45.

## Four fixed ways to estimate the background

A weight is the share given to the older 30 seconds of a 40-second history. The latest 10 seconds supply the rest. For each run in [the #5351 table](https://github.com/ivanbaluta/whales2human/blob/61a16ddcbe032d37abad1de3b0d375dcf9f55116/experiments/noise-borrow/refits-fit.txt), we omitted that run and averaged the constant, lower and upper weights separately over the remaining 29. We used all 30 exclusions. The midpoint is halfway between the constant and lower weights before scoring.

| Rule | Gap below [0.580](../current/gap-choice.md) | Gap at least 0.580 |
| --- | --- | --- |
| P, constant | Constant | Constant |
| H, upper change only | Constant | Upper |
| M, half the lower adjustment | Midpoint | Upper |
| B, full adjustment | Lower | Upper |

For example, excluding run 11 gave 14.7717% for the constant, 14.4314% for the midpoint, 14.0911% for the lower weight and 22.4051% for the upper weight. We kept full precision. No data from the new test were used to choose these values.

## How we tested transfer

We simulated three independent Gaussian axes at 12.5 Hz with unit variance and lag-one correlation 0.5. We shifted the mean of the older segment by a root mean square (RMS) of 0.50 across axes. We compared the two segment means separately for their first and second halves. The angle between these two difference vectors had to exceed 60 degrees. The RMS gap between the whole segment means, divided by the pooled RMS of residuals around each segment mean, had to reach 0.475. We used this same gap to choose the weight before seeing the next four seconds.

Each eligible history had 64 continuations shared across all rules and exclusions. We subtracted the weighted background estimate and calculated lag-one correlation from adjacent products. We averaged squared errors against 0.5 over the continuations and then over histories. For each rule and exclusion, we took the square root to obtain root mean squared error (RMSE). We then averaged paired differences over the exclusions.

The [decision rule](../../experiments/noise-borrow/transfer29-plan.md#paired-decision) requires positive lower limits for both the full gain D = RMSE(P) minus RMSE(B) and the margin G minus 0.90 times D, where G = RMSE(P) minus RMSE(M). When D clears zero, an upper limit below zero for the margin means the midpoint falls short. The percentage divides mean G by mean D.

## Results on fresh noise

Of 419,430,400 candidates (IDs 6794217536-7213647935), 18,931,104 passed the angle screen. The gap requirement left **3,512,545 histories**. Of these, 3,179,991 fell below 0.580 and 332,554 reached or exceeded it. All 120 choices used the same 224,802,880 continuations. No cases were dropped after scoring.

| Rule | Mean RMSE | Reduction relative to P |
| --- | ---: | ---: |
| P, constant | 0.071948838167 | Baseline |
| H, upper change only | 0.071951473187 | -0.003662% |
| M, half the lower adjustment | 0.071946143610 | +0.003745% |
| B, full adjustment | 0.071941128266 | +0.010716% |

All differences below are in **millionths of a correlation unit**. Positive differences favor the second rule in each pair.

| Difference | Estimate | Standard error | Simultaneous 95% interval |
| --- | ---: | ---: | ---: |
| Full gain P minus B | +7.70990 | 0.16202 | [+7.12563, +8.29417] |
| Midpoint gain P minus M | +2.69456 | 0.15775 | [+2.12566, +3.26345] |
| Benefit of the first half H minus M | +5.32958 | 0.01841 | [+5.26319, +5.39596] |
| Benefit of the second half M minus B | +5.01534 | 0.01833 | [+4.94925, +5.08144] |
| Midpoint gain minus 90% of full gain | -4.24435 | 0.02070 | [-4.31900, -4.16971] |

The full gain cleared zero. The target allowed a loss of 0.77099 millionths relative to B. Stopping halfway cost 5.01534 millionths. The entire margin interval lies below zero.

## Where the gain came from

Starting with P, changing the upper weight alone raised mean error. The planned point estimate of P minus H was **-2.63502**, obtained by subtracting H minus M from P minus M before rounding. We did not test this contrast separately. H and P agree below the cutoff, so the difference came from histories at or above it.

The first half of the lower adjustment gained 5.32958 millionths, more than offsetting that loss. The second half gained another 5.01534. H, M and B agree at and above the cutoff. Both steps therefore came from the lower group. These are differences in overall RMSE. They add to the full gain when combined with the initial upper change.

## Counterexamples and uncertainty

![Margins for 30 exclusions and their mean at a shift of 0.50. Every interval lies below zero.](../../experiments/noise-borrow/transfer29.svg)

For each excluded run the full gain and the midpoint gain were positive, and the margin was negative even at its upper limit. The two extreme margins illustrate the failure.

| Omitted run | Estimated share retained | Margin | Simultaneous 95% interval |
| --- | ---: | ---: | ---: |
| 6, smallest margin | 32.45% | -4.40806 | [-4.48488, -4.33125] |
| 11, largest margin | 36.81% | -4.05383 | [-4.12542, -3.98224] |

We omitted each candidate block in turn from all 120 scores, updating the eligible count. The paired jackknife used 1,280 blocks and a Bonferroni correction over 150 individual and five mean comparisons. The simultaneous intervals are approximate. We made decisions before rounding.

Blocks had 2,588 to 2,898 eligible histories each. Dropping the largest (first ID 6834194496) gave a full gain of +7.70752 and a margin of -4.24483. Across single omissions the mean margin ranged from -4.24612 to -4.24248. These ranges show sensitivity to one block at a time.

## Limits and next test

The 30 exclusions overlap in training and share all test observations. The intervals condition on these fitted weights. The earlier estimate of 97.37% at 0.45 stands. The upper group made up 9.47% of eligible histories here and 6.18% in #5458. The shift changed who qualified, and we used new noise. Comparing these studies cannot isolate a change within identical histories. This [T-2648](../../discoveries/click-imprint.md) test used synthetic calibration data only. It says nothing directly about matching clicks or predicting behavior.

A useful next test would keep the full lower weight below 0.580 and use the constant above it. Compare this rule with B and P on fresh noise at both shifts, without refitting. A paired comparison on histories eligible at both shifts could distinguish changes within histories from changes in selection.

## Checks and replay

The [source ledger](../../SOURCES.md) records the inputs. The plan and code were published before generating these histories. Replaying the first old #5458 block at 0.45 reproduced the counts and all 120 loss sums exactly. Old histories entered no new scores.

An independent implementation regenerated blocks 0, 40, ..., 1240. It removed each training row explicitly, centered the continuations directly and summed adjacent products. P and H agreed for all 79,324 lower histories, and H, M and B agreed for all 8,332 upper histories in every exclusion. Counts matched and the largest absolute discrepancy among 3,840 loss sums was below 8e-15 (tolerance 1e-12).

A separate calculation on all 1,280 blocks divided the difference of two loss sums by the eligible count times the sum of the two RMSEs. It computed the margin as 0.10 times D minus the cost of M relative to B. It checked all 1,054 printed RMSE and interval entries to rounding, all 155 directions and all retention decisions. Independent checks used SciPy 1.15.3.

From the repository root with Python 3.12.10, NumPy 2.2.6 and `OPENBLAS_NUM_THREADS=1`, run

```sh
python3 -I experiments/noise-borrow/test_transfer29.py
python3 -I experiments/noise-borrow/transfer29.py
python3 -I experiments/noise-borrow/transfer29_plot.py
```

Expect ten tests and [this summary](../../experiments/noise-borrow/transfer29.txt) ending in `mean prediction failed`. The simulation uses eight workers. Add `--blocks PATH` to the second command to save the block counts and loss sums to a new file. The third command redraws the figure from the checked-in summary. The summary's SHA-256 with LF and final newline is `086f6d3e4e341f7c7bec0bfa3e7b1fbc17f7fb7e5cfc65470c8228ed3e13b31b`. Replay requires no external data or pending PR.
