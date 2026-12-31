# Two fitted weights slightly reduced error at the fixed RMS cutoff

T-2648 · @ivanbaluta · [#5331](https://github.com/DenisSergeevitch/whales2human/pull/5331) · 31 December 2026 · synthetic calibration

[Plan](https://github.com/ivanbaluta/whales2human/blob/81730ea021c6593876e9f4f5b5b8e045ddf3689f/experiments/noise-borrow/two-plan.md) · [Test code before new draws](https://github.com/ivanbaluta/whales2human/blob/0765b5c387ec3bb32d41df90dffd12800ac83f9f/experiments/noise-borrow/two.py) · [Fit](../../experiments/noise-borrow/twofit.py) · [Summary](../../experiments/noise-borrow/two.txt)

**On 2,246,902 new eligible histories, using two fitted weights reduced error by 0.0164% relative to one fitted constant.** The largest difference was in the 9.47% of histories at or above the cutoff. Below it the two methods performed almost identically.

## Why fit two weights?

[In #5314](../../theories/current/gap-choice.md) a switch at a root mean square (RMS) gap of 0.580 beat two constant weights. It used zero below the cutoff and 24.691% at or above it. Then [#5326](https://github.com/ivanbaluta/whales2human/blob/06e45fc3f806784083051cd62da8b9ead23e0ea4/theories/failed/tuned-weight.md) found a better constant. A fixed 7.806% weight on older noise beat the switch overall, but the larger weight had lower observed error above the cutoff. That split motivated this experiment. We kept the cutoff and gave each side the same choice of weights as the constant.

## What we learned on the old histories

We verified the [#5290 table](../../theories/current/rms-entry.md#replay) and reconstructed its 140,206 histories and continuations. All RMS gaps and the estimates at 0% and 24.691% matched the saved rows to within 1e-12. The printed gaps and full-precision reconstructions put the same IDs on either side of 0.580.

For every weight from 0 to 1 in steps of 0.00001, we recomputed lag-one correlation after centering the fresh samples. The [replay code](../../experiments/noise-borrow/tune.py) uses the fact that centering leaves adjacent differences unchanged while their endpoint energy is quadratic in the weight. We minimized the sum of squared errors against 0.5 separately in each group. Summing both loss curves before minimization recovered the pooled constant.

| Training set | Histories | Older weight | Training RMSE |
| --- | ---: | ---: | ---: |
| Gap below 0.580 | 126,957 | 6.191% | 0.07178874 |
| Gap at least 0.580 | 13,249 | 21.013% | 0.07168139 |
| All histories, one weight | 140,206 | 7.806% | 0.07179879 |

Combined training root mean squared error (RMSE) was 0.07177860 for the two weights. They could always copy the constant in both groups, so their training advantage of 0.00002018 alone tells us little. A separate numerical minimization on independently reconstructed signals recovered the same grid choices. We froze the cutoff and all three weights before generating new IDs.

## Who qualified?

We generated 268,435,456 independent three-axis Gaussian histories (IDs 1272416320-1540851775) with unit variance and lag-one correlation 0.5. Each covered 40 seconds at 12.5 Hz. We shifted the older 30 seconds by a vector with RMS 0.50 across the axes and kept the latest 10 seconds unchanged. Rotational symmetry allowed a fixed direction.

Call the older and recent means A and B. Compare A minus B in the first halves of both segments with the same vector from their second halves. Omit each segment's middle sample for the angle only. The [conditional simulation](../../experiments/noise-borrow/choice.py) draws the vectors first and restores the rest of each history passing this screen. The [current gap](../../experiments/noise-borrow/rms.py) divides the RMS of A minus B by the pooled RMS of all residuals around their segment means.

The two methods share the eligibility screens. Before the next four seconds, use the unrounded gap to choose 6.191% or 21.013%, or always use 7.806%. Each method subtracts w A + (1-w) B from the same continuation. We [estimate lag-one correlation](../../experiments/noise-borrow/borrow.py) from adjacent samples, then take the root after averaging squared error against 0.5 across all eligible histories.

| Screen | Retained | Removed at this step |
| --- | ---: | ---: |
| New histories | 268,435,456 | 0 |
| Angle above 60 degrees | 12,115,607 | 256,319,849 |
| Current gap at least 0.475 | 2,246,902 | 9,868,705 |

## Did the two weights help?

| Current RMS gap | Histories | Chosen weight | Two-weight RMSE | Constant 7.806% RMSE |
| --- | ---: | ---: | ---: | ---: |
| All eligible | 2,246,902 | By gap | 0.07192444 | 0.07193623 |
| Below 0.580 | 2,034,050 | 6.191% | 0.07192901 | 0.07192952 |
| At least 0.580 | 212,852 | 21.013% | 0.07188081 | 0.07200037 |

The planned gain was constant RMSE minus two-weight RMSE. Its estimate was **+0.00001179** with a paired 95% interval of **[+0.00000679, +0.00001678]**. The positive lower limit supports the two-weight rule. We used the paired delta method with one independent history per row and both rules frozen throughout. The estimated gain is smaller than in development.

The group rows are descriptive. The observed RMSE reduction was about 0.00000051 below the cutoff and 0.00011956 above it. These are not separate tests of benefit or equivalence. As a post hoc description, the upper group contributed 96.1% of the total reduction in summed squared error. This fraction uses each group's count times the difference of its two squared RMSEs.

If we randomly assign the same numbers of low and high weights, the square root of expected MSE is 0.07195876. We calculated this by mixing the two full-sample MSEs in their observed selection proportions. This control describes the value of the assignment and does not change the planned verdict.

## Where did the rule fail?

The two-weight rule won 1,131,996 times and lost 1,114,906 times. There were no ties. Even above the cutoff, the larger weight could move the correlation estimate either closer to or further from the target of 0.5.

| ID | Gap | Two-weight estimate | Constant estimate | Effect on squared error |
| --- | ---: | ---: | ---: | --- |
| 1352425790 | 0.61840 | 0.26851 | 0.22145 | Largest saving, 0.02400112 |
| 1471955972 | 0.63830 | 0.17607 | 0.22086 | Largest cost, 0.02701339 |

Each of the 512 blocks contributed 4,219 to 4,539 eligible histories. Omitting one block at a time left the gain between +0.00001137 and +0.00001219. The most influential block began at ID 1361545280. Resampling 512 whole blocks with replacement 20,000 times gave a percentile interval of [+0.00000690, +0.00001672]. Each draw used its actual eligible count. These checks use the same observations.

## Limits and next test

This estimates performance conditional on one training sample under a fixed Gaussian model, a shift of 0.50 and two eligibility screens. It does not establish that the weights or the cutoff are optimal for another shift or sensor. No [click matching](../../discoveries/click-imprint.md), caller assignments or listener behavior were tested.

The lower group changed very little. On new histories, keep 7.806% below the same cutoff and change only the upper group to 21.013%. Compare this simpler rule with both the constant and the two fitted weights. Define the acceptable loss relative to the two fitted weights before scoring.

## Replay

Run from the repository root with Python 3.12.10, NumPy 2.2.6 and one BLAS thread. The simulation uses four workers and requires no recordings, external inputs or pending PRs. On Windows set `$env:OPENBLAS_NUM_THREADS='1'` in PowerShell and use the corresponding Python executable. Use a new filename or omit `--records comparison.txt` for just the summary.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/noise-borrow/test_two.py
python3 -I experiments/noise-borrow/two.py --records comparison.txt
python3 -I -c "from pathlib import Path; import hashlib; print(hashlib.sha256(Path('comparison.txt').read_bytes()).hexdigest())"
```

Expect eight fixture tests and a 12-line summary ending in `winner adaptive`. The optional table contains a header and 2,246,902 rows. After each ID come the gap, cosine, chosen weight and four estimates (chosen, pooled, low and high). Scores precede rounding to 15 decimals. The SHA-256 for UTF-8 with LF on the tested Windows system was `5577a42155177510697723de0047a9c7cc0c3ec1f837619ef560936930245116`. Last digits can vary across numerical environments.

An independent calculation on the same inputs used SciPy 1.15.3 filtering and correlation from adjacent differences. All selected IDs and decisions matched exactly. Recomputing from the saved rows agreed with the independent primary results within 3e-15, and with all 512 block omissions and 20,000 resamples within 1e-16.

To repeat training separately, run the following in the same checkout.

```sh
python3 -I experiments/noise-borrow/entry.py --records eligible.txt
python3 -I experiments/noise-borrow/twofit.py eligible.txt
```

The training script checks the [original checksum](../../theories/current/rms-entry.md#replay). Expect `verified rows 140206`, fitted weights 0.06191, 0.21013 and 0.07806, then `gain paired_SD 0.0000201831 0.0038210808`. The test reads the locked weights directly. [Sources and reuse](../../SOURCES.md).
