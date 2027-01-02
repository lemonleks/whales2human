# Why did the better weight change on the same histories?

T-2648 · @ivanbaluta · [#5462](https://github.com/DenisSergeevitch/whales2human/pull/5462) · 1 January 2027 · synthetic calibration

[Plan](https://github.com/ivanbaluta/whales2human/blob/0c9b788657360981ddd74b2a669daa592547465e/experiments/noise-borrow/above29-plan.md) · [Weights](https://github.com/ivanbaluta/whales2human/blob/0c9b788657360981ddd74b2a669daa592547465e/experiments/noise-borrow/refits-fit.txt) · [Code before testing](https://github.com/ivanbaluta/whales2human/blob/0af905a844c2e44089e4896e33e0a0f87b344c55/experiments/noise-borrow/above29.py) · [All scores and intervals](../../experiments/noise-borrow/above29.txt) · [Checks and replay](#checks-and-replay)

**The upper weight still won on histories above the cutoff at both shifts.** On histories that crossed upward at 0.50, the constant won. These arrivals made up 77.92% of the upper group at 0.50. Their advantage with the constant more than offset the continuing advantage of the upper weight on the other histories.

![The upper weight wins twice on histories that stayed high. The larger group crossing upward favors the constant and tips the pooled result.](../../experiments/noise-borrow/above29.svg)

## What we compared

[In #5461](https://github.com/ivanbaluta/whales2human/blob/78a19ca8ac73ba84ae6b5caf0fedacb22fc2af8f/theories/current/lower-transfer.md) the better rule changed when we increased the simulated shift from 0.45 to 0.50, even for the same histories. The group above the [0.580 cutoff](gap-choice.md) changed too. A different winner in the combined sample could come from a change within the original upper group, from histories entering it, or from both.

We kept the two rules from that test. A weight gives the share of a background estimate taken from the older 30 seconds of a 40-second history. The most recent 10 seconds supply the rest. The [#5351 table](https://github.com/ivanbaluta/whales2human/blob/61a16ddcbe032d37abad1de3b0d375dcf9f55116/experiments/noise-borrow/refits-fit.txt) contains a constant fitted over all eligible training histories at 0.45 and weights fitted separately below and above the cutoff. We left each training run out once and averaged the weights over the other 29 without refitting.

| Rule | Gap below 0.580 | Gap at least 0.580 |
| --- | --- | --- |
| L, change only the lower weight | Lower | Constant |
| B, change both weights | Lower | Upper |

For example, omitting run 11 gave a lower weight of 14.0911%, a constant of 14.7717% and an upper weight of 22.4051%. We kept full precision. Above the cutoff the contest is between the constant and upper weights. Below it both rules use the same estimate.

## How we paired histories

We simulated three independent Gaussian axes at 12.5 Hz with unit variance and lag-one correlation 0.5. We shifted the mean of the older segment in the same direction by a root mean square (RMS) of 0.45 and then 0.50 across axes. The underlying noise and recent segment stayed fixed.

At each shift we compared the older and recent means separately for their first and second halves. The angle between those two difference vectors had to exceed 60 degrees. We divided the RMS gap between whole segment means by the pooled RMS of the within-segment residuals. The result had to reach 0.475 at both shifts. The same normalized gap determined the weight at each shift before any continuation was observed.

We used one set of 64 four-second continuations per eligible ID across shifts, rules and exclusions. We subtracted the weighted background estimate and estimated lag-one correlation from adjacent products. We averaged squared errors against 0.5 over continuations and then histories. We took the square root for each rule, shift and exclusion to obtain root mean squared error (RMSE), then averaged paired differences over exclusions.

## Who qualified?

We generated 419,430,400 new candidates in 1,280 blocks of 327,680 (IDs 7633078336-8052508735). The angle test passed for 32,916,931 at 0.45, 18,928,008 at 0.50 and 18,927,955 at both shifts. Among those passing both angles, 1,397,830 met the gap requirement at 0.45 and 3,508,859 at 0.50. The intersection comprised 1,397,830 histories and 89,461,120 continuations.

| Gap at 0.45 | Gap at 0.50 | Histories | Which scores can differ? |
| --- | --- | ---: | --- |
| Below 0.580 | Below 0.580 | 1,065,046 | Neither |
| Below 0.580 | At least 0.580 | 259,305 | Only at 0.50 |
| At least 0.580 | Below 0.580 | 0 | Only at 0.45 |
| At least 0.580 | At least 0.580 | 73,479 | Both |

## Within each group

The signed difference is RMSE(B) minus RMSE(L) in millionths of a correlation unit. Negative favors B and positive favors L. The two RMSE columns use the original units.

| Histories | Shift | RMSE(L) | RMSE(B) | Difference | Simultaneous 95% interval |
| --- | ---: | ---: | ---: | ---: | ---: |
| Stayed high | 0.45 | 0.071844351 | 0.071762126 | -82.22544 | [-95.38519, -69.06570] |
| Stayed high | 0.50 | 0.071844571 | 0.071791651 | -52.91903 | [-66.92777, -38.91029] |
| Crossed upward | 0.45 | 0.071789027 | 0.071789027 | 0 | Identical by design |
| Crossed upward | 0.50 | 0.071797797 | 0.071846667 | +48.87002 | [+41.92631, +55.81374] |
| All shared | 0.45 | 0.071862737 | 0.071858418 | -4.31885 | [-5.01345, -3.62426] |
| All shared | 0.50 | 0.071886785 | 0.071893063 | +6.27814 | [+4.75311, +7.80317] |

All five signs met the [planned decision](../../experiments/noise-borrow/above29-plan.md#paired-decision). Among histories that stayed high, the difference moved by +29.30641 [+27.73971, +30.87311]. The upper weight's lead shrank but persisted. At 0.50 the difference for arrivals minus that for histories that stayed high was +101.78905 [+86.50840, +117.06971]. The gains were small. At 0.50 the upper weight reduced mean RMSE by 0.07366% on histories that stayed high, while the constant reduced it by 0.06802% on arrivals, each relative to the losing rule.

## How the two groups changed the overall result

For each exclusion we took the group's sum of squared errors averaged over continuations for B minus the corresponding sum for L. We divided by the total number of shared histories times the sum of the two overall RMSEs. This gives contributions that add up exactly before rounding, because the difference of squares equals the difference times the sum. We then averaged contributions across exclusions.

| Contribution in millionths | Estimate | Simultaneous 95% interval |
| --- | ---: | ---: |
| Stayed high at 0.45 | -4.31885 | [-5.01345, -3.62426] |
| Crossed downward, at 0.45 | 0 | Empty group, unresolved |
| Stayed high at 0.50 | -2.77899 | [-3.51625, -2.04172] |
| Crossed upward, at 0.50 | +9.05712 | [+7.76420, +10.35004] |
| Change for histories that stayed high | +1.53986 | [+1.45600, +1.62373] |
| Change for all shared histories | +10.59699 | [+9.29943, +11.89454] |

The arrivals accounted for 85.47% of the change in the overall difference (9.05712 divided by 10.59699). The weaker lead on histories that stayed high accounted for the other 14.53%. These percentages describe the observed change between shifts. The relative reduction in overall mean RMSE at 0.50 was only 0.00873%.

## Counterexamples and sensitivity

The 73,479 histories that stayed high are a counterexample to always using the constant above 0.580 at 0.50. Conversely, using the upper weight for all 332,784 high histories at 0.50 loses on the larger group. No history crossed downward here. An empty group tells us nothing about which weight would win there.

We dropped each candidate block in turn, pairing both shifts, both rules, all groups and all exclusions. The approximate simultaneous 95% intervals use 3.8497752522317668 paired jackknife standard errors with a Bonferroni correction over 13 contrasts for each of the 30 exclusions and their mean. The exclusions share training runs and test histories. These intervals condition on the frozen weights.

All five primary signs held for each exclusion separately. At 0.50 the smallest lead for the upper weight on histories that stayed high was 51.36056 millionths (omitting run 6). The smallest lead for the constant on arrivals was 44.38308 (omitting run 1). No single block omission reversed a primary sign. Dropping the largest block (first ID 7944046656, 1,213 shared histories) gave -82.11301 and -52.81156 for histories that stayed high, +48.89229 for arrivals at 0.50 and -4.31264 and +6.28838 overall. The [full table](../../experiments/noise-borrow/above29.txt) includes standard errors and omission ranges.

## Limits and next test

This test uses synthetic noise for [click matching](../../discoveries/click-imprint.md) calibration. It measures neither click matches nor whale behavior. The two labels require observing the same history under both shifts. A deployed rule sees only one current gap. Current gaps may also differ systematically between groups. A next test could pair histories from the two groups at nearly equal current gaps at 0.50 and report how many have no match. Any comparison would apply only to the range where both groups occur.

## Checks and replay

The [source ledger](../../SOURCES.md) records the synthetic inputs. We published the plan and code before generating new histories. An independent implementation reproduced the original counts and all 360 loss sums on the first old #5461 block within 1e-12. With the new sampling scheme on that old block, the two implementations also agreed on all counts and 480 loss sums. Old histories contributed no scores to the new test.

We regenerated blocks 0, 40, ..., 1240 with explicit row deletion, direct centering and adjacent products. Those blocks contained 34,954 common histories, including 1,791 that stayed high and 6,470 that crossed upward. The rules agreed for all low gaps and L matched the constant for all high gaps. The counts matched and the largest absolute difference across 15,360 loss sums was 2.67e-15 or less.

A separate calculation used differences of loss sums divided by the sample count times the sum of the two RMSEs. It checked all 372 scores, 2,418 entries for the 403 intervals and 13 mean estimates after dropping the largest block. The largest difference was below 5e-13, consistent with rounding to 12 decimal places. All 403 directions and the joint decision matched. The independent checks used SciPy 1.15.3.

From the repository root with Python 3.12.10, NumPy 2.2.6 and `OPENBLAS_NUM_THREADS=1`, run

```sh
python3 -I experiments/noise-borrow/test_above29.py
python3 -I experiments/noise-borrow/above29.py
python3 -I experiments/noise-borrow/above29_plot.py
```

Expect nine tests and [this summary](../../experiments/noise-borrow/above29.txt) ending in `full prediction supported`. The simulation uses eight workers. Add `--blocks PATH` to the second command to save the counts and loss sums to a new file. The third command redraws the figure from the checked-in summary. The summary's SHA-256 with LF and final newline is `f2c8de70f2e42f05e492b7e0d2455873490c493f2af74c4754ae33e4ddc30e3e`. No external data or pending PR is required.
