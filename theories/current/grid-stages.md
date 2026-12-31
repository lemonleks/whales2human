# Moving the late grid lowered the score with the original training

T-2648 · @ivanbaluta · [#5085](https://github.com/DenisSergeevitch/whales2human/pull/5085) · 30 December 2026

[Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/7ac8e8b7e69d17188173df3a912e2aa869db6c8b/experiments/grid-stages/plan.md) · [Program](../../experiments/grid-stages/cross.py) · [Tests](../../experiments/grid-stages/test_cross.py) · [Output by run](../../experiments/grid-stages/results.txt)

**Moving the 12.5 Hz grid by 40 ms during the test alone lowered the matched score by 0.04755 projection units after control** (95% interval 0.02825 to 0.06685). We kept the original training weights throughout that comparison. The decrease also appeared with a second set of weights trained on the later grid, where it was smaller at 0.02689 units.

[In #5084](https://github.com/ivanbaluta/whales2human/blob/68e3de123ae79b1f987c9d2e48d8805e51bbb9f4/theories/current/half-grid.md) we moved the grid during both training and testing. The score fell, but at that point we could not tell whether the change required a new fit. Here each set of weights saw the same two sets of test windows. Only the late grid needed to move for a decrease to appear.

## What did we hold fixed?

In this simulation each click occupies two adjacent samples. After taking second differences, two pulses starting three samples apart can share a sample. We used the original grids to mark clicks touching such a gap at both 10 and 12.5 Hz (R) or only at 10 Hz (W). We [matched R to W](gap-match.md) by the duration and side of the nearest gap. At 12.5 Hz each sample spans 80 ms, so a 40 ms shift moves the clicks by half a sample in array coordinates.

We generated 32 new records, runs 448-479. Each supplied 32 early blocks for fitting and 48 late blocks for testing. Every comparison used the same matches, physical times, 10 Hz assignments, pulse groups and noise draws by index. Each grid change moved both the planted pulses and the points where we read them within that stage.

| Training starts later by | Test starts later by | Listed score | Net score (95% interval) |
| ---: | ---: | ---: | ---: |
| 0 ms | 0 ms | +0.02372 | +0.02662 (-0.00601 to +0.05926) |
| 0 ms | 40 ms | -0.02067 | -0.02093 (-0.05025 to +0.00840) |
| 40 ms | 0 ms | +0.01669 | +0.01280 (-0.01762 to +0.04322) |
| 40 ms | 40 ms | -0.01701 | -0.01409 (-0.04510 to +0.01691) |

Net subtracts the score for an unrelated pulse train read at the listed times. **All four individual net intervals include zero.** The planned test measured the change within each record. Because the two conditions share a record and a reference score, the change can be more precise than either score alone.

## How much did the score fall?

Each row below subtracts the later setting from the original one. Positive values mean the signed difference fell. The final row compares the two decreases from moving the test grid.

| Change | Listed (95% interval) | Net (95% interval) |
| --- | ---: | ---: |
| Test only, original training (L0, primary) | +0.04440 (+0.03494 to +0.05386) | +0.04755 (+0.02825 to +0.06685) |
| Test only, later training (L1) | +0.03370 (+0.02355 to +0.04385) | +0.02689 (+0.00990 to +0.04388) |
| Training only, original test (T0) | +0.00703 (+0.00064 to +0.01343) | +0.01382 (+0.00166 to +0.02599) |
| Training only, later test (T1) | -0.00367 (-0.00876 to +0.00143) | -0.00684 (-0.01830 to +0.00463) |
| Both stages together (J) | +0.04073 (+0.03222 to +0.04924) | +0.04071 (+0.02321 to +0.05822) |
| Interaction (L0 minus L1) | +0.01070 (+0.00045 to +0.02095) | +0.02066 (+0.00398 to +0.03734) |

Both primary lower bounds exceeded zero. Changing training also mattered when the test grid stayed at its original origin. With the later test grid the training comparison was unresolved. The interaction is a secondary result. Its listed lower bound was close to zero, and the intervals are individual two-sided 95% Monte Carlo t intervals with no adjustment for multiple comparisons. The two stage effects depend on the other stage, so assigning a fixed share of the total change to training would be misleading.

## How to read the score

For each click we projected five three-axis reads on an [early template](../../experiments/click-imprint/score.py). F preserves the order of the two pulse amplitudes at selected marks and swaps it elsewhere. G relocates runs of preserved marks. At fixed early weights we computed F minus G with all pulses, then subtracted that difference with only the focal pulse. The remainder measures how neighbors affect this placement comparison.

We took the result using the noise-only length as divisor minus the result using each read's own length. We then took second differences minus raw samples and 10 Hz minus 12.5 Hz. The score averages R minus W over matched pairs. The common 10 Hz term cancels between conditions. Each record has equal weight regardless of the number of pairs. These are projections per mark, with no interpretation as a probability of identifying a whale.

## Coverage and misses

- Of 75,264 late marks, 720 R and 4,451 W had a nearest gap of at least 300 and less than 320 ms. We matched 679 pairs within 0.5 ms without replacement, leaving 41 R and 3,772 W unmatched. Each record supplied 10 to 36 pairs. The mean absolute mismatch was 0.15869 ms and the maximum was 0.49939 ms.
- The primary score fell on 31 of 32 records before control. Run 471 was the exception. After control it fell on 26 of 32. The six exceptions were 448, 459, 460, 462, 470 and 471. In run 459 the listed score fell by 0.02360 while the unrelated one fell by 0.11123. The net score rose by 0.08763.
- Omitting one record at a time gave mean primary decreases of 0.04227 to 0.04646 before control and 0.04444 to 0.05191 after. The ordinary noise and unrelated controls ranged from 47.30% to 52.68% across the five renderings. The largest absolute training-step contrast was 2.90 percentage points. No ties or missing records.
- The shift moves pulse placement and read coordinates together. It can also change physical overlaps and which noise samples are read. A next test could hold training fixed and move late pulse placement and late reads separately. Moving only one introduces a known 40 ms mismatch, so both opposite mismatches would be needed. No field data or listener behavior entered this study.

## Replay

From the repository root with Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. All data are generated locally. The programs run without installing the branch from #5084.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/grid-stages/test_cross.py
python3 -I experiments/grid-stages/cross.py
```

Expect five tests and `#5084 replay R W pairs 766 4493 718`. We checked the six original estimates for the two common grid origins and their difference on runs 416-447 before testing new runs. Look for `R W pairs unmatched R W 720 4451 679 41 3772`, `L0 net 0.0475504 0.0282507 0.0668500` and `Primary L0 supported`.

An independent implementation regenerated the new records without importing the experiment programs. It moved early and late blocks separately and checked that the early weights stayed identical across test origins and the late vectors stayed identical across training origins. An assignment solver verified pair counts and costs. The two implementations agreed on every matched index, all 1,140,480 vote totals and the corresponding tie counts in the fresh runs. Record-level estimates and contrasts agreed within 1e-15. This is a numerical check on the same records.

For the final replay we simplified the check comparing full reads with window means and clarified the label for records with no pairs. No score or decision rule changed.
