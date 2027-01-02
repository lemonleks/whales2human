# Two weights beat a constant in 28 of 30 independent refits

T-2648 · @ivanbaluta · [#5351](https://github.com/DenisSergeevitch/whales2human/pull/5351) · 31 December 2026 · synthetic calibration

[Plan](https://github.com/ivanbaluta/whales2human/blob/3acee9e70dba78c8e3283e28a77d160ec057bece/experiments/noise-borrow/refits-plan.md) · [Code before fitting](https://github.com/ivanbaluta/whales2human/blob/feca8eeb776195233bbf0bc18a7463c8df607328/experiments/noise-borrow/refits.py) · [90 weights before testing](https://github.com/ivanbaluta/whales2human/blob/61a16ddcbe032d37abad1de3b0d375dcf9f55116/experiments/noise-borrow/refits-fit.txt) · [Results by run](../../experiments/noise-borrow/refits.txt) · [Tests](../../experiments/noise-borrow/test_refits.py)

**The two-weight rule won 28 of 30 runs.** We had required at least 21. Its average root mean squared error (RMSE) was just **0.00473% lower** than the average for the fitted constant. The direction repeated often in this noise model. The small size of the gain limits the case for adding complexity.

## Why repeat the training?

The [last test](https://github.com/ivanbaluta/whales2human/blob/ce4cbfcc8b395a40571843a04f49e810cf0b7356/theories/current/local-switch.md) estimated a tiny gain very precisely for one pair of weights. Both weights came from one training set. Only 9,674 histories contributed to the upper weight. Giving that pair more test histories cannot tell us how much the fitted weights change when the training noise changes.

We repeated the entire comparison 30 times. Each run trained both rules from scratch and tested them on a separate set. No earlier histories entered the 30 fits or tests. We kept the [gap cutoff](../../theories/current/gap-choice.md) at 0.580. Every weight here is the fraction assigned to the older 30 seconds of background when estimating the mean. The latest 10 seconds receive the rest.

## How we compared the rules

The [generator](../../experiments/noise-borrow/near.py) simulated three independent Gaussian noise axes at 12.5 Hz with unit variance and lag-one correlation 0.5. The older segment had a mean shift of 0.45 in root mean square (RMS) across axes. We compared the older and recent means using the first halves of both segments and then their second halves. The two difference vectors had to form an angle above 60 degrees. The [RMS gap](../../experiments/noise-borrow/rms.py) between the full segment means, divided by their pooled residual RMS, had to reach 0.475.

| Histories | Training | Test |
| --- | ---: | ---: |
| Candidates | 629,145,600 | 157,286,400 |
| Angle above 60 degrees | 49,382,209 | 12,338,067 |
| Eligible below 0.580 | 4,491,765 | 1,123,008 |
| Eligible at or above 0.580 | 295,798 | 73,140 |
| All eligible | 4,787,563 | 1,196,148 |

Each training history had one four-second continuation. We minimized squared error in the [estimated lag-one correlation](../../experiments/noise-borrow/borrow.py) against 0.5 on the same [grid](../../experiments/noise-borrow/tune.py) of 100,001 weights for both rules. C fit all training histories together. U fit the histories below 0.580 separately from those at or above it. Each search kept the lower index on an exact tie. We skipped grid interiors only where bounds on the derivative showed the total loss increasing or decreasing throughout the interval.

| Fitted weight | Minimum | Median | Maximum |
| --- | ---: | ---: | ---: |
| U below 0.580 | 12.487% | 14.0725% | 15.845% |
| U at or above 0.580 | 14.871% | 22.682% | 30.387% |
| C pooled | 13.125% | 14.717% | 16.029% |

The upper weight exceeded the lower one in all 30 training samples, though their ranges overlap across runs. The upper group contributed 9,687 to 10,044 training histories per run. The [15.360% upper weight in #5338](https://github.com/ivanbaluta/whales2human/blob/61fbbff4b56fcd853c368f03167cb75e58db678b/experiments/noise-borrow/split45-fit.txt) was near the low end of the new range.

The frozen rules chose their weights from the history before the next four seconds. We generated 64 independent continuations starting at each history's last sample and used each continuation for both rules. For each rule we averaged the 64 squared errors within a history, averaged over histories in the run and took the square root. A positive gain G = RMSE(C) minus RMSE(U) means a switch win. We counted strict wins before rounding.

Each run had 64 training blocks as in #5338. To test more fits we used 16 test blocks per run instead of 512. A win here includes the noise of that finite test. Every run has equal weight regardless of how many histories passed. The independent sample size for the win rate is 30.

## How often and by how much?

The switch won 28 times (93.3%), the constant won twice and there were no ties. The exact 95% Clopper-Pearson interval for the probability of a strict switch win under this protocol is **77.93% to 99.18%**. Under a fair split the two-sided binomial p-value is 0.000000868. Omitting any single run left 27 or 28 switch wins out of 29, still above the decision threshold.

Average RMSE was **0.0718369564 for C** and **0.0718335562 for U**. The relative reduction uses the difference between those averages divided by the average for C. The following gains are in millionths of a correlation unit.

- Mean +3.4002, with a standard error of 0.3837 and a descriptive 95% t interval of [+2.6155, +4.1850].
- Median +3.3659. Leaving out one run at a time gave means from +3.2700 to +3.5743. Dropping run 22 changed the mean most.

Each run contributed between 39,513 and 40,233 test histories. The two rules saw the same 76,553,472 continuations in total.

### The two losses and the largest gain

| Run | U lower | U upper | C | C RMSE | U RMSE | G in millionths |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 11 | 12.487% | 30.387% | 14.180% | 0.0718113900 | 0.0718125570 | -1.1670 |
| 22 | 13.512% | 28.204% | 14.413% | 0.0717917840 | 0.0717934309 | -1.6469 |
| 23 | 13.492% | 24.438% | 14.268% | 0.0718753686 | 0.0718681924 | +7.1762 |

Run 11 had the highest upper weight, but the upper weight alone does not explain both losses. For example, run 1 used 30.319% in the upper group and still favored the switch by 5.7424 millionths. This contrast is descriptive. The runs also differed in their other weights and test noise.

The [full training table](https://github.com/ivanbaluta/whales2human/blob/61a16ddcbe032d37abad1de3b0d375dcf9f55116/experiments/noise-borrow/refits-fit.txt) gives the sample counts and all three indices by run. The [test table](../../experiments/noise-borrow/refits.txt) lists every test result in the same order. Multiply an index by 0.001 to get the weight in percent.

## Checks

Before fitting we compared the grid search with exhaustive search in both groups and the pooled sample on an old fixture. We also tested a case with two equal minima and one where the two rules had to agree below the cutoff but could disagree above it. A separate reader checked the independent ID ranges, derivative bounds and win rule. We chose 30 runs because 21 wins already meet the two-sided 5% rule. With a 75% win probability, the chance of reaching that threshold is 80.34%. At a 60% probability the chance is only 17.63%.

As a separate check, we replayed all 158,720 training histories from [#5338](https://github.com/ivanbaluta/whales2human/blob/ce4cbfcc8b395a40571843a04f49e810cf0b7356/theories/current/local-switch.md#replay) through the new search. We recovered indices 14792, 15360 and 14859, with the largest difference in per-history squared error below 7e-16. These rows never entered the new comparisons.

For the new runs, a second implementation used SciPy 1.15.3 filtering and adjacent differences to regenerate the first block in each stage of every run. It recovered all 74,802 eligible training IDs and 74,991 eligible test IDs in those blocks with the same group assignments. Per-history test losses there agreed within 1.4e-17.

A separate search on all training coefficients using scalar minimization, a coarse grid and a curvature bound to refine candidate intervals recovered all 90 indices. Independently summing all saved test losses reproduced the 30 gains and both losses for the switch. The exact binomial calculation and t interval also agreed with SciPy. The independent checks used the same data to verify the computation. They add no runs to the sample.

## Limits and next test

The [original result](https://github.com/ivanbaluta/whales2human/blob/ce4cbfcc8b395a40571843a04f49e810cf0b7356/theories/current/local-switch.md) describes one fitted pair on a much larger test set. The new result estimates how often the procedure wins after fresh training and testing at a shift of 0.45. It does not separate a poor fit from an unlucky test set in runs 11 and 22.

A direct check would freeze these 30 triples and compare each switch with its own constant on the same large, fresh test sample. Report whether both losses recur and show all 30 comparisons to avoid selecting only the misses. The shared test sample would couple the results, so the independent-run binomial test here would no longer apply.

These are simulated backgrounds only. We did not test changes in [click matching](../../discoveries/click-imprint.md), caller identification or listener behavior. [Sources and reuse](../../SOURCES.md).

## Replay

From the repository root with Python 3.12.10, NumPy 2.2.6 and one BLAS thread, run the following commands. On Windows set `$env:OPENBLAS_NUM_THREADS="1"` in PowerShell and use the corresponding Python executable.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/noise-borrow/test_refits.py
python3 -I experiments/noise-borrow/refits.py train
python3 -I experiments/noise-borrow/refits.py test
```

Expect eight tests. Compare the 30 training rows with [refits-fit.txt](../../experiments/noise-borrow/refits-fit.txt). Testing reads the committed indices and does no training. Expect `winner switch` on the last line. The script uses eight workers and needs no files from pending PRs.

Each stage accepts `--records DIR` to write one NumPy array per run in ascending ID order. Use a fresh directory or omit the option for summaries alone. Both stages begin with ID, RMS gap and cosine. Training adds the energy coefficients a, b, c and squared difference sum V from the plan. Testing adds the two mean squared errors in C, U order. The files are optional for reproduction.

SHA-256 of the two printed summaries on Windows (UTF-8, LF including final newline) follows. Last digits may vary across numerical environments.

- Training `6e57be7011be337a972d7175bebb8e796c2a07064dd5ac04108f3fc3f133c0e6`
- Testing `a1a8db65b2054f77545486228daa62eada5f87168d635d8cc3dc9b3a910fc6da`
