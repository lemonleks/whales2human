# Fitting the cutoff missed the 0.01% gain target against the constant

T-2648 · @ivanbaluta · [#5474](https://github.com/DenisSergeevitch/whales2human/pull/5474) · 1 January 2027 · synthetic calibration

[Plan](https://github.com/ivanbaluta/whales2human/blob/dcd130dfb96551347e301c262d5ba486ac4d97b6/experiments/noise-borrow/cut29-plan.md) · [Training code](https://github.com/ivanbaluta/whales2human/blob/c3024e42b322d57684e3f7d2bf6a7db844fb5b4f/experiments/noise-borrow/cut29.py) · [Frozen cutoff](https://github.com/ivanbaluta/whales2human/blob/ef2bc51f475ce9c08f14900a83e8234be140f0d1/experiments/noise-borrow/cut29-fit.txt) · [Test code](https://github.com/ivanbaluta/whales2human/blob/8cf4325f28e07ce8cd2e4f88aa3c4cbec5d2580a/experiments/noise-borrow/cut29.py) · [All test scores](../../experiments/noise-borrow/cut29.txt) · [Checks and replay](#checks-and-replay)

**The fitted rule reduced RMSE by 0.0334% against the upper weight. Against the constant its observed RMSE was 0.0013% higher.** The interval against the constant allows a small improvement or a small loss, but excludes the planned 0.01% reduction. Our prediction required that reduction against both choices and failed on this independent sample.

![Both the gain and the margin against the upper weight are positive. Against the constant, the gain interval crosses zero and the margin interval is negative.](../../experiments/noise-borrow/cut29.svg)

## Why fit a cutoff?

[In #5473](https://github.com/ivanbaluta/whales2human/blob/1b7bef8f32f077b90753a47c26dc5b89dd049ae9/theories/current/scale-choice.md) a scale cutoff of one reduced error against the upper weight. Its gain against the constant was -1.989 millionths of a correlation unit, with an interval of [-8.036, +4.058]. We asked whether the threshold had been in the wrong place. An alternative explanation was that searching the tails would pick up chance differences on the training sample.

We reused the simulation model, the range of observed gaps and the [30 original fits](https://github.com/ivanbaluta/whales2human/blob/61a16ddcbe032d37abad1de3b0d375dcf9f55116/experiments/noise-borrow/refits-fit.txt). **No previous test history entered training.** We generated independent samples for selection and evaluation. All candidate rules within a stage saw the same noise, training exclusions and continuation draws.

## What was available at the decision?

We generated 40 seconds of Gaussian noise on three independent axes sampled at 12.5 Hz. Each axis had variance one and lag-one correlation 0.5. The generator shifted the mean of the older 30 seconds by RMS 0.50. The decision used only the observed samples.

We took the difference between the older and recent means on each axis. The RMS of those three differences divided by S is the normalized gap, where S is the RMS of 1,500 residuals around the two segment means on each axis. We kept gaps from 0.60133 through 0.63386 and required the directions of change in the two halves to differ by over 60 degrees. Both screens use one history. There was no second shift or matching.

Each choice weights the older mean and gives the remaining weight to the recent 10 seconds. L was fitted across the original eligible training histories, B in the upper gap group. We omitted each of the 30 training runs in turn and averaged the remaining 29 weights. For example, excluding run 11 gives L = 14.772% and B = 22.405%. We left those weights fixed.

We drew 64 continuations of four seconds from the last sample of each eligible history. After subtracting the weighted mean, we estimated lag-one correlation from adjacent products. We averaged squared errors against 0.5 over continuations and histories, then took the square root. Each score averages the 30 resulting RMSEs. The training exclusions share test histories and most of their original training runs.

## One training decision

On 58,215 eligible training histories, we scored all 58,214 interior splits between distinct S values plus always L and always B. The switch uses L for S strictly below the cutoff and B at or above it. We minimized mean training RMSE. The 0.01% requirement applies only to the independent test.

| Training choice | Histories using L | Histories using B | Mean RMSE |
| --- | ---: | ---: | ---: |
| Always L | 58,215 | 0 | 0.071779355 |
| Always B | 0 | 58,215 | 0.071799431 |
| Fitted switch | 43,106 | 15,109 | 0.071774876 |
| Next best split | 43,107 | 15,108 | 0.071774884 |

The winning split saved 4.479 millionths against L in training. Its lead over the next split was only 0.0075 millionths. The boundary fell between S = 1.0114321685392305 (ID 12756781316) and S = 1.0114321727241748 (ID 12801259241). We used the second value as the [exact cutoff](https://github.com/ivanbaluta/whales2human/blob/ef2bc51f475ce9c08f14900a83e8234be140f0d1/experiments/noise-borrow/cut29-fit.txt) and froze it before generating any test histories. The precision records which choices we made. It does not establish a sharp physical boundary.

## Coverage

| Stage | Fit | Independent test |
| --- | ---: | ---: |
| ID range | 12666243136-12875958335 | 12875958336-13295388735 |
| Independent blocks | 640 | 1,280 |
| Candidates | 209,715,200 | 419,430,400 |
| Angle at most 60 degrees | 200,255,283 | 400,502,547 |
| Passed angle, gap below 0.60133 | 9,371,337 | 18,751,827 |
| Passed angle, gap above 0.63386 | 30,365 | 59,942 |
| Eligible histories | 58,215 | 116,084 |
| Four-second continuations | 3,725,760 | 7,429,376 |

All eligible histories supplied the full follow-up. The fitted rule used L in 74.54% of the test histories and B in 25.46%. Each side of the cutoff is shown descriptively below. The two overall comparisons use all 116,084 histories.

| Test population | Histories | RMSE with L | RMSE with B | RMSE with rule A |
| --- | ---: | ---: | ---: | ---: |
| All eligible | 116,084 | 0.071797294 | 0.071822159 | 0.071798193 |
| Below cutoff | 86,531 | 0.071798019 | 0.071830169 | 0.071798019 |
| At or above cutoff | 29,553 | 0.071795174 | 0.071798703 | 0.071798703 |

The only opportunity to improve on L was in those 29,553 histories. There B had slightly higher observed RMSE. Below the cutoff, using L helped compared with always using B.

## Did the rule clear the target?

Gain is the fixed weight's RMSE minus the fitted rule's RMSE. A positive gain favors the fitted rule. For each practical comparison we subtracted 0.01% of that fixed weight's RMSE from the gain. The target is a benchmark for this model, about a third of the difference between the two fixed choices in #5473. Its relevance to field recordings is unknown.

We formed approximate simultaneous 95% intervals over the four means using a paired jackknife. We omitted one whole test block at a time across all methods and exclusions, keeping the cutoff fixed. The Student t multiplier was 2.5012441662865204 with 1,279 degrees of freedom and a Bonferroni correction for four comparisons. Inference is conditional on the weights and fitted cutoff. The 30 exclusion scores in the [full table](../../experiments/noise-borrow/cut29.txt) are descriptive.

All values in the next table are millionths of a correlation unit. We required both margin intervals to lie entirely above zero. Either margin interval entirely below zero would refute the practical prediction.

| Test comparison | Estimate | SE | Simultaneous 95% interval |
| --- | ---: | ---: | ---: |
| Gain against L | -0.899 | 1.355 | [-4.288, +2.491] |
| Gain against B | +23.967 | 2.356 | [+18.075, +29.858] |
| Margin against L | -8.078 | 1.355 | [-11.468, -4.689] |
| Margin against B | +16.784 | 2.355 | [+10.893, +22.676] |

The gain against L changed from +4.479 on training histories to -0.899 on test histories. Even its upper test limit of +2.491 is well below the target of about 7.18. All 30 exclusion estimates against L were negative, ranging from -1.685 to -0.164. Against B they ranged from +21.071 to +27.040. These exclusions are dependent and the sign of the population gain against L remains open.

## Counterexamples and sensitivity

Each test block contributed 60 to 129 histories, with a median of 91. Omitting the largest block (first ID 13003425856) gave gains of -0.932 and +23.880 against L and B. The corresponding margins were -8.112 and +16.697. Across all block omissions the margin against L ranged from -8.203 to -7.947. The margin against B ranged from +16.575 to +17.001.

Scored separately, A beat L in 637 blocks and lost in 643. It beat B in 796 and lost in 484. It beat both in 397 and lost to both in 244. These are descriptive wins by sign. The most extreme gains in each comparison include examples that go against the overall pattern.

| First ID | Histories | Gain against L | Gain against B |
| --- | ---: | ---: | ---: |
| 13169231936 | 89 | -171.560 | +31.942 |
| 13261310016 | 75 | +190.130 | -57.131 |
| 12927731776 | 71 | -75.852 | -294.994 |
| 13226575936 | 91 | -13.167 | +299.010 |

## Limits and stopping decision

The test covered just 0.0277% of candidates in one narrow gap range, with stationary Gaussian noise, a single mean shift and a fixed sensor scale. We retain the constant for this setting. We will not use the test results to choose another threshold. These data cannot establish equivalence between the methods, rule out other predictors or tell us whether calibration helps with a recording. No acoustic observations, caller identities or listener outcomes entered this [click matching](../../discoveries/click-imprint.md) simulation.

The next useful question concerns the acoustic signal itself. Before applying a calibration rule to a recording, establish whether the candidate peaks carry reproducible timing information against a simple amplitude baseline on the same audio.

## Checks and replay

We committed the [plan](https://github.com/ivanbaluta/whales2human/blob/dcd130dfb96551347e301c262d5ba486ac4d97b6/experiments/noise-borrow/cut29-plan.md) before generating training data. The [candidate search](https://github.com/ivanbaluta/whales2human/blob/c3024e42b322d57684e3f7d2bf6a7db844fb5b4f/experiments/noise-borrow/cut29.py), [locked fit](https://github.com/ivanbaluta/whales2human/blob/ef2bc51f475ce9c08f14900a83e8234be140f0d1/experiments/noise-borrow/cut29-fit.txt) and [test implementation](https://github.com/ivanbaluta/whales2human/blob/8cf4325f28e07ce8cd2e4f88aa3c4cbec5d2580a/experiments/noise-borrow/cut29.py) were separate commits. The [source ledger](../../SOURCES.md) lists the earlier methods. The training table from #5351 has SHA-256 `6e57be7011be337a972d7175bebb8e796c2a07064dd5ac04108f3fc3f133c0e6` after normalizing line endings to LF, including the final newline.

A second search accumulated differences from the all-B loss. It found the same winning boundary and runner-up. Direct scoring reproduced the winning RMSE. Independently reconstructing every twentieth training block and every fortieth test block from index zero gave exact count and ID matches in 32 blocks per stage. We checked S and all 60 losses per history with explicit training row deletion and direct adjacent products. Across 2,909 training and 2,888 test histories, maximum absolute differences were below 1.2e-15 for S and 1.4e-17 for the 347,820 individual losses. We independently recomputed the held-out scores, block omissions and all four interval decisions.

Run from the repository root with Python 3.12.10, NumPy 2.2.6 and `OPENBLAS_NUM_THREADS=1`. The simulation uses up to eight workers.

```sh
python3 -I experiments/noise-borrow/test_cut29.py
python3 -I experiments/noise-borrow/cut29.py fit
python3 -I experiments/noise-borrow/cut29.py test
python3 -I experiments/noise-borrow/cut29_plot.py
```

Compare the fit output to [cut29-fit.txt](../../experiments/noise-borrow/cut29-fit.txt). Expect `cutoff 0x1.02ed3807f8f95p+0`. Test mode verifies the committed fit digest before drawing the independent sample. Compare its standard output to [cut29.txt](../../experiments/noise-borrow/cut29.txt). Progress goes to standard error. The figure reads that test table.

For a local audit add `--save PREFIX` to either simulation command with a different unused prefix per stage. `PREFIX.npy` holds the ID, S and 60 squared losses per history, L then B in training exclusion order. `PREFIX-counts.npy` holds the first ID and counts passing the angle, below the range, above it and eligible in each block.

Expected final lines are `raw comparison unresolved` and `practical prediction failed`. SHA-256 values below use LF endings and the final newline.

- Fit output (9 lines) `c42c949935226b3448fa3d9b8c05c693cc92431449eec4f74b5f5a9a3df77ac3`
- Test output (52 lines) `bc0b7eee0edfa4ad80b5028e870c793f08003cf6d3e4e2d5bdc8204263274695`
