# T-666 · Does a changed opening predict a return toward upright?

**Holding bank constant beat the forecast with the acoustic cue**,
56.15 vs 57.42 squared degrees. The cue improved on a more elaborate
movement and call-history model on all six dates, 66.19 to 57.42.
That 13.26% reduction depended on the model and one disputed date.
Retire the forecast. The question concerns the tag's estimate of
roll, with no independent evidence of a listener response.

*Added 30 December 2026 by @egbred, audits by @sergey-nechaev
([#2669](https://github.com/DenisSergeevitch/whales2human/pull/2669),
[#3765](https://github.com/DenisSergeevitch/whales2human/pull/3765)):*
with the [drifting posture put
right](../../experiments/posture-audit/README.md#same-verdict-but-a-sentence-no-longer-holds)
the cue scores 59.30, the history model 59.18 and constant bank 59.85. So
the 13.26% are gone, and constant bank no longer wins. Without FORK the
gain is +5.60%, not −7.83%. But this is a forecast of roll, and the roll
of the repair [failed its
checks](../../experiments/posture-audit/README.md#what-this-cannot-clear).
So the new numbers are open. The forecast stays retired.

[Plan](../../experiments/righting-plan.md) ·
[Replay](../../experiments/README.md#righting) ·
[Further checks](../../experiments/righting-checks.md)

## What is different?

After two marks from an apparent other voice, ask how far the tag
wearer's absolute roll angle moves toward zero in two seconds.
Going from −30° to +10° earns +20°, going from +10° to −30° earns
−20°. Crossing zero can give no net righting. Roll comes from
[Jacobs et al., S06 v2](../../SOURCES.md#s06-depth-and-posture).
This is a signed endpoint, distinct from a
[sustained bank](https://github.com/DenisSergeevitch/whales2human/pull/525),
[roll path](https://github.com/DenisSergeevitch/whales2human/pull/536)
and [simultaneous bank and turn](https://github.com/DenisSergeevitch/whales2human/pull/567).

[Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
provide first gaps and no received levels. Take the absolute log
ratio of the current first gap to the previous first gap from that
local role. Unlike [#32](https://github.com/DenisSergeevitch/whales2human/pull/32)
this needs only two marks from the new row. Both log gaps enter
the baseline. The extra term tests a particular nonlinear contrast
of two known measurements. Predict a larger movement toward zero
after a larger change in either direction.

## Who enters the test?

Take the ten repeat-wearer deployments from
[#609](https://github.com/DenisSergeevitch/whales2human/pull/609),
one per date. On the wearer's recorder use local Focal 0 and Whale
above 1. These are retrospective assignments that could rely on
later sounds. Arrival means a mark at this recorder, even where
the plan says hearing. We cannot establish that the wearer heard
a direct signal or that the same role always names the same animal.

Of 1,352 series, 817 were nonfocal. Exclude 30 first occurrences
of a role, 70 outside 1–30 seconds since that role's previous
onset and 67 with competing marks in a different row within 2 ms of
either opening click in either series through decision. Use unique
starts, gaps in (0,1] seconds and require the earlier second mark
before the new onset. Score at the first sensor sample at or after
the second mark. Time zero is the first sample. Respect the W02
release guard and require finite coverage from −5 to +2 seconds.
No extra losses on these checks.

Remove 246 with depth below 5 m or absolute pitch above 60° at
decision and 60 with overlapping outcome periods, earliest retained
first. Of 428 distinct series in 344 comparisons, some appear as both
an earlier and a later call. No trial survived on 091a, 097a, 133a
or 134a. All retained sensors ran at 10 Hz. No independent test dates.

## Forecasts

Wrap roll into [−180°, 180°). The baseline uses current absolute roll,
its decrease and summed absolute circular increments over two seconds,
pitch, depth, depth change over two seconds, both log gaps, log time
between starts and counts of focal and other starts in the ten seconds
before the new onset. Hold out each wearer in turn. Fit ridge regression
by trial on the rest, standardizing on training rows with population
SD and adding ten times the sum of squared slopes to squared error
sum. Free intercept. Compare with the same fit plus the absolute log
ratio, and zero change. Average squared error within each date,
then give dates equal weight.

| Date | Wearer | N | Zero | Baseline | Add cue |
| --- | --- | ---: | ---: | ---: | ---: |
| 24 Apr 2014 | JOCASTA | 1 | 17.96 | 38.93 | 37.73 |
| 29 Apr 2014 | TBB | 27 | 29.85 | 26.85 | 25.49 |
| 19 Mar 2015 | FORK | 62 | 61.53 | 71.23 | 60.08 |
| 26 Mar 2015 | FORK | 154 | 33.65 | 39.15 | 34.50 |
| 31 Mar 2015 | FORK | 98 | 181.44 | 220.36 | 186.12 |
| 10 Apr 2015 | LAIUS | 2 | 12.44 | 0.65 | 0.58 |

All four slopes were positive. Of 499 within-date circular shifts
of just the extra term, one matched or beat its error after refitting.
This breaks consistency with the two log gaps and is no probability
of a response. The planned 2% gain, shift and coverage checks passed.
The forecast failed against zero change. On rows 2574–2575, roll
moved 59.41° toward level and the cue softened an incorrect prediction
from −13.30° to −5.98°. Two rows later, the outcome was −55.43° and
the forecast worsened from −16.44° to −5.59°.

## Why the apparent benefit is fragile

- Delete a date and refit. The gain spans −29.38% to +24.17%.
  Removing [29 April](../current/voice-marker.md), a date with
  disputed assignments, leaves 317 cases but just **three** training
  rows for the 314 FORK forecasts. This changes both the test sample
  and the fitted model. All 344 pairs have one matching local role
  in [S01](../../SOURCES.md#s01-dominica-dialogues) for each series,
  matching tag, onset and first gap within 2 ms. These related
  annotations are no independent validation.
- Require moderate pitch through follow-up and 343 remain, gain
  13.41%. Predict movement from three seconds before decision to one
  second before using then-available motion but the later sound
  context. Error rises from 126.23 to 143.90. This negative control
  cannot establish causality.
- **After scoring**, restrict movement features to bank and recent
  righting alone. Adding the cue now raises error from 60.89 to 62.21.
  With all features and penalty 100 the gain falls to 1.32%.
  Replacing just the cue's earlier gap by that of the preceding trial
  on the date, wrapping once, raises error from 66.19 to 66.66.
- Equal wearer weights with equal dates within wearer give 38.11,
  44.17 and 39.34. Omitting FORK leaves just 30 trials, gain −7.83%.
  Keeping each series once gives 202 trials, gain 4.52%. Removing
  the 73 with a focal start marked from one second before the onset
  through decision gives 271 trials, gain 6.65%. Neither subset beats
  constant bank. Unmarked activity remains possible.

A second implementation with rational timestamps, trigonometric
angle differences and augmented least squares reproduced all 344
selections, forecasts and the rotation count. This checks computation
on the same data. A new test needs balanced wearer coverage,
independent source localization and a motion model competitive with
holding bank constant before adding the cue.
