# At a shift of 0.45 the simplified rule had the lowest error

T-2648 · @ivanbaluta · [#5335](https://github.com/DenisSergeevitch/whales2human/pull/5335) · 31 December 2026 · synthetic calibration

[Plan](https://github.com/ivanbaluta/whales2human/blob/3d74acf4502fa36559b718dbddaeba0f9bd1d326/experiments/noise-borrow/transfer-plan.md) · [Code before new draws](https://github.com/ivanbaluta/whales2human/blob/1345b6aae4fbbd68d626fe1ccba4500ff72afd3e/experiments/noise-borrow/transfer.py) · [Summary](../../experiments/noise-borrow/transfer.txt) · [Tests](../../experiments/noise-borrow/test_transfer.py)

**Transfer of the full rule's gain remains unresolved.** Its error was close to that of the constant. The simplified rule lowered RMSE by 0.0242% against the same constant in the planned secondary comparison. We cannot say how much of a full gain it retained.

## Why a smaller shift could matter

[At 0.50](https://github.com/ivanbaluta/whales2human/blob/398cd438d4e4e29cfbc12f2bf00963e45a369d0d/theories/current/upper-only.md), changing the weight of older noise only at or above a cutoff retained at least 90% of the gain from fitting both weights. [An earlier test with other weights](../../theories/current/shift-reversal.md) found a different tradeoff at 0.45. Older observations could be more useful when the background moves less. Also, the shift affects which histories qualify.

We changed the shift to 0.45 and kept the [#5314 cutoff](../../theories/current/gap-choice.md), [#5326 constant](https://github.com/ivanbaluta/whales2human/blob/06e45fc3f806784083051cd62da8b9ead23e0ea4/theories/failed/tuned-weight.md) and [#5331 weights](https://github.com/ivanbaluta/whales2human/blob/efc1ebbf0851b812c2f75738734304c3d0bb22da/theories/current/two-weights.md) from the same [#5290 development sample](../../theories/current/rms-entry.md). The first 30 seconds supply the fraction shown below. The recent 10 seconds supply the rest. For each history all rules choose their weights before the next four seconds, without knowing the imposed shift.

| Rule | Gap below 0.580 | Gap at least 0.580 |
| --- | ---: | ---: |
| C, constant | 7.806% | 7.806% |
| F, full | 6.191% | 21.013% |
| U, change only the upper weight | 7.806% | 21.013% |

## What entered the test?

The [generator](../../experiments/noise-borrow/choice.py) uses three independent Gaussian axes with unit variance and lag-one correlation 0.5, sampled at 12.5 Hz. We added a shift with root mean square (RMS) magnitude 0.45 across axes to the older segment. We compared old and recent means in the first halves of both segments, then in their second halves. For this angle only we left out each segment's middle sample.

We drew the two mean differences first and required an angle above 60 degrees between the shifted vectors. We then reconstructed the rest of each passing history conditionally and applied the same shift to its older segment. The [current gap](../../experiments/noise-borrow/rms.py) divides the RMS difference between the full segment means by the pooled RMS of residuals around them. We required an unrounded gap of at least 0.475. IDs 1708623936-1876396095 were new.

| Screen | Retained | Removed at step |
| --- | ---: | ---: |
| Generated | 167,772,160 | 0 |
| Angle above 60 degrees | 13,170,081 | 154,602,079 |
| Gap at least 0.475 | 1,275,111 | 11,894,970 |

Each eligible history had 64 possible four-second continuations, all restarted from its last sample with independent innovations. The rules shared those continuations. Each subtracted its weighted mean and [estimated lag-one correlation](../../experiments/noise-borrow/borrow.py) from adjacent samples. We averaged squared errors against 0.5 over the 64 continuations, then over histories, before taking the square root (RMSE). Each history supplied one independent row.

## Did the gain transfer?

| Current RMS gap | Histories | C RMSE | F RMSE | U RMSE |
| --- | ---: | ---: | ---: | ---: |
| All eligible | 1,275,111 | 0.071893367 | 0.071893996 | 0.071875987 |
| Below 0.580 | 1,196,236 | 0.071882457 | 0.071901652 | 0.071882457 |
| At least 0.580 | 78,875 | 0.072058626 | 0.071777786 | 0.071777786 |

Let Gf and Gu be the reductions in RMSE from C to F and from C to U. The joint prediction requires positive lower bounds for Gf and for the margin T = Gu - 0.90 Gf. We kept the paired delta method and one row per history. These are two-sided 95% intervals. The lower bounds for the two decision quantities have at least 95% joint nominal coverage by Bonferroni.

All contrasts below are in **millionths of an RMSE unit**. A positive gain favors the rule being compared with C.

| Quantity | Estimate | Paired SE | Marginal 95% interval |
| --- | ---: | ---: | ---: |
| Full gain Gf | -0.629 | 0.393 | [-1.399, 0.141] |
| Simplified gain Gu | 17.380 | 0.366 | [16.662, 18.098] |
| Margin T | 17.946 | 0.132 | [17.688, 18.204] |

The interval for Gf spans zero. We cannot establish that F improves on C, or that it loses. A negative point estimate for Gf makes the observed margin larger than Gu. Even a clearly positive margin cannot establish retention in this case. We therefore omit the gain ratio. The comparison of U with C stands on its own and does not change this decision.

## Why the averages are so close

Below 0.580, U and C use exactly the same weight. F increased RMSE by about 0.00001919 there. At or above 0.580, F and U use the same higher weight and both gained about 0.00028084 relative to C. Only 6.19% of eligible histories reached that range, compared with 9.47% [at 0.50](https://github.com/ivanbaluta/whales2human/blob/398cd438d4e4e29cfbc12f2bf00963e45a369d0d/theories/current/upper-only.md). For F, a small cost in the large group nearly offset a larger saving in the small group. U avoided the change in the large group.

These group comparisons describe the observed losses. We did not test a difference between shifts or a change of winner within the same histories. The overall RMSE uses pooled squared errors before taking the root.

## Counterexamples

Each win compares the mean squared error (MSE) of one history across 64 continuations. All ties used the same weights. Among the 78,875 histories where U differed from C, it lost 34,760 times.

| Comparison | U wins | Ties | U losses |
| --- | ---: | ---: | ---: |
| Against C | 44,115 | 1,196,236 | 34,760 |
| Against F | 646,631 | 78,875 | 549,605 |

| Largest change | History ID | Gap | Other MSE | U MSE | Other minus U |
| --- | ---: | ---: | ---: | ---: | ---: |
| Saving against C | 1809113780 | 0.64718 | 0.00859118 | 0.00643915 | +0.00215203 |
| Cost against C | 1821286093 | 0.64609 | 0.00899767 | 0.01003444 | -0.00103677 |
| Saving against F | 1809226207 | 0.57319 | 0.00794300 | 0.00770213 | +0.00024087 |
| Cost against F | 1734120268 | 0.54481 | 0.00637142 | 0.00650951 | -0.00013809 |

## Sensitivity and limits

Each of 512 blocks contributed between 2,329 and 2,703 eligible histories. We omitted each block in turn. The most influential block is identified by its first ID. We also resampled whole blocks with replacement 20,000 times, dividing by each draw's eligible count. Only the array of resampled block positions was shared with #5333. The following values are in millionths of an RMSE unit.

| Quantity | Omission range | First ID of most influential block | Block 95% interval |
| --- | ---: | ---: | ---: |
| Gf | [-0.678, -0.565] | 1862961216 | [-1.418, 0.149] |
| Gu | [17.324, 17.442] | 1862961216 | [16.651, 18.116] |
| T | [17.929, 17.964] | 1773176896 | [17.680, 18.215] |

Every omission gave a slightly negative Gf. These estimates share nearly all observations. The bootstrap interval still crosses zero, in line with the paired analysis.

The comparison is conditional on one training set, Gaussian noise with correlation 0.5 and two screens. The constant was learned at 0.50. A constant fitted at 0.45 could be a stronger baseline. A decisive next test would fit just that constant on a separate 0.45 development sample, freeze it, then compare it with unchanged U on new 0.45 histories. No [click matching](../../discoveries/click-imprint.md), caller attribution, or listener behavior was tested.

## Replay

Use Python 3.12.10, NumPy 2.2.6 and one BLAS thread. From the repository root run the following with a new filename. On Windows use `$env:OPENBLAS_NUM_THREADS="1"` in PowerShell and the corresponding Python executable. There are four workers. No earlier PR, data download or training step is needed.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/noise-borrow/test_transfer.py
python3 -I experiments/noise-borrow/transfer.py --records comparison.txt
python3 -I -c "from pathlib import Path; import hashlib; print(hashlib.sha256(Path('comparison.txt').read_bytes()).hexdigest())"
```

The [scoring code](https://github.com/ivanbaluta/whales2human/blob/0cab52cf4075c3f11660f42f4b3988280ca3fbe0/experiments/noise-borrow/upper.py) is identical to #5333 and included here so this replay stands alone. The [shift argument](../../experiments/noise-borrow/choice.py) still defaults to 0.50 for earlier callers. As a regression check we verified the [#5333 table checksum](https://github.com/ivanbaluta/whales2human/blob/398cd438d4e4e29cfbc12f2bf00963e45a369d0d/theories/current/upper-only.md#replay) and replayed its first block at 0.50 with both drivers. Both matched all 2,721 IDs and the saved values within 6e-16. These rows never enter the 0.45 scores.

Expect four tests and an 18-line summary ending in `gain ratio none` and `retention unresolved`. Omit `--records comparison.txt` for just the summary. The optional table has a header and 1,275,111 rows giving ID, gap, cosine and MSE for C, F and U. Decisions use unrounded values. The SHA-256 of the 15-decimal table on Windows with UTF-8 and LF was `b265bde40671d0417ffa857f2a1e0d0169f87bd2b4f304ba276be172a6a87d29`. Last digits can vary by numerical environment.

An independent implementation using SciPy 1.15.3 filtering and adjacent differences recovered the same IDs and decisions. Recomputing from the saved table reproduced the primary estimates, intervals, 512 omissions and 20,000 bootstrap draws within 1e-16. [Sources and reuse](../../SOURCES.md).
