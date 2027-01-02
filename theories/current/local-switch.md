# Two weights fitted at 0.45 slightly reduced error against one constant

T-2648 · @ivanbaluta · [#5338](https://github.com/DenisSergeevitch/whales2human/pull/5338) · 31 December 2026 · synthetic calibration

[Plan](https://github.com/ivanbaluta/whales2human/blob/be8681e1731f3b87db849ea31cca8155368863a9/experiments/noise-borrow/split45-plan.md) · [Code before fitting](https://github.com/ivanbaluta/whales2human/blob/c0af43a0e48b9de675984652d673450d09b19d10/experiments/noise-borrow/split45.py) · [Weights before the test](https://github.com/ivanbaluta/whales2human/blob/61fbbff4b56fcd853c368f03167cb75e58db678b/experiments/noise-borrow/split45-fit.txt) · [Test summary](../../experiments/noise-borrow/split45.txt) · [Tests](../../experiments/noise-borrow/test_split45.py)

**The two weights lowered root mean squared error (RMSE) by 0.000885% on 1,276,262 new eligible histories.** The paired interval was above zero, but the reduction was less than one millionth of a correlation unit. The largest observed difference was in the 6.17% of histories at or above the cutoff.

## Why fit both sides?

[In #5336](https://github.com/ivanbaluta/whales2human/blob/61c9747ed02aac8da0ec874d1bbc16f2c167d064/theories/failed/local-constant.md), a constant trained at a shift of 0.45 beat a switch whose weights came from 0.50. Only the constant had training at the test shift. Here both methods used exactly the same 158,720 histories and the same continuations at 0.45. We kept the [cutoff of 0.580](../../theories/current/gap-choice.md) fixed. If it separates histories that need different weights, two fits could help. The smaller training group could also give a noisy estimate.

Each rule estimates the background mean before the next four seconds. It assigns weight w to the older 30 seconds and 1-w to the recent 10 seconds. The constant C uses [14.859%](https://github.com/ivanbaluta/whales2human/blob/a4ae7128eb59d9b78a8652527f8b191676d3a680/experiments/noise-borrow/local-fit.txt) everywhere. The switch U uses the fitted weight for its side of the current root mean square (RMS) gap.

## How we reproduced the training sample

We used the [#5336 streams](https://github.com/ivanbaluta/whales2human/blob/0fd1d0a7ea7b744242e641bf6241ef5e91b4e06e/experiments/noise-borrow/local-plan.md) with IDs 1876396096-1897367615 and one continuation per eligible history. The [conditional generator](../../experiments/noise-borrow/near.py) simulates three independent Gaussian axes with unit variance and lag-one correlation 0.5, sampled at 12.5 Hz. The older segment has a mean shift with RMS magnitude 0.45 across axes.

We compared the older and recent means in the first halves of both segments and again in their second halves. For this screen only we omitted the middle sample of each segment. We drew the two mean differences first and required an angle above 60 degrees between the shifted vectors. For survivors we reconstructed the rest of the history conditionally and shifted the older segment. The [current gap](../../experiments/noise-borrow/rms.py) divides the RMS difference between the full segment means by the pooled RMS of residuals around them. We kept gaps of at least 0.475. These screens also applied to the new test histories.

We verified the [original table checksum](https://github.com/ivanbaluta/whales2human/blob/61c9747ed02aac8da0ec874d1bbc16f2c167d064/theories/failed/local-constant.md#replay). All eligible IDs and cutoff decisions matched. We reproduced gaps, cosines and per-history squared errors for the constant and the earlier switch to within 1e-12. The training comparison used no previous test IDs. The new test used IDs 2065139776-2232911935.

| Screen | Training | Test |
| --- | ---: | ---: |
| Candidates | 20,971,520 | 167,772,160 |
| Angle above 60 degrees | 1,643,976 | 13,164,567 |
| Gap at least 0.475 | 158,720 | 1,276,262 |

## What we learned on those histories

We minimized the sum of squared errors against the true correlation of 0.5 for each group separately. The [#5326 grid](../../experiments/noise-borrow/tune.py) covers 100,001 weights from 0 to 1 in steps of 0.00001. The lower weight wins an exact tie. Subtracting a mean leaves adjacent differences unchanged, and the denominator of the correlation estimate is quadratic in w. We checked this fast calculation against direct centering at the original weights.

| Training group | Histories | Fitted weight | Constant RMSE | Fitted RMSE |
| --- | ---: | ---: | ---: | ---: |
| Below 0.580 | 149,046 | 14.792% | 0.071907665 | 0.071907661 |
| At or above 0.580 | 9,674 | 15.360% | 0.071019464 | 0.071019054 |
| All eligible | 158,720 | By gap | 0.071853843 | 0.071853815 |

Adding the two loss curves before minimizing recovered 14.859%. This gives every history equal weight even though the groups differ in size. The constant was available in both searches, so a training improvement was possible by construction. The difference in training RMSE was only 0.000000028. [The neighboring grid scores](https://github.com/ivanbaluta/whales2human/blob/61fbbff4b56fcd853c368f03167cb75e58db678b/experiments/noise-borrow/split45-fit.txt) are nearly tied. The three decimal places in the percentages specify replay settings and say little about precision across training samples.

A second implementation recovered all three grid choices independently. We published the two indices before generating the test histories. Neither the weights nor the cutoff changed after fitting.

## Did the switch help on new histories?

Before observing the next four seconds, both methods chose their weight from the current history. We simulated 64 independent continuations per eligible history, each starting from the same final sample. Both methods saw the same 81,680,768 continuations. We subtracted the weighted mean, [estimated lag-one correlation](../../experiments/noise-borrow/borrow.py) from adjacent samples and squared the error against 0.5. We averaged over continuations within each history and over histories before taking the root. Each history supplied one independent row.

| Current gap | Histories | C RMSE | U RMSE |
| --- | ---: | ---: | ---: |
| All eligible | 1,276,262 | 0.07184576411 | 0.07184512839 |
| Below 0.580 | 1,197,479 | 0.07184658865 | 0.07184648909 |
| At least 0.580 | 78,783 | 0.07183323012 | 0.07182444291 |

The only decision was whether RMSE(C) minus RMSE(U) cleared zero. In millionths of a correlation unit, the gain was **+0.63572**, with a paired standard error of 0.01470 and a 95% interval of **[+0.60691, +0.66452]**. This supports U under the [planned rule](https://github.com/ivanbaluta/whales2human/blob/be8681e1731f3b87db849ea31cca8155368863a9/experiments/noise-borrow/split45-plan.md). As a numerical check, dividing the mean paired difference of squared errors by the sum of the two RMSEs reproduced the gain within 1e-15.

The gain was smaller than the two detectable differences used in planning. Those calculations used the variability of earlier contrasts. The new weights were much closer to the constant, and the observed standard error of the paired difference was much smaller than either planning value.

The observed gain was about 0.100 millionths below the cutoff and 8.787 millionths at or above it. These are descriptive group results. Overall RMSE pools squared errors before taking the root.

## Counterexamples and sensitivity

The switch won on 652,301 histories and lost on 623,961, with no ties. Each comparison uses one mean squared error (MSE) per history across 64 continuations. These examples show the largest saving and the largest cost of using the switch.

| Extreme for U | ID | Gap | C MSE | U MSE | C minus U |
| --- | ---: | ---: | ---: | ---: | ---: |
| Largest saving | 2110416577 | 0.69287 | 0.0069734292 | 0.0068974167 | +0.0000760126 |
| Largest cost | 2068475659 | 0.61691 | 0.0056977153 | 0.0057350767 | -0.0000373614 |

Each block contained 2,357 to 2,687 eligible histories. In the same millionths of a correlation unit, the gain ranged from +0.63295 to +0.63720 across all 512 single-block omissions. The most influential block started at ID 2129365056. Resampling whole blocks with replacement 20,000 times gave a percentile interval of [+0.60833, +0.66327]. Every draw used its actual count of eligible histories and the same frozen weights.

## What remains open?

The [earlier comparison](https://github.com/ivanbaluta/whales2human/blob/61c9747ed02aac8da0ec874d1bbc16f2c167d064/theories/failed/local-constant.md) stands. It tested a different switch, using 7.806% and 21.013%. Here both rules had training at the same shift. The new interval measures test uncertainty for this particular fitted pair. It does not tell us how often another training set would produce a useful pair. The upper weight came from only 9,674 histories with one continuation each.

A direct next test would repeat the complete fit on several independent training samples, including the pooled constant each time. Compare each pair with its own constant on separate new test histories and use the independent training runs to assess variability across fits. These simulations tested background calibration only. No [click matches](../../discoveries/click-imprint.md), caller assignments or listener responses were evaluated.

## Replay

Use Python 3.12.10, NumPy 2.2.6 and one BLAS thread from the repository root. On Windows set `$env:OPENBLAS_NUM_THREADS="1"` in PowerShell and use the corresponding Python executable. The two stages use four processes each.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/noise-borrow/test_split45.py
python3 -I experiments/noise-borrow/split45.py train --records train.txt
python3 -I experiments/noise-borrow/split45.py test --records test.txt
python3 -I -c "from pathlib import Path; import hashlib; print([hashlib.sha256(Path(f).read_bytes()).hexdigest() for f in ('train.txt','test.txt')])"
```

Expect seven tests. Compare the training output with [split45-fit.txt](../../experiments/noise-borrow/split45-fit.txt). Its first lines are `grid_indices 14792 15360` and `pooled 14859`. Testing reads the two committed indices and never fits weights. Its [summary](../../experiments/noise-borrow/split45.txt) ends in `winner switch`.

The estimates require no files from pending PRs. To repeat the additional check against the previous table, regenerate the original training records using the [#5336 replay](https://github.com/ivanbaluta/whales2human/blob/61c9747ed02aac8da0ec874d1bbc16f2c167d064/theories/failed/local-constant.md#replay) in that revision. Append `--reference PATH` to the training command here with the path to that original file. The new train.txt contains the new switch losses and is a different file.

Use new filenames or omit the `--records` options for summaries alone. Each table contains ID, gap, cosine and mean squared errors for C and U. Decisions precede rounding. SHA-256 values on Windows with UTF-8, header, 15 decimals and LF including the final newline were as follows.

- Training, 158,720 rows, `fe0ecd21ff5066f585afd1b62cb2bc5e437aeb8a771c55d3d963f0996cc8f217`
- Test, 1,276,262 rows, `72363bc247a88dc2e144fb705dae774606a7fca6f6e23af0c50bfb7cdd444145`

Last digits may vary by numerical environment. We also checked that all IDs remained in order, including 650,436 above 2147483647. An independent implementation using SciPy 1.15.3 filtering and adjacent differences recovered the same eligible IDs and decisions. Recomputing from the saved test rows matched the independent estimates, interval, 512 omissions and 20,000 resamples within 1e-15. [Sources and reuse](../../SOURCES.md).
