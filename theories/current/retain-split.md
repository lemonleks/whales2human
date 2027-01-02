# Changing only the averaged upper weight left the 90% target unresolved

T-2648 · @ivanbaluta · [#5420](https://github.com/DenisSergeevitch/whales2human/pull/5420) · 31 December 2026 · synthetic calibration

[Plan](https://github.com/ivanbaluta/whales2human/blob/eb6e7a335122483519365eea7c7bc35374c2aa26/experiments/noise-borrow/retain29-plan.md) · [Frozen weights](https://github.com/ivanbaluta/whales2human/blob/eb6e7a335122483519365eea7c7bc35374c2aa26/experiments/noise-borrow/refits-fit.txt) · [Code before testing](https://github.com/ivanbaluta/whales2human/blob/97086fef298b157dd998083e5283d9ce7755551e/experiments/noise-borrow/retain29.py) · [Full results](../../experiments/noise-borrow/retain29.txt) · [Checks and replay](#checks-and-replay)

**The simpler rule retained an estimated 90.14% of the full reduction in error.** Its margin above 90% was too small to establish that it met the target. Both rules beat the constant. Changing the lower weight as well gave a small additional improvement.

## Why measure the simpler rule directly?

[In #5416](https://github.com/ivanbaluta/whales2human/blob/d0e2ba3d0d584766fad1f00796bc48727d9db488/theories/current/matched-constant.md) two averaged weights beat a constant averaged over the same training runs. On 32 control blocks, the upper group accounted for 96.83% of the difference. That calculation used the sum of the constant and full RMSEs in its denominator. The simpler rule has its own RMSE, so the subgroup share alone cannot settle how much it retains on new noise.

[In #5389](https://github.com/ivanbaluta/whales2human/blob/cf8282de2abf5c8c44a35eb8a9d1b9c92d0e69ca/theories/current/upper-panel.md) changing only the upper weight kept an estimated 89.88% of the gain on 28 selected individual fits. The 90% test remained unresolved. Here we used averages and included all 30 training runs in turn as the omitted run. The old observations do not enter the new scores.

## Three ways to estimate the background mean

For each row in [the #5351 table](https://github.com/ivanbaluta/whales2human/blob/61a16ddcbe032d37abad1de3b0d375dcf9f55116/experiments/noise-borrow/refits-fit.txt), we omitted that row and averaged each of the three weight columns over the remaining 29 runs. We kept all digits and did no new fitting. The weight applies to the older 30 seconds of a 40-second history. The latest 10 seconds get the rest. Each training run supplied a constant fitted to all its eligible histories and two weights fitted separately below and above the [cutoff](gap-choice.md).

| Rule | Gap below 0.580 | Gap at least 0.580 |
| --- | --- | --- |
| P, constant | Averaged constant | Averaged constant |
| H, upper change only | Averaged constant | Averaged upper weight |
| B, both changes | Averaged lower weight | Averaged upper weight |

For example, excluding training run 11 gave a constant of about 14.7717%, a lower weight of 14.0911% and an upper weight of 22.4051%. H matches P below the cutoff and B at or above it. All three use the same training sets.

## What counted

We used the same noise model and [#5360 loss calculation](../../experiments/noise-borrow/same30.py). Each new history had three independent Gaussian axes sampled at 12.5 Hz with unit variance and lag-one correlation 0.5. The older segment had a mean shift of 0.45 in root mean square (RMS) across axes. The recent segment had no shift.

We compared the old and recent means separately for their first and second halves. The two difference vectors had to form an angle above 60 degrees. The RMS gap between the full segment means, divided by the pooled within-segment residual RMS, had to reach 0.475. This same normalized gap determined the split at [0.580](gap-choice.md) before the next four seconds.

Each rule subtracted its weighted mean from each continuation and estimated lag-one correlation from adjacent products. We averaged squared errors against 0.5 over 64 shared continuations per history and then over all eligible histories. We took the square root for each rule and exclusion before averaging the 30 paired differences.

The primary test uses two mean differences. D is the full gain, RMSE(P) minus RMSE(B). G is the simpler rule's gain, RMSE(P) minus RMSE(H). We required positive lower limits for D and for **G minus 0.90 times D**. This margin measures the distance from the target in correlation units. The descriptive percentage divides the two mean gains. A positive H minus B means that the full rule still has an advantage.

## Results on fresh histories

Of 419,430,400 candidates (IDs 5955356736-6374787135), 32,920,785 passed the angle screen. The gap requirement left **3,192,472 histories**. There were 2,994,762 below 0.580 and 197,710 at or above it. All 90 choices used the same 204,318,208 continuations. We included all ties and made no exclusions after scoring.

| Rule | Mean RMSE | Reduction relative to P |
| --- | ---: | ---: |
| P, constant | 0.071844061332 | Baseline |
| H, change only the upper weight | 0.071839667821 | 0.006115% |
| B, change both weights | 0.071839187462 | 0.006784% |

All values below are in **millionths of a correlation unit**. Intervals concern the paired differences, including the margin itself.

| Difference | Estimate | Standard error | Simultaneous 95% interval |
| --- | ---: | ---: | ---: |
| P minus B, full gain | +4.87387 | 0.13543 | [+4.39345, +5.35428] |
| P minus H, simpler gain | +4.39351 | 0.13004 | [+3.93220, +4.85482] |
| H minus B, cost of keeping the constant below 0.580 | +0.48036 | 0.03733 | [+0.34794, +0.61278] |
| Simpler gain minus 90% of full gain | +0.00703 | 0.03598 | [-0.12061, +0.13466] |

The cost of leaving the lower weight alone was clearly positive. The 90% target allows a cost of up to one tenth of the full gain, estimated here at 0.48739 millionths. The observed cost of 0.48036 fell just inside that allowance. The margin interval spans zero, so the experiment cannot tell whether the true cost exceeds the allowance.

We omitted one candidate block at a time from all 90 scores, updating the actual remaining eligible count. We used paired jackknife standard errors and approximate simultaneous intervals with a Bonferroni correction for 120 individual and four mean comparisons. We made all decisions before rounding.

The 1,280 blocks had 2,350 to 2,674 eligible histories each. Removing the largest (first ID 6324324416) gave a full gain of +4.87404 and a margin of +0.00712. Across all single omissions the mean margin ranged from +0.00377 to +0.01061. Each omission keeps nearly the entire sample. These ranges show sensitivity to individual blocks and do not replace the uncertainty intervals.

## Counterexamples and limits

![Margins above the 90% target for all exclusions and their mean. Every interval spans zero.](../../experiments/noise-borrow/retain29.svg)

For every omitted training run, H beat P and B beat H. The margin point estimate was positive in 16 exclusions and negative in 14. Every individual margin interval included zero.

| Omitted run | Estimated share retained | Margin | Simultaneous 95% interval |
| --- | ---: | ---: | ---: |
| 25, lowest margin | 88.82% | -0.05746 | [-0.18638, +0.07146] |
| 3, highest margin | 91.16% | +0.05648 | [-0.07038, +0.18335] |

These exclusions overlap in training data and share the same test observations. The intervals cover new test noise conditional on the frozen weights. This [T-2648](../../discoveries/click-imprint.md) experiment measures only synthetic calibration at a shift of 0.45 and correlation of 0.5. It says nothing directly about click matches or whale behavior.

## Next test

The measured extra benefit of B comes entirely from histories below 0.580. [An earlier test with individual fits](https://github.com/ivanbaluta/whales2human/blob/786f651746afd6716c5bf6f9cbfe6a6019943444/theories/current/midpoint-panel.md) tried half the lower adjustment. On fresh histories, use the midpoint of the averaged constant and the averaged lower weight below 0.580. Keep the averaged upper weight at or above 0.580. Compare this rule with H and B on the same exclusions and apply the 90% criterion against P. This would test a different lower adjustment. The original target for H remains open.

## Checks and replay

The [source ledger](../../SOURCES.md) records the synthetic inputs. We published the plan and scoring code before drawing new histories. The first old #5416 block reproduced the screen counts and all 60 P and B loss sums exactly.

An independent implementation regenerated blocks 0, 40, ..., 1240. It deleted each row before averaging, centered the continuations directly and summed adjacent products. It checked the two rules that should agree for each of 79,772 eligible histories and each exclusion. H matched P on 74,753 lower histories and B on 5,019 upper histories. The counts and all 2,880 loss sums agreed within 1e-12.

A separate calculation on all blocks divided each difference of loss sums by the product of the eligible count and the sum of the two RMSEs. It computed the margin as 0.10 times D minus (RMSE(H) minus RMSE(B)). It verified all 837 printed score and interval values to rounding, all 124 directions and the retention decisions. The independent checks used SciPy 1.15.3.

From the repository root with Python 3.12.10, NumPy 2.2.6 and `OPENBLAS_NUM_THREADS=1`, run

```sh
python3 -I experiments/noise-borrow/test_retain29.py
python3 -I experiments/noise-borrow/retain29.py
python3 -I experiments/noise-borrow/retain29_plot.py
```

Expect nine tests and [this summary](../../experiments/noise-borrow/retain29.txt) ending in `mean prediction unresolved`. The simulation uses eight workers. Add `--blocks PATH` to the second command to save the 1,280 count and loss rows to a new file. The third command redraws the figure from the checked-in summary, whose SHA-256 is `96226ff35cd1fcf2ecb4ada3746123595262b7b55ee621c31981f828036c74f0` with LF and final newline. Replay requires no pending PR or external data.
