# Dropping older noise helped at 0.50, with no clear winner at 0.45

T-2648 · @ivanbaluta · [#5249](https://github.com/DenisSergeevitch/whales2human/pull/5249) · 31 December 2026 · synthetic calibration

[Plan](https://github.com/ivanbaluta/whales2human/blob/134c48c0bc64d5ce67eaaf19e3690fe4dec224e6/experiments/noise-borrow/turn-plan.md) · [Code fixed before simulation](https://github.com/ivanbaluta/whales2human/blob/6de486054358af7f1e1739393680ca05db8f9f49/experiments/noise-borrow/turn.py) · [Results and omissions](../../experiments/noise-borrow/turn.txt)

**The effect of dropping older noise differed between shifts, but a reversal remains unresolved.** At 0.50, using only the latest 10 seconds reduced error by 0.382% relative to keeping 24.691% weight on the older noise. At 0.45, keeping the older noise gave 0.144% lower error in the sample. Its interval still allows a small advantage for dropping.

## Why require three contrasts?

[In #5244](https://github.com/ivanbaluta/whales2human/blob/c655ca889d8fef3f7f1bfc9fab99543a91d842c9/theories/failed/drop-test.md) the older 30 seconds helped overall when the RMS gap was at least 0.475 and two directions differed by more than 60 degrees. Of eleven imposed shift magnitudes, only 0.50 favored dropping the older noise. We verified the earlier table checksum and recounted its 8,575 eligible pairs at 0.45 and 9,449 at 0.50. Fixed minus zero root mean squared error (RMSE) was -0.00025942 and +0.00034158 respectively. Those rows suggested the question and informed the sample size. They were excluded from this test.

An increase in the cost of keeping older noise could leave the same weight ahead at both shifts. To test for a change of winner, we required a negative difference at 0.45, a positive difference at 0.50 and a positive change between them. All three intervals had to exclude zero in those directions.

## Same filters, separate histories

We generated 16,777,216 new independent histories (IDs 14125120-30902335) of three-axis Gaussian noise with lag-one correlation 0.5 at 12.5 Hz. Each history received one of four equally probable steps, +0.45, -0.45, +0.50 or -0.50, applied in a random direction to the oldest 30 seconds. We pooled signs within each magnitude.

Before the next four seconds, calculate the three-axis means A of the oldest 30 seconds and B of the most recent 10. Compare A minus B from the first halves of the two segments with the corresponding vector from their second halves. For that angle only, omit each segment's middle sample. The [RMS gap](../../experiments/noise-borrow/rms.py) is the root mean square of A minus B across axes divided by the pooled within-segment standard deviation. Apply both filters before rounding.

| Shift | Generated | Angle over 60 degrees | Also RMS gap at least 0.475 | Fraction passing both |
| --- | ---: | ---: | ---: | ---: |
| 0.45 | 8,385,385 | 657,675 | 63,859 | 0.762% |
| 0.50 | 8,391,831 | 378,638 | 69,891 | 0.833% |

The filters excluded 16,643,466 histories. At 0.50 fewer histories passed the angle test, yet more passed both tests.

Each retained history contributed two estimates on the same four fresh seconds, continuing from its own last sample. Subtract either B alone or 0.24691 A + 0.75309 B and [estimate lag-one correlation](../../experiments/noise-borrow/borrow.py) from adjacent values. Score against 0.5. Neither the filters nor the two references require knowing the imposed shift. No training, additional exclusions or changes after scoring.

## One reversal test

| Shift | RMSE with zero | RMSE with 24.691% | Zero wins / ties / losses |
| --- | ---: | ---: | ---: |
| 0.45 | 0.0722737247 | 0.0721699056 | 31,731 / 0 / 32,128 |
| 0.50 | 0.0721550638 | 0.0724317300 | 35,838 / 0 / 34,053 |

Let D be RMSE with the fixed weight minus RMSE with zero. Positive favors dropping. Within each magnitude take the root after averaging squared error over eligible IDs. Resample whole IDs with replacement 24,000 times, independently within each magnitude, preserving both weights and both group sizes. Compute D50 minus D45 within each draw. Quantiles 1/120 and 119/120 give two-sided 98.33% intervals per contrast, targeting 95% simultaneous coverage by Bonferroni.

| Contrast | Estimate | Adjusted interval | Planned condition |
| --- | ---: | ---: | --- |
| D45 | -0.0001038191 | [-0.0002775172, +0.0000734445] | Upper limit below zero failed |
| D50 | +0.0002766662 | [+0.0001054562, +0.0004502871] | Lower limit above zero passed |
| D50 minus D45 | +0.0003804852 | [+0.0001328878, +0.0006248275] | Lower limit above zero passed |

The earlier point estimates had the same signs and a larger difference of 0.00060101. The new data establish a change in the effect across selected groups. They do not show that keeping the older noise wins at 0.45 or that the weights are equivalent there.

## Counterexamples and stability

| Shift | Largest squared error saving from dropping | Largest cost from dropping |
| --- | --- | --- |
| 0.45 | 0.02893428 on ID 21050327 | 0.02417147 on ID 29975694 |
| 0.50 | 0.03773324 on ID 30811101 | 0.03584933 on ID 30445856 |

For example, at 0.50 dropping moved the estimated correlation from 0.25587 to 0.19106 on ID 30445856, further from 0.5. On ID 30811101 it moved from 0.13210 to 0.18756, closer to the target.

Omitting one eligible ID at a time left D45 between -0.00010697 and -0.00010120, D50 between +0.00027298 and +0.00028025 and the direct difference between +0.00037680 and +0.00038406. ID 21050327 had the largest influence on D45. ID 30811101 had the largest influence on the other two contrasts. These ranges describe single omissions only.

## What would distinguish the explanations?

The shift changes both the observed gap and the angle. It can change which histories qualify as well as which reference performs better. The comparison cannot locate a switching threshold or tell us how to observe the imposed magnitude on a recording. This is a synthetic calibration result. No whale recordings, [click matching](../../discoveries/click-imprint.md), caller assignments or listener outcomes entered the test.

Next, apply both magnitudes in the same direction to each new history. Use the same continuation and retain histories that pass both filters at both magnitudes. Compare the change in the effect within each history, resampling all four estimates together. This would target the common subset and remove the difference in group membership.

## Replay

From the repository root use Python 3.12.10 and NumPy 2.2.6. No external input files, recordings or pending PRs are required. The four-worker simulation writes only the eligible pairs if given a new filename in an existing directory. Omit `--records eligible.txt` for just the summary.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/noise-borrow/test_turn.py
python3 -I experiments/noise-borrow/turn.py --records eligible.txt
python3 -I -c "from pathlib import Path; import hashlib; print(hashlib.sha256(Path('eligible.txt').read_bytes()).hexdigest())"
```

Expect six fixture tests, a 16-line summary ending in `Reversal unresolved` and a header plus 133,750 eligible pairs. The records file uses UTF-8 and LF endings. Its SHA-256 is `0af22145140d71504b287ef04545eeb942d054f9cefb91203b3c5620fd83c184`. The script scores at full precision before printing the pairs to twelve decimals.

A separate implementation used SciPy 1.15.3 filtering, within-segment variances and adjacent differences for correlation. The filter counts, selected IDs and steps matched exactly. All summary values agreed at the printed precision. The independent values matched the printed pairs within 5.1e-13. Recomputing from those rounded pairs matched all 24,000 bootstrap draws and 133,750 omissions within 1.1e-14. This checks the calculation on the same random inputs. [Sources and reuse](../../SOURCES.md).
