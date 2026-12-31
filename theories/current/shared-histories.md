# Keeping the same histories reduced the change in error between shifts

T-2648 · @ivanbaluta · [#5250](https://github.com/DenisSergeevitch/whales2human/pull/5250) · 31 December 2026 · synthetic calibration

[Plan](https://github.com/ivanbaluta/whales2human/blob/aace65532987f2d78f8c9244cb851e3ef5054b95/experiments/noise-borrow/common-plan.md) · [Code fixed before simulation](https://github.com/ivanbaluta/whales2human/blob/c9318a407d62e29df527f842f4a95403d5b1d0db/experiments/noise-borrow/common.py) · [Results and omissions](../../experiments/noise-borrow/common.txt)

**Increasing the shift from 0.45 to 0.50 reduced the advantage of keeping older noise even on the same 55,984 histories.** The change was 0.00010066 in fixed minus zero RMSE. With separate selection it was 0.00037104. Both the shift and the changing membership mattered. On the common histories a switch in the better weight remains unresolved.

## Why hold the histories fixed?

[In #5249](https://github.com/ivanbaluta/whales2human/blob/c27b62fdb90d7f779a898d83ca204031aac15807/theories/current/shift-reversal.md) the cost of keeping older noise rose by 0.00038049 in root mean squared error (RMSE) from a shift of 0.45 to 0.50. A recount reproduced that contrast and the intervals. Each history had only one shift. Changing the shift could change the reference itself, which histories qualified, or both.

For sample planning we reapplied the filters at both magnitudes on the first 262,144 earlier histories, using the same sign and direction within each ID. Only 876 qualified twice. No estimates from those alternative views entered this test.

## What stays the same?

Each of 16,777,216 new histories (IDs 30902336-47679551) has three axes of Gaussian noise sampled at 12.5 Hz with lag-one correlation 0.5. Apply each shift to the original first 30 seconds in the same randomly signed direction. Keep the last 10 seconds and the following four seconds identical.

Before those four seconds begin, compute the three-axis means A of the oldest 30 seconds and B of the latest 10. The [RMS gap](../../experiments/noise-borrow/rms.py) is the root mean square of A minus B divided by the pooled within-segment standard deviation. Compare the older minus recent mean vectors from the first halves and the second halves of the two segments. Only this angle calculation skips the middle sample of each segment. Keep a view if the angle exceeds 60 degrees and the gap is at least 0.475. Use unrounded values.

| Shift | Angle over 60 degrees | Also gap at least 0.475 | Passed only here | Passed both shifts |
| --- | ---: | ---: | ---: | ---: |
| 0.45 | 1,316,846 | 127,826 | 71,842 | 55,984 |
| 0.50 | 757,788 | 140,492 | 84,508 | 55,984 |

Of the 212,334 histories passing at least once, 55,984 qualified twice. That common set accounts for 43.8% of those eligible at 0.45 and 39.8% at 0.50. The other 16,564,882 histories failed at both shifts and never entered the analysis.

For each history passing at least once, continue the noise process once from the end of the history. Subtract either B alone or 0.24691 A + 0.75309 B from the same four seconds and [estimate correlation](../../experiments/noise-borrow/borrow.py) from adjacent samples. Score against 0.5. The zero-weight estimates had to agree exactly. We excluded the failed view of every history passing only once from all scores. No other exclusions, tuning or changes after scoring.

## What changed within the same histories?

D is fixed minus zero RMSE. A positive D favors dropping. Compute each RMSE by averaging squared error across IDs before taking the root.

| Shift | Common RMSE zero | Common RMSE fixed | Common zero wins / ties / losses | Separate RMSE zero | Separate RMSE fixed |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0.45 | 0.07174544 | 0.07148546 | 27,901 / 0 / 28,083 | 0.07189699 | 0.07176786 |
| 0.50 | 0.07174544 | 0.07158612 | 28,165 / 0 / 27,819 | 0.07193137 | 0.07217327 |

C is the change in D from 0.45 to 0.50 among histories passing twice. On this set the zero-weight error cancels. We verified that C equals the difference between the two fixed-weight RMSEs, including in every bootstrap draw. S uses everyone who qualifies separately at each shift. R = S - C measures how the answer changes when we allow membership to vary.

Resample whole IDs from the union with replacement 20,000 times. Keep both eligibility flags and all estimates together, recomputing the three group sizes and all RMSEs in each draw. The 0.5th and 99.5th percentiles give 99% intervals for each of five planned contrasts, targeting 95% simultaneous coverage by Bonferroni.

| Contrast | Estimate | Adjusted interval |
| --- | ---: | ---: |
| D45 on common histories | -0.00025998 | [-0.00046439, -0.00005956] |
| D50 on common histories | -0.00015932 | [-0.00038142, +0.00005678] |
| C, change on common histories | +0.00010066 | [+0.00007772, +0.00012363] |
| S, change with separate selection | +0.00037104 | [+0.00023231, +0.00051111] |
| R, separate minus common change | +0.00027038 | [+0.00012889, +0.00041395] |

The lower limit for C exceeded zero. Keeping the older noise at 24.691% weight helped at 0.45 on the common set. At 0.50 the point estimate still favored keeping it, with an interval crossing zero. To claim a reversal the interval at 0.50 also had to favor dropping. The frequency of individual wins alone does not measure the size of the errors.

## Which histories changed the comparison?

Returning the histories eligible only at 0.45 moved D45 up by 0.00013085, to -0.00012913. Returning those eligible only at 0.50 moved D50 up by 0.00040123, to +0.00024191. The second change was larger, making R positive. Separate selection gave a contrast about 3.7 times the common one. This ratio describes these populations and cannot assign a causal share to selection.

A descriptive recount of the saved rows after scoring shows which filter separated the two groups. There were no additional tests by subgroup.

| Qualified only at | Histories | Failed at the other shift | RMSE zero at qualifying shift | RMSE fixed at qualifying shift |
| --- | ---: | --- | ---: | ---: |
| 0.45 | 71,842 | Angle only | 0.07201486 | 0.07198715 |
| 0.50 | 84,508 | RMS gap only | 0.07205427 | 0.07255963 |

To check this breakdown, group rows with exactly one pass flag by the qualifying shift. Inspect the other shift's gap and cosine. Compute the RMSE against 0.5 using `zero` and the fixed estimate at the qualifying shift only. No row in these groups failed both filters at the other shift. The pattern need not hold for other simulations.

## Counterexamples and sensitivity

On common history 39363675 increasing the shift moved the fixed estimate from 0.23095 to 0.23817, closer to 0.5. This was the largest squared error reduction, 0.00383431. On 42964507 it moved from 0.30441 to 0.29891, the largest increase of 0.00218167.

Omitting each of the 212,334 union IDs once left C between 0.00010040 and 0.00010115, S between 0.00036893 and 0.00037389 and R between 0.00026827 and 0.00027322. ID 39363675 had the largest influence on D45, D50 and C. ID 41354643 had the largest influence on S and R. The [summary](../../experiments/noise-borrow/common.txt) includes all five ranges.

This comparison uses a small selected subset of one Gaussian noise model. An observer cannot see both imposed shifts for a field recording. No recordings, [click matching](../../discoveries/click-imprint.md), caller assignments or listener outcomes entered this experiment.

Next, test whether dropping helps more at 0.50 among histories newly above the RMS threshold than among histories passing at both shifts. Use new paired histories and compare the two effects directly before interpreting the exploratory breakdown.

## Replay

From the repository root use Python 3.12.10 and NumPy 2.2.6. No recordings, extra inputs or pending PRs are needed. Use a new filename in an existing directory or omit `--records eligible.txt` for just the summary. The simulation uses four workers.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/noise-borrow/test_common.py
python3 -I experiments/noise-borrow/common.py --records eligible.txt
python3 -I -c "from pathlib import Path; import hashlib; print(hashlib.sha256(Path('eligible.txt').read_bytes()).hexdigest())"
```

Expect five fixture tests, a 16-line summary and a header plus 212,334 union rows. The records file uses UTF-8 and LF endings. SHA-256 is `0d810242d361036ead32251ddf882a6a2cd6c922410f19c6740c4acf22eab864`. Use the pass flags for selection. The script scores at full precision before printing the measurements to twelve decimals.

A separate implementation used SciPy 1.15.3 filtering, within-segment variances, correlation from adjacent differences and separate sums for the three disjoint membership groups. The eligible IDs, signs and flags matched exactly. All summary values agreed at printed precision. Independent measurements matched the saved rows within 5.1e-13. Recalculating from those rounded rows matched the independent 20,000 bootstrap draws and all omissions within 8e-15. This checks the same random inputs. [Sources and reuse](../../SOURCES.md).
