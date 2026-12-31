# Moving neighboring pulses produced the larger difference between read methods

T-2648 · @ivanbaluta · [#5092](https://github.com/DenisSergeevitch/whales2human/pull/5092) · 30 December 2026

[Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/0e085fc6c24251674733967733743bbb7ff630ec/experiments/focal-shifts/plan.md) · [Program](../../experiments/focal-shifts/focal.py) · [Tests](../../experiments/focal-shifts/test_focal.py) · [Per-record results](../../experiments/focal-shifts/results.txt)

**Moving the neighbors alone produced a gap of 0.01212 units between the two read methods. Moving the focal pulse alone produced a gap of 0.00048.** The paired difference was 0.01165 (95% interval 0.00716 to 0.01614). It held after omitting any one of 128 new simulated records. The focal effect was small but measurable in this simulation (descriptive 95% interval for linear minus nearest -0.00092 to -0.00003).

## What moved?

[In #5091](https://github.com/ivanbaluta/whales2human/blob/a6dc4dcab71996bda5f9bfdbab8b654ebe792bd1/theories/current/read-components.md) the pulses moved together while we kept the read positions fixed. For each selected mark we now move its own pulse, all the other pulses, or both. We repeat each shift 40 ms earlier and 40 ms later. At 12.5 Hz this is half a sample.

We read the same five positions with either linear interpolation or the nearest sample and use the same two early templates for each method. The following are average **decreases** from the unchanged score in signed projection units per mark. We average directions within each record and subtract the unrelated pulse control.

| Shift | Linear | Nearest | Linear minus nearest |
| --- | ---: | ---: | ---: |
| Focal pulse alone (U) | 0.00036 | 0.00083 | -0.00048 |
| Neighbors alone (V) | 0.00412 | 0.01624 | -0.01212 |
| All pulses together (C) | 0.00326 | 0.01623 | -0.01298 |

Negative values in the last column mean that the decrease was greater with nearest reads. All contrasts use the unrounded estimates.

### Did the earlier result hold?

The joint contrast C was -0.01590 after control on the previous 128 records. On the new records it was -0.01410 before control (97.5% interval -0.01763 to -0.01057) and **-0.01298 after control** (-0.01824 to -0.00771). Both upper bounds were negative, so the planned comparison of the two separate shifts went ahead.

### Comparing the shifts directly

D is the difference between the last-column values for neighbors and focal pulse, V minus U. It measures how much more the method comparison changes when we move the neighbors. We paired the two changes on the same marks before averaging across records.

| D | Before control | After control, 95% interval |
| --- | ---: | ---: |
| 40 ms earlier | -0.01455 | -0.01319 (-0.01967 to -0.00672) |
| 40 ms later | -0.01062 | -0.01011 (-0.01672 to -0.00349) |
| **Direction average** | **-0.01258** | **-0.01165 (-0.01614 to -0.00716)** |

The primary direction average passed both before control (95% interval -0.01546 to -0.00971) and after control. The two directions are descriptive checks. Intervals use simulated records as the unit, with equal weight per record and no simultaneous coverage claim.

The shifts need not add exactly. Their interaction K = C - U - V was -0.00038 after control (descriptive 95% interval -0.00134 to +0.00058). To account for both orders, we averaged each pulse group's effect when moved first and when moved second. That allocates half the interaction to each group. The resulting shares were -0.00067 for the focal pulse and -0.01231 for its neighbors. They add to C and their difference still equals D. Other allocations are possible.

## Exceptions and stability

- C was negative after control in 94 of 128 records. D was negative in 92. Run 714 had the largest reversal of D (+0.07083). Its focal contrast was +0.00157 and the neighbor contrast was +0.07241. All 26 pairs from that record stayed in the test.
- Both tests still passed in all 128 single-record omissions. Mean D after control ranged from -0.01230 to -0.01102. Dropping run 792 gave the least favorable upper bound after control for both D (-0.00667) and C (-0.00723).
- The contact pattern changed even with fixed reads. Among matched R and W marks, 2,794 R and no W touched a three-sample gap at 12.5 Hz originally. Moving all pulses half a sample in either direction gave zero R and 622 W contacts. Moving just the focal pulse earlier gave 1,472 R and 877 W contacts. Moving just its neighbors earlier gave 1,398 R and 916 W. We kept the original labels throughout.

## What the score measures

A simulated pulse occupies two samples. Two pulses starting three indices apart share a sample after taking second differences. We [matched](gap-match.md) marks touching such a gap at both original rates (R) to marks touching one only at 10 Hz (W). On runs 704-831 there were 301,056 late marks. Among 2,946 R and 18,443 W with the nearest gap in [300, 320) ms, 2,794 pairs matched on neighbor side and gap within 0.5 ms without replacement. That left 152 R and 15,649 W unmatched. Each record supplied 6 to 44 pairs. The average of the record mean absolute gap mismatches was 0.13814 ms and the maximum mismatch was 0.49913 ms.

The score compares two arrangements of split pulse amplitudes. One preserves their order at selected marks and reverses it elsewhere. The other moves whole groups of preserved marks. We project the difference on templates from 32 early blocks. In 48 late blocks we subtract the score with the focal pulse alone from the score with every pulse. We compare dividing each read by the length of the noise alone with dividing by the read's own length. Finally we take second differences minus raw samples, 10 Hz minus 12.5 Hz and R minus W. The unchanged 10 Hz reference cancels from the shifts.

**Why the focal pulse can still matter.** With a fixed noise divisor the focal contribution cancels from the subtraction. When each read is divided by its own length the focal pulse can change that length. The comparison therefore depends on normalization as well as the samples captured in the read.

Each intervention is local to its mark. A pulse can be focal in one read and a neighbor in another. In the unrelated control the focal pulse follows the same block and ordinal, even outside the read. The mixed placements do not define a single recording for a rhythm-choice test. This is a check of a simulated estimator. It cannot identify a caller or predict a whale's response.

[An earlier study](pulse-sides.md) removed pulses on either side at 10 Hz. A next test could keep the focal pulse fixed, move only the pulses preceding it or only those following it and compare those shifts directly at 12.5 Hz. Both groups would move earlier and later so that neighbor side and shift direction stay separate.

## Replay

From the repository root with Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. No downloads, private inputs or other branches are needed.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/focal-shifts/test_focal.py
python3 -I experiments/focal-shifts/focal.py
```

Expect seven tests and `#5091 replay R W pairs 2908 18450 2756`. The replay checks 18 estimates on 576-703 using only the unchanged and two joint placements. Look for `R W pairs unmatched R W 2946 18443 2794 152 15649`, `C level 0.975 decision supported` and `D level 0.95 decision supported`.

The first edge test expected a floor change from 17.8 to 17.3. Both floor to 17. We corrected the expected contact count and added a case that crosses the boundary. No scoring rule changed. A separate implementation rebuilt all 49 pulse positions for each selected mark. It confirmed the pairs, contacts, 3,584 new scores and all omission intervals. The largest score discrepancy was below 2.1e-15.
