# Moving pulses had a smaller effect with linear interpolation

T-2648 · @ivanbaluta · [#5091](https://github.com/DenisSergeevitch/whales2human/pull/5091) · 30 December 2026

[Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/83216e05e89e6efe8225d6a1c64ee58dc2e78c67/experiments/read-components/plan.md) · [Program](../../experiments/read-components/components.py) · [Tests](../../experiments/read-components/test_components.py) · [Results by run](../../experiments/read-components/results.txt)

**With the read positions fixed, moving the simulated pulses by 40 ms reduced the score by 0.00855 with linear interpolation and 0.02445 with the nearest sample.** The difference of 0.01590 held after removing any one of 128 new records. With the pulses fixed, moving the read positions lowered the score under both methods. The difference between methods for that intervention remains uncertain.

## What changed since #5090?

[The earlier test](https://github.com/ivanbaluta/whales2human/blob/638d83d679e006c9531dc7af9fece517ecd9965a/theories/current/late-reads.md) found a larger gap between the two interventions with linear interpolation. That gap could grow because moving pulses mattered less, moving reads mattered more, or both. We separated those possibilities after seeing the earlier result. Half of the 32 intervals for the gap included zero when we dropped one record at a time.

Here we specified both component tests and the omission checks in advance. We replayed the old records separately. The estimates below use only runs 576-703. The unit of uncertainty is one simulated record, regardless of pair count. Both methods shared the same early templates, matched marks and noise draws within each record. A 40 ms shift is half a sample at 12.5 Hz.

## Effects on the same 2,756 pairs

These are decreases in signed projection units per mark after subtracting an unrelated pulse train. A positive value means the score fell. Each estimate averages the two directions within a record and weights the 128 records equally.

| What moved | Linear | Nearest | Linear minus nearest, adjusted for the unrelated train |
| --- | ---: | ---: | ---: |
| Pulses alone (P0) | 0.00855 | 0.02445 | **C = -0.01590** (97.5% interval -0.02046 to -0.01134) |
| Read positions alone (Q0) | 0.07277 | 0.06478 | **T = +0.00799** (97.5% interval -0.00143 to +0.01742) |
| P0 minus Q0 | -0.06423 | -0.04033 | **B = -0.02389** (95% interval -0.03088 to -0.01691) |

The individual 95% interval for the linear pulse decrease includes zero (-0.00012 to +0.01721). The direct paired comparison C tests the difference between the two methods on the same records.

We first tested B = C - T with the same rule as in #5090. Before subtracting the unrelated train, B was -0.02355 (-0.02993 to -0.01718). Both upper bounds were negative. In #5090 the net estimate was -0.01932 on 32 other records. We did not pool the batches.

Passing that test allowed the two planned component comparisons. We used two-sided 97.5% t intervals for each, with a Bonferroni adjustment for the two claims. Each needed agreement before and after control. Before control C was -0.01495 (-0.01780 to -0.01211) and T was +0.00860 (+0.00072 to +0.01648). **Only C passed both checks.** The interval for T after control allows a small difference in the opposite direction. The read contrast remains uncertain. The data do not show whether the pulse contrast explains the full gap.

### Counterexamples and omissions

| Prediction | Records in the predicted direction after control | Single omissions passing both bounds | Net intervals including zero after omission |
| --- | ---: | ---: | ---: |
| B below zero | 97/128 | 128/128 | 0/128 |
| C below zero | 101/128 | 128/128 | 0/128 |
| T above zero | 69/128 | 1/128 | 127/128 |

- B remained between -0.02517 and -0.02310 after control when dropping one record. Its least favorable upper bound was -0.01624 without run 607. For C the means ranged from -0.01644 to -0.01545 and the least favorable upper bound was -0.01097 without 697.
- Run 625 gave the strongest reversal of B (+0.13824). Its C was -0.04436 and T was -0.18260. Removing it was the only omission where T passed both checks (+0.00949 after control, interval +0.00063 to +0.01835). We kept it. Run 598 went against the pulse prediction (C = +0.05251).
- The extra decrease from shifting reads compared with shifting pulses was positive in each direction on average. For earlier and later shifts it was 0.06785 and 0.06060 with linear interpolation, 0.04723 and 0.03343 with nearest reads. Only 62 of 128 records gave that ordering in all four comparisons. [Every record](../../experiments/read-components/results.txt) includes the directional contrasts and all three tests.

## How we measured the change

A split pulse occupies two samples. Pulses three starting indices apart can share a sample after taking second differences. We [matched](gap-match.md) marks touching such a gap at both original rates (R) to those touching one only at 10 Hz (W). The nearest gap had to be in [300, 320) ms. We required the same neighbor side and at most 0.5 ms difference, without replacement. We froze the pairs before shifting anything.

Each record has 32 early training blocks, an empty slot and 48 late blocks of 49 marks. We scored five samples around each late mark using either linear interpolation or the nearest sample. Each method used the same two early fits. We moved either the late pulses or the read positions 40 ms earlier and later, plus both together and the unchanged reference. The 10 Hz comparison never moved.

The score measures the contribution of neighboring pulses to a contrast between two arrangements of split amplitudes. We projected the difference on fixed templates and subtracted the contribution of the focal pulse alone. We compared dividing by the noise length with dividing by each read's own length, then took second differences minus raw samples, 10 Hz minus 12.5 Hz and R minus W. The unchanged 10 Hz term cancels when comparing shifts. The control reads the listed times with an independently timed train of pulses.

## Checks and limits

- Replay on 544-575 reproduced 638 pairs, all 18 estimates and the 16 intervals including zero from #5090. In the new batch, 2,908 R and 18,450 W marks qualified among 301,056 late marks. We matched 6 to 41 pairs per record, leaving 152 R and 15,694 W unmatched. The average of the record mean absolute gap mismatches was 0.13705 ms and the maximum was 0.49707 ms.
- In 150,333 cases the earlier read kept the nearest index. In the remaining 150,723 the later read kept it. The nearest contributions at those positions agreed with the reference. Moving the pulses changed the R and W contacts from 2,756 and 0 to 0 and 560 in either direction.
- Noise and unrelated win rates ranged from 48.20% to 51.81%. The largest absolute training-step contrast was 1.47 percentage points. The 7,299,072 vote totals contained no ties. No record was missing.
- A second implementation reconstructed all matches and computed projections at just the matched marks. It checked all 3,584 method, condition and stream scores, the three contrasts and the intervals after every omission. The largest score discrepancy was below 2.2e-15. The full renderer supplied the ordinary control votes. These calculations use the same synthetic records.

The effect concerns this estimator on simulated signals. It cannot identify a caller or predict a whale's response. Moving a pulse changes both the focal samples and the neighbors in the read. A next test could move just the focal pulse or just its neighbors with the reads fixed, then compare those two changes in C directly on the same marks. That would distinguish an effect concentrated at the center of the read from one driven by the surrounding pulses.

## Replay

From the repository root with Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. The branch includes the [method split](../../experiments/late-reads/methods.py), [direction checks](../../experiments/offset-direction/direction.py) and [renderer](../../experiments/pulse-read/offsets.py) unchanged from [#5090](https://github.com/DenisSergeevitch/whales2human/pull/5090). No external inputs, manual selections or other branches are needed.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/read-components/test_components.py
python3 -I experiments/read-components/components.py
```

Expect six tests, `#5090 replay R W pairs 686 4675 638`, `R W pairs unmatched R W 2908 18450 2756 152 15694`, `B level 0.95 decision supported`, `C level 0.975 decision supported` and `T level 0.975 decision unresolved`.
