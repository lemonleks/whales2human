# Changing only the upper weight kept at least 90% of the gain

T-2648 · @ivanbaluta · [#5333](https://github.com/DenisSergeevitch/whales2human/pull/5333) · 31 December 2026 · synthetic calibration

[Plan](https://github.com/ivanbaluta/whales2human/blob/2f080b6d426cb77abf0b645622c8d185da360906/experiments/noise-borrow/upper-plan.md) · [Code before new draws](https://github.com/ivanbaluta/whales2human/blob/0cab52cf4075c3f11660f42f4b3988280ca3fbe0/experiments/noise-borrow/upper.py) · [Summary](../../experiments/noise-borrow/upper.txt) · [Tests](../../experiments/noise-borrow/test_upper.py)

**Changing the weight in just 9.47% of eligible histories reduced the error of the constant rule by 0.0121%.** This cleared the planned 90% retention target. The gain was small in absolute terms.

## Why change only one weight?

In [#5331](https://github.com/ivanbaluta/whales2human/blob/efc1ebbf0851b812c2f75738734304c3d0bb22da/theories/current/two-weights.md), 96.1% of the reduction in summed squared error came from the 9.47% of histories at or above a root mean square (RMS) gap of 0.580. Could we keep the [pooled weight](https://github.com/ivanbaluta/whales2human/blob/06e45fc3f806784083051cd62da8b9ead23e0ea4/theories/failed/tuned-weight.md) everywhere else? Even a small cost below the cutoff could matter because most histories fall there.

Each weight controls how much the older 30 seconds contribute to the background mean. The recent 10 seconds supply the rest. The [cutoff](../../theories/current/gap-choice.md) and all weights came from the same [140,206 development histories](../../theories/current/rms-entry.md). We froze them before testing.

| Rule | Gap below 0.580 | Gap at least 0.580 |
| --- | ---: | ---: |
| C, constant | 7.806% | 7.806% |
| F, full rule from #5331 | 6.191% | 21.013% |
| U, change only at or above the cutoff | 7.806% | 21.013% |

Replaying the old #5331 rows with U gave 96.0994% of F's reduction in root mean squared error (RMSE) against C. This was exploratory. We used those rows and six old blocks with additional simulated continuations for [sample planning](https://github.com/ivanbaluta/whales2human/blob/2f080b6d426cb77abf0b645622c8d185da360906/experiments/noise-borrow/upper-plan.md). The new test allowed a loss of up to 10% of F's gain. This is a practical tolerance for the experiment.

## How the comparison works

We generated 167,772,160 new histories (IDs 1540851776-1708623935). The noise has three independent Gaussian axes with unit variance and lag-one correlation 0.5, sampled at 12.5 Hz. A shift with RMS 0.50 affects the older 30 seconds. We compared the old and recent means in the first halves of both segments and repeated this in the second halves, omitting each segment's middle sample for this angle calculation. We required an angle above 60 degrees between the two difference vectors.

The [generator](../../experiments/noise-borrow/choice.py) draws both vectors first and reconstructs the rest of each qualifying history conditionally. The [current gap](../../experiments/noise-borrow/rms.py) is the RMS difference between the two full segment means divided by the pooled RMS of residuals around those means. We required a gap of at least 0.475 and used its unrounded value to choose the weight before the next four seconds.

For each eligible history we generated 64 possible four-second continuations, restarting each from the same last sample with fresh innovations. All rules saw the same continuations. Each rule subtracts its weighted mean and [estimates lag-one correlation](../../experiments/noise-borrow/borrow.py) from adjacent samples. We average squared errors against 0.5 within a history, average over histories and take the square root. The 64 repeats reduce simulation noise. Each prediction still uses one four-second observation, and each history contributes one independent row.

| Screen | Histories retained | Removed at this step |
| --- | ---: | ---: |
| Generated | 167,772,160 | 0 |
| Angle above 60 degrees | 7,571,107 | 160,201,053 |
| Current gap at least 0.475 | 1,404,536 | 6,166,571 |

## Did the change preserve the gain?

| Current RMS gap | Histories | C RMSE | F RMSE | U RMSE |
| --- | ---: | ---: | ---: | ---: |
| All eligible | 1,404,536 | 0.071914098 | 0.071905705 | 0.071905393 |
| Below 0.580 | 1,271,476 | 0.071912383 | 0.071912727 | 0.071912383 |
| At least 0.580 | 133,060 | 0.071930484 | 0.071838561 | 0.071838561 |

We required F to beat C again and U to retain at least 90% of that gain. Define Gf and Gu as the reductions in RMSE from C to F and from C to U. The decision uses the margin Gu - 0.90 Gf so that uncertainty in both gains enters the test.

The following values are **millionths of an RMSE unit**. All comparisons use the same histories.

| Quantity | Estimate | Paired SE | Marginal 95% interval |
| --- | ---: | ---: | ---: |
| Full gain Gf | 8.394 | 0.423 | [7.565, 9.222] |
| Upper-only gain Gu | 8.705 | 0.403 | [7.916, 9.494] |
| Margin above the target | 1.151 | 0.123 | [0.910, 1.392] |

Both decision lower bounds were positive. The paired delta method uses one row per history. The two one-sided 97.5% lower bounds have at least 95% joint nominal coverage by Bonferroni.

The point ratio Gu/Gf was **103.7%**. It can exceed 100% because below 0.580 the pooled weight had slightly lower observed error than 6.191%. Above the cutoff U and F are identical. The planned test supports retention of 90%. We did not test superiority over F. The earlier 96.0994% was an exploratory estimate from a different sample with one continuation per history.

## Where did U lose?

Each win or loss compares the mean squared error (MSE) over 64 continuations for one history. The ties come from assigning exactly the same weight. U lost to F slightly more often than it won, yet its average error was smaller because the size of each difference matters.

| Comparison | U wins | Ties | U losses |
| --- | ---: | ---: | ---: |
| Against C | 69,042 | 1,271,476 | 64,018 |
| Against F | 632,546 | 133,060 | 638,930 |

| Largest change | History ID | Gap | Other MSE | U MSE | Other minus U |
| --- | ---: | ---: | ---: | ---: | ---: |
| Saving against C | 1627549291 | 0.78854 | 0.00724990 | 0.00542795 | +0.00182194 |
| Cost against C | 1640727165 | 0.58322 | 0.00667467 | 0.00794006 | -0.00126539 |
| Saving against F | 1602585763 | 0.55223 | 0.01023287 | 0.00997549 | +0.00025738 |
| Cost against F | 1623240110 | 0.47639 | 0.00878613 | 0.00893626 | -0.00015013 |

## Sensitivity and limits

Each block contributed 2,584 to 2,924 histories. We omitted each of the 512 blocks once, then resampled whole blocks with replacement 20,000 times using each draw's actual eligible count. The ranges and percentile intervals below are also in millionths of an RMSE unit. The most influential block is the one whose omission moved the estimate furthest.

| Quantity | Omission range | First ID of most influential block | Block 95% interval |
| --- | ---: | ---: | ---: |
| Gf | [8.344, 8.468] | 1674545216 | [7.546, 9.259] |
| Gu | [8.656, 8.764] | 1674545216 | [7.905, 9.518] |
| Margin | [1.135, 1.166] | 1668319296 | [0.922, 1.382] |

The rule needs only one exception to the pooled weight, but still needs the same gap calculation. Results apply to the selected histories, one training set, one shift and one noise model. No [click matching](../../discoveries/click-imprint.md), caller assignments or listener behavior were tested.

The next test should keep the cutoff and all weights fixed and reduce the shift to 0.45 on new histories. First check whether F still beats C. If that fails, there is no established gain to retain. Report U against C in either case.

## Replay

Use Python 3.12.10, NumPy 2.2.6 and one BLAS thread. From the repository root run the following with a new filename. On Windows use `$env:OPENBLAS_NUM_THREADS="1"` in PowerShell and the corresponding Python executable. There are four workers. No earlier PR, data download or training step is needed.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/noise-borrow/test_upper.py
python3 -I experiments/noise-borrow/upper.py --records comparison.txt
python3 -I -c "from pathlib import Path; import hashlib; print(hashlib.sha256(Path('comparison.txt').read_bytes()).hexdigest())"
```

Expect six tests and an 18-line summary ending in `retention retained`. Omit `--records comparison.txt` for the summary alone. The optional file contains a header and 1,404,536 rows with ID, gap, cosine and the three history MSEs in C, F, U order. The scores use unrounded data. SHA-256 for the 15-decimal table with UTF-8 and LF on Windows was `eaf6f87a9e9a058fae3cefbc17f15a0e1bc19aac374666bcaa588c7bf410bed5`. Last digits can vary across numerical environments.

An independent implementation used SciPy 1.15.3 filtering, adjacent differences and a covariance calculation. All eligible IDs and choices matched. Recomputing from the saved rows reproduced the primary estimates, standard errors, limits, 512 omissions and 20,000 resamples within 2e-16. [Sources and reuse](../../SOURCES.md).
