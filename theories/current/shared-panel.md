# A shared test favored 29 of the 30 frozen switches

T-2648 · @ivanbaluta · [#5360](https://github.com/DenisSergeevitch/whales2human/pull/5360) · 31 December 2026 · synthetic calibration

[Plan](https://github.com/ivanbaluta/whales2human/blob/233cd749fa9048e49cd56d675863dee9f2c499cd/experiments/noise-borrow/same30-plan.md) · [Weights before testing](https://github.com/ivanbaluta/whales2human/blob/233cd749fa9048e49cd56d675863dee9f2c499cd/experiments/noise-borrow/same30-fit.txt) · [Scoring code](https://github.com/ivanbaluta/whales2human/blob/0e16fd74e2efeced7dae6ebd530756cf41f6e68c/experiments/noise-borrow/same30.py) · [Full results](../../experiments/noise-borrow/same30.txt) · [Checks and replay](#checks-and-replay)

**Mean RMSE fell by 0.00476% relative to the fitted constants.** The two earlier losses had different outcomes. Run 22 now favored the switch. Run 11 still had a small negative estimate, but its interval included zero. The average advantage held for these fixed weights and remains very small.

## Why give every switch the same noise?

[In #5351](https://github.com/ivanbaluta/whales2human/blob/51a25637929f933092463516d3e4a9516c93e5c9/theories/current/refit-runs.md) each training run produced a constant and a switch. We tested each pair on a different set of simulated histories. The switch won 28 times. It lost in runs 11 and 22. Both the training data and the test noise changed between runs, so we could not tell whether those losses would recur with the same weights.

Here we took the [30 fitted triples](https://github.com/ivanbaluta/whales2human/blob/61a16ddcbe032d37abad1de3b0d375dcf9f55116/experiments/noise-borrow/refits-fit.txt) unchanged and gave all of them one large new test set. All 30 switches and their 30 constants saw exactly the same observations. No weight was trained or selected on these data.

## What did each rule predict?

We used the [same simulation](https://github.com/ivanbaluta/whales2human/blob/3acee9e70dba78c8e3283e28a77d160ec057bece/experiments/noise-borrow/refits-plan.md) as before. We generated three independent Gaussian noise axes at 12.5 Hz with unit variance and lag-one correlation 0.5. Each history contained an older 30 seconds with a mean shift of 0.45 in root mean square (RMS) across axes, followed by 10 seconds without that shift.

To qualify, the difference between the older and more recent means had to point in directions more than 60 degrees apart when computed on first halves and second halves of the two segments. The [RMS gap](../../experiments/noise-borrow/rms.py) between the full segment means divided by their pooled residual RMS had to reach 0.475.

| Screen | Histories |
| --- | ---: |
| New candidates | 419,430,400 |
| Angle above 60 degrees | 32,926,687 |
| Eligible below 0.580 | 2,991,442 |
| Eligible at or above 0.580 | 197,811 |
| All eligible | 3,189,253 |

Each weight specifies the fraction of the background mean estimate supplied by the older 30 seconds. The recent 10 seconds supply the rest. Within each triple, C uses one constant. U uses the lower-group weight below a gap of [0.580](../../theories/current/gap-choice.md) and the upper-group weight at or above it. The history fixes these choices before the next four seconds.

From the final sample of each history we drew 64 independent four-second continuations, 204,112,192 in total. For each rule we subtracted its estimated background mean and [estimated lag-one correlation](../../experiments/noise-borrow/borrow.py). We averaged squared error against 0.5 over continuations within a history and then across histories before taking the square root. The [quadratic energy formula](../../experiments/noise-borrow/tune.py) lets all 60 methods share one set of coefficients per continuation.

## Results on shared histories

For each triple, gain is the root mean squared error (RMSE) of C minus that of U. A positive value favors the switch. The primary comparison is the arithmetic mean of the 30 paired gains. All differences and intervals below are in millionths of a correlation unit.

Mean RMSE across the fixed triples was **0.0718446664 for C** and **0.0718412441 for U**. Mean gain was **+3.422** with standard error 0.135 and a simultaneous interval of **[+2.997, +3.848]**. This clears the planned zero threshold. The relative improvement divides that gain by mean RMSE for C.

We omitted each of the 1,280 blocks in turn from **all 60 methods together** and recomputed the gains with the actual remaining history count. We used these paired omissions to estimate uncertainty by the jackknife. The approximate simultaneous 95% intervals cover the mean and all 30 individual gains with a Bonferroni correction. The multiplier is 3.160323 standard errors. An interval crossing or touching zero leaves that comparison unresolved.

![Paired gains and simultaneous intervals for all 30 runs](../../experiments/noise-borrow/same30.svg)

All but one individual interval lay above zero. None lay entirely below zero. The largest observed gain was +4.955 in run 4. The only observed cost was 0.656 in run 11. The [results table](../../experiments/noise-borrow/same30.txt) gives each comparison in unscaled units.

### The two earlier losses

[Earlier gain by run](https://github.com/ivanbaluta/whales2human/blob/51a25637929f933092463516d3e4a9516c93e5c9/experiments/noise-borrow/refits.txt) · [Current estimates, intervals and omission ranges](../../experiments/noise-borrow/same30.txt)

| Run | Earlier gain | Shared gain | Simultaneous interval | Decision here |
| --- | ---: | ---: | ---: | --- |
| 11 | -1.167 | -0.656 | [-1.537, +0.224] | Unresolved |
| 22 | -1.647 | +2.866 | [+2.142, +3.590] | Switch |

Run 11 put 12.487% on the older segment below the cutoff and 30.387% above or at it. Its constant used 14.180%. The observed loss was smaller than the 1.137 millionths used as the approximate 80% detection threshold in [planning](https://github.com/ivanbaluta/whales2human/blob/233cd749fa9048e49cd56d675863dee9f2c499cd/experiments/noise-borrow/same30-plan.md#what-could-this-study-detect). We cannot conclude that its switch hurts or that the two methods are equivalent.

Run 22 used 13.512% and 28.204% against a constant of 14.413%. Its sign reversed with the same weights. The new comparison shows which method did better on this sample. It does not establish why the previous test favored the constant.

### Sensitivity and limits

Each block contributed 2,362 to 2,661 eligible histories. Leaving one block out put the mean gain between +3.410 and +3.437. The largest change came from omitting the block starting at ID 3123546176. All 30 individual point estimates kept their signs in every omission. The negative sign for 11 under these small changes does not settle its wider uncertainty interval.

The 30 comparisons share test noise. Their signs are descriptive and cannot be used as 30 independent votes in the earlier binomial test. These intervals only measure test uncertainty for this fixed collection of fitted weights. They exclude uncertainty from fitting new weights or switching to another noise model.

One follow-up could isolate the two groups in runs 11 and 22 on fresh data. Change just the below-cutoff weight or just the upper weight from the corresponding constant. Report each group's contribution to the paired difference in squared errors on the full sample. This would test whether one part of the switch offsets the other.

This study concerns synthetic background calibration. It contains no new evidence about [click matching](../../discoveries/click-imprint.md), caller identity or listener behavior. [Sources and reuse](../../SOURCES.md).

## Checks and replay

The SHA-256 of the [input table](../../experiments/noise-borrow/same30-fit.txt) matched the original file in #5351 before scoring. We normalized checkout line endings to LF. The eight tests cover the fixed triples, boundary cases, equal and different predictions, direct centering, paired omissions and interval decisions. A pre-test review found that rounding could give a tiny positive standard error when all omissions were identical. We centered the differences from the first omission, added a regression test and verified that such a contrast stays unresolved.

We replayed the first test blocks of runs 1, 11 and 22 from #5351 separately. The group counts matched and both mean squared errors in each block agreed with the saved rows to within 7e-18. Those histories were excluded from this test.

An independent implementation used SciPy 1.15.3 filtering, direct centering and adjacent products for all 60 rules in the 32 specified blocks. It matched all counts, including 79,725 eligible histories, and all 1,920 loss sums within 8e-15. Recomputing the paired intervals from all 1,280 saved blocks reproduced all 31 decisions. A first comparison script read the wrong columns for the interval limits. We corrected that column mapping and checked all 248 printed values to within 5.1e-13. No score or decision rule changed.

From the repository root use Python 3.12.10, NumPy 2.2.6 and one BLAS thread. On Windows set `$env:OPENBLAS_NUM_THREADS="1"` in PowerShell and use the corresponding Python executable. The simulation uses eight workers.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/noise-borrow/test_same30.py
python3 -I experiments/noise-borrow/same30.py --blocks blocks.npy
python3 -I experiments/noise-borrow/same30_plot.py
```

Compare standard output with [same30.txt](../../experiments/noise-borrow/same30.txt). The simulator prints progress to standard error. The optional block file needs a fresh path. Omit `--blocks blocks.npy` for the summary alone. Each row holds the first ID, the angle count, the two eligible group counts and 30 sums of history losses for C followed by 30 for U. The [figure script](../../experiments/noise-borrow/same30_plot.py) reads the committed summary. No pending branch or prior simulation files are required.

SHA-256 values on Windows with UTF-8, LF and a final newline follow. Last digits can vary by numerical environment.

- Weights `6e57be7011be337a972d7175bebb8e796c2a07064dd5ac04108f3fc3f133c0e6`
- Summary `880b61f541c1ef13f5edb966ffa0cc34c6fda45a2f230d0a2b4ce5a6f7cf35cf`
