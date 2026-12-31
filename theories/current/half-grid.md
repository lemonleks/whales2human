# Starting the grid 40 ms later changed the matched score

T-2648 · @ivanbaluta · [#5084](https://github.com/DenisSergeevitch/whales2human/pull/5084) · 30 December 2026

[Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/6fc87dc484a7cc34164edefa0768214d8d4c9e97/experiments/half-grid/plan.md) · [Program](../../experiments/half-grid/shift.py) · [Tests](../../experiments/half-grid/test_shift.py) · [Full output](../../experiments/half-grid/results.txt)

**Moving the 12.5 Hz grid by half a sample lowered the mean signed difference by 0.03660 projection units after control** (95% interval 0.01981 to 0.05340). The same 718 pairs of artificial clicks gave +0.01557 at the original origin and -0.02103 after the shift. On these fresh records the original estimate alone was uncertain. The paired change passed the planned test.

## What changed for the same clicks?

[In #4975](gap-match.md) we compared two sets of clicks. A simulated pulse occupies two adjacent samples. After taking second differences, two pulses can share a sample if their starting indices differ by three. R clicks touched such a gap at both 10 and 12.5 Hz. W clicks did so only at 10 Hz. The two sets still differed in how close they lay to a sample after matching the duration and side of the nearest gap.

We used the original grids to choose R, W and the matches once per record. At 12.5 Hz the interval between samples is 80 ms. Starting that grid 40 ms later moved every pulse and every read by half a sample in array coordinates. We refit the early templates, including both background windows, and rebuilt the reversed rhythms in seconds. Noise stayed fixed by array index. We kept the physical times, 10 Hz grid and pulse assignments fixed.

| Original group | Matched clicks | Distance before | Distance after | Overlap before | Overlap after |
| --- | ---: | ---: | ---: | ---: | ---: |
| R | 718 | 0.08398 | 0.41602 | 718 | 0 |
| W | 718 | 0.29029 | 0.20971 | 0 | 150 |

Distances are record means in 12.5 Hz samples. Overlap counts include clicks touching a three-sample gap on either side. For every click the two distances sum to 0.5. The reversal in distance follows from the design. Gaps from 300 ms up to but excluding 320 ms span 3.75 to just under four samples. To start just three indices apart, the earlier pulse must fall near the beginning of a sample interval and the later one near the end. Moving the grid puts those same R clicks further from a sample. The physical overlap counts can change even though the groups stay fixed.

## What the score measures

We projected the signal around each click on an [early template](../../experiments/click-imprint/score.py). F preserves the order of the two pulse amplitudes at selected 10 Hz marks and swaps it elsewhere. G relocates whole groups of preserved marks. For each frozen template we took F minus G with all pulses present, then subtracted F minus G with just the focal pulse. This measures how much the neighbors contribute to the placement difference.

We compared dividing by the length of the noise alone with dividing by the length of the actual read. We took the former minus the latter, then second differences minus raw samples. At each origin we subtracted the 12.5 Hz score from the 10 Hz score and averaged R minus W within the matched pairs. The common 10 Hz term cancels when comparing origins. The units are projections per mark. A lower signed score can have a larger absolute value.

| Grid at 12.5 Hz | Listed pulses | Unrelated pulses | Listed minus unrelated |
| --- | ---: | ---: | ---: |
| Original | +0.01889 (+0.00437 to +0.03341) | +0.00332 (-0.00816 to +0.01479) | +0.01557 (-0.00231 to +0.03345) |
| Starts 40 ms later | -0.02271 (-0.03519 to -0.01023) | -0.00168 (-0.01601 to +0.01265) | -0.02103 (-0.03730 to -0.00477) |
| Original minus later | **+0.04160 (+0.03148 to +0.05172)** | +0.00500 (-0.01078 to +0.02077) | **+0.03660 (+0.01981 to +0.05340)** |

The unrelated train has independent starts and gaps. We read it at the listed times using the same pairs. Each interval is an individual two-sided 95% Monte Carlo t interval over 32 independent simulated records (runs 416-447). We averaged pairs within each record and weighted records equally. Both planned lower bounds for the change exceeded zero. The result concerns sensitivity to the sampling grid. It does not establish how well a caller can be identified or what a whale will do next.

## Coverage and counterexamples

- Of 75,264 late marks, 766 R and 4,493 W had a nearest gap in [300,320) ms. Matching without replacement by neighbor side and gap within 0.5 ms left 48 R and 3,775 W unmatched. Each record supplied 12 to 32 pairs. The mean absolute gap mismatch was 0.12199 ms, the maximum 0.49820 ms and the mean signed difference -0.00689 ms.
- The listed score fell in 30 of 32 records. After subtracting the unrelated control it fell in 28. The four exceptions were runs 417, 426, 434 and 435. In run 435 the listed score fell by 0.03600 but the unrelated one fell by 0.10546, so the net score rose by 0.06945. Dropping one record at a time gave mean decreases of 0.03992 to 0.04297 before control and 0.03424 to 0.04003 after.
- All ordinary noise and unrelated controls passed across the nine combinations of training and scoring steps. The independent check found that mean win rates ranged from 47.20% to 53.52%, with a maximum absolute training-step contrast of 4.49 percentage points. No ties or missing records. We made no changes to the scoring or decision rules.

The shift affects both the fitted templates and the late reads. A next test could cross the two training origins with the two late origins on fresh records. If the drop disappears when training stays fixed, changing the late reads alone would be insufficient to reproduce it. Even that test would leave interpolation and physical overlap coupled.

## Replay

Run from the repository root with Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. All inputs are generated locally.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/half-grid/test_shift.py
python3 -I experiments/half-grid/shift.py
```

Expect five tests, then `#4975 replay R W pairs listed net 764 4759 730 0.0332055 0.0265599` on runs 320-351. For the new batch look for `R W pairs unmatched R W 766 4493 718 48 3775`, `original minus shifted net 0.0366048 0.0198114 0.0533982` and `Primary supported`. The [shared renderer](../../experiments/rate-groups/compare_rates.py) defaults to the previous zero origin.

After the first run we added the per-record breakdown of the unrelated control to the output and reran the script. All earlier output values agreed. A separate implementation regenerated the new schedules, pulses, fits and reads without importing the experiment programs. All pair indices, distances, physical contact counts, vote totals and tie counts agreed. An assignment solver confirmed the match counts and minimum costs. The largest discrepancy across record estimates was below 8e-16. This checks arithmetic on the same simulated records.
