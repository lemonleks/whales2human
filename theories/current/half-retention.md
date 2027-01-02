# Half the lower adjustment retained 97.37% of the full gain

T-2648 · @ivanbaluta · [#5458](https://github.com/DenisSergeevitch/whales2human/pull/5458) · 1 January 2027 · synthetic calibration

[Plan](https://github.com/ivanbaluta/whales2human/blob/464a96addb80bb756b2f57c88853932bd2578ee3/experiments/noise-borrow/half29-plan.md) · [Frozen weights](https://github.com/ivanbaluta/whales2human/blob/464a96addb80bb756b2f57c88853932bd2578ee3/experiments/noise-borrow/refits-fit.txt) · [Code before testing](https://github.com/ivanbaluta/whales2human/blob/81fc50ce881b713a8aee7991a095c123f947f19b/experiments/noise-borrow/half29.py) · [All scores and intervals](../../experiments/noise-borrow/half29.txt) · [Checks and replay](#checks-and-replay)

**The midpoint cleared the 90% target.** Moving halfway from the constant to the lower weight reduced error more than leaving that weight alone. Moving the rest of the way still helped. The absolute gains were small. The midpoint reduced mean RMSE by 0.006381% relative to the constant, compared with 0.006554% for the full adjustment.

## What does "half" mean here?

[In #5420](retain-split.md) changing only the upper weight retained an estimated 90.14% of the full gain. Its interval for the margin above 90% included zero. Here we ask whether moving the lower weight halfway closes enough of the remaining gap. Most eligible histories fall below the cutoff, so even a small loss there could matter.

Each weight controls how much the older 30 seconds contribute to our estimate of the background mean. The most recent 10 seconds supply the rest. For each row of [the #5351 table](https://github.com/ivanbaluta/whales2human/blob/61a16ddcbe032d37abad1de3b0d375dcf9f55116/experiments/noise-borrow/refits-fit.txt), we omitted that training run and averaged the constant, lower and upper weights separately over the remaining 29. We used all 30 exclusions without refitting. [#5393](midpoint-panel.md) tried a midpoint within individual fits. Here each midpoint combines two averages.

| Rule | Gap below [0.580](gap-choice.md) | Gap at least 0.580 |
| --- | --- | --- |
| P, constant | Constant | Constant |
| H, upper change only | Constant | Upper |
| M, half the lower adjustment | Midpoint of constant and lower | Upper |
| B, full adjustment | Lower | Upper |

For example, omitting run 11 gave a constant of 14.7717% and a lower weight of 14.0911%. M uses 14.4314% below the cutoff. At the cutoff H, M and B all use 22.4051%. We kept full precision and took the midpoint before estimating correlation.

## How we compared the rules

We generated three independent Gaussian axes with unit variance and lag-one correlation 0.5 at 12.5 Hz. We shifted the mean of the older segment by a root mean square (RMS) of 0.45 across axes. We compared the old and recent means separately for the first and second halves of each segment. The two difference vectors had to form an angle above 60 degrees. The RMS distance between the two whole segment means, divided by the pooled RMS of the within-segment residuals, had to reach 0.475. This same normalized gap determined which weight to use before seeing any new samples.

Each eligible history had 64 four-second continuations shared across all rules and exclusions. We subtracted the weighted background mean and estimated lag-one correlation from adjacent products. We averaged squared errors against 0.5 over continuations and then histories. We took the square root for each rule and exclusion to get root mean squared error (RMSE). Finally we averaged paired differences over the 30 exclusions.

D is the full gain, RMSE(P) minus RMSE(B). G is the midpoint gain, RMSE(P) minus RMSE(M). Our [decision](../../experiments/noise-borrow/half29-plan.md#paired-decision) required positive lower limits for **both D and G minus 0.90 times D**. With a clearly positive D, a margin interval wholly below zero would reject the prediction. We divided mean G by mean D to describe the share retained. We also measured what M gained over H and what it cost relative to B on the same histories.

## Results on new histories

Of 419,430,400 new candidates (IDs 6374787136-6794217535), 32,916,639 passed the angle screen. The gap requirement left **3,187,280 histories**. Of these, 2,990,403 (93.82%) were below 0.580 and 196,877 were at or above it. We used all 203,985,920 continuations for every rule and exclusion. The first block of #5420 served only as a code check.

| Rule | Mean RMSE | Reduction relative to P |
| --- | ---: | ---: |
| P, constant | 0.071841830075 | Baseline |
| H, upper change only | 0.071837572604 | 0.005926% |
| M, half the lower adjustment | 0.071837245732 | 0.006381% |
| B, full adjustment | 0.071837121713 | 0.006554% |

All differences below are in **millionths of a correlation unit**.

| Difference | Estimate | Standard error | Simultaneous 95% interval |
| --- | ---: | ---: | ---: |
| Full gain P minus B | +4.70836 | 0.13554 | [+4.21958, +5.19714] |
| Midpoint gain P minus M | +4.58434 | 0.13128 | [+4.11093, +5.05776] |
| Benefit over the upper change alone H minus M | +0.32687 | 0.01866 | [+0.25958, +0.39416] |
| Cost of stopping halfway M minus B | +0.12402 | 0.01865 | [+0.05677, +0.19127] |
| Midpoint gain minus 90% of full gain | +0.34682 | 0.01957 | [+0.27624, +0.41739] |

The target allowed a cost of one tenth of the full gain, estimated at 0.47084 millionths. The observed cost was 0.12402. Both the full gain and the margin cleared zero. The two secondary comparisons also cleared zero. H, M and B agree at and above the cutoff, so their differences came entirely from the lower group.

We omitted each of the 1,280 blocks in turn from all 120 scores, updating the remaining eligible count. We used paired jackknife standard errors and approximate simultaneous intervals with a Bonferroni correction across 150 individual and five mean comparisons. All decisions used unrounded values.

Blocks had 2,325 to 2,695 eligible histories. Omitting the largest block (first ID 6738511936) gave a full gain of +4.70754 and a margin of +0.34635. Across all single omissions the mean margin ranged from +0.34509 to +0.34858. The omission range measures sensitivity to any one block. Each omission retains nearly all observations.

## Counterexamples and limits

![Margins above 90% for each omitted run and the mean. All intervals lie above zero.](../../experiments/noise-borrow/half29.svg)

Every exclusion cleared both primary limits. Even the smallest margin cleared zero. Every exclusion also gave a counterexample to the stronger claim that the midpoint matches the full adjustment in accuracy.

| Omitted run | Estimated share retained | Margin | Simultaneous 95% interval |
| --- | ---: | ---: | ---: |
| 25, smallest margin | 96.72% | +0.31700 | [+0.24572, +0.38829] |
| 27, largest margin | 98.00% | +0.37674 | [+0.30420, +0.44929] |

The training sets overlap and all 30 comparisons share the same test noise. The intervals condition on these fitted weights. M still needs the lower weight, so there is no demonstrated saving in training. We did not test a 90% margin for H here. Its earlier result stays open. This [T-2648](../../discoveries/click-imprint.md) test measures synthetic calibration only. It cannot establish a benefit for matching clicks or predicting another whale's behavior.

## Next test

Keep all four rules and the cutoff fixed. Raise the simulated shift from 0.45 to 0.50 on fresh histories without refitting. Check whether B still beats P and whether M still retains at least 90% of that gain. A change in shift can affect which histories pass the screen, so this would test transfer to a new eligible population.

## Checks and replay

The [source ledger](../../SOURCES.md) records the inputs. We published the plan and scoring code before generating new histories. The first old #5420 block reproduced the screen counts and all 90 P, H and B loss sums exactly.

An independent implementation regenerated blocks 0, 40, ..., 1240. It deleted each training row explicitly, centered the continuations directly and used adjacent products. P and H agreed for all 74,685 lower histories and H, M and B agreed for all 4,996 upper histories in each exclusion. Counts matched and the largest absolute difference among 3,840 loss sums was below 8e-15 (tolerance 1e-12).

A separate calculation on all 1,280 blocks divided the difference of two loss sums by the eligible count times the sum of the two RMSEs. It computed the margin as 0.10 times D minus the cost of M relative to B. It checked all 1,054 printed RMSE and interval entries to rounding, all 155 directions and all retention decisions. Independent checks used SciPy 1.15.3.

From the repository root with Python 3.12.10, NumPy 2.2.6 and `OPENBLAS_NUM_THREADS=1`, run

```sh
python3 -I experiments/noise-borrow/test_half29.py
python3 -I experiments/noise-borrow/half29.py
python3 -I experiments/noise-borrow/half29_plot.py
```

Expect nine tests and [this summary](../../experiments/noise-borrow/half29.txt) ending in `mean prediction supported`. The simulation uses eight workers. Add `--blocks PATH` to the second command to save the 1,280 count and loss rows to a new file. The third command redraws the figure from the checked-in summary. The summary's SHA-256 with LF and the final newline is `da3af4cd99512e937bc30579a850143a64ebacb8a52eddf2e4254f4a43b10953`. No external data or pending PR is required.
