# Two averaged weights reduced mean calibration error by 0.006585%

T-2648 · @ivanbaluta · [#5416](https://github.com/DenisSergeevitch/whales2human/pull/5416) · 31 December 2026 · synthetic calibration

[Plan](https://github.com/ivanbaluta/whales2human/blob/02b1bc92b3d760d219fcf060a702a16aad2ea8ce/experiments/noise-borrow/pool29-plan.md) · [Fixed weights](https://github.com/ivanbaluta/whales2human/blob/02b1bc92b3d760d219fcf060a702a16aad2ea8ce/experiments/noise-borrow/refits-fit.txt) · [Code before testing](https://github.com/ivanbaluta/whales2human/blob/958faf7a62e686980314b7655c819b01f1d2e04e/experiments/noise-borrow/pool29.py) · [All 30 comparisons](../../experiments/noise-borrow/pool29.txt) · [Checks and replay](#checks-and-replay)

**The split at 0.580 still helped when both rules used the same 29 training sets.** Mean root mean squared error (RMSE) fell from 0.071842815236 with the constant to 0.071838084386 with two weights. The improvement was small even in this controlled simulation.

## Why match the training sets?

[In #5360](shared-panel.md) we compared a switch and a constant from each of 30 separate training runs. [In #5411](https://github.com/ivanbaluta/whales2human/blob/0e8440ec19fc9d89f8edc0940cee95f26dae138a/theories/current/both-weights.md) averaging the two weights over the other 29 runs reduced error relative to a single fitted pair. That left a simpler explanation open. Perhaps a constant would do just as well if it also had access to 29 training sets.

Both rules estimate the background mean before observing the next four seconds. A weight says how much of that estimate comes from the older 30 seconds. The latest 10 seconds supply the rest.

For each row of [the #5351 table](https://github.com/ivanbaluta/whales2human/blob/61a16ddcbe032d37abad1de3b0d375dcf9f55116/experiments/noise-borrow/refits-fit.txt), we left out that row and took the arithmetic mean of each column over the same remaining 29 rows. Each training run counted equally. We kept the weights at full precision. No test observation was used for fitting.

| Rule | How it chooses the weight | Average across exclusions | Range |
| --- | --- | ---: | ---: |
| P, constant | Use the mean of k_pool at every eligible gap | 14.7520% | 14.7080%-14.8081% |
| B, split | Below 0.580 use the mean of k_low | 14.0376% | 13.9753%-14.0911% |
| B, split | At or above 0.580 use the mean of k_high | 22.6712% | 22.4051%-22.9401% |

The integer indices in the table represent weights in units of 0.00001. For example, excluding run 11 gave P about 14.7717% and B about 14.0911% or 22.4051%. The constant in each run was learned on all eligible training histories. Each of the two split weights used only its own group. Averaging those fitted weights does not refit on the union of 29 samples.

## What counted

We kept the [#5360 simulator and scorer](../../experiments/noise-borrow/same30.py). Each new history had three independent Gaussian axes sampled at 12.5 Hz with unit variance and lag-one correlation 0.5. The older segment had a mean shift of 0.45 in root mean square (RMS) across axes. The recent segment had no shift.

We compared the old and recent means separately for their first and second halves. The two difference vectors had to form an angle above 60 degrees. The RMS gap between the full segment means, divided by the pooled within-segment residual RMS, had to reach 0.475. This same normalized gap determined the split at [0.580](gap-choice.md) before the next four seconds.

Each rule subtracted its weighted mean from each continuation and estimated lag-one correlation from adjacent products. We averaged squared errors against 0.5 over 64 shared continuations per history and then over all eligible histories. We took the square root for each rule and exclusion before averaging the 30 paired differences. The primary score is mean RMSE(P) minus mean RMSE(B). A positive value favors B.

## Results on new noise

| Screen | Histories |
| --- | ---: |
| Candidates with IDs 5535926336-5955356735 | 419,430,400 |
| Angle above 60 degrees | 32,921,526 |
| Eligible below 0.580 | 2,993,019 |
| Eligible at or above 0.580 | 197,511 |
| All eligible | 3,190,530 |

Both rules used all 204,193,920 continuations without abstaining. Scores below are in correlation units. Gains and intervals are in **millionths of a correlation unit**. A row number identifies the training run left out of both averages.

| Excluded run | RMSE(P) | RMSE(B) | Gain | Simultaneous 95% interval |
| --- | ---: | ---: | ---: | ---: |
| 11, smallest gain | 0.071842816032 | 0.071838099758 | +4.71627 | [+4.30439, +5.12816] |
| 6, largest gain | 0.071842817357 | 0.071838078708 | +4.73865 | [+4.29938, +5.17792] |
| Mean | 0.071842815236 | 0.071838084386 | +4.73085 | [+4.30366, +5.15804] |

The primary prediction required the mean lower limit to exceed zero. All 30 individual intervals also lay above zero. The overlapping training sets and shared observations mean these are **30 sensitivity checks on one test sample**. In particular, excluding run 11 here says nothing about whether its own fitted weights worked in [#5360](shared-panel.md).

![Gain and simultaneous intervals for each excluded run, with the mean at the bottom](../../experiments/noise-borrow/pool29.svg)

We omitted one candidate block at a time from all 60 scores together, updating the actual eligible count. We used paired jackknife standard errors and a Bonferroni correction over the 30 individual differences and their mean. The 1,280 blocks held 2,276 to 2,661 eligible histories each. Dropping the largest block (first ID 5825923136) gave +4.73577. Across all single omissions, the mean gain ranged from +4.71949 to +4.74577.

## Which histories contributed?

We checked this **only on the 32 prespecified blocks**, starting with block zero and taking every 40th block. For each exclusion, we summed the per-history squared loss differences P minus B within each group. We divided each sum by the combined eligible count times the sum of the two RMSEs on that subset. The two contributions then add to that exclusion's RMSE difference. We averaged them across exclusions.

| Current gap | Histories on the subset | Contribution in millionths |
| --- | ---: | ---: |
| Below 0.580 | 74,667 | +0.158690 |
| At least 0.580 | 4,849 | +4.855161 |
| Total | 79,516 | +5.013851 |

The upper group supplied 96.83% of the subset gain on 6.10% of its histories. The subset gain exceeds the full estimate. These descriptive figures cannot establish the share on the whole sample or the gain from changing only one weight in a new test.

The 67.03% upper share in [#5411](https://github.com/ivanbaluta/whales2human/blob/0e8440ec19fc9d89f8edc0940cee95f26dae138a/theories/current/both-weights.md) answered a different question. It measured the drop in mean squared error from averaging an existing pair of weights across training runs, using all eligible histories. Here the baseline is an averaged constant, the score is RMSE and the breakdown covers 32 blocks. Subtracting the two percentages would have no useful interpretation.

## Limits and next test

The intervals cover new test noise conditional on the original fitted values. The study compares two fixed rules at a shift of 0.45 and a true correlation of 0.5. It cannot establish that 0.580 is optimal. This [T-2648](../../discoveries/click-imprint.md) calibration test measured no click matches, caller assignments or listener behavior.

[An earlier test on 28 individual fits](https://github.com/ivanbaluta/whales2human/blob/cf8282de2abf5c8c44a35eb8a9d1b9c92d0e69ca/theories/current/upper-panel.md) kept the pooled weight below the cutoff. On new shared histories, keep the averaged constant below 0.580 and use the averaged upper weight from 0.580 up. Compare that rule with P and B on the same 30 exclusions. Can it retain at least 90% of the full gain? Test the paired difference between its gain and 0.9 times the full gain, with a positive full gain required.

## Checks and replay

The [source ledger](../../SOURCES.md) describes the simulated inputs. The plan and scoring code were committed before generating new histories. We reproduced all 30 B loss sums exactly on the first old #5411 block. On an old example, setting all three columns equal gave exact ties.

A separate implementation deleted each row explicitly, regenerated the 32 control blocks and directly centered each continuation before multiplying adjacent samples. It reproduced all counts and 1,920 block loss sums within 1e-12. The [group replay](../../experiments/noise-borrow/pool29_groups.py) used the same histories three times. It scored the original pair, then set one group at a time to the constant to make its contribution zero. Both contributions matched direct subtraction to the precision shown.

Using all 1,280 blocks, a second calculation divided differences of loss sums by the product of the eligible count and the sum of the two RMSEs. It reproduced all 248 score and interval entries to rounding, all 31 decisions and the result without the largest block. These independent checks used SciPy 1.15.3.

From the repository root with Python 3.12.10, NumPy 2.2.6 and `OPENBLAS_NUM_THREADS=1`, run

```sh
python3 -I experiments/noise-borrow/test_pool29.py
python3 -I experiments/noise-borrow/pool29.py
python3 -I experiments/noise-borrow/pool29_groups.py
python3 -I experiments/noise-borrow/pool29_plot.py
```

Expect four tests and [this summary](../../experiments/noise-borrow/pool29.txt) with a mean verdict of `switch`. The simulation uses eight workers. Add `--blocks PATH` to the second command to save 1,280 rows of counts and loss sums to a new file. The third command prints the two group counts and contributions on the 32 blocks only. The last redraws the figure from the checked-in summary, whose SHA-256 is `f2873a75ef3e001af98772094198fef9c8ab4e1b1714c2706dc3fbb94c73db06` with LF and final newline. Replay requires no pending PR or external recordings.
