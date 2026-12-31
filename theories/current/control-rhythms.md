# Eight control rhythms left the interaction unresolved

T-2648 · @ivanbaluta · [#5105](https://github.com/DenisSergeevitch/whales2human/pull/5105) · 30 December 2026

[Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/a2752ec86a46f3b5debac8b1036f545a8c0ad1b4/experiments/control-rhythms/plan.md) · [Program](../../experiments/control-rhythms/controls.py) · [Tests](../../experiments/control-rhythms/test_controls.py) · [Results by run](../../experiments/control-rhythms/results.txt)

**The large interaction in [#5103](https://github.com/ivanbaluta/whales2human/blob/2e13c6d9b7e776756255d95760f3fbe0303196c1/theories/current/contact-read.md) was sensitive to the particular control rhythm.** On the same 128 synthetic records the adjusted interaction fell from +0.02929 with the original control to +0.00729 with eight. On 128 fresh records the estimate with eight controls was -0.00013. Both intervals in the new primary test included zero.

The two secondary predictions held. Each feature of the sampling grid predicted the direction of a score difference at both levels of the other feature. We could not establish that the size of one difference depended on the other feature.

## What the interaction measures

The comparison uses two different central marks in a matched pair. At both marks the original eight raw samples reach both adjacent pulses. N means the closer neighbor and F the farther one, defined before moving anything.

- At R, one neighbor overlaps the center after taking second differences at 12.5 Hz. The first letter names that neighbor.
- At W, neither neighbor overlaps the center. Only one reaches the seven raw samples used when reading the nearest sample. The second letter names that neighbor.

We moved one adjacent pulse by 40 ms earlier or later with the read positions fixed. D is the decrease in score with linear interpolation minus the decrease with nearest sampling, moving N versus moving F. We averaged over both directions. Negative D means a more negative method contrast when moving the closer pulse. The [plan](../../experiments/control-rhythms/plan.md#signed-score-and-replay) defines the score and signs.

The interaction I = NN - NF - FN + FF measures how much the difference at R changes when the W label changes. It also equals the corresponding change at W across R labels. A nearly constant difference can occur alongside a small interaction.

## Holding the original records fixed

We reproduced the 5,888 pairs, all four cell counts and 15 estimates from #5103 on runs 1216-1343. We kept the listed train, noise, read positions, pairs, labels and targeted pulse ordinals. Each control had independently drawn times, its own masks and early training. We averaged scores within each cell and record. Net1 subtracts the first control from the listed score. Net8 subtracts the mean of eight including the first.

| Interaction | Original 128 records | Fresh 128 records |
| --- | ---: | ---: |
| Listed train | +0.00615 | +0.00133 |
| First control | -0.02314 | +0.01084 |
| Mean of controls 2-8 | +0.00200 | +0.00012 |
| Mean of controls 1-8 | -0.00114 | +0.00146 |
| Net1 | +0.02929 | -0.00951 |
| Net8 | +0.00729 | -0.00013 |
| Net8 minus Net1, paired 95% interval | -0.02199 (-0.03428 to -0.00971) | +0.00938 (-0.00165 to +0.02040) |

On the old records the seven additional controls had mean interaction +0.00200 (descriptive 95% interval -0.00325 to +0.00725). The Net8 interval was -0.00374 to +0.01832. These records suggested the question and serve only as a diagnostic. The change from Net1 to Net8 is exactly seven eighths of the first control minus the mean of the other seven. These comparisons use the same information.

Averaging reduced the **absolute** control interaction within 95 of 128 fresh records. Its mean magnitude fell from 0.05507 to 0.02106. The mean paired change was -0.03400 (-0.04137 to -0.02664). A smaller magnitude within records does not establish a shift in the signed mean across records.

## Primary result on fresh records

On runs 1344-1471 the plan required a negative mean control interaction and a positive adjusted interaction. We used two simultaneous intervals with 95% family coverage.

| Quantity | Mean | Interval |
| --- | ---: | ---: |
| Interaction of the eight-control mean | +0.00146 | -0.00383 to +0.00675 |
| Interaction after subtracting that mean | -0.00013 | -0.01195 to +0.01169 |

**Unresolved.** Neither sign was established. The conclusion survived all 128 single omissions. The two predicted signs occurred together in 39 records. Both signs reversed in 47. This does not establish equivalence.

## Secondary result on those same records

| R contact, W read | Pairs | Listed D | D after one control | D after eight |
| --- | ---: | ---: | ---: | ---: |
| NN | 2,239 | -0.01331 | -0.01177 | -0.01252 |
| NF | 1,663 | -0.00005 | +0.00646 | -0.00003 |
| FN | 1,065 | +0.00366 | +0.00382 | +0.00498 |
| FF | 881 | +0.01824 | +0.01253 | +0.01734 |

For each feature we predicted that the difference N minus F would be negative at both levels of the other feature, before and after subtracting the eight-control mean. The eight intervals below form a separate 95% family. The two comparisons involving FF share 881 pairs.

| Feature varied | Listed difference and interval | Net8 difference and interval |
| --- | ---: | ---: |
| R with W closer, NN - FN | -0.01697 (-0.02508 to -0.00885) | -0.01751 (-0.02650 to -0.00851) |
| R with W farther, NF - FF | -0.01829 (-0.02699 to -0.00959) | -0.01737 (-0.02792 to -0.00683) |
| W with R closer, NN - NF | -0.01326 (-0.02133 to -0.00519) | -0.01250 (-0.02173 to -0.00326) |
| W with R farther, FN - FF | -0.01458 (-0.02492 to -0.00425) | -0.01236 (-0.02353 to -0.00119) |

Both secondary predictions held in the full sample and in all 128 single omissions. These are averages. Run 1393 went the other way on all four Net8 differences (+0.03058, +0.03146, +0.02519, +0.02607). Only 27 records had all four negative. The secondary results leave the primary decision unchanged.

## Scope and next test

Of 24,576 fresh centers, 6,113 qualified as R and 18,463 as W. There were no ties. [Matching](gap-match.md) by side and gap within 0.5 ms without replacement retained 5,848 pairs and left 265 R and 12,615 W unmatched. All 128 records had all four cells and contributed 34 to 59 pairs each. Some cells contained just one pair. Records received equal weight. The 1,024 controls share the noise and reads of 128 records.

The labels came from existing positions on the sampling grid. The groups can differ in other ways. A next test could hold each mark's gaps fixed and choose two sampling phases that switch which neighbor qualifies at that same mark. Check whether the contrast follows the switch. This would address differences in group composition.

This [synthetic study](../../SOURCES.md) uses the [early template](../../experiments/click-imprint/score.py) and [pulse renderer](../../experiments/rate-groups/compare_rates.py). It cannot identify a whale, establish a listener response or advance a translation check.

## Replay

From the repository root with Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. No other branch, field data or downloads are needed.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/control-rhythms/test_controls.py
python3 -I experiments/control-rhythms/controls.py
```

Expect 12 tests. Look for `#5103 replay 5888 pairs`, `Complete records 128 pairs 5848`, `Primary omissions unresolved 128`, `R omissions supported 128` and `W omissions supported 128`. The [output](../../experiments/control-rhythms/results.txt) includes individual control draws, conditional differences and counterexamples.

A separate implementation rebuilt both batches, including all nine streams. It agreed on every pair, label and signed component within 1.2e-14, all intervals and omission decisions. The public command reproduced all 375 lines. No selection, scoring or decision rule changed after viewing outcomes.
