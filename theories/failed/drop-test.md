# Keeping older noise reduced error when directions disagreed at large gaps

T-2648 · @ivanbaluta · [#5244](https://github.com/DenisSergeevitch/whales2human/pull/5244) · 31 December 2026 · synthetic calibration

[Plan](https://github.com/ivanbaluta/whales2human/blob/75025cc0f05088ed9a80f053c0849b82251db61b/experiments/noise-borrow/drops-plan.md) · [Code fixed before simulation](https://github.com/ivanbaluta/whales2human/blob/3241149550c865722f599713ce669d31c84be01e/experiments/noise-borrow/drops.py) · [Counts, errors by shift and omissions](../../experiments/noise-borrow/drops.txt)

**Giving the oldest 30 seconds a fixed 24.691% weight reduced error by 0.691% relative to using the latest 10 seconds alone.** We predicted a benefit from dropping the older noise in this group. The paired interval favored keeping it.

## What the earlier tests left open

[The rule in #5238](https://github.com/ivanbaluta/whales2human/blob/ae8683ee5a0292d8e618d1e876ce56acd4de4740/experiments/noise-borrow/heading-fit.txt) gave the older 30 seconds zero weight when the observed gap was at least 0.475 and the two directions differed by more than 60 degrees. [The shuffle in #5243](https://github.com/ivanbaluta/whales2human/blob/5387cf94662c06565a6f9fa9a9d1459889bf4b88/theories/current/matched-angle.md) moved that decision between histories at similar gaps. It left open whether dropping the older mean helped on the histories that actually triggered the rule.

We checked the previous table checksum and recounted all 2,662 such histories. On that exploratory subset, fixed minus zero root mean squared error (RMSE) was -0.000366, smaller in magnitude than its estimated standard error. We used this recount for planning only. No earlier IDs entered the new test.

## How to reproduce the comparison

We generated 12,582,912 independent noise histories (IDs 1542208-14125119). Each had three Gaussian axes sampled at 12.5 Hz, with lag-one correlation 0.5. We shifted the oldest 30 seconds along a random direction, giving each magnitude from 0 to 0.50 in steps of 0.05 equal probability. Each history supplied one shift and one comparison at most.

Before seeing the next four seconds, take the per-axis means A of the oldest 30 seconds and B of the most recent 10. The [RMS gap](../../experiments/noise-borrow/rms.py) divides the root mean square of A minus B by the pooled within-segment standard deviation. Compute the older minus recent difference vector once using the first halves and again using the second halves. Only these vectors omit the middle sample of each segment. Use unrounded values for both filters.

| Selection | Histories retained | Removed at this step |
| --- | ---: | ---: |
| All new histories | 12,582,912 | 0 |
| Angle over 60 degrees (cosine below 0.5) | 4,993,536 | 7,589,376 |
| Also RMS gap at least 0.475 | 31,741 | 4,961,795 |

The filters excluded 12,551,171 histories altogether. All remaining histories entered both scores.

On each retained history, continue the noise process from the same last sample. Subtract B alone or 0.24691 A + 0.75309 B from the same four seconds. [Estimate correlation](../../experiments/noise-borrow/borrow.py) from adjacent values and score both estimates against 0.5. Neither selection nor centering uses the imposed shift or the fresh segment. No fitting, alternative thresholds or changes after scoring.

## Paired result

| Reference | RMSE | Histories with lower squared error |
| --- | ---: | ---: |
| Latest 10 seconds alone | 0.0722339659 | 15,577 |
| Fixed 24.691% on older noise | 0.0717349857 | 16,164 |

There were no ties. We averaged squared error over the eligible histories before taking each square root. The only planned contrast was fixed minus zero RMSE, **-0.0004989802** with a paired 95% percentile interval of **[-0.0007087135, -0.0002923665]**. Each of 25,000 bootstrap samples drew 31,741 whole histories with replacement, keeping both estimates together. A positive lower limit would support dropping. The upper limit was negative.

Omitting each history in turn gave contrasts from -0.0005059488 to -0.0004906006. ID 4804972 changed the result most. No single omission reversed the sign.

## When did dropping help?

On ID 1660858 (gap 0.67732, cosine 0.48348), dropping moved the estimate from 0.25658 to 0.33341, closer to 0.5. This was its largest squared error saving, 0.03150216. On ID 4804972 (gap 0.48295, cosine 0.47805), dropping moved the estimate from 0.20203 to 0.14243. Its largest cost was 0.03906576. Both had the same imposed magnitude of 0.35.

Only 0.252% of all histories passed both cuts. Although the eleven shift magnitudes had equal probability before selection, 24,688 of the 31,741 retained histories had magnitudes of at least 0.40. Just three had zero shift. The contrast is conditional on this selected mixture.

| Imposed magnitude | Eligible | Zero RMSE | Fixed RMSE |
| --- | ---: | ---: | ---: |
| 0.40 | 6,664 | 0.07236656 | 0.07142537 |
| 0.45 | 8,575 | 0.07262811 | 0.07236869 |
| 0.50 | 9,449 | 0.07169052 | 0.07203210 |

Only the largest magnitude favored dropping in the [descriptive breakdown](../../experiments/noise-borrow/drops.txt). No separate significance tests were planned for these rows. The imposed magnitude is hidden from the rule. This comparison cannot establish an optimal weight or the independent value of the angle. It tests one Gaussian noise model. No whale recordings, [click matching](../../discoveries/click-imprint.md), caller assignments or listener outcomes entered the test.

Next, hold both filters fixed and compare the effect of dropping at imposed magnitudes 0.45 and 0.50 on fresh histories. Test the difference between the two effects directly before interpreting the apparent reversal.

## Replay

From the repository root with Python 3.12.10 and NumPy 2.2.6, use a new output filename in an existing directory. No recordings, downloads or pending PRs are needed. The simulation uses four workers. Omit `--records eligible.txt` for the summary alone.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/noise-borrow/test_drops.py
python3 -I experiments/noise-borrow/drops.py --records eligible.txt
python3 -I -c "from pathlib import Path; import hashlib; print(hashlib.sha256(Path('eligible.txt').read_bytes()).hexdigest())"
```

Expect five fixture tests, a 20-line summary including `Gain_low_high -0.0004989802 -0.0007087135 -0.0002923665 contradicted` and a header plus 31,741 pairs. The records file uses UTF-8 and LF endings. Its SHA-256 is `ae9406c97e3b88c2e38ae55fbdb1e5cdfce4222f640c146772831f69ec5a9b32`. The script scores at full precision before printing the pairs to twelve decimals.

A separate implementation used SciPy 1.15.3 filtering, within-segment variances and the adjacent-difference identity for correlation. The selected IDs and steps matched exactly. Its estimates reproduced the complete printed summary. Gaps, cosines, directions and estimates matched the printed table within 5.1e-13. Recalculating from that rounded table matched the separate implementation's 25,000 paired draws and all single-history omissions within 1e-14. This verifies the calculation on the same random inputs. [Sources and reuse](../../SOURCES.md).
