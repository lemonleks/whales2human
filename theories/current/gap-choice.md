# A switch at 0.580 beat both constant weights in simulated noise

T-2648 · @ivanbaluta · [#5314](https://github.com/DenisSergeevitch/whales2human/pull/5314) · 31 December 2026 · synthetic calibration

[Plan](https://github.com/ivanbaluta/whales2human/blob/fc42f5445363400d913c6b1bc55122d95599c638/experiments/noise-borrow/choice-plan.md) · [Code fixed before testing](https://github.com/ivanbaluta/whales2human/blob/fa08cc40910255faf30777970afbd95c79d65f9b/experiments/noise-borrow/choice.py) · [Summary](../../experiments/noise-borrow/choice.txt)

**The switch reduced calibration error by 0.063% relative to always dropping older noise and by 0.450% relative to always giving it 24.691% weight.** It chose zero on 90.55% of eligible histories. The modest gain over zero came entirely from the remaining 9.45%.

## Why test a switch?

[In #5293](https://github.com/ivanbaluta/whales2human/blob/e8fb013a1203c0b5c5f541a5e6f24e5feeba33d3/theories/current/matched-gap.md) histories matched on the current gap mostly came from a narrow range near 0.522. Dropping older noise helped both matched groups. [In #5244](../../theories/failed/drop-test.md) keeping some older noise helped across a different selection of simulated shifts. We asked whether a choice using just the gap could improve on both constants at a single shift, without seeing a second version of each history.

**Development.** We checked the [#5290 table](https://github.com/ivanbaluta/whales2human/blob/d59842ed577a2a8460820f5e7a12b1273e5b28ad/theories/current/rms-entry.md#replay) against its checksum. For all 140,206 rows we compared 31 thresholds from 0.500 to 0.650 in steps of 0.005. Below the threshold use the mean of the latest 10 seconds alone. At or above it give the preceding 30 seconds 24.691% weight. The old table included a check at the smaller shift that removed no extra histories. This search read only current gaps and cosines and the two estimates at 0.50.

On those rows, the lowest root mean squared error (RMSE) was 0.07181395 at 0.580. The runner-up at 0.550 scored 0.07181595. The apparent gain over constant zero was only 0.00004966 and could reflect choosing the best of 31 values. We locked 0.580 before testing. We never used the old rows for the test scores.

## Which histories count?

Simulate 134,217,728 new independent three-axis Gaussian noise histories (IDs 601327680-735545407). Each has 40 seconds at 12.5 Hz with lag-one correlation 0.5 and unit marginal variance. Add a shift with root mean square (RMS) 0.50 across the three axes to the oldest 30 seconds. By rotational symmetry we use the first axis. There is no smaller shift or matching.

Take the older mean A minus the recent mean B. Compare this vector from the first halves of the two segments with the vector from the second halves. Only this angle calculation skips the middle sample of each segment. For the [current gap](../../experiments/noise-borrow/rms.py), divide the RMS of A minus B across axes by the pooled RMS of residuals around the two segment means. The [conditional simulation](https://github.com/ivanbaluta/whales2human/blob/fc42f5445363400d913c6b1bc55122d95599c638/experiments/noise-borrow/choice-plan.md#generate-and-qualify-once) draws the angle vectors first, then restores full histories for those passing the angle screen.

We require an angle over 60 degrees and a current gap of at least 0.475 for **all** methods. After that screen, only the gap determines the weight. The decision precedes the next four seconds. Each method subtracts its weighted mean from those same four seconds, [estimates correlation](../../experiments/noise-borrow/borrow.py) from adjacent values and scores against 0.5. Take the root after averaging squared error over all eligible histories.

| Screen | Histories retained | Excluded at this step |
| --- | ---: | ---: |
| New candidates | 134,217,728 | 0 |
| Angle over 60 degrees | 6,056,735 | 128,160,993 |
| Current RMS gap at least 0.475 | 1,123,337 | 4,933,398 |

## Did the switch beat both constants?

The switch scored **0.0719175970 RMSE**. Gain is the constant's RMSE minus the switch's RMSE over the same histories. Both lower limits had to exceed zero.

| Constant | RMSE | Gain | Paired standard error | Adjusted interval |
| --- | ---: | ---: | ---: | ---: |
| Always zero | 0.0719629504 | +0.0000453534 | 0.0000063126 | [+0.0000312043, +0.0000595025] |
| Always 24.691% | 0.0722427938 | +0.0003251968 | 0.0000167829 | [+0.0002875795, +0.0003628140] |

Both comparisons passed. We used the paired delta method with one independent history as the unit. Each two-sided interval uses 2.241403 standard errors, targeting 95% simultaneous coverage by Bonferroni. No refitting or exclusions after scoring.

| Current gap | Decision | Histories | RMSE zero | RMSE 24.691% |
| --- | --- | ---: | ---: | ---: |
| 0.475 to below 0.580 | Zero | 1,017,129 | 0.0719470479 | 0.0723059709 |
| 0.580 or above | 24.691% | 106,208 | 0.0721150674 | 0.0716349394 |

The lower error belonged to a different weight on each side. Shuffling the same decisions across histories gives 0.0719894553 for the square root of the expected mean squared error. This control is a mixture of the two constant MSEs before taking the root. It illustrates why the assignment matters and provides no independent third test.

## When did the switch make things worse?

| Compared with | Switch wins | Ties | Losses | Largest squared error saving | Largest squared error cost |
| --- | ---: | ---: | ---: | --- | --- |
| Zero | 54,564 | 1,017,129 | 51,644 | 0.03625040 on ID 643212480 | 0.03950256 on ID 693781704 |
| 24.691% | 526,791 | 106,208 | 490,338 | 0.03956446 on ID 650602193 | 0.04278869 on ID 624275207 |

Every tie came from choosing the same weight as the constant. Among the 106,208 histories where the switch differed from zero, it won only 51.37% of the time. At a gap of 0.72223 on ID 693781704, keeping older noise moved the estimate from 0.24938 to 0.18014, further from 0.5. At a gap of 0.50109 on ID 624275207, dropping it moved the estimate from 0.24706 to 0.17325.

## Sensitivity and limits

Each of the 512 generation blocks contributed 2,025 to 2,340 eligible IDs. For 20,000 bootstrap draws, resample 512 whole blocks with replacement and divide sums by the actual eligible count in each draw. The limits below use quantiles 1/80 and 79/80. These checks use the same histories.

| Gain over | Omit one block, range | Most influential block, first ID | Block bootstrap interval |
| --- | ---: | ---: | ---: |
| Zero | [0.00004446, 0.00004616] | 636192832 | [0.00003143, 0.00005914] |
| 24.691% | [0.00032317, 0.00032723] | 706709568 | [0.00028782, 0.00036217] |

These findings concern one imposed shift of 0.50, true correlation 0.5 and the histories passing both screens. They do not establish an optimal threshold, transfer to other shifts or an improvement in [click matching](../../discoveries/click-imprint.md). No whale recordings, caller assignments or listener outcomes entered the test.

A single intermediate weight could still do better. Next, choose one constant weight on development histories only, then compare it with the unchanged switch on new histories. That would test the value of adapting to the gap against a tuned constant.

## Replay

From the repository root use Python 3.12.10, NumPy 2.2.6 and one BLAS thread. The simulation uses four workers. It requires no external inputs or pending PRs. Supply a new filename or omit `--records choices.txt` for just the summary. On Windows use the corresponding Python executable and set `$env:OPENBLAS_NUM_THREADS='1'` in PowerShell.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/noise-borrow/test_choice.py
python3 -I experiments/noise-borrow/choice.py --records choices.txt
python3 -I -c "from pathlib import Path; import hashlib; print(hashlib.sha256(Path('choices.txt').read_bytes()).hexdigest())"
```

Expect five fixture tests and a 16-line summary ending in `Beats_both supported`. The file has a header and 1,123,337 rows in ascending ID order with gap, cosine, selected weight and the three estimates. Scores use full precision. SHA-256 for 15 decimals and UTF-8 with LF on the tested Windows system was `6a9580dec5646dcfebd1a3b58ec11d46da836b8c8da4e26481e04a2f10c98374`. The last digits may vary across numerical environments.

To reproduce only the development search, follow the [#5290 replay](https://github.com/ivanbaluta/whales2human/blob/d59842ed577a2a8460820f5e7a12b1273e5b28ad/theories/current/rms-entry.md#replay) at that revision to produce `eligible.txt`. From this revision run `python3 -I experiments/noise-borrow/choice.py --development eligible.txt`. It verifies the old checksum and prints threshold, fixed count and RMSE. The minimum row is `0.58 13249 0.0718139517`. This option cannot change the test threshold.

A separate calculation used SciPy 1.15.3 filtering, correlation from adjacent differences and the covariance of paired losses. All eligible IDs and decisions matched exactly. The saved measurements and the primary results recomputed from them agreed with that calculation within 2e-15. All 512 omissions and 20,000 resamples agreed within 1e-16. This checks the same simulation inputs. [Sources and reuse](../../SOURCES.md).
