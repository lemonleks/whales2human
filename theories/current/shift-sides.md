# Neither side consistently produced the larger difference between read methods

T-2648 · @ivanbaluta · [#5094](https://github.com/DenisSergeevitch/whales2human/pull/5094) · 30 December 2026

[Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/6df140d9275a899547222a85f9b11ecea87c0cc2/experiments/shift-sides/plan.md) · [Program](../../experiments/shift-sides/shift.py) · [Tests](../../experiments/shift-sides/test_shift.py) · [Results by run](../../experiments/shift-sides/results.txt)

**Moving the neighbors together reproduced the difference between linear interpolation and nearest reads. We could not assign the larger effect to either side of the fixed pulse.** Across 128 new simulated records the preceding-minus-following difference was +0.00118 after control (95% interval -0.00391 to +0.00627). The interval allows either ordering.

[In #5092](https://github.com/ivanbaluta/whales2human/blob/9fd294ae74f9e00a2efe2f9ecfed3252f11a402a/theories/current/focal-shifts.md) we moved all neighbors together. Here we hold the focal pulse, the read positions and the early templates still. For each selected mark we move all pulses before it, all pulses after it or both groups. Each group moves 40 ms earlier and 40 ms later in separate trials. At 12.5 Hz that is half a sample.

## What changed when we moved one side?

The entries are mean **decreases** in the matched score after subtracting the unrelated train. A negative decrease means the score rose. The last column subtracts the nearest decrease from the linear one, using the unrounded values.

| Pulses moved | Linear | Nearest | Linear minus nearest |
| --- | ---: | ---: | ---: |
| Preceding only (P) | +0.00117 | +0.00589 | -0.00471 |
| Following only (F) | -0.00040 | +0.00550 | -0.00590 |
| Both sides (C) | +0.00082 | +0.01141 | -0.01059 |

The joint contrast C was -0.01442 before control and -0.01059 after control. Both 97.5% intervals were below zero (-0.01760 to -0.01125 and -0.01572 to -0.00546). The joint effect passed the [planned check](../../experiments/shift-sides/plan.md#test-on-128-new-records) after omitting any one run.

For the direct comparison D we subtract the following contrast from the preceding contrast on the same marks. Negative values mean a more negative contrast for preceding pulses. Positive values favor following pulses on that measure.

| Direction of motion | D before control | D after control | 95% interval after control |
| --- | ---: | ---: | ---: |
| 40 ms earlier | +0.01833 | +0.01964 | +0.01246 to +0.02683 |
| 40 ms later | -0.02023 | -0.01728 | -0.02474 to -0.00981 |
| **Average within record** | **-0.00095** | **+0.00118** | **-0.00391 to +0.00627** |

Only the average decided the side comparison. For a shift to earlier times the preceding pulses move away from the focal pulse and the following pulses move closer. For a shift to later times the roles reverse. The two directional results largely canceled. Both before and after control the average interval included zero in all 128 single omissions. After control 70 records gave positive D and 58 gave negative D. Run 842 gave -0.11513 and run 860 gave +0.10101.

The interaction C - P - F was +0.000025 (descriptive 95% interval -0.000019 to +0.000069). Averaging over the two possible orders gave -0.00470 for preceding and -0.00588 for following. Splitting the interaction equally leaves D unchanged.

## Which side had the closer neighbor?

We grouped the original pairs by the position of the closer adjacent pulse **before** any shift. All 128 records supplied pairs to both groups.

| Closer pulse | Pairs | D after control | Descriptive 95% interval |
| --- | ---: | ---: | ---: |
| Preceding | 1,361 | -0.01085 | -0.01768 to -0.00402 |
| Following | 1,363 | +0.01296 | +0.00627 to +0.01965 |

On average, the side with the closer pulse gave the more negative contrast. Giving both groups equal weight within records yielded D = +0.00105 (-0.00404 to +0.00614). These were planned descriptive checks. The two ends of a short gap can land in different groups. We also moved every pulse on a side, so we cannot tell whether the closest one alone accounts for the pattern.

**Next test.** On fresh simulations with a neighbor on each side, move only the closer adjacent pulse or only the farther adjacent pulse. Keep all other pulses and reads fixed. Compare the two shifts on the same marks in both time directions. A consistent advantage for the farther pulse would argue against the proximity explanation.

## What the score measures

Each record contains 32 early blocks for fitting [T-2648 templates](../../experiments/click-imprint/score.py) and 48 late blocks of 49 artificial pulses. Each split pulse occupies two samples. After taking second differences two pulses starting three floor indices apart share a sample. We used [#4975 matching](gap-match.md) to pair marks touching such a gap at both original rates (R) with marks touching one only at 10 Hz (W).

Of 301,056 late marks, 2,902 R and 18,312 W qualified with the nearest gap in [300, 320) ms. We matched 2,724 pairs without replacement within each record by closer side and gap within 0.5 ms. This left 178 R and 15,588 W unmatched. Records supplied 8 to 42 pairs. The mean of the record mean absolute mismatches was 0.14446 ms and the maximum mismatch was 0.49822 ms. We kept those pairs and the original pulse ordinals fixed in every condition, even in the independently timed control.

We keep the two amplitudes of a split pulse in their original order at selected marks and reverse them elsewhere. We compare this with moving whole groups of selected marks. We project the difference on the same early templates, then subtract the contribution with the focal pulse alone from that with the whole train. We compare dividing by the noise length with dividing by each read's own length. We take second differences minus raw reads, R minus W and 10 Hz minus 12.5 Hz. The unchanged 10 Hz term cancels in the shifts. Each record has equal weight. Uncertainty is across records.

[#4929](pulse-sides.md) removed neighbors at 10 Hz. Here the focal pulse stays in place during shifts at 12.5 Hz. Each intervention is local to a mark. It does not define a single recording for comparing rhythms. These [synthetic scores](../../SOURCES.md) cannot identify a caller or predict a listener's behavior.

## Replay

Run from the repository root with Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. No downloads or other branches are needed.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/shift-sides/test_shift.py
python3 -I experiments/shift-sides/shift.py
```

Expect nine tests. The replay checks the 18 fixed-center estimates from #5092 on 704-831 before running 832-959. Look for `#5092 replay R W pairs 2946 18443 2794`, `R W pairs unmatched R W 2902 18312 2724 178 15588`, `C level 0.975 decision supported` and `D level 0.95 decision unresolved`.

A separate implementation moved pulses by ordinal before rendering each local train. It confirmed the matches, contacts, both closer-side groups, all 3,584 new cell scores and the intervals for every single omission. The largest score difference was below 2.9e-15. Repeating the public command reproduced all 472 lines. No scoring rule changed after we saw the results.
