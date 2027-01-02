# The mean lower weight from the other 29 fits beat both alternatives on average

T-2648 · @ivanbaluta · [#5407](https://github.com/DenisSergeevitch/whales2human/pull/5407) · 31 December 2026 · synthetic calibration

[Plan](https://github.com/ivanbaluta/whales2human/blob/36fcd00b71bcea9c1d88ac9d588a47c32c20e3e2/experiments/noise-borrow/other29-plan.md) · [Fixed weights](https://github.com/ivanbaluta/whales2human/blob/36fcd00b71bcea9c1d88ac9d588a47c32c20e3e2/experiments/noise-borrow/same30-fit.txt) · [Code before testing](https://github.com/ivanbaluta/whales2human/blob/9171a9ba249c0aa963b2631bfcb4c8a40309a403/experiments/noise-borrow/other29.py) · [All comparisons](../../experiments/noise-borrow/other29.txt) · [Checks and replay](#checks-and-replay)

**Keeping each fit's upper weight and averaging the other 29 lower weights reduced mean error by 0.000900% against the halfway rule and 0.000879% against the full switch.** Both gains cleared the planned threshold. Each was smaller than one millionth of a correlation unit. We tested fixed weights on simulated noise.

## Why use the other fits?

[In #5393](https://github.com/ivanbaluta/whales2human/blob/786f651746afd6716c5bf6f9cbfe6a6019943444/theories/current/midpoint-panel.md) taking half the adjustment below 0.580 helped relative to keeping a constant weight, but the comparison with the full adjustment remained open. The full adjustment did better in some fits and worse in others. Could those differences reflect variation in the weights learned on separate training samples?

We kept all 30 [sets of weights from #5351](https://github.com/ivanbaluta/whales2human/blob/61a16ddcbe032d37abad1de3b0d375dcf9f55116/experiments/noise-borrow/refits-fit.txt). Each fit supplied a pooled weight and two weights for different gaps between old and recent noise. A weight is the share of the background mean estimate contributed by the older 30 seconds. The latest 10 seconds supply the rest.

| Rule | Gap below [0.580](../../theories/current/gap-choice.md) | Gap at least 0.580 |
| --- | --- | --- |
| M, halfway | Mean of this fit's pooled and lower weights | Own upper weight |
| A, other 29 | Mean of the other 29 lower weights | Own upper weight |
| F, full switch | Own lower weight | Own upper weight |

Each of the other 29 fits has equal weight in the arithmetic mean, regardless of its training count. We kept full precision and used no test observations to set weights. For example, fit 11 used 12.487% under F. Excluding that weight from the sum gave A about 14.0911% for fit 11. All three rules used 30.387% for fit 11 from the cutoff up.

The average lower weight across fits was **14.0376%** for both A and F. If the original lower weight is a distance d above that mean, the average of the other 29 is d/29 below it. So A concentrates the weights near the same mean and reverses their ordering. Its lower weights range from 13.9753% to 14.0911%.

## How we measured error

Each [simulated history](https://github.com/ivanbaluta/whales2human/blob/36fcd00b71bcea9c1d88ac9d588a47c32c20e3e2/experiments/noise-borrow/other29-plan.md) contained three independent Gaussian noise axes sampled at 12.5 Hz, with unit variance and lag-one correlation 0.5. The older segment had a mean shift of 0.45 in root mean square (RMS) across axes. The recent segment had no shift.

We measured the difference between old and recent means on the first halves and again on the second halves. The angle between these differences had to exceed 60 degrees. We divided the RMS difference between the full segment means by the pooled residual RMS within segments. That gap had to reach 0.475. The observed gap fixed every weight before the next four seconds.

After subtracting the weighted mean, we estimated lag-one correlation from adjacent products. We averaged squared errors against 0.5 across 64 shared continuations per history and then across all eligible histories, including ties. We took the square root for each fit and rule before averaging these root mean squared errors (RMSE) over the 30 fits.

## Results on fresh histories

| Screen | Histories |
| --- | ---: |
| Candidates with IDs 4697065536-5116495935 | 419,430,400 |
| Angle above 60 degrees | 32,915,151 |
| Eligible below 0.580 | 2,989,910 |
| Eligible at or above 0.580 | 196,410 |
| All eligible | 3,186,320 |

The 90 rules saw the same 203,924,480 continuations. They scored every eligible history without abstentions. Mean RMSE was 0.071841275775 for M, 0.071840629145 for A and 0.071841260788 for F.

Differences and limits below are in **millionths of a correlation unit**. Positive estimates favor A. The primary test required both mean lower limits to exceed zero. We made all decisions before rounding.

| Mean RMSE difference | Estimate | Simultaneous 95% interval | Fits favoring A | Unresolved | Fits favoring the alternative |
| --- | ---: | ---: | ---: | ---: | ---: |
| M minus A | +0.6466 | [+0.5822, +0.7111] | 21 | 9 | 0 |
| F minus A | +0.6316 | [+0.6284, +0.6349] | 26 | 4 | 0 |

We omitted the same candidate block from every score at once. Each omission used the actual remaining eligible count. The approximate 95% intervals use paired jackknife standard errors and a Bonferroni adjustment for the 60 individual and two mean contrasts. The 30 fits share test data and the sets of 29 weights overlap. The win counts are descriptive.

The 1,280 blocks contained 2,324 to 2,661 eligible histories each. Omitting the largest block (first ID 4898916416) gave gains of +0.6464 against M and +0.6316 against F. Across all single omissions the mean gains ranged from +0.6446 to +0.6487 and from +0.63155 to +0.63173 respectively. These changes measure sensitivity to removing one block.

## Where the advantage was uncertain

![Reductions in error against the halfway and full rules for all 30 fits, with simultaneous intervals](../../experiments/noise-borrow/other29.svg)

A beat both alternatives in 20 fits. In the other ten, at least one comparison was unresolved. Four point estimates against M and two against F were negative. Their intervals all included zero.

| Fit | M minus A | F minus A | What happened |
| --- | ---: | ---: | --- |
| 22 | -0.0072 | +0.1499 | Smallest estimate against M |
| 17 | +0.0020 | -0.0051 | Smallest estimate against F |
| 27 | +3.0555 | +2.8470 | Largest estimates against both |

For fit 22 the interval against M was [-0.0240, +0.0096]. For fit 17 the interval against F was [-0.0197, +0.0096]. A single average gain therefore gives no guarantee for a particular fit. Fit 27 illustrates a larger change. Its own lower weight was 15.845%, while the average of the other 29 was about 13.9753%.

## Limits and next test

This is a calibration check for [T-2648](../../discoveries/click-imprint.md). The intervals describe uncertainty from fresh test histories conditional on the 30 fitted triples. A draws on 29 training samples for its lower weight while M and F use one. The test cannot separate the value of additional training data from the choice of averaging rule. We measured no click matches, caller assignments or listener behavior.

All three rules kept each fit's upper weight. A next test could average the other 29 upper weights too. On new shared histories compare this change with keeping the fit's own upper weight, first with its original lower weight and then with A's lower weight. Only histories at or above 0.580 can separate the two upper choices.

## Checks and replay

The [source ledger](../../SOURCES.md) records the simulated inputs. We committed the plan and scoring code before drawing new histories. No rule changed after scoring. The input matches the original [#5351 table](https://github.com/ivanbaluta/whales2human/blob/61a16ddcbe032d37abad1de3b0d375dcf9f55116/experiments/noise-borrow/refits-fit.txt). Replaying the first [#5393 block](https://github.com/ivanbaluta/whales2human/blob/786f651746afd6716c5bf6f9cbfe6a6019943444/theories/current/midpoint-panel.md) reproduced both screens and all 60 M and F loss sums.

An independent calculation explicitly removed each row before averaging, centered the samples directly and summed adjacent products on every 40th block starting at zero. It matched counts for all 79,575 eligible histories and all 2,880 loss sums within 5.4e-15. On 4,851 upper histories the three losses agreed exactly within each fit.

A separate calculation used differences in loss sums divided by the product of the eligible count and the sum of the two RMSEs. It reproduced all 465 printed score and interval values to rounding and every decision. These independent checks used SciPy 1.15.3. The public replay uses Python 3.12.10, NumPy 2.2.6 and `OPENBLAS_NUM_THREADS=1`.

From the repository root, run

```sh
python3 -I experiments/noise-borrow/test_other29.py
python3 -I experiments/noise-borrow/other29.py
python3 -I experiments/noise-borrow/other29_plot.py
```

Expect 12 tests and [this summary](../../experiments/noise-borrow/other29.txt) ending in `mean prediction supported`. The simulation uses eight workers. Add `--blocks PATH` to the second command to save 1,280 rows of counts and loss sums to a new path. The third command redraws the figure from the checked-in summary. Its input has SHA-256 `cf9f41edde14090cb3c45404abe1d142ad34c0f17eb09f35ddf669b4770c9193` with LF and final newline. No pending PR or external download is required.
