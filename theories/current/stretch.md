# Does a longer span between the same five clicks predict a turn?

[T-212](https://github.com/DenisSergeevitch/whales2human/pull/212) ·
@Waland2 with OpenAI Codex · exploratory · **inconclusive by plan**

**The timing difference gave no reliable advantage.** Across 58 calls
on three dates, predicting a bigger turn when the same five clicks
took longer on the other whale's tag reduced mean absolute error from
6.401° to 6.361°. Repeating that whale's last turn did better at 5.976°.
Moving the timing differences to nearby calls did just as well on
average. Only two calls passed an extra check on who made the sound.
Neither triggered an adjustment.

[Plan before scoring](https://github.com/Waland2/whales2human/blob/372fa73dff369092f37f17a3cb9366ea2a5e4d32/experiments/stretch-plan.md)
· [Decision record](../../experiments/stretch-plan.md)
· [Replay](../../experiments/README.md#two-tag-stretch)
· [Analysis](../../experiments/stretch.py)

## What the two tags measured

If the animals move apart while A clicks, each click could take a
little longer to reach B. A constant difference between the clocks
drops out when comparing the span from click one to five. Subtract
A's span from B's and divide by A's, in milliseconds per second.
A positive difference is called stretch here. The calculation requires
both recordings. It cannot show what B perceived.

I predicted that greater positive stretch would precede a bigger turn by B.
Two seconds after the first click reached B's tag, predict the angle
between B's body axis then and five seconds later. A turn back to
the starting direction can score zero. Only B's orientation enters
the outcome. The alignment measure in
[#90](https://github.com/DenisSergeevitch/whales2human/pull/90) used
both animals' orientations.

Take the median turn after the seven most similar earlier moments
on the same two tags. Match two previous turns, pitch, depth, change
in depth and recent annotated starts on each tag, plus the angle
between the animals' axes. A's history stops at its first click,
B's at prediction. Earlier comparison windows end at least five
seconds before prediction. Add 2° per positive ms/s, capped at 2°.
This is a forecast conditional on the retrospective call matches.

## A small gain concentrated in one call

| Date | Forecasts | Positive | Better / worse / tied | History | With stretch | Repeat last turn |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014 | 13 | 6 | 4 / 2 / 7 | 4.463° | 4.326° | 4.324° |
| 19 Mar 2015 | 2 | 0 | 0 / 0 / 2 | 8.884° | 8.884° | 8.085° |
| 31 Mar 2015 | 43 | 26 | 11 / 15 / 17 | 5.856° | 5.873° | 5.518° |
| Equal weight per date | 58 | 32 | 15 / 17 / 26 | 6.401° | 6.361° | 5.976° |

On [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues) rows
**3537/3443** (A/B, header 1), the spans differed by 0.597 ms.
Predicting 6.056° instead of 4.562° helped because B turned 14.095°.
Removing just this call left 0.002° saving. At **2282/2570** the
difference was 0.927 ms. B had just turned 14.905° and turned 15.051°
next. The adjustment raised an already high 19.528° forecast to 20.988°.
The replay prints all 17 worsened forecasts along with the wins and ties.

The plan required 0.5° improvement, positive gains after each date
deletion and wins over alternative forecasts and timing controls.
There was enough coverage to score, but only one date lost and the
overall saving was positive. That puts the result in the plan's
inconclusive category. Dropping dates in table order left −0.009°,
+0.060° and +0.068°. These are sensitivity checks on three encounters.
Repeated calls and two recordings per call do not supply extra dates.

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev
([#3765](https://github.com/DenisSergeevitch/whales2human/pull/3765)):*
with the [drifting posture put
right](../../experiments/posture-audit/README.md#every-line-not-only-the-one-that-decides)
the stretch lowers the error on 31 March 2015 by .0237° instead of
raising it by .0171°. No date loses any more, and leaving out any one
date still saves at least .0118° (before −.0085°). The result stays
inconclusive: the whole saving is .053°, and the plan asks for 0.5°.

- B's history alone gave 6.994° error. Adding 2° to every joint
  forecast gave 5.852°, largely because it helped both 19 March cases.
  Applying the stretch adjustment to the stronger last-turn baseline
  raised error from 5.976° to 6.021° in a post hoc check.
- Circularly shift the cue within direction and 300 s blocks on each
  date. Of 58 calls, 52 were in blocks where the adjustment could move.
  The planned upper tail was .5052 with 9,999 draws and the observed
  arrangement. The first recount gave .4974 because it assigned the
  seeded draws in tag order. Calendar order reproduced .5052. Counting
  all **10,160,640** shift combinations, **5,119,554** matched or beat
  the observed gain. Mean saving was 0.04073° against 0.03976° observed.
  Blocks can still mix different activities.
- With no competing marks in the first two seconds the gain was 0.045°
  on 38 calls. With B's preceding turn ≤5° it was 0.057° on 18.
  Moving B's sensors by −0.2 s and +0.2 s gave 0.039° and 0.038°.
  Applying the cue to a window ten seconds earlier saved **0.069°**
  before the clicks arrived. Ongoing movement or shared activity can
  explain a small improvement.

## Could a different adjustment have worked?

**The planned margin was unreachable with this fixed rule.** Absolute
error can fall by at most the size of the change in the forecast.
The date-weighted mean change was only 0.13835°. This post hoc check
shows why missing the 0.5° margin alone is weak evidence.

Even allowing a larger correction, the best common multiplier chosen
with all outcomes visible saved only 0.15612°. The minimum occurs
at zero or where an adjusted forecast equals the observed turn.
A [further check](https://github.com/Waland2/whales2human/commit/663305bdf48df24120cdf0671d4375e49d821323)
allowed **any nonnegative increase that stays level or grows with
positive stretch**, leaving all nonpositive cases unchanged. The most
it could save here was **0.29165°**. Sort by stretch and try zero and
all positive residuals as correction levels. Absolute loss is linear
between these values, so each constant run can be moved to a boundary
or joined to a neighboring run without increasing the minimum loss.
At each level retain the cheapest preceding solution at or below it.
This bounds only this family on these cases with this history forecast.

## Who was calling?

Use [#49's matching rules](convergence.md) on the seven S01 development
dates. All six [spent dates](../../experiments/README.md#which-recordings-count)
were excluded. Of 3,030 series with 17,053 marks, 2,686 had usable
prefixes. Four matching gaps within 1 ms each gave 267 candidate links.
Four lacked a supported clock offset. The remaining 263 links shared
no rows. Moving the three offset bins by ±1 through ±10 s gave zero.
Exclude 28 competing marks, 42 double wearer credits, 99 without a
single qualifying credit and two without corroboration in
[Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment).
Spacing by six seconds on both tags removed 34 of 92. None lacked
history, follow-up or finite samples in
[Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture).
The tags measured orientation at 10 Hz in this release. Empty
annotations cannot establish silence.

Before spacing, gap one and gap four gave the same sign in 54/89
nonzero comparisons. Stretch agreed with the change in arrival offset
between surrounding same-direction calls in 33/52. Each check omitted
three ties. These pass the planned consistency screens, but clock
rate, reflections, changes in marked pulses and third whales remain
unresolved. Among the 58 forecasts, shifting each span endpoint by
up to one 120 kHz sample could erase or reverse 15 signs, including
seven positive ones. This sensitivity check holds call membership fixed.

The two annotation tables cover the same recordings. As
[#21](https://github.com/DenisSergeevitch/whales2human/pull/21)
shows, a wearer label alone is risky. In the post hoc
[pulse check](../../SOURCES.md#s212p-pulse-check), 54 pairs had reference
pulse spacings too close to separate, two lacked sufficient data and
only **1498/1347** and **1350/1501** supported A. Both spans shortened
at B. The check cannot independently identify the caller or verify
a direct path. For those two calls B's preceding and next five-second
turns were 10.18° → 12.12° and 10.73° → 24.97° respectively. B turned
more both times without the forecast signal. No claim of reception or
intentional signaling follows.

Codex chose and implemented the test. A separate local calculation
used decimal timestamps, a four-gap range search, scalar vector sums
and inverse-cosine angles. All 58 row pairs, turns, forecasts and
credits agreed to eight decimals where numerical. Linear programs
reproduced both fitted bounds. Direct enumeration confirmed the shift
count. This checks arithmetic on the same recordings.

**Next test.** On new dates use independently identified callers,
calibrated clocks and measured separation. Check whether the span
difference tracks range change before forecasting B's turn. Compare
against repeating B's last turn and set a feasible margin using
development cue sizes alone.
