# The halfway adjustment beat the simpler rule but left the full comparison open

T-2648 · @ivanbaluta · [#5393](https://github.com/DenisSergeevitch/whales2human/pull/5393) · 31 December 2026 · synthetic calibration

[Plan](https://github.com/ivanbaluta/whales2human/blob/ecb5ae7a5745e288a40b04f405bfd3d1dd6175e7/experiments/noise-borrow/mid30-plan.md) · [Fixed weights](https://github.com/ivanbaluta/whales2human/blob/ecb5ae7a5745e288a40b04f405bfd3d1dd6175e7/experiments/noise-borrow/same30-fit.txt) · [Code before testing](https://github.com/ivanbaluta/whales2human/blob/ed8cae5589fe4fcf165c4a3ca0afd4bfea624c5f/experiments/noise-borrow/mid30.py) · [All comparisons](../../experiments/noise-borrow/mid30.txt) · [Checks and replay](#checks-and-replay)

**Taking half the lower adjustment reduced mean error by 0.000338% against the simpler rule.** Against the full switch the estimated reduction was 0.000031%. Its interval included zero. The planned test required gains over both alternatives, so the joint result is unresolved.

## Why take a half step?

[In #5389](https://github.com/ivanbaluta/whales2human/blob/cf8282de2abf5c8c44a35eb8a9d1b9c92d0e69ca/theories/current/upper-panel.md) the full switch improved on the simpler rule on average. But in seven fits the simpler rule won. These 28 fits were the original winners in [#5351](https://github.com/ivanbaluta/whales2human/blob/51a25637929f933092463516d3e4a9516c93e5c9/theories/current/refit-runs.md). We had examined the [two original losses](https://github.com/ivanbaluta/whales2human/blob/5ae0c8d959ae489085b8bbfa3c3f3ea9c17ddd6d/theories/current/weight-sides.md) separately.

For this test we restored fits 11 and 22 and froze [all 30 triples](https://github.com/ivanbaluta/whales2human/blob/61a16ddcbe032d37abad1de3b0d375dcf9f55116/experiments/noise-borrow/refits-fit.txt). The halfway rule changes the weight before predicting. It could help if some fitted adjustments go too far. If most lower adjustments are already about right, moving halfway back to the constant could cost accuracy.

## Three rules on the same histories

To estimate background noise, we combined an older 30-second mean and a recent 10-second mean. Each fit supplied a pooled weight and two weights for different gaps between the means. The table gives the share of the older mean. The recent mean gets the rest.

| Rule | Gap below [0.580](../../theories/current/gap-choice.md) | Gap at least 0.580 |
| --- | --- | --- |
| H, simpler rule | Pooled weight | Upper weight |
| M, halfway rule | Mean of pooled and lower weights | Upper weight |
| F, full switch | Lower weight | Upper weight |

For example, below the cutoff fit 11 gave the older mean 14.18% under H, 13.3335% under M and 12.487% under F. All three used 30.387% from the cutoff up. We kept all 16 midpoints that fall between grid values without rounding them back to the grid.

We used the [same noise model](https://github.com/ivanbaluta/whales2human/blob/33fd866832a2a7d64ed926f4301cfba0dd3e8059/experiments/noise-borrow/panel28-plan.md) as before. The three independent Gaussian axes have unit variance, lag-one correlation 0.5 and 12.5 samples per second. Only the older segment has a mean shift, with root mean square (RMS) magnitude 0.45 across axes. For each half of the segments we measured the change between their means. The two change vectors had to form an angle above 60 degrees. The RMS difference between the full segment means divided by their pooled residual RMS had to reach 0.475.

The observed gap fixed all weights before the next four seconds. After subtracting the weighted mean, we estimated lag-one correlation from adjacent products. We averaged squared errors against 0.5 over 64 shared continuations per history and then across all eligible histories. We took the square root within each fit and rule, then averaged the root mean squared errors (RMSE) across fits. All three rules agree in the upper group. We kept those histories in every score.

## Results on fresh histories

| Screen | Histories |
| --- | ---: |
| Candidates with IDs 4277635136-4697065535 | 419,430,400 |
| Angle above 60 degrees | 32,916,418 |
| Eligible below 0.580 | 2,996,987 |
| Eligible at or above 0.580 | 197,654 |
| All eligible | 3,194,641 |

We scored all eligible histories without abstentions. All 90 rules used the same 204,457,024 continuations. Mean RMSE was 0.071853913453 for H, 0.071853670416 for M and 0.071853692732 for F.

Estimates and interval limits below are in **millionths of a correlation unit**. Positive estimates favor M. Each mean gives the same weight to all 30 fits. We made decisions before rounding.

| Mean RMSE difference | Estimate | Simultaneous 95% interval | Fits favoring M | Unresolved | Fits favoring the other rule |
| --- | ---: | ---: | ---: | ---: | ---: |
| H minus M | +0.2430 | [+0.1823, +0.3038] | 18 | 6 | 6 |
| F minus M | +0.0223 | [-0.0385, +0.0831] | 12 | 3 | 15 |

We removed one candidate block at a time from all scores together. Each omission used the remaining eligible count. The approximate 95% intervals use paired jackknife standard errors and a Bonferroni adjustment for the 60 individual contrasts and two means. The intervals reflect variation in fresh noise conditional on the 30 fitted triples. The fits share test data and their win counts are descriptive.

The 1,280 blocks contained 2,348 to 2,680 eligible histories each. Removing the largest (first ID 4450322496) gave +0.2440 for H minus M and +0.0213 for F minus M. Across all single omissions the estimates ranged from +0.2415 to +0.2447 and from +0.0207 to +0.0238 respectively. Each omission keeps almost the entire sample. This explains why the second estimate can stay positive after every deletion while its uncertainty interval still crosses zero.

## Where the halfway rule won and lost

![Paired reductions in error for the halfway weight against both alternatives in each fit](../../experiments/noise-borrow/mid30.svg)

Only fit 22 clearly favored M against both alternatives. In 21 fits M lost to at least one rule. Eight were unresolved. The table includes fit 22 and the minimum and maximum of each contrast.

| Fit | H minus M | F minus M | What happened |
| --- | ---: | ---: | --- |
| 1 | +1.4780 | -0.6363 | Largest gain over H, but F did better |
| 3 | +1.2095 | -0.9219 | Largest loss to F |
| 11 | -0.3567 | +1.4673 | Largest gain over F, but H did better |
| 16 | -0.4202 | +1.4052 | Largest loss to H |
| 22 | +0.1148 | +0.2039 | M beat both |

Below the cutoff, fit 22 used 14.413% for H, 13.9625% for M and 13.512% for F. The simultaneous intervals were [+0.0381, +0.1914] for H minus M and [+0.1271, +0.2807] for F minus M. In [#5385](https://github.com/ivanbaluta/whales2human/blob/5ae0c8d959ae489085b8bbfa3c3f3ea9c17ddd6d/theories/current/weight-sides.md) the two endpoints were hard to distinguish in this fit. Here the intermediate weight reduced error against both. Selecting fit 22 after this test would require another independent evaluation.

## What remains open

These small differences concern simulated background calibration for [T-2648](../../discoveries/click-imprint.md). We tested no recordings, click assignments or listener behavior. The results do not establish how the rules would perform after new training or with another mean shift.

The opposite results for fits 1 and 11 suggest testing whether variation in the fitted lower weights costs accuracy. For each fit, use the average lower weight of the other 29 fits below 0.580. Keep that fit's upper weight from 0.580 up. On new shared histories compare this rule with M and F. A lower mean RMSE against both would support pooling across fits. We did not try that rule here.

## Checks and replay

The [source ledger](../../SOURCES.md) records the simulated inputs. We committed the plan and scoring code before new draws. No scoring rule changed. The table matches the original [#5351 file](https://github.com/ivanbaluta/whales2human/blob/61a16ddcbe032d37abad1de3b0d375dcf9f55116/experiments/noise-borrow/refits-fit.txt). The first old [#5360 block](https://github.com/ivanbaluta/whales2human/blob/c30848095813da5e6225b0d0cd53187e21f5c5a9/theories/current/shared-panel.md) reproduced all 30 F loss sums. The first [#5389 block](https://github.com/ivanbaluta/whales2human/blob/cf8282de2abf5c8c44a35eb8a9d1b9c92d0e69ca/theories/current/upper-panel.md) reproduced the 28 H and 28 F sums for its original subset.

An independent calculation used direct centering and adjacent products on every 40th block starting at zero. It matched counts for all 79,921 eligible histories and all 2,880 loss sums within 7.2e-15. This included 30 blocks starting above 2^32. For all 4,972 eligible upper histories the three losses matched exactly within every fit.

We independently recomputed both differences of square roots by dividing each difference in loss sums by the product of the eligible count and the sum of the two RMSEs. This verified all 465 printed score and interval values to rounding and reproduced every decision. These additional checks used SciPy 1.15.3. The replay uses Python 3.12.10, NumPy 2.2.6 and `OPENBLAS_NUM_THREADS=1`.

From the repository root, run

```sh
python3 -I experiments/noise-borrow/test_mid30.py
python3 -I experiments/noise-borrow/mid30.py
python3 -I experiments/noise-borrow/mid30_plot.py
```

Expect 11 tests and [this summary](../../experiments/noise-borrow/mid30.txt) ending in `mean prediction unresolved`. The simulation uses eight workers. Add `--blocks PATH` to the second command to save 1,280 rows of counts and loss sums to a new path. The third command redraws the figure from the checked-in summary. Its input has SHA-256 `1d2ede61236750feda0a70368ca22386b08066c3a1bfb9cff2c7c5f8c36ca8f5` with LF and final newline. No pending PR or external download is required.
