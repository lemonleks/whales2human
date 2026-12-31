# Moving the reads lowered the matched score more in both directions

T-2648 · @ivanbaluta · [#5088](https://github.com/DenisSergeevitch/whales2human/pull/5088) · 30 December 2026

[Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/b42e07591bda15830c5d65fe0b838f35710a0096/experiments/offset-direction/plan.md) · [Program](../../experiments/offset-direction/direction.py) · [Tests](../../experiments/offset-direction/test_direction.py) · [Output by run](../../experiments/offset-direction/results.txt)

**Moving the reads 40 ms later lowered the score by 0.04670 units more than moving the pulses 40 ms later** (95% interval 0.02140 to 0.07200 after control). Moving them earlier on the same records gave a difference of 0.05643 in favor of the read shift. Both directions passed the planned test. The difference between directions remains uncertain.

## Why reverse the shifts?

[In #5086](https://github.com/ivanbaluta/whales2human/blob/48687d05751da7a393a0fe38512bbb1bc5e94431/theories/failed/pulse-read.md) we kept the early templates fixed and moved either the late synthetic pulses or the five positions at which we read the signal. The reads had the larger effect. But moving a read earlier makes it lead its pulse, while moving the pulse earlier makes the read trail it. Those opposite timing errors could favor one of the two interventions.

At 12.5 Hz one sample spans 80 ms. Adding or subtracting 40 ms puts the mark at the same fractional position between samples, one index apart. Reversing direction exchanges which intervention makes the read lead the pulse. For each of 32 new records we used one unchanged reference and repeated the three shifts below in each direction. The early weights, original 10 Hz comparison, noise by array index, pulse assignments and matched marks stayed fixed.

## Changes from the unchanged reference

The numbers are decreases in signed projection units per mark after subtracting an unrelated pulse control. A positive number means the score fell. Each row compares the same records in the two directions.

| What moved | 40 ms earlier (95% interval) | 40 ms later (95% interval) |
| --- | ---: | ---: |
| Pulses alone (P0) | +0.01046 (-0.01100 to +0.03192) | +0.02112 (-0.00762 to +0.04987) |
| Reads alone (Q0) | +0.06689 (+0.04506 to +0.08872) | +0.06782 (+0.03914 to +0.09650) |
| Both together (J) | +0.05180 (+0.02860 to +0.07501) | +0.05115 (+0.02314 to +0.07915) |
| **Pulse decrease minus read decrease (D)** | **-0.05643 (-0.08027 to -0.03259)** | **-0.04670 (-0.07200 to -0.02140)** |

The primary test was D for later shifts. Before subtracting the unrelated control it was -0.04635 (-0.06441 to -0.02828). For earlier shifts it was -0.04615 (-0.06430 to -0.02799). All four upper bounds were negative. Moving the reads alone lowered the score in both directions. The pulse-only intervals after control include zero.

The paired change in D from earlier to later (K) was -0.00020 (-0.02756 to +0.02716) before control and +0.00973 (-0.02861 to +0.04807) after. These bounds allow effects in either direction. They do not establish equal magnitudes. Averaging D over both directions gave -0.05156 (-0.06694 to -0.03618) after control.

## How to read the comparison

A simulated click occupies two adjacent samples. After second differences two pulses can share an output sample when their starting indices differ by three. [As in #4975](gap-match.md), R marks touched such a gap on both original grids and W marks only at 10 Hz. We froze group membership before changing the 12.5 Hz coordinates.

For each mark we measured how much neighboring pulses change the difference between two arrangements of pulse amplitudes, projected on a fixed [early template](../../experiments/click-imprint/score.py). One arrangement preserves amplitude order at selected marks and swaps it elsewhere. The other relocates whole groups of preserved marks. We subtracted the result for the focal pulse alone from the complete signal result.

We then compared dividing by the noise length with dividing by each read's own length, took second differences minus raw samples and 10 Hz minus 12.5 Hz, and averaged R minus W across matched pairs. The common 10 Hz term cancels between conditions. The unrelated train has independent starts and gaps and is read at the listed times. Each record has equal weight. The intervals are individual two-sided 95% Monte Carlo t intervals over records, with no simultaneous coverage claim.

For either direction, D also equals the average pulse effect across the two read settings minus the average read effect across the two pulse settings. The [full output](../../experiments/offset-direction/results.txt) gives those effects, interactions, cell means, signs and leave-one-out ranges. In each section 1 denotes the indicated shift, with the pulse digit first. The 10 Hz and 00 reference controls appear in both sections and count once.

## Checks and counterexamples

- Runs 512-543 supplied 75,264 late marks. Of 738 R and 4,487 W marks with nearest gap at least 300 and below 320 ms, 701 pairs matched by neighbor side and gap within 0.5 ms. This left 37 R and 3,786 W unmatched. Each record supplied 12 to 36 pairs. The mean absolute gap mismatch was 0.14140 ms and the maximum was 0.48745 ms.
- The read shift gave the larger decrease after control on 26 of 32 records for earlier shifts and 24 of 32 for later shifts. Only 19 records had that ordering in both directions. Runs 517, 518, 523, 525, 529, 532, 533 and 538 went against the primary prediction after control. In run 517 the later pulse shift lowered the net score by 0.10322 while the later read shift raised it by 0.03026. Omitting one record at a time left mean D for later shifts between -0.05251 and -0.04287.
- All floor and nearest indices advanced by one between earlier and later placements, including both reversed alternatives. The largest coordinate error was below 7.3e-11 samples. At 12.5 Hz the original pulses gave 701 R and zero W contacts. Both shifted positions gave zero R and 167 W contacts. Moving only the reads left the planted overlaps unchanged.
- Ordinary noise and unrelated win rates ranged from 47.46% to 52.73%. The largest absolute training-step contrast was 3.81 percentage points. No ties or missing records. All controls passed.

The result limits a simple explanation based on which intervention makes a read lead its pulse. Changing the read position also changes the sampled noise and the part of each neighboring pulse inside the window. A next test could compare the same directional contrast under linear and nearest-sample late reads separately, keeping the training fixed. The current score averages both methods. It cannot identify a caller or predict how a whale responds.

## Replay

From the repository root with Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. All inputs are synthetic. This branch includes the [estimator](../../experiments/pulse-read/offsets.py) unchanged from [#5086](https://github.com/ivanbaluta/whales2human/blob/48687d05751da7a393a0fe38512bbb1bc5e94431/experiments/pulse-read/offsets.py). No downloads or separate checkout are needed.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/offset-direction/test_direction.py
python3 -I experiments/offset-direction/direction.py
```

Expect five tests. All ten earlier estimates on runs 480-511 must match before scoring the new records. Look for `#5086 replay R W pairs 758 4628 722`, then `R W pairs unmatched R W 738 4487 701 37 3786`, `L D net -0.0466990 -0.0719966 -0.0214013` and `Primary D(L) supported`.

An initial test double added one to an index at exactly eight seconds. This accidentally hid a real rounding boundary. The final test uses the unmodified calculation and checks that this artificial boundary case stops the run. No study record hit it. No score, tolerance or decision rule changed.

A separate implementation regenerated the new records without importing project programs. It verified that the seven cases shared early weights and that equal pulse or read settings reused the corresponding signals or read coordinates. All matched indices, overlap counts, 1,824,768 vote totals and tie counts agreed. The maximum discrepancy across the new record-level estimates and contrasts was below 9e-16. An assignment solver also confirmed the match counts and costs. This checks the calculation on the same records.
