# A constant 7.806% weight beat the RMS switch

T-2648 · @ivanbaluta · [#5326](https://github.com/DenisSergeevitch/whales2human/pull/5326) · 31 December 2026 · synthetic calibration

[Plan](https://github.com/ivanbaluta/whales2human/blob/4681cfd6c78527aeddf6a615f445bc7c1263717e/experiments/noise-borrow/tuned-plan.md) · [Test code before new draws](https://github.com/ivanbaluta/whales2human/blob/b91759f72b3d29bf3be9163c6b29cc17dac1dd1b/experiments/noise-borrow/tuned.py) · [Training code](../../experiments/noise-borrow/tune.py) · [Summary](../../experiments/noise-borrow/tuned.txt)

**The switch failed against a tuned constant.** On 4,492,550 new eligible histories the constant reduced error by 0.0465% relative to the switch. The switch still beat both of its original constant alternatives on the same histories. The stronger comparison changed which method we would choose in this setting.

## What changed?

[In #5314](https://github.com/ivanbaluta/whales2human/blob/a34d75e753ab701fc03d8db8b7d5c09c1a574c6b/theories/current/gap-choice.md) a rule using the current root mean square (RMS) gap beat two constant weights. It reduced root mean squared error (RMSE) by 0.063% relative to always dropping older noise and by 0.450% relative to always giving it 24.691% weight. Both constants came from earlier comparisons. A single intermediate weight might be a stronger alternative.

Here both methods use the same [140,206 development histories from #5290](../../theories/current/rms-entry.md#replay). Neither gets to see new outcomes during training.

- **Switch.** Keep the winner of the [original 31-threshold search](https://github.com/ivanbaluta/whales2human/blob/fc42f5445363400d913c6b1bc55122d95599c638/experiments/noise-borrow/choice-plan.md#development-only). Use only the most recent 10 seconds when the current gap is below 0.580. At or above 0.580, give the preceding 30 seconds 24.691% weight.
- **Constant.** Test all 100,001 weights from zero to one in steps of 0.00001. Use the one with the lowest training RMSE, taking the smaller weight in an exact tie. Freeze it for all new histories.

## Recovering the training signals

The old table contains estimates at two weights. Interpolating those estimates would miss how centering changes the denominator of the correlation. We verified the table checksum and reconstructed the original histories and continuations from their random streams. All old gaps and both endpoint estimates agreed within 1e-12. The printed and full-precision gaps gave identical decisions.

Subtracting a constant vector from a continuation leaves the differences between adjacent samples unchanged. The sum of squared endpoints is quadratic in the weight. The [training calculation](https://github.com/ivanbaluta/whales2human/blob/4681cfd6c78527aeddf6a615f445bc7c1263717e/experiments/noise-borrow/tuned-plan.md#fit-only-on-old-data) uses that identity to recompute the correlation for each weight. Direct centering on fixtures gave the same estimates.

| Older weight | Training RMSE |
| --- | ---: |
| 0% | 0.071863608755561 |
| 7.805% | 0.071798785422740 |
| **7.806%** | **0.071798785422411** |
| 7.807% | 0.071798785424137 |
| 24.691% | 0.072182561536409 |
| 100% | 0.116932249389462 |
| Frozen switch | 0.071813951736724 |

The last few decimals separate adjacent grid points. They do not indicate a precisely known population optimum. A separate reconstruction used SciPy filtering, energy from three direct centerings and numerical minimization. It recovered a minimum near 0.0780566, rounding to the same grid weight. The switch trailed by 0.00001517 in development. We locked both competitors before the new simulation.

## Independent comparison

Generate 536,870,912 new independent histories (IDs 735545408-1272416319) in 512 blocks. Each history has three independent stationary Gaussian axes at 12.5 Hz, unit variance and lag-one correlation 0.5. Apply a shift with RMS 0.50 across axes to the oldest 30 seconds. Isotropy lets us use the first axis. The recent 10 seconds remain unchanged.

Let A and B be the older and recent mean vectors. Compare A minus B in the first halves of the segments with the corresponding vector in their second halves. Omit each segment's middle sample for this angle only. Use the [conditional generator](../../experiments/noise-borrow/near.py) to draw those vectors first and restore the full histories for angle survivors. The [current gap](../../experiments/noise-borrow/rms.py) is the RMS of A minus B across axes divided by the RMS of all residuals around the two segment means.

Require the same angle over 60 degrees and current gap at least 0.475 for both methods. Use unrounded gaps and no second shift or matching. Before observing the next four seconds, choose each method's weight w. Both subtract w A + (1-w) B from the same continuation and [estimate lag-one correlation](../../experiments/noise-borrow/borrow.py) against 0.5. Every eligible history contributes once to each score. No refitting or exclusions after scoring.

| Screen | Retained | Removed at this step |
| --- | ---: | ---: |
| New histories | 536,870,912 | 0 |
| Angle above 60 degrees | 24,228,145 | 512,642,767 |
| Current gap at least 0.475 | 4,492,550 | 19,735,595 |

## Did adapting help?

| Method | RMSE | Role |
| --- | ---: | --- |
| Always zero | 0.0719994782 | Earlier comparison |
| Always 24.691% | 0.0722950195 | Earlier comparison |
| Switch at 0.580 | 0.0719624797 | Frozen rule |
| Always 7.806% | **0.0719290183** | Tuned constant |

The planned gain was constant RMSE minus switch RMSE. Its estimate was **-0.00003346** with a paired 95% interval of **[-0.00004019, -0.00002673]**. The negative upper limit contradicts the prediction that the switch would improve on the tuned constant. The 95% interval uses the paired delta method with one independent history as the unit. It holds both training decisions fixed.

| Current gap | Histories | Switch weight | Switch RMSE | Constant RMSE |
| --- | ---: | ---: | ---: | ---: |
| 0.475 to below 0.580 | 4,067,511 | 0% | 0.07197241 | 0.07192936 |
| 0.580 or above | 425,039 | 24.691% | 0.07186741 | 0.07192580 |

Below the threshold the intermediate weight helped relative to dropping older noise. Those histories accounted for 90.54% of the sample. On the other 9.46%, the larger weight produced lower observed error. These are descriptive splits. The main comparison pools squared errors over individual histories before taking roots.

## Counterexamples and sensitivity

The switch won on 2,231,708 histories and lost on 2,260,842, with no ties. Two examples from above the same cutoff illustrate why the weight cannot identify a winner for every history.

| ID | Gap | Switch estimate | Constant estimate | Change in squared error with switch |
| --- | ---: | ---: | ---: | --- |
| 1092991039 | 0.63815 | 0.24844 | 0.19750 | Largest saving, 0.02821964 |
| 1119141038 | 0.64435 | 0.17317 | 0.21961 | Largest cost, 0.02819804 |

The target was 0.5 in both cases. The higher weight moved the first estimate closer to that target and the second one further away.

Each block contributed 8,509 to 9,013 eligible histories. Omitting each block once left the gain between -0.00003397 and -0.00003301. The most influential block began at ID 1269270592. Resampling 512 whole blocks with replacement 20,000 times gave a percentile interval of [-0.00004014, -0.00002694]. Each draw used its actual count of eligible histories. These checks describe the same test sample.

## Limits and next test

The comparison concerns stationary Gaussian noise with correlation 0.5, one imposed shift of 0.50 and two eligibility screens. The intervals exclude uncertainty from choosing new training samples. The result rules against this particular switch in this setting. It leaves open whether the gap helps when both weights are free to move. No recordings, [click matching](../../discoveries/click-imprint.md), caller identifications or listener outcomes were tested.

Next, hold the 0.580 threshold fixed, fit one weight on each side using only the original development histories and compare that rule against 7.806% on fresh IDs. This isolates the value of using different weights while giving both alternatives the same training information.

## Replay

Use Python 3.12.10, NumPy 2.2.6, one BLAS thread and four workers. Run from the repository root. No pending PR, recording or external file is required. On Windows set `$env:OPENBLAS_NUM_THREADS='1'` in PowerShell and use the corresponding Python executable. Use new filenames or omit `--records comparison.txt` for just the test summary.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/noise-borrow/test_tuned.py
python3 -I experiments/noise-borrow/tuned.py --records comparison.txt
python3 -I -c "from pathlib import Path; import hashlib; print(hashlib.sha256(Path('comparison.txt').read_bytes()).hexdigest())"
```

Expect six fixture tests and an 11-line summary ending in `winner constant`. The records file has a header and 4,492,550 rows. After each ID come the gap, cosine, switch weight and four estimates (zero, 24.691%, switch, tuned constant). Scoring uses full precision before saving 15 decimals. SHA-256 for UTF-8 with LF in the tested Windows environment was `1042c568051fd4da80d07b7492d411e220a09f2dffdf9c5e2a87f117393cde66`.

A separate implementation generated noise with SciPy 1.15.3 filtering and computed correlation from adjacent differences. It returned identical eligible IDs and weight choices. Recomputing the primary results from the saved records agreed with the independent calculation within 4e-15. All 512 block omissions and 20,000 draws agreed within 1e-16. This verifies the calculation on the same random inputs. [Sources and reuse](../../SOURCES.md).

To audit the training step separately, reproduce the old table in this checkout and fit the constant. The test reads the frozen weight directly and does not rerun this search.

```sh
python3 -I experiments/noise-borrow/entry.py --records eligible.txt
python3 -I experiments/noise-borrow/tune.py eligible.txt
```

Expect `verified rows 140206` and `weights 100001 best 0.07806 RMSE tuned switch 0.0717987854 0.0718139517`. The last digits of records may vary across numerical environments. The training replay requires the [original table checksum](../../theories/current/rms-entry.md#replay).
