# The upper weight change partly offset a loss below the cutoff in run 11

T-2648 · @ivanbaluta · [#5385](https://github.com/DenisSergeevitch/whales2human/pull/5385) · 31 December 2026 · synthetic calibration

[Plan](https://github.com/ivanbaluta/whales2human/blob/f4aff8c0addf11e567f55aa7f15bcf7b1910a96b/experiments/noise-borrow/sides45-plan.md) · [Code before testing](https://github.com/ivanbaluta/whales2human/blob/7451dc84b97341732179e26f93d91d2231d9c454/experiments/noise-borrow/sides45.py) · [All ten comparisons](../../experiments/noise-borrow/sides45.txt) · [Checks and replay](#checks-and-replay)

**In run 11 the change below the cutoff increased error. The change at or above the cutoff reduced it, offsetting about 70% of the estimated cost.** The combined difference remained unresolved. In run 22 the upper change and the full switch both reduced error. The lower change there had no clear direction.

## What was unknown?

In [#5351](https://github.com/ivanbaluta/whales2human/blob/51a25637929f933092463516d3e4a9516c93e5c9/theories/current/refit-runs.md) two of 30 fitted switches lost to their own constant weights on separate test sets. In [#5360](https://github.com/ivanbaluta/whales2human/blob/c30848095813da5e6225b0d0cd53187e21f5c5a9/theories/current/shared-panel.md) we tested all 30 on the same histories. Run 22 then favored the switch. Run 11 still had a small estimated loss, but the interval included zero. The full comparison could conceal changes with opposite effects on the two sides of the cutoff.

We took the two [original fitted triples](https://github.com/ivanbaluta/whales2human/blob/61a16ddcbe032d37abad1de3b0d375dcf9f55116/experiments/noise-borrow/refits-fit.txt) unchanged. For each history we estimated the background mean by assigning a weight to the older 30 seconds and the remaining weight to the latest 10 seconds. The [current RMS gap](../../experiments/noise-borrow/rms.py) is the root mean square difference between those segment means across axes, divided by their pooled residual RMS.

| Run | Constant on both sides | Switch below 0.580 | Switch at or above 0.580 |
| --- | ---: | ---: | ---: |
| 11 | 14.180% | 12.487% | 30.387% |
| 22 | 14.413% | 13.512% | 28.204% |

For each run we tested the constant C, changing only the lower weight L, changing only the upper weight H, and applying both changes U. For example, L in run 11 used 12.487% below 0.580 and kept 14.180% at or above it. All four choices were available before the next four seconds.

## The new test set

We kept the [noise model and screens from #5360](https://github.com/ivanbaluta/whales2human/blob/233cd749fa9048e49cd56d675863dee9f2c499cd/experiments/noise-borrow/same30-plan.md). The [generator](../../experiments/noise-borrow/near.py) simulated three independent Gaussian axes at 12.5 Hz with unit variance and lag-one correlation 0.5. The older segment had an RMS mean shift of 0.45. We compared the two segment means on their first halves and again on their second halves. The resulting difference vectors had to form an angle above 60 degrees. We then required a full-segment RMS gap of at least 0.475.

| Screen | Histories |
| --- | ---: |
| New candidates | 419,430,400 |
| Angle above 60 degrees | 32,933,884 |
| Eligible below 0.580 | 2,993,811 |
| Eligible at or above 0.580 | 197,558 |
| All eligible | 3,191,369 |

Each eligible history supplied 64 independent four-second continuations from its last sample. All eight rules saw the same 204,247,616 continuations in total. For each rule we subtracted its background mean, [estimated lag-one correlation](../../experiments/noise-borrow/borrow.py) and squared the error against 0.5. We averaged over continuations for each history before averaging over histories.

## Where did the gain come from?

Gain is the mean squared error (MSE) of the constant minus the MSE after a change. A positive value means less error. The following table and figure use **billionths of MSE** with simultaneous 95% intervals. The earlier reports used differences of root mean squared errors, so the sizes are on different scales.

For each change we divide by the number of **all eligible histories**. A history where the rule keeps the constant contributes zero. Because the two changes affect disjoint groups, the two contributions add up to the gain from making both changes. We checked this identity in each block and overall.

![Effects of changing one weight at a time for runs 11 and 22](../../experiments/noise-borrow/sides45.svg)

| Gain | Below 0.580 | At least 0.580 | Both changes |
| --- | ---: | ---: | ---: |
| Run 11 | -239.5 [-276.3, -202.8] | +168.8 [+64.9, +272.7] | -70.7 [-180.1, +38.7] |
| Run 22 | -0.4 [-20.0, +19.1] | +434.2 [+345.3, +523.0] | +433.7 [+343.1, +524.3] |
| 22 minus 11 | +239.1 [+221.9, +256.3] | +265.3 [+249.4, +281.3] | +504.4 [+481.4, +527.5] |

**Run 11 met the offset prediction.** Changing the weight from 14.180% to 12.487% below the cutoff cost 239.5 billionths of MSE across the test set. Moving from 14.180% to 30.387% at or above the cutoff saved 168.8. Both component intervals cleared zero in the predicted directions. Their sum was -70.7 with an interval from -180.1 to +38.7. The 70% offset is the ratio of the two point estimates.

**Run 22 gained in the smaller group.** Only 6.19% of eligible histories reached the cutoff. Raising the weight from 14.413% to 28.204% there saved 434.2 billionths across the full test set. The lower change to 13.512% had an estimated contribution of -0.4 and its interval included zero. This leaves room for a small cost or benefit. Values were rounded after summing.

### Comparing the two runs

The last row of the table takes the gain for run 22 minus the gain for run 11, each measured against its own constant. This comparison tells us how much the switches improve on their respective baselines. The [full results](../../experiments/noise-borrow/sides45.txt) also give absolute MSEs for all eight rules.

Both sides contributed to the larger gain in run 22. The lower side accounted for +239.1 and the upper side for +265.3 of the +504.4 difference. Subtracting the upper contribution from the lower one gave **-26.2 [-50.1, -2.4]**. Thus the upper side contributed slightly more. This direct comparison uses the pairing of the histories across runs. Both the fitted constants and the switch weights differ between runs.

## Checks against chance and individual blocks

We left out each of 1,280 blocks in turn, dropping the same histories for every rule. We recomputed all ten estimates with the remaining eligible count and used their jackknife standard errors. The approximate simultaneous 95% intervals use the [planned Bonferroni adjustment](https://github.com/ivanbaluta/whales2human/blob/f4aff8c0addf11e567f55aa7f15bcf7b1910a96b/experiments/noise-borrow/sides45-plan.md#contributions-and-decision) with a multiplier of 2.811914. An interval including zero is unresolved. The decision about offsetting effects in run 11 required both component intervals to clear zero in the predicted directions.

Each block supplied 2,326 to 2,675 eligible histories. The lower and upper contributions for run 11 kept their signs in all omissions. Its combined estimate ranged from -74.2 to -66.5. These small perturbations do not resolve the wider interval for the combined effect. The lower contribution for run 22 was the only estimate that changed sign under an omission, ranging from -1.2 to +0.2. Its full gain stayed between +430.9 and +437.3.

The following extremes show how much the full switch could help or hurt in a single block. Each ID identifies the first candidate in that block. These examples are descriptive.

| Run | Lowest gain | First ID | Highest gain | First ID |
| --- | ---: | ---: | ---: | ---: |
| 11 | -5690.8 | 3457452096 | +4485.9 | 3765798976 |
| 22 | -4277.6 | 3457452096 | +4226.0 | 3765798976 |

## Limits and next test

We had seen the earlier losses and chose these runs for that reason. The [plan](https://github.com/ivanbaluta/whales2human/blob/f4aff8c0addf11e567f55aa7f15bcf7b1910a96b/experiments/noise-borrow/sides45-plan.md) records the earlier component estimates used for planning. No earlier history contributed to the new test. These intervals are conditional on two sets of weights, one cutoff and one noise model. The test does not establish an effect on [click matching](../../discoveries/click-imprint.md), caller identity or listener behavior.

A direct check would use the other 28 triples from #5351 unchanged on fresh histories. For each, keep the constant below 0.580 and switch only at or above it. Compare that rule with both its own constant and its full switch, allowing for shared test noise. This could show whether keeping the lower weight fixed also helps outside the two selected cases.

## Checks and replay

The published weight table in #5351 and its [copy in #5360](https://github.com/ivanbaluta/whales2human/blob/233cd749fa9048e49cd56d675863dee9f2c499cd/experiments/noise-borrow/same30-fit.txt) had the same SHA-256 with LF endings. Both rows are given in the plan and the analysis needs no files from a pending branch. An independent reader checked the ten comparisons and their signs before scoring. We tested both equal and different predictions, including the exact boundary and cases with unequal group sizes.

We replayed the first #5351 test blocks for runs 11 and 22 as code checks. The 2,541 and 2,450 eligible histories gave the same four mean losses per run as selecting the saved constant or switch loss by group, to within 2e-18.

A second implementation used SciPy 1.15.3 filtering, direct centering and adjacent products in the 32 prespecified blocks. It recovered all counts, including 80,171 eligible histories. All 256 sums of losses agreed to within 6e-15. Independent calculations from the complete block table reproduced all ten decisions, the extreme blocks and all 72 printed loss, contrast and extreme values within 5e-15.

From the repository root use Python 3.12.10, NumPy 2.2.6 and one BLAS thread. On Windows set `$env:OPENBLAS_NUM_THREADS="1"` in PowerShell and use the corresponding Python executable. The simulation uses eight workers.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/noise-borrow/test_sides45.py
python3 -I experiments/noise-borrow/sides45.py --blocks blocks.npy
python3 -I experiments/noise-borrow/sides45_plot.py
```

Expect eight tests. Compare standard output with [sides45.txt](../../experiments/noise-borrow/sides45.txt), ending in `offset_11 supported`. Progress goes to standard error. Omit `--blocks blocks.npy` for the summary alone. The optional file needs a new path. Each row contains first ID, angle count, lower and upper counts, then loss sums for C, L, H and U for run 11 followed by run 22. The [figure script](../../experiments/noise-borrow/sides45_plot.py) reads the committed summary.

Summary SHA-256 on Windows using UTF-8, LF and a final newline was `6eca8d4f231ecc4bd9b704adea793b52c7a88d5725eaedc4587d9edd5710d0b9`. Last digits may vary by numerical environment. [Sources and reuse](../../SOURCES.md).
