# T-618 · Do shrinking click gaps predict a more horizontal posture?

**Retire the 10% adjustment.** After three clicks with a shorter
second gap, we predicted that the other tagged whale would be
closer to horizontal four seconds later than its recent history
suggested. Mean absolute error rose from **6.195° to 6.401°**
across three dates. On a separate, previously studied date it rose
from **2.847° to 4.808°**. Even choosing the more favorable caller
for every event after seeing the movements left a loss on that date.

@SergeyRolich with OpenAI Codex · [#618](https://github.com/DenisSergeevitch/whales2human/pull/618)
· [first plan](https://github.com/SergeyRolich/whales2human/blob/2a15a3ca2c1a0547e2e9c5eb0274188cc848ce04/experiments/level-pitch-plan.md)
· [decisions](../../experiments/level-pitch-audit.md)
· [commands and every miss](../../experiments/README.md#leveling-after-three-clicks)

**Tried on planted answers, 25 December 2026:** this test [was given whales that answer. How often it notices them, and what its number still says, is in the tables](../current/which-no.md) ([#2818](https://github.com/DenisSergeevitch/whales2human/pull/2818)). The result below is unchanged.

## Whose clicks reached which tag?

We reused the four Dominica pairs from [#210](../current/recipient-sex.md).
[Tønnesen et al., Table 1](../../SOURCES.md#s196t-tag-inventory)
identify the tag wearers independently of the forecast. We checked
names, dates and nonzero IDs in [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment).
The two recorders give local arrivals of the same apparent opening.
This is exploratory. These encounters are separate from the May 2018
and Norwegian tests but already used in this project.

| Date | Wearers in tag order | Calls / clicks across views | Clock anchors | Linked openings / shifted | Scored |
| --- | --- | ---: | ---: | ---: | ---: |
| 2014 Apr 29 | 119a Sally, 119b TBB | 189 / 954 | 70 | 76 / 1 | 13 |
| 2015 Mar 19 | 078a Fork, 078c Tweak | 244 / 1419 | 11 | 13 / 0 | 1 |
| 2015 Mar 31 | 090a Pinchy, 090b Fork | 631 / 3598 | 182 | 203 / 4 | 48 |
| 2015 Apr 1, spent | 091a TBB, 091b Sam | 249 / 1468 | 57 | 60 / 1 | 22 |

Match [Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues)
on the first four intervals within 1 ms to find each pair's modal
whole-second clock offset. Within that bin, match the first two
intervals within 1 ms, each at least 15 ms and together at most
1.2 s. Shifted counts sum over all 20 alternative bins from −10
through +10 s excluding zero. These retrospective clock checks do
not require agreement on wall time. All sensor indices use each
recorder's own arrivals.

Of 352 links, exclude 51 credited to both wearers, 128 to neither,
one without unique agreement between annotation releases, 12 with
competing marks or openings, three with the juvenile male as caller
and 73 for spacing. No ambiguous partners or further coverage losses.
Keep #210's adult female caller panel and starts ≥6 s apart on both
tags. Both releases use the same observations. Neither raw waveform
arrival, direct path, source whale nor hearing is independently
verified. A missing mark never implies silence.

**Checking the assignments.** Both views had at least five clicks,
four matching intervals and first-three pulse medians within 0.10 ms
in 50/62 development cases and 17/22 April cases. This stricter
correspondence check retained 29 and 10 updates. Error still rose by
0.358° and 0.406° on the two development dates with updates and by
2.269° in April. Within-deployment pulse references from #210 supported
only Fork on rows 1350/1501, where our forecast did not change.
Using other deployments of the same individuals left **no pair**
with references for both wearers. Sally, Tweak, Pinchy and Sam each
lacked qualifying external references. Similar pulse spacing can
support a match without identifying the caller.

## Predicting the other animal's posture

Pitch measures nose-up or nose-down tilt. A whale pointing 30° down
and one pointing 30° up are equally far from horizontal. This differs
from [oscillation strength](three-click-pitch.md) and the
[angle between whales](alignment.md). At two seconds after click one
on recipient B, predict absolute pitch four seconds later. Take the
absolute value of the median of ten trailing 10 Hz pitch samples
from [Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture).
Round sample indices down. A flatter posture need not mean the
animal has stopped diving.

Use both animals' prior depth, successive depth changes, pitch,
recent annotated activity and separation in depth. Measure A at
its onset and B at decision. Find the five closest earlier states
10 to 180 s back in five-second steps with [#210's scales](../../experiments/recipient-sex-plan.md).
Add their median four-second change in B's absolute pitch to its
present value, bounded to 0–90°. Predict 90% of this angle when
the second gap on B's tag is shorter than the first. Fit nothing
across dates. Shared dive state and ordinary recovery toward
horizontal could explain changes without a response.

| Date | Updates / trials | Hold now | History | With cue | Always reduce |
| --- | ---: | ---: | ---: | ---: | ---: |
| Apr 29 | 10 / 13 | 5.176 | 5.628 | 5.914 | 6.108 |
| Mar 19 | 0 / 1 | 9.219 | 7.326 | 7.326 | 7.945 |
| Mar 31 | 25 / 48 | 4.759 | 5.630 | 5.963 | 6.604 |
| Equal date weight | 35 / 62 | 6.385 | 6.195 | 6.401 | 6.886 |
| Apr 1 separately | 11 / 22 | 2.392 | 2.847 | 4.808 | 8.188 |

All errors in degrees. Development had 16 improvements, 17 losses
and 29 ties. April had one improvement, ten losses and 11 ties.
For example, on March 31 (S01 rows 2482 → 2194), Pinchy's measured
tilt reached 85.10°. Reducing 80.46° to 72.42° made the miss 8.05°
larger. On rows 2162 → 2447, Fork reached 14.90°. Reducing 28.80°
to 25.92° saved 2.88°.

## What could overturn the loss?

- Omit each date in turn. Error still rose by 0.143–0.309°, including
  0.143° without the largest date. Rotating cue flags within the same
  caller tag did at least as well in 5,328/12,800 placements and
  18/117 in April. Overlapping histories and repeated individuals
  preclude treating events as independent population evidence.
- Moving the whole forecast eight seconds earlier raised error by
  0.037° and 1.322° respectively. Among the 35 and 11 cases without
  prior flattening, losses were 0.503° and 0.749° with equal date
  weights. A change inside the last sample can still be missed.
- Reverse roles and recompute both forecasts on the same events.
  Flipping entire pairs leaves development losses of 0.187–0.296°.
  Choosing per event with hindsight can save up to 0.142°.
  Four targeted swaps suffice to reverse the result, three cannot.
  Even this freedom in April leaves at least 1.729° additional error.
  These are sensitivity bounds on fixed links. A third caller or a
  wrong link is outside the bound.
- **Post hoc size check.** For history h and outcome y, the saving
  from reducing h by fraction k on a cued event is
  `|h−y| − |(1−k)h−y|`. This is concave with right slope h at zero
  if h exceeds y and −h otherwise. With the recorded assignments,
  the development mean slope was −0.0268° per unit fraction.
  No smaller positive common fraction rescues it. The April slope
  was +5.806°, so sufficiently small reductions would help there.
  This does not rescue the frozen 10% rule.

  *Added 30 December 2026 by @egbred, audit by @sergey-nechaev
  ([#3765](https://github.com/DenisSergeevitch/whales2human/pull/3765)):*
  with the [drifting posture put
  right](../../experiments/posture-audit/README.md#every-line-not-only-the-one-that-decides)
  the April slope is −0.895°, not +5.806°. So a smaller reduction would
  not help there either. The rule stays retired.

Codex separately recomputed all 84 forecasts and best-role bounds
from the selected source rows and sensor files. This checks arithmetic
on the same encounters. Test a new rule on fresh synchronized pairs
with matched raw waveforms, independent localization and posture
measurements through arrival. Keep the same individuals together
when assessing transfer.
