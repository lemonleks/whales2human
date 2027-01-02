# Averaging both weights reduced mean calibration error by 0.00267%

T-2648 · @ivanbaluta · [#5411](https://github.com/DenisSergeevitch/whales2human/pull/5411) · 31 December 2026 · synthetic calibration

[Plan](https://github.com/ivanbaluta/whales2human/blob/ebf2e33cbd2fd46fae0048bc96d6943ae7bb7b06/experiments/noise-borrow/four29-plan.md) · [Fixed weights](https://github.com/ivanbaluta/whales2human/blob/ebf2e33cbd2fd46fae0048bc96d6943ae7bb7b06/experiments/noise-borrow/refits-fit.txt) · [Code before testing](https://github.com/ivanbaluta/whales2human/blob/7fd1b43929035632d5e74ab7a9da22abd6d80a01/experiments/noise-borrow/four29.py) · [All comparisons](../../experiments/noise-borrow/four29.txt) · [Checks and replay](#checks-and-replay)

**Averaging the upper weights helped with either choice of lower weight.** Just 6.19% of eligible histories used an upper weight, yet this change accounted for 67.03% of the decrease in mean squared error. Averaging both weights beat all three alternatives on average and in 23 of the 30 fits. The gain over the original pair was less than two millionths of a correlation unit.

## Which weights changed?

[In #5407](https://github.com/ivanbaluta/whales2human/blob/f90ccaa8af68c5204cbe6919594533e727b7f4ff/theories/current/other-lower.md) averaging the lower weights reduced error on average. That comparison could tell us nothing about the upper weights because all rules used the same one. Here we isolated what each change adds.

Each of the [30 fits from #5351](https://github.com/ivanbaluta/whales2human/blob/61a16ddcbe032d37abad1de3b0d375dcf9f55116/experiments/noise-borrow/refits-fit.txt) supplied two gap-specific weights for the older 30 seconds of a 40-second noise history. The latest 10 seconds get the remaining weight. A gap between the old and recent means determines which weight to use. We kept the [cutoff](../../theories/current/gap-choice.md) and all fitted values fixed.

| Rule | Gap below 0.580 | Gap at least 0.580 |
| --- | --- | --- |
| F, original pair | Own lower | Own upper |
| L, average lower only | Other 29 lower | Own upper |
| U, average upper only | Own lower | Other 29 upper |
| B, average both | Other 29 lower | Other 29 upper |

"Other 29" means an equal-weight average within one column after excluding the current fit. For example, fit 11 contributed 12.487% and 30.387% under F. Under B, the same fit used about 14.0911% and 22.4051% respectively. Calculations retained full precision. Averaging leaves each column mean unchanged (14.0376% lower and about 22.6712% upper) but divides deviations from it by 29 and reverses their sign.

## How we measured error

We [generated](https://github.com/ivanbaluta/whales2human/blob/ebf2e33cbd2fd46fae0048bc96d6943ae7bb7b06/experiments/noise-borrow/four29-plan.md) three independent axes of Gaussian noise at 12.5 Hz with unit variance and lag-one correlation 0.5. Only the older segment had a mean shift, with root mean square (RMS) 0.45 across axes. We compared the old and recent means on the first halves and again on the second halves. The angle between the two difference vectors had to exceed 60 degrees. Dividing the RMS difference of the full segment means by their pooled within-segment residual RMS gave the gap. We required a gap of at least 0.475.

All 120 choices were fixed before the next four seconds. After subtracting the weighted mean, we estimated lag-one correlation from adjacent products. Each history contributed the average squared error against 0.5 over 64 shared continuations. For each fit and rule, we averaged over all eligible histories including ties, then took the square root (RMSE). Each fit contributed equally to the mean RMSE.

## Results on fresh histories

Of 419,430,400 candidates (IDs 5116495936-5535926335), 32,910,836 passed the angle screen. The gap requirement left **3,189,128 histories**, with 2,991,611 below 0.580 and 197,517 at or above it. All rules shared the same 204,104,192 continuations.

| Rule | Mean RMSE |
| --- | ---: |
| F, original | 0.071840800282 |
| L, lower only | 0.071840168504 |
| U, upper only | 0.071839515649 |
| B, both | 0.071838883857 |

Differences and limits are in **millionths of a correlation unit**. Positive values favor the second rule. The primary prediction required positive mean differences for F minus U and L minus B. For B to beat all alternatives we also required positive means for F minus B and U minus B, alongside L minus B. Each required interval had to lie strictly above zero before rounding.

| RMSE difference | Mean | Simultaneous 95% interval | Fits favoring second | Unresolved | Fits favoring first |
| --- | ---: | ---: | ---: | ---: | ---: |
| F minus L | +0.63178 | [+0.62832, +0.63524] | 26 | 4 | 0 |
| F minus U | +1.28463 | [+1.25273, +1.31654] | 26 | 4 | 0 |
| F minus B | +1.91643 | [+1.88444, +1.94841] | 29 | 1 | 0 |
| L minus B | +1.28465 | [+1.25274, +1.31655] | 26 | 4 | 0 |
| U minus B | +0.63179 | [+0.62834, +0.63525] | 26 | 4 | 0 |
| L minus U | +0.65285 | [+0.62066, +0.68505] | 15 | 6 | 9 |

We omitted the same block from all rules at once, using the actual remaining eligible count. The approximate 95% intervals use paired jackknife standard errors and a Bonferroni adjustment across 180 individual and six mean comparisons. The 1,280 blocks held 2,311 to 2,640 eligible histories each. Omitting the largest (first ID 5183014976) gave +1.28447 for F minus U and +1.28448 for L minus B. Across all single omissions those means ranged from +1.28381 to +1.28561 and from +1.28383 to +1.28562 respectively.

## Where the gain came from

On a lower history F and U coincide, as do L and B. On an upper history F and L coincide, as do U and B. The two tests of the upper change therefore measure **one contribution**. For squared losses, F minus U equals L minus B. Taking square roots changes the denominator of each paired difference slightly. The two tests share the same evidence.

Averaged over fits with all eligible histories in the denominator, the decrease in mean squared error (MSE) was 9.07755e-8 from changing the lower weight and 1.84579e-7 from changing the upper one. They sum to 2.75354e-7 before rounding, giving shares of 32.97% and 67.03%. These shares are descriptive. We checked F + B = L + U on squared losses in each block and overall within 1e-12.

## Counterexamples

![The gains from each remaining change and the joint verdict on averaging both weights](../../experiments/noise-borrow/four29.svg)

The upper change cleared both comparisons in 26 fits. Fits 4, 5, 12 and 14 remained unresolved. The stronger claim that B beat all three alternatives also remained open in fits 6, 10 and 17. Only fit 12 had an unresolved comparison of B with F.

| Fit | L minus B | Simultaneous 95% interval | What happened |
| --- | ---: | ---: | --- |
| 14 | -0.00496 | [-0.02248, +0.01256] | Smallest estimated gain from adding upper averaging |
| 6 | +4.19940 | [+3.73454, +4.66427] | Largest gain, but the further gain of B over U remained uncertain |
| 12 | +0.04709 | [-0.02370, +0.11787] | No comparison with B cleared zero |

If only one weight can be averaged, U beat L in 15 fits and L beat U in nine. For example, fit 28 favored L by 1.08222 [0.64238, 1.52207]. The other six comparisons remained open. The 30 fits share test noise and their sets of 29 weights overlap. Counts describe this panel of fits.

## Limits and next test

These intervals cover new test noise conditional on the fitted weights and the simulation settings. The observed gain is tiny. This [T-2648](../../discoveries/click-imprint.md) check measured no click matches, caller identities or listener behavior.

B draws on 29 training samples while F draws on one. [The original refits](refit-runs.md) compared two weights and a constant trained on a single sample each. Compare B with a constant averaged over the same 29 fits. For each fit, average the other 29 pooled weights from the same table and apply that one weight at every eligible gap. On new shared histories, does the split at 0.580 still reduce mean RMSE when both sides use equal training data?

## Checks and replay

The [source ledger](../../SOURCES.md) records all inputs. We committed the plan and scoring code before generating new histories. We reused the original weights without refitting. The first old [#5407 block](https://github.com/ivanbaluta/whales2human/blob/f90ccaa8af68c5204cbe6919594533e727b7f4ff/theories/current/other-lower.md) reproduced both screen counts and all 60 loss sums for F and L exactly.

An independent calculation explicitly excluded each fit, centered every continuation directly and summed adjacent products on blocks 0, 40, ..., 1240. It checked the ties for all 79,801 eligible histories (4,901 upper) and matched all 3,840 block loss sums within 1e-12.

On all 1,280 blocks a separate calculation divided each difference of loss sums by the eligible count times the sum of the two RMSEs. It reproduced the 1,240 printed score and comparison values to rounding, all 186 interval decisions and the MSE breakdown. The checks used SciPy 1.15.3. Replay requires only Python 3.12.10 and NumPy 2.2.6 with `OPENBLAS_NUM_THREADS=1`.

From the repository root, run

```sh
python3 -I experiments/noise-borrow/test_four29.py
python3 -I experiments/noise-borrow/four29.py
python3 -I experiments/noise-borrow/four29_plot.py
```

Expect 11 tests and [this summary](../../experiments/noise-borrow/four29.txt) ending in `mean upper both supported supported`. The simulation uses eight workers. Add `--blocks PATH` to the second command to save the 1,280 count and loss rows to a new file. The last command redraws the figure from the checked-in summary. Its input has SHA-256 `7f915f5c3afb0d03175822e40b87fd7c1ab3649106f0c48c3cc878265ae0f9b5` with LF and final newline. The replay needs no pending PR or external data.
