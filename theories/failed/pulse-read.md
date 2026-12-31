# Moving the read positions lowered the score more than moving the pulses

T-2648 · @ivanbaluta · [#5086](https://github.com/DenisSergeevitch/whales2human/pull/5086) · 30 December 2026

[Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/5fb7df2a8477549c490b36f47d4d1aad84fa0bec/experiments/pulse-read/plan.md) · [Program](../../experiments/pulse-read/offsets.py) · [Tests](../../experiments/pulse-read/test_offsets.py) · [Output by run](../../experiments/pulse-read/results.txt)

**The predicted ordering failed.** With the original training held fixed, shifting only the read positions lowered the score by 0.06346 units after control. Shifting only the synthetic pulses gave a decrease of 0.01562, with an interval that included zero. The paired difference in favor of the read shift was 0.04784 projection units per mark (95% interval 0.02491 to 0.07078).

## What moved?

[In #5085](https://github.com/ivanbaluta/whales2human/blob/623d264ce42e0acccf34f4d2406401603911392d/theories/current/grid-stages.md), the score fell when we moved the test grid by half a sample at 12.5 Hz without changing the training. Moving that grid changed two things at once. Each artificial click landed at a different position between samples. The five points at which we read the signal also moved. We expected the first change to matter more because it could alter which pulses physically overlapped.

We shifted the late pulses, the late read positions or both by 40 ms toward earlier array coordinates. At 12.5 Hz a sample spans 80 ms. In the two single shifts the read is therefore either half a sample early or half a sample late relative to the listed pulse. In the joint shift the two stay aligned. Each early template stayed fixed across all four cases. Noise stayed fixed by array index.

| Case | Pulse position | Read position | Listed score | Net score (95% interval) |
| --- | --- | --- | ---: | ---: |
| 00 | Original | Original | +0.01487 | +0.02769 (+0.00076 to +0.05462) |
| 01 | Original | 40 ms earlier | -0.04649 | -0.03578 (-0.06806 to -0.00349) |
| 10 | 40 ms earlier | Original | +0.00358 | +0.01207 (-0.01591 to +0.04004) |
| 11 | 40 ms earlier | 40 ms earlier | -0.02348 | -0.01079 (-0.03654 to +0.01495) |

Net subtracts the same comparison with an unrelated pulse train read at the listed times. The intervals use the paired records, with individual two-sided 95% Monte Carlo t intervals across 32 independent simulations. The four levels share records. The direct comparison below accounts for that pairing.

## Which shift had the larger effect?

Positive numbers in this table mean that the signed score fell. P compares pulse positions, Q compares read positions. We averaged each effect over the two settings of the other factor. The planned comparison D is the average pulse decrease minus the average read decrease. This is also the difference between cases 01 and 10. It compares the two single shifts directly.

| Comparison | Listed (95% interval) | Net (95% interval) |
| --- | ---: | ---: |
| Pulse shift with original reads (P0) | +0.01129 (+0.00178 to +0.02080) | +0.01562 (-0.00308 to +0.03432) |
| Pulse shift with earlier reads (P1) | -0.02301 (-0.03800 to -0.00802) | -0.02498 (-0.04420 to -0.00576) |
| Read shift with original pulses (Q0) | +0.06136 (+0.04773 to +0.07499) | +0.06346 (+0.04903 to +0.07790) |
| Read shift with earlier pulses (Q1) | +0.02706 (+0.01941 to +0.03471) | +0.02286 (+0.00984 to +0.03588) |
| Average pulse decrease (P) | -0.00586 (-0.01583 to +0.00411) | -0.00468 (-0.02130 to +0.01194) |
| Average read decrease (Q) | +0.04421 (+0.03621 to +0.05220) | +0.04316 (+0.03289 to +0.05344) |
| **P minus Q (D, primary)** | **-0.05007 (-0.06601 to -0.03413)** | **-0.04784 (-0.07078 to -0.02491)** |
| Both shifts together (J) | +0.03835 (+0.02983 to +0.04686) | +0.03848 (+0.02307 to +0.05389) |
| Interaction (P0 minus P1) | +0.03430 (+0.01904 to +0.04956) | +0.04060 (+0.02233 to +0.05887) |

Both upper bounds for D were negative. The read shift lowered the score at either pulse position. The average effect of shifting pulses was unresolved. Once the reads were already earlier, moving the pulses to meet them raised the net score by 0.02498. This partly reversed the read-only decrease. The interaction and other secondary intervals have no adjustment for multiple comparisons.

## What the score measures

A simulated pulse occupies two raw samples. After second differences, pulses starting three samples apart can share an output sample. As in [#4975](../current/gap-match.md), R marks touch a gap of three starting indices at both original rates, W only at 10 Hz. We fixed the labels and matches before moving anything. At 12.5 Hz the original pulses gave 722 R and zero W marks touching such a gap. Moving the pulses changed these counts to zero R and 149 W. Moving only the reads left the physical overlaps unchanged.

We projected each mark on a fixed [early template](../../experiments/click-imprint/score.py). F keeps the order of pulse amplitudes at selected 10 Hz marks and swaps it elsewhere. G relocates whole runs of preserved marks. We took F minus G with all pulses present and subtracted that change with only the focal pulse. We kept its actual planted indices even when reading elsewhere.

For that neighbor contribution we took normalization by the noise length minus normalization by the read's own length, then second differences minus raw samples and 10 Hz minus 12.5 Hz. The score averages R minus W across the matched pairs. The 10 Hz term cancels when we compare shifts. This is a signed projection per mark. It cannot tell us who made a click or whether another whale responded.

## Coverage and counterexamples

- Runs 480-511 supplied 75,264 late marks in 32 records. Requiring the nearest gap to be at least 300 and less than 320 ms left 758 eligible R and 4,628 eligible W. We matched 722 pairs by neighbor side and gap within 0.5 ms without replacement, leaving 36 R and 3,906 W unmatched. Each record supplied 12 to 32 pairs and had equal weight. The mean absolute gap mismatch was 0.12950 ms and the maximum 0.49174 ms.
- The read shift gave the larger decrease in 28 of 32 records before control and 26 of 32 after. The pulse shift won after control on runs 487, 490, 498, 503, 506 and 511. Run 511 gave D = +0.12939 after control. In run 488 the read shift lowered the net score by 0.14625 and the pulse shift raised it by 0.02816. The [per-record table](../../experiments/pulse-read/results.txt) includes both changes and D for each record.
- Leaving out one record at a time gave mean D from -0.05268 to -0.04624 before control and -0.05356 to -0.04376 after. All noise and unrelated controls passed. Ordinary win rates ranged from 47.48% to 52.38%, with a maximum absolute training-step contrast of 3.30 percentage points. There were no ties or missing records.

Changing a read position can change the sampled noise, the neighbors in the window and the timing relative to the pulse. The two mismatches also have opposite directions. To check direction dependence, repeat the four conditions with offsets of 40 ms toward later coordinates on fresh records. At this rate the two directions have the same fractional sample positions but differ by one whole sample in index. A reversal of the ordering would rule out a general claim that moving the reads matters more.

## Replay

Use Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3 from the repository root. No downloads, field recordings or checkout of #5085.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/pulse-read/test_offsets.py
python3 -I experiments/pulse-read/offsets.py
```

Expect six tests and `#5085 replay R W pairs 720 4451 679`. The two aligned cases reproduced the six planned estimates for runs 448-479 before any fresh scores. On new records look for `R W pairs unmatched R W 758 4628 722 36 3906`, `D net -0.0478427 -0.0707754 -0.0249101` and `Primary D contradicted`.

A separate implementation regenerated the signals and estimates without importing the experiment programs. It checked that the early weights matched across all four cases, the planted signal stayed fixed at each pulse offset and the coordinates and noise lengths stayed fixed at each read offset. The two implementations agreed on all matched indices, physical overlap counts, 1,140,480 vote totals and the corresponding tie counts on fresh records. The largest difference across estimates and contrasts was below 1e-15. An assignment solver also confirmed the number and cost of the matches.

For the final run we clarified the label of the training-step control and simplified how the per-record rows are printed. The scoring and decision rules stayed fixed.
