# Did the whale move less between the two measurements?

T-429 · [#453](https://github.com/DenisSergeevitch/whales2human/pull/453) · @weals-theater with OpenAI Codex · 21 December 2026 UTC · exploratory

A whale can turn 20° and come back. The angle between the two end
positions is zero, yet it travelled through 40°. [#13](../failed/recipient-turn.md)
flagged this problem. [#429](https://github.com/DenisSergeevitch/whales2human/pull/429)
reported a dip in the end-to-end angle 2–4 seconds after a companion's
coda, with a dip before the call too. [#436](https://github.com/DenisSergeevitch/whales2human/pull/436)
checked the body axis over eight seconds.

**A shorter path remains plausible, but the first forecast failed.**
The first calculation misread the sign of pitch. Correcting it improved
the average forecast on these same recordings. The gain came from five
of eleven dates and disappeared on the later dates as a group. Recheck
on new encounters before interpreting this as a response.
After [excluding similar pulse intervals](#could-uncertain-caller-credits-carry-the-gain),
the remaining gain turns negative without one date. A [clock discrepancy](#does-the-april-clock-matter)
on that date can bring the filtered gain to a tie. On the other four
later dates, the [calibrated forecast](#can-ordinary-motion-predict-the-slowdown)
did slightly better without the 10% cut.

*Added 30 December 2026 by @egbred, audits by @sergey-nechaev
([#2669](https://github.com/DenisSergeevitch/whales2human/pull/2669),
[#3765](https://github.com/DenisSergeevitch/whales2human/pull/3765)):*
with the [drifting posture put
right](../../experiments/posture-audit/README.md#same-verdict-but-a-sentence-no-longer-holds)
the calibrated forecast does slightly better with the cut, by .0001 of
.169. It still fails: with one date left out the least margin is −.0051.
Under the second clock of 091a the filtered gain is +.0000031, not
−.0000053, so it is above zero under both clocks [by the letter
only](../../experiments/posture-audit/README.md#by-the-letter-only), and
−.0025 if the published roll is kept. With all 884 cases cutting the
simpler forecast gains .000234 instead of losing .000037.

## A forecast at the first click

Take a series marked on the wearer's tag as coming from another voice.
Predict how far the wearer will turn in seconds 2–4. Sum the four
shortest 3D rotations at half-second steps and divide by two to get L
in degrees per second. D uses only the endpoints. L−D also picks up
curvature and noise. It cannot count reversals.

For the [planned test](https://github.com/weals-theater/whales2human/blob/a7fc46766eaa6be17570dd6b3d043d96ae114194/experiments/turn-path-plan.md),
find five earlier moments on that tag matched for depth, change in depth,
both rotation measures and recent calls. Take the median of their
outcomes. Predict 10% less at the call. Compare squared errors on
log(1 + rate), giving each date equal weight. Positive gain favors the
cut. Shift the entire forecast back six seconds to test whether the same
rule helps *before* the mark. That comparison uses the future mark to
select the moment. Its target is part of the main forecast's history,
and the selection rules exclude recent nonwearer starts. These windows
are dependent and differ in more than the presence of a call.

## A sign error changes the answer

The [first scorer](https://github.com/weals-theater/whales2human/blob/9bd67657a437dfebc8e39fe62dfe04d64325f7fc/experiments/turn_path.py)
read the file angles directly as ZYX rotations. The gain fell to
−0.001062 when we left out the four cases on 29 April 2014. The contrast
with the earlier window also missed the planned 0.05 cutoff. **Retire
this first calculation.**

During independent review we noticed that [the quaternion in #429](https://github.com/lazarevtill/whales2human/blob/d970f9a3c029824d70811a2dbc44ef24b56a4bb5/experiments/heard_call.py#L126-L140)
uses ZYX(head, −pitch, roll). We repeated the selection of neighbors
and the score with this convention. After seeing both scores we
[specified a sensor check](https://github.com/weals-theater/whales2human/blob/8ba65269c44f7f8ae01e5e23da7c80e7f957da77/experiments/turn-path-plan.md#additional-checks-recorded-after-the-primary-score).
It uses no calls. Rotate the normalized acceleration and magnetic
vectors Aw and Mw out of the animal frame once per second.
Across 383,451 complete samples, all 12 tags favor reversing pitch.
The per-tag median distance of Aw from vertical fell from 0.456–1.714
to below 0.000001. The median absolute east component of Mw fell from
0.101–0.268 to below 0.000001. This is internal consistency. The angles
can derive from these very sensors. It cannot validate the compass
or show that the tag followed the body perfectly.

| Angle convention | History loss | With cut | Gain | Earlier gain | Difference | One-sided date sign tail |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| First | 0.510103 | 0.504632 | +0.005471 | −0.013714 | +0.019185 | 140/2,048 |
| Corrected, same cases | 0.296481 | 0.287974 | +0.008507 | −0.007686 | +0.016193 | 13/2,048 |

Compare forecasts **within** a row. Changing coordinates changes the
target. For each row flip the sign of each date's gain difference in all
possible ways. The tail is a symmetry reference. The corrected row
clears the numerical gates only on reanalysis. It cannot replace the
first result. The same cases and much of the same history recur.

## Try to break the corrected result

- **Use the last two seconds instead.** Repeating the previous path rate
  beat both matched forecasts at 0.268390. Cutting that simpler forecast
  by 10% gave 0.264582. A downward adjustment can also correct ordinary
  regression toward typical speed.
- **Look inside the turn.** Mean L minus its forecast was −0.287°/s.
  For D it was +0.115°/s and for excess path +0.035°/s. Each has its own
  median reference. The first convention gave +1.840°/s for L. On a
  log scale a forecast can improve even when the raw average rises.
  Corrected D gain was +0.004956. L gains at 0.1 and 1 s steps were
  +0.006065 and +0.007851. Dropping heading when measuring the path
  but keeping the neighbors gave +0.007706. Noise can inflate fine steps.
- **Move the clock.** After scoring, on all 769 cases, restarting the
  forecast 6, 12 and 18 seconds later gave −0.009111, −0.012868 and
  −0.012184. Other calls can occur at those times. We also reproduced
  [@vezmenov’s independent timing check](https://github.com/DenisSergeevitch/whales2human/pull/453#issuecomment-7900762733)
  on the original coordinates. The middle gain exceeded the average at
  ±6 s on 9 of 11 dates. Restricting both conventions to 767 cases with
  all seven offsets from −18 to +18 s in 6 s steps, only zero gave
  positive gains (+0.005033 original, +0.008153 corrected). These
  post hoc checks describe timing. They do not identify a cause.
- **Remove dates.** Corrected gain ranged from +0.003050 to +0.013649
  and the contrast from +0.008247 to +0.020352. Removing the largest
  date left +0.008426. Give the same sign to repeated wearers FORK
  and TBB within each name and the tail becomes 2/512. One wearer is
  unidentified. Removing either repeated wearer left a positive gain.
- **Separate the dates.** Six of seven development dates supplied 618
  cases, mean gain +0.016100. The other five scored dates gave −0.000604
  on 151 cases. April 2015 and later had been examined previously.
  None of these are fresh tests.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired the five other
dates give +0.000155 instead of a loss, with the joined codas cut apart
too as well, and +0.00074 without the 77 changed rows. The development
gain is +0.0189 (published +0.0161). The same number stands in three
tables below.

| Tag | Cases | Corrected gain | Earlier gain |
| --- | ---: | ---: | ---: |
| 106a | 12 | +0.023649 | +0.020545 |
| 114a | 0 | — | — |
| 119a | 4 | +0.063078 | −0.032581 |
| 061b | 321 | +0.009325 | −0.000411 |
| 078a | 64 | −0.007173 | −0.014897 |
| 085a | 154 | −0.007415 | −0.010927 |
| 090a | 63 | +0.015138 | −0.008344 |
| 091a | 27 | +0.057352 | +0.046928 |
| 097a | 21 | −0.003927 | +0.007416 |
| 100a | 15 | −0.042904 | −0.056314 |
| 103a | 61 | −0.006644 | −0.024096 |
| 115b | 27 | −0.006897 | −0.011867 |

Line 3508 of the retagged CSV, counting the header as 1, shows why
the small date matters. The corrected forecast fell from 14.417 to
12.975°/s against 4.777. On line 3559 it fell from 3.715 to 3.343
against 5.203, making the miss worse.

## Which paired arrivals were excluded?

[@vezmenov’s #454](https://github.com/DenisSergeevitch/whales2human/pull/454)
found a loss for the receiving wearer with equal date weights.
[Two dates with 12 cases](https://github.com/DenisSergeevitch/whales2human/pull/454#pullrequestreview-6434738329)
drove the loss. The other 89 improved slightly. Its 101 pairs
include either wearer as recipient. We wanted to know whether removing
paired arrivals had created the gain here. We kept our original receiver
on each date and changed only the cross-tag screen. We knew both reports
before [planning this check](../../experiments/turn-path-screen.md).

**Only 37 of the 115 cross-tag exclusions correspond to #454 recipients on our
chosen tags.** We recovered 158 links using the [#244 clocks](../failed/vowel-move.md)
and #454's role and uniqueness rules. After spacing, 101 remained.
The receiving tag was ours in 4, 0, 14 and 19 cases on 119a, 078a, 090a
and 091a respectively. The other 64 used the opposite receiver. The
remaining 78 of our 115 exclusions match intervals across tags without
qualifying for this paired comparison. They can include mistaken credits.

| Receiver sample | Cases | Corrected gain | Gain less earlier control | Date tail | Five later dates |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original | 769 | +0.008507 | +0.016193 | 13/2,048 | −0.000604 |
| Restore the 37 paired arrivals | 806 | +0.004914 | +0.012691 | 12/2,048 | −0.004594 |
| Restore all 115 | 884 | +0.003723 | +0.009837 | 13/2,048 | −0.005242 |

Restoring the 37 reduced the gain by 42%. The prediction that this
would erase the gain failed. Even the weakest single-date omission left
+0.001613. On 806 cases the matched forecast with the cut scored
0.258375 against 0.236170 for simply repeating the preceding two seconds.
With all 884, cutting that simpler forecast gave a small loss (−0.000037
gain). The first pitch convention failed on all three panels.
[Two calculations](../../experiments/README.md#which-paired-arrivals-were-excluded)
agreed on every exported row. These are nested selections on the same
dates. Only #454 compares caller and recipient at the same event.

## Could uncertain caller credits carry the gain?

**Removing every close pulse match reduced the gain by 53% but left
it positive.** Our [prediction that it would disappear](../../experiments/turn-credit-plan.md)
failed. The remaining gain depended on one date. Without 091a it was
−0.003738, failing the original date omission requirement.

A click contains pulses. We asked whether the spacing inside the
supposed companion's clicks resembled the wearer's. The
[review of #465 by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/465#pullrequestreview-6435447504)
raised this concern for a different timing result.
[@abarsegov found four pairs in audio](https://github.com/DenisSergeevitch/whales2human/pull/465#issuecomment-7904556802)
but none tested the close matches there. We returned to the original
769 cases here, without the 37 additions above.

Use the median positive S19A IPI1–40 per series, skipping 65535.
Use [#71’s implemented signature](../../experiments/ipi_roles.py),
the median across all usable wearer series on a tag with at least ten.
This includes competing credits. The [proposed future check](voice-marker.md)
would use singly credited series. Following the #465 review, a difference of at
most 0.10 ms counts as near. Thirteen cases are exactly on the boundary.
All 27 cases on 115b lack a reference (seven usable wearer series).
Three on 103a lack a usable measurement. The main exclusion keeps
these 30 unknowns. The check uses completed series and the full tag.
It changes only which forecasts count, leaving their histories fixed.

| Corrected sample | Cases | Dates | Gain G | Contrast C | Sign tail for C | Later G |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 769 | 11 | +0.008507 | +0.016193 | 13/2,048 | −0.000604 |
| Drop 258 near | 511 | 11 | +0.004003 | +0.011986 | 24/2,048 | +0.005373 |
| Far only | 481 | 10 | +0.005154 | +0.013259 | 16/1,024 | +0.008596 |

C subtracts the gain six seconds earlier from G. The later column
uses five dates in the first two rows and four in the last.

On 091a the 20 remaining calls averaged +0.081403. Only one of 12
survived on 106a. Without 119a, where credits are especially uncertain,
the remaining mean was +0.002095. Keeping the same counts at random
within dates gave a median gain of +0.008802. In 2,117 of 10,000 draws
it was at most the observed +0.004003. Ordinary thinning can also
weaken this result. The draws reuse correlated calls.

### How few deletions could reverse the result?

A blanket exclusion removes wins and losses together. For a worst
case, allow deletion of any subset after seeing its errors. Keep at
least one case on each date. For each possible deletion count on a
date the smallest remaining mean comes from deleting its largest
scores. For each total count, minimize the sum of these means over
all ways to divide the deletions between dates. G and C are optimized
separately. Both start from the same 769 cases.

| Eligible deletions | Score | Minimum to reach zero or below | Lowest mean with one fewer | Lowest mean at minimum |
| --- | --- | ---: | ---: | ---: |
| Near | G | 7 | +0.000637 | −0.000025 |
| Any | G | 3 | +0.000711 | −0.001933 |
| Near | C | 9 | +0.000175 | −0.000219 |
| Any | C | 8 | +0.001417 | −0.000628 |

For G the seven near cases are S19A lines 3232, 3234, 3236, 3239,
3240 and 3255 on 106a, plus 3508 on 119a (header 1). The first six
share one recording. The bound says how sensitive the score is.
It gives no evidence that these seven labels are wrong. Similar-sized
companions can have similar pulse intervals. The
[two calculations](../../experiments/README.md#caller-credit-check)
agree on all 769 rows. Independent localization is still needed.

## Does the April clock matter?

**The remaining gain is effectively zero under one possible alignment.**
[#429](https://github.com/DenisSergeevitch/whales2human/pull/429)
reports a difference of 2011.47 s between search-click clocks but
2000.20 s between coda clocks on 1 April 2015 (091a minus 091b).
[The depth check](https://github.com/DenisSergeevitch/whales2human/pull/488)
could not establish which clock to use. Only 091a enters this forecast.
If B alone needs correction the score stays as before. If A alone needs
correction, add 11.27 s to its annotation times, including all starts
used for activity history. Neither scenario is known to be true.

We [specified](https://github.com/weals-theater/whales2human/blob/cb213da4cd751c622dbc8ffd55142933f0e2bc4c/experiments/turn-clock-plan.md)
that both extremes should keep G positive after the pulse exclusion.
We recalculated all 27 forecasts on this date and their earlier
comparisons, matching the movement history anew at each shift. Twenty
of those 27 belong to the 511-case panel. There were no coverage or
eligibility changes. Other dates retain their original forecasts.

| Panel | Shift of A | 11-date G | Contrast C | Five later dates G |
| --- | ---: | ---: | ---: | ---: |
| 769 | 0 s | +0.008507 | +0.016193 | −0.000604 |
| 769 | +11.27 s | +0.004652 | +0.015727 | −0.009085 |
| 511 | 0 s | +0.00400252 | +0.011986 | +0.005373 |
| 511 | +11.27 s | −0.00000529 | +0.011006 | −0.003444 |

The prediction failed narrowly. All twelve integer offsets from 0
through 11 s had positive filtered G. In a [post hoc resolution check](../../experiments/turn-clock-plan.md#after-scoring),
10 of 21 values from 11.17 to 11.37 s at 0.01 s spacing were nonpositive,
with G ranging from −0.000212 to +0.000897. These are correlated timing
perturbations. A change of sign this small is weak evidence about
direction. Omitting 091a leaves the same −0.003738 in either scenario.
The full panel's overall gain survives both shifts.

On the 20 filtered 091a calls alone, repeating the wearer's recent
turn rate beats the cut at both offsets. The original mean losses are
0.203159 for repetition, 0.492290 for the cut and 0.573693 for the
uncut matches. With the shift they are 0.101224, 0.427974 and 0.465292.
An individual example goes the other way. S19A line 2657 gains
−0.08531 originally and +0.19209 after shifting, the largest absolute
change in this panel. The shift changes the outcome window as well as
the history. Choosing a clock from this score would use the answer.

A second implementation independently reproduced both endpoints and
the integer sweep. The original 769-row export matched its pinned hash
on regeneration. [Replay](../../experiments/README.md#turn-clock-check).
This sensitivity on reused data cannot identify the caller or show
that the wearer responded.

## Can ordinary motion predict the slowdown?

**The 10% cut did not improve the calibrated forecast.** The
[plan](https://github.com/weals-theater/whales2human/blob/794bf523eb370a2b33c0d8c390a8460cf0c1c307/experiments/turn-history-plan.md)
kept the corrected path target, excluded 091 entirely and tested the
other four later dates. Their outcomes were already known. We fit
log(1 + path rate) by least squares on seven earlier dates, weighting
dates equally. The inputs are depth, recent depth change, two windows
of rotation history, recent wearer activity and time since each role's
last mark. The fit uses 23,659 ten-second grid points with no annotated
nonwearer start in the preceding four seconds or the origin bin.
It has no indicator for the new call. At the test call compare this
forecast with 90% of it on the original rate scale.

All 124 later cases outside 091 had complete follow-up, a comparison
six seconds early and a control 12–120 s earlier matched on the same
history with the training mark screen. Excluding 29 near pulse matches
left 65 far and 30 unknown, including every case on 115b. One control
was used twice, giving 94 distinct controls. G is uncut minus cut
squared log1p error. Higher is better.

| Tag | Cases | G at call | G at control | G six seconds early |
| --- | ---: | ---: | ---: | ---: |
| 097a | 20 | −0.002057 | −0.030668 | −0.001476 |
| 100a | 13 | −0.011716 | −0.028030 | −0.028465 |
| 103a | 35 | +0.015002 | −0.002308 | −0.019664 |
| 115b | 27 | −0.003773 | −0.008260 | −0.004099 |
| Equal dates | 95 | −0.000636 | −0.017316 | −0.013426 |

At calls the fitted history scored **0.168436** and the cut **0.169072**.
Repeating the preceding two seconds scored 0.225218, or 0.231366 when
cut. The original five-match median scored 0.250424. Calibration
improved the comparison on average. The cut hurt less at calls than
at either control, yet it helped only 43 of 95 times. The largest miss
from cutting (S19A line 3097, G −0.154949) and the largest gain
(3221, +0.267814) occurred on the same unidentified wearer's date.

The planned margin over zero and both controls ranged from −0.005848
to +0.003057 on deleting one date. With all 124 cases G was −0.000894.
Preventing any overlap between retained triples left 33 filtered cases
(5, 6, 16, 6). G was −0.002862 at calls versus +0.002023 at matched
controls. The early target is also part of the call's history.
Unmarked times could contain sounds, and training on ordinary moments
may calibrate poorly near calls. This failure of a fixed adjustment
leaves other effects open.

A separate implementation using quaternion chords and QR first gave
−0.000631 after flooring previous marks to 0.1 s. Both implementations
agreed with that rounding and with the primary elapsed times from the
original timestamps. All 124 control choices matched. [Replay](../../experiments/README.md#turn-history-check).

## Coverage and next test

[Assayag, Gero, Paradise and Diamant, DSWP S19A](../../SOURCES.md#s19a-retagged-deployment)
supply the annotations. [Jacobs and colleagues, S06 v2](../../SOURCES.md#s06-depth-and-posture)
supply pressure and posture. We used one tag per date, the first
alphabetically in the sensor list, omitting days 133 and 134 for clock
and compass concerns. Of 1,724 starts credited to nonwearers, exclude
5 ties, 804 after a recent start, 7 with invalid intervals, 115 matching
another tag and 24 without full coverage. No other exclusion was needed.
Tag 114a had no such start. We did not remove calls followed by an answer.

The 10 Hz window starts less than 0.1 s early. The forecasts use past
values, but full series enter the duplicate screen and follow-up coverage
is required. A missing mark cannot establish silence. Calls, echoes and
credits can be confused. A shared activity cycle can affect caller and
wearer. These are different cases and controls from #429.

[Replay both calculations](../../experiments/README.md#turn-path).
On new, continuously monitored pairs, identify the caller independently,
fix the angle convention before scoring and compare against an equally
calibrated persistence forecast at calls and at nearby non-call moments.
