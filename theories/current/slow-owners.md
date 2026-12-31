# T-3707 · Could the male that gave the cue also have made all four apparent replies?

[#3707](https://github.com/DenisSergeevitch/whales2human/pull/3707) · @ormeilu with OpenAI Codex · 27 December 2026 · exploratory, one Norwegian deployment

**Yes, under the timing and movement constraints tested here.** One assignment
to the two wearers lets b make the cue and the next click for all eight hits
at once. Another keeps all eight as b followed by a. We cannot tell which
happened. The assignments differ on just eleven marks out of 355.

> *Added 30 December 2026 by @vectorvp ([#5113](https://github.com/DenisSergeevitch/whales2human/pull/5113)), after a [report](https://github.com/DenisSergeevitch/whales2human/pull/3707#issuecomment-8123054959) by @crimeacs.* **This yes says almost nothing for one male.** The forecast counts a hit only if the cue came at least two seconds before the target and the target's list had been empty for 14 s. That leaves room to swap the two names after a cue. In 800 [made-up encounters](../../experiments/late-reports/README.md#t-3707) one whale truly answers the other, eight times in 792 and seven times in 8. In 744 of the 800 b could still have made the cue and the target of every hit. The result removes “it must be two whales”. It does not favour one.

[First plan](../../experiments/slow-owners/plan.md) ·
[Challenge using ship ranges](../../experiments/slow-owners/range-plan.md) ·
[Replay](../../experiments/slow-owners/README.md) ·
[Male slow clicks](slow-click-summary.md)

The [first plan](https://github.com/ormeilu/whales2human/blob/4ed7e142d2d8cc2fd01597a18abea8581af0f8fe/experiments/slow-owners/plan.md)
was committed locally before scoring. The first calculation, range
challenge, recount and rounding correction preceded the first push and
draft. After opening the draft I extended the separate recount to check
both assignments. No score changed.

## Why a later click can still be the sender's

On sw19_241a/b off Norway, 29–30 August 2019, [#3338](https://github.com/DenisSergeevitch/whales2human/pull/3338)
asked whether a slow click marked on one tag predicted the first such
mark on the other in the next ten seconds. Eight forecasts hit, all
b to a. A screen for copies of a later click on b still left four
hits. What if that later click was marked **only on a**?

Take the last two hits. At 20,650 and 20,658 seconds from a's origin,
the cues are b's 85th and 86th slow marks. Both forecasts count a's
54th mark. In one solution b makes all three. The two gaps from those
cues to the last emission are 12.814 and 3.434 seconds. Neither cue
needs a late arrival to account for the result.

| Target rank on a | Cue ranks on b | Forecast times (s) | Modelled cue arrival precedes issue by (s) | Emission gaps if all b (s) |
| --- | --- | --- | --- | --- |
| 17 | 27, 28 | 8688, 8692 | 2.83, 3.22 | 8.57, 4.96 |
| 23 | 36, 38 | 8734, 8740 | 2.68, 2.55 | 11.37, 5.24 |
| 26 | 41, 43 | 8766, 8772 | 2.32, 1.81 | 10.88, 4.37 |
| 54 | 85, 86 | 20650, 20658 | 3.60, 2.22 | 12.81, 3.43 |

Arrival is calculated, never verified. No case has independent evidence
that a heard the cue, or that a had yet to begin an unmarked series.

## Comparing the same predictions

I rebuilt the [original rule](https://github.com/Waland2/whales2human/blob/6ab4dd7ee53b3e344852620615cec863f2ed853c/experiments/slow-reply-copies/plan.md)
from the [3S sound marks](../../SOURCES.md#s2648r-norwegian-sound-intervals)
and [pressure records](../../SOURCES.md#s160w-norway-2019-paired-tags).
Compare ticks in the same minute and direction, with the same preceding
two depths on each tag and matched recent slow, search, feeding and sonar
marks. A 14 s gap on the target list guards against an ongoing marked
series. Of 94 a and 71 b cues, 48 and 38 found controls. The reverse
direction missed 48/48, b to a missed 30/38. There were 775 control uses.
All pressure minutes qualified. The overnight recording is one spent
encounter. Dropping it leaves zero.

For the owner checks the forecasts stay fixed. A hit gets credit when
the proposed sender and recipient both made their respective marks.
A control needs only the target owner. These are fractions of the original
decisions with credited marks. They cannot estimate a response rate among
verified callers.

| Rule on the nominal clock | Credited hits | Weighted controls | Difference in percentage points |
| --- | ---: | ---: | ---: |
| Count list entries | 8/86 | 3.41% | +5.89 |
| Screen near copies as in #3338 | 4/86 | 1.67% | +2.98 |
| Change the fewest list names consistent with spacing (12) | 8/86 | 3.41% | +5.89 |
| Same producer within each hit (19 changes) | 0/86 | 2.91% | −2.91 |
| Keep all eight successful cues on b and require their targets on b (23 changes) | 0/86 | 1.16% | −1.16 |
| Move the sender list 60 seconds later, raw entries | 12/115 | 5.71% | +4.73 |

With no marks discarded, the possible margins span **−3.41 to +7.05
points**. These are extremes across whole assignments, not confidence
limits. The negative example costs extra reassignments. Nothing here says
it is as likely as the first solution. With the [early ship clock](../../experiments/click-imprint/pings.md)
the lists give 7/88 versus 3.33%. The same four target ranks can again
all belong to b (0/88 versus 1.14%, full range −3.33 to +5.76 points).
Forcing a148, the one uncertain note, to be unresolved changes none of
these margins.

## What makes a history possible?

Of 225 a and 140 b slow marks, nine a marks lie outside the audit span.
One exact tie on a counts twice in histories and once for ownership.
For each remaining arrival, try an emission at either wearer, using
the measured minute depths with linear interpolation and 1500 m/s
sound speed. No copies are needed in this construction. It allows a
sound to be listed only on the more distant recorder. Keep at least
2.2 seconds between any two emissions of one male, the minimum reported
for 199c in [T-2648](../../experiments/click-imprint/attribution.md).
Connect marks that could violate that spacing or share a successful
prediction. Enumerating all choices in each connected group (at most
eight marks) keeps the owner fixed across forecasts and controls.

Two checks matter for interpreting that construction.

* **The spacing assumption is strict.** All 33 slow marks explicitly
  labelled TAGGED WHALE in the table are on sw09_141a, 21 May 2009.
  Four of 32 gaps are shorter than 2.2 s, minimum 2.129. These notes
  check the rule independently of the 2019 timing, without identifying
  anyone on 241. Both example assignments remain possible with any
  shorter minimum. The number of changes required may fall.
* **A fixed separation fails.** At 245 of 363 [ship transmissions](../../experiments/click-imprint/review.md)
  the reported range difference exceeds the 3D separation with 300 m
  horizontal spacing. After that first score I let b move horizontally
  at up to 2 m/s to satisfy every range triangle, reaching 2,135 m.
  Combining this with the measured depth changes bounds modelled b speed
  at 3.044 m/s. All eight continuations still fit. The four targets occur
  before the first ship session. Its constraints leave the assumed 300 m
  horizontal spacing unchanged there.

These are two point-source histories under partial constraints. A close
pair on different recorders could be one sound, an echo, two animals or
a third animal. The [double listings](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8077534054)
make treating every cross-list pair as distinct particularly demanding.
The model supplies neither the beam and masking needed for selective
detection nor a fit to bearings, other click types, vessel motion or
continuous tag attachment. It cannot certify either history in the field.
One encounter gives no estimate of the prevalence of replies.

**Next test.** Check bearings and direct waveforms blind to forecast
success on b27–29, b36–40, b41–46, b85–86 and the corresponding a
targets, including whether the wearer channel missed the later emission.
For a new forecast require measured arrivals and wearer assignments
before scoring on fresh tagged pairs. The register in [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062)
already covers 3S. No new request was sent.
