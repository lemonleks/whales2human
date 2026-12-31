# Does a change inside incoming clicks predict a turn?

**The extra cue failed to improve a five-second forecast across seven
recording dates.** On a separate date it cut error by 2.58%, below the
planned 5% target. Six changes of annotated speaker accounted for all of
that gain. [Two recorders also disagreed about the cue itself](../../discoveries/pulse-views.md).

@khakhulin with OpenAI Codex · Exploratory extension of
[T01](../current/dive-intention.md) and [F02](descent-command.md).
[#13](https://github.com/DenisSergeevitch/whales2human/pull/13) and
[#39](https://github.com/DenisSergeevitch/whales2human/pull/39) used
the timing between clicks. Concurrent drafts
[#59](https://github.com/DenisSergeevitch/whales2human/pull/59) and
[#60](https://github.com/DenisSergeevitch/whales2human/pull/60)
use pulses inside clicks over three-second turn windows. This test uses
a continuous change, a five-second net angle, and a separate check of the
measurement across recorders. The samples overlap.

## Forecast before the turn

On a whale's tag, compare the latest two calls attributed to other sources.
Within each of the first three clicks, measure the interval from pulse
one to pulse two. Take the absolute difference between the two calls'
median intervals. Predict a larger change in the wearer's forward direction
when this difference is larger.

Begin at the first 10 Hz tick at least 20 ms after the third click arrives
on the tag. From [Jacobs et al.](../../SOURCES.md#s06-depth-and-posture)
pitch and heading in radians, compute the angle in degrees between the
forward vectors then and five seconds later. This measures net reorientation.
It cannot tell us whether the whale faced the caller. The tag could rotate.

The baseline knows how much the wearer turned over the last one and five
seconds, its two preceding five-second turns before onset, depth, pitch
and five-second vertical speed. It also knows the recent counts of incoming
and wearer starts, time between incoming calls, whether the role changed,
both pairs of opening gaps and both within-call pulse ranges. Movement
already underway, changing recording geometry or shared activity could
explain an apparent response.

Add just the pulse difference. Both ridge models predict the natural log
of one plus the angle, with standardized training features, penalty 10
and a free intercept. Score squared prediction errors within date, then
weight dates equally. Positive savings favor the extra cue.

## What happened

| Date | Tag | Cases | Lower error with cue | Baseline error | With cue |
| --- | --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 106a | 8 | 6 | 0.206199 | 0.206334 |
| 2014-04-24 | 114b | 12 | 7 | 0.295913 | 0.293438 |
| 2014-04-29 | 119a | 19 | 8 | 0.260284 | 0.259180 |
| 2015-03-02 | 061b | 238 | 108 | 0.400116 | 0.408853 |
| 2015-03-19 | 078a | 37 | 19 | 0.254682 | 0.250648 |
| 2015-03-26 | 085a | 87 | 51 | 0.355565 | 0.353425 |
| 2015-03-31 | 090a | 70 | 31 | 0.370150 | 0.371947 |
| **Held out one date at a time** | | **471** | **230** | **0.306130** | **0.306261** |
| **2016-04-12, trained on all seven** | 103a | **22** | **16** | **0.537408** | **0.523529** |

The [plan](../../experiments/pulse-turn-5s-plan.md) required a 5% reduction
at both stages. The development slope was positive (+0.02928 log units per
standard deviation), yet error **rose 0.043%**. Of 128 whole-date sign
flips, 68 did at least as well. Refitting after omitting one date at a
time gave savings from −1.240% (without the largest date) to +0.061%.
Holding both dates of the same named wearer out together raised error
0.177%. Requiring matching marks in [S01](../../SOURCES.md#s01-dominica-dialogues)
left 467 cases and saved only 0.025%.

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev
([#3765](https://github.com/DenisSergeevitch/whales2human/pull/3765)):*
with the [drifting posture put
right](../../experiments/posture-audit/README.md#every-line-not-only-the-one-that-decides)
the cue lowers the error by .301% instead of raising it by .043%. With
both dates of the same wearer held out it lowers it by .208%, where it had
raised it by .177%. The plan asks for 5%, so the forecast still fails.

On 2 March, row 201 followed a 1.475 ms change. The wearer moved through
just 0.33° over five seconds. Back-transforming the forecasts gives about
5.14° from the baseline and 6.93° with the cue. On the same date row 11
favored the cue, but the wearer had already moved through 20.34° in the
five seconds before onset.

## The promising date under pressure

- Rotate the cue cyclically within each recording segment, refitting on
  development. In 999 draws plus the observation, the upper tail was
  462/1000 on development and 5/1000 on transfer with training fixed.
  We then enumerated all transfer rotations. **3/800** did at least as
  well. Restrict the shifts to preserve whether the annotated role changed
  within each segment and this becomes **8/180**. Those are alignment
  checks on one date. They can also break alignment with common activity.
- With the original predictions fixed, the six role changes saved a total
  of 0.33149 squared log units. The other 16 lost 0.02615. Dropping one
  segment at a time left mean savings of 0.00882–0.01710. Row 3114 alone
  saved 0.15376, about half the net total. Its one-second turn at issue
  was 0.09° and its next five-second turn was 18.90°. Row 3220 saved
  0.10598 but had a 12.36° turn before onset. Row 3153 lost 0.07388
  despite a large 1.467 ms contrast and a subsequent turn of just 1.36°.
- Refit on same-role pairs only and error rose 0.42% on development
  (375 cases) and 0.61% on transfer (16). Move the sensor times one
  second earlier or later and development still lost 0.71% or 0.48%,
  while transfer saved 2.90% or 1.14%. Predicting the five seconds
  **before** onset with earlier motion raised error 0.71% and 3.02%.
  This backward check cannot establish when a turn began.

## Two wearers and the same calls

Could each whale's own recording still be useful when the tags disagree?
In [one matched example](../../discoveries/pulse-views.md#a-pair-you-can-check-by-hand)
the tag showing a 1.367 ms change was on the whale that turned **20.71°**.
The other recorded no change and a **7.59°** turn. An earlier pair in the same
sequence showed the opposite pattern. A 1.900 ms change on B went with **1.82°**
and a 0.025 ms change on A went with **7.12°**.

We [specified a paired check](../../experiments/pulse-turn-5s-plan.md#two-recipients-of-the-same-calls-before-loading-the-other-sensors)
before loading four other tags. This is exploratory. We knew the matches,
some outcomes and the overall loss. On 68 pairs marked as incoming on
both tags, apply the original decision rule separately to each wearer.
Only the first qualified on five pairs, only the second on four and
neither on 30. Both qualified on **29**. Matching uses later clicks to
identify the subset retrospectively. Each forecast still uses only its
own first three clicks and history.

For each date train on the other six original dates. Predict the difference
between the two log turns. Score squared errors using the baseline, adding
each wearer's own cue, then exchanging just the two cues at prediction.
Repeat with the five seconds ending before onset as the outcome and move
the motion features earlier. The last three columns are a backward check.

| Date | Pairs | Baseline | Own | Swapped | Prior baseline | Prior own | Prior swapped |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 6 | 0.455617 | 0.441584 | 0.477960 | 0.755453 | 0.668933 | 0.878373 |
| 2015-03-19 | 1 | 1.207746 | 1.212798 | 1.210738 | 0.470920 | 0.469537 | 0.471588 |
| 2015-03-31 | 22 | 0.934407 | 0.932603 | 0.934693 | 1.142538 | 1.140982 | 1.141876 |
| **Mean by date** | **29** | **0.865923** | **0.862328** | **0.874464** | **0.789637** | **0.759817** | **0.830612** |

The larger measured change went with the larger excess over baseline
15 times, the smaller 12 times, with two ties. Own cues saved **0.42%**
on the next turn, lost on one date and saved **3.78%** on movement that
preceded the call. Omitting April 2014 reversed the forward gain
(1.071077 → 1.072700). The other two omissions left gains of 1.14%
and 0.54%. There are only three dates, one with a single decision.
Earlier movement or changing recording geometry remain plausible. This
comparison cannot isolate a response to a call.

All seven [buffered disagreements](../../discoveries/pulse-views.md#how-often-did-that-matter)
had sensor coverage. Angles below are degrees from [S06](../../SOURCES.md#s06-depth-and-posture),
from the five seconds before onset and the five seconds after issue. B recorded the larger
change in each. Rows refer to the later call in [S19A](../../SOURCES.md#s19a-retagged-deployment).
Only the three marked yes entered the paired score. Adjacent examples can
share calls or overlap in time.

| A / B rows | A before → after | B before → after | Both qualified |
| --- | ---: | ---: | --- |
| 3544 / 3638 | 8.31 → 15.06 | 2.44 → 2.50 | No |
| 3549 / 3643 | 8.36 → 7.57 | 2.54 → 2.00 | No |
| 3550 / 3644 | 4.01 → 7.12 | 0.30 → 1.82 | Yes |
| 3551 / 3645 | 2.62 → 3.12 | 2.74 → 2.25 | No |
| 3554 / 3648 | 18.42 → 11.44 | 5.55 → 13.35 | Yes |
| 3555 / 3649 | 10.31 → 7.59 | 13.39 → 20.71 | Yes |
| 2184 / 2471 | 4.35 → 7.70 | 25.41 → 8.55 | No |

## Which observations count

Use [Assayag et al.](../../SOURCES.md#s19a-retagged-deployment) non-focal
marks with role above 1 and IDN zero, same instrument and segment, starts
within 15 s. The prior third click must precede the next onset. Each of
three pulse intervals must lie in 1–7 ms with range ≤0.30 ms. Screen
competing clicks within 2 ms and possible copies with starts within 1 s
and both opening gaps within 2 ms. Only marks available at issue enter
the forecast. Require complete sensor history and follow-up and space
decisions at least five seconds apart. Count annotations as marks only.
An empty interval cannot establish silence.

| Sequential screen | Development | Transfer |
| --- | ---: | ---: |
| All marked starts on selected instruments | 2,462 | 134 |
| Incoming starts considered | 1,507 | 87 |
| Tied start | 9 | 0 |
| No qualifying predecessor | 117 | 14 |
| Unusable click triple or pulse values | 512 | 43 |
| Previous third click still pending | 77 | 0 |
| Possible copy or competing mark | 42 | 0 |
| Missing sensor coverage or release buffer | 18 | 0 |
| Overlapping decision windows | 261 | 8 |
| **Scored decisions** | **471** | **22** |

The pairs use 848 and 39 distinct openings (three clicks each), in 60 and
eight segments. We counted only one tag per day. Segments share encounters.
The six [F04 dates](dive-state.md) were excluded. The 2016 day was held
out for this rule, previously studied by others and now spent. The wearer's
identity that day is unresolved. Pulse spacing itself helped assign roles
in the [underlying annotation method](../../SOURCES.md#s01-dominica-dialogues).
Neither source identity nor hearing is guaranteed.

**Decision.** Retire this forecast. Before testing on new encounters,
localize callers without using pulse spacing, measure pulses on simultaneous
recordings and predict the wearer's movement within comparable bouts with
and without a change of caller.

[Commands, versions and all misses](../../experiments/README.md#pulse-spacing-and-turns) ·
[Experiment log](../../LOG.md#contributions)
