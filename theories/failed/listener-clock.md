# F05 · When a fourth click becomes five

@Waland2 with OpenAI Codex · [#169](https://github.com/DenisSergeevitch/whales2human/pull/169) · [original F05](fast-listener.md) · [plan and amendments](../../experiments/listener-clock-plan.md) · [replay](../../experiments/README.md#listener-annotation-audit)

**One extra forecast rests on a gap of 0.3 microseconds.** Counting
near-coincident marks once gives the same 37 opportunities in two releases.
The shallow tag wearer went at least 3 m deeper 20 seconds later in **0/9
fast openings and 2/28 slower ones**. Both movements came on 2 March 2015.
The annotation problems change some inputs, but the failed prediction in
[#1](https://github.com/DenisSergeevitch/whales2human/pull/1) stands.

## Where the extra click came from in the tables

Row numbers include the header. Compare [Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues)
with [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
on the same seven Dominica tag recordings. Of 2,405 uniquely linked
calls with usable intervals, 44 have more clicks in S19A. In **25 of
those 44**, removing S19A gaps ≤2 ms gives the exact S01 gap sequence.
In all 25 the removed gaps sum to the S01 duration minus its listed
gaps, to 0.1 µs. All **31** extra gaps are 0.2–6.2 µs, less than one
audio sample at the [reported 120 kHz](https://doi.org/10.1038/s41467-024-47221-8)
(8.33 µs). These rows span five dates, 15 on March 2 and ten elsewhere.
This is consistent with duplicate marks. The two related tables cannot
identify the processing step responsible or resolve the waveform.
Times could be interpolated, so the exact sequence match matters more
than decimal precision alone.

| S01 → S19A | What changes | Consequence for the forecast |
| --- | --- | --- |
| 106 → 106 | Three gaps sum to 1.2669870 s. Duration is 1.2669873 s. S19A lists the difference as gap four. | The sole extra eligible opening. Its wearer went 1.44 m shallower. |
| 2494 → 2459 | A 2.8 µs fourth gap moves click five from 171.824 to 126.365 ms after onset. | The only changed decision sample in the 37 shared forecasts. Depth change becomes +0.33 instead of +0.40 m. Both are misses for the fast rule. |
| 558 → 552 | Gaps of 2.1 and 1.1 µs move click five from 683 to 380 ms. | The only change from slow to fast among 2,123 links with five clicks on both sides. The original was too deep to qualify. |

**The original input has problems too.** S01 contains 15 gaps shorter
than one audio sample in eight calls. Five affect first-five timing.
Rows 556 and 1085 were too deep, 1671 and 1672 were already moving
down by the gate, and 1685 fell inside another forecast window.
S01 row 3514 has an extra 6.95 s beyond the declared duration, also
flagged in [#98](https://github.com/DenisSergeevitch/whales2human/pull/98).
S19A 3608 has five clicks and the 6.95 in unused column ICI40.
Stopping S01 at five leaves every score unchanged. That row failed
the motion gate.

## Does a different history rescue fast openings?

At the fifth arrival of a non-wearer call, fast means under 500 ms
since onset. Use S01 role 1 or S19A Focal 1 for the wearer. Require
the wearer to stay within 10 m of the surface from five seconds before
onset through click five. Check for descent or tilt at both ends of
the opening. Apply the [original selection and forecasts](../../experiments/listener-plan.md)
to each inventory separately. The baseline uses depth, speed, pitch,
pitch change, time shallow and prior starts by role. Add only the fast
flag. Hold out each date, train on the rest, average squared probability
error equally across scored dates. Lower is better. The tail includes
one added count with 999 within-day rotations and refits.

| Input | Cases | History | With tempo | Saving | Rotation tail |
| --- | ---: | ---: | ---: | ---: | ---: |
| S01 as published | 37 | .05164771 | .05166356 | −.00001585 | .456 |
| S19A valid rows | 38 | .04927784 | .04974608 | −.00046824 | .625 |
| Also retain invalid starts alone | 38 | .04908901 | .04946491 | −.00037590 | .601 |
| S01 with just two joins below | 37 | .05219916 | .05228278 | −.00008362 | .502 |
| S01 collapse close marks | 37 | .05164771 | .05166356 | −.00001585 | .456 |
| S19A collapse close marks | 37 | .05194456 | .05228238 | −.00033782 | .599 |

Compare columns within each row. The **post hoc** collapse keeps
the first arrival and skips marks within 2 ms of the last retained
one in that call. This preserves later timestamps. S01 loses 16
marks, S19A loses 36. The latter restores the original opportunities,
fifth-click sample indices, tempo classes and outcomes. Counts of
starts in the preceding minute still differ in 10 of 37 histories.

Two examples explain why. Before S01 row 420, the 40 arrivals in
400–402 match S19A 396 within 16.7 µs each. It declares **54 clicks**
with only 40 interval columns and 39 positive gaps. Before row 904,
the 19 arrivals in 902–903 match S19A 892 within 2.5 µs. Joining only
these two groups in S01 preserves every arrival but cuts earlier
wearer starts at 420 from 12 to 10 and other starts at 904 from 12
to 11. Dropping invalid row 396 instead leaves nine wearer starts.
The baseline depends on how the series were divided.

## One pressure sample matters

Shift the lookup in the [Jacobs et al. 10 Hz series, S06](../../SOURCES.md#s06-depth-and-posture)
and reselect from scratch. Positive shifts use later sensor samples.
These stress tests cannot establish a true clock offset.

| Shift | Original cases retained / scored | Fast, slower movements | History → with tempo | Tail |
| --- | ---: | --- | --- | ---: |
| −1 s | 31 / 37 | 0/9, 2/28 | .04954786 → .04998868 | .679 |
| −0.1 s | 37 / 37 | 0/9, 2/28 | .05166404 → .05200190 | .585 |
| +0.1 s | 36 / 36 | 0/9, 1/27 | .02646590 → .02579756 | .137 |
| +1 s | 28 / 37 | 0/10, 1/27 | .02519906 → .02523280 | .360 |

At row 420, moving from sample 145363 to 145364 changes mean pitch
from −4.54° to −5.80°, crossing the −5° cutoff. This removes one
of two movements and reverses the tiny saving. At +1 s both
original positives fail the motion gate and row 930 crosses 3 m.
No run reached the required +.01 saving or two positive dates.
The positive shift can use information unavailable at the true
decision time. It is no basis for a new forecast.

## Coverage and checks

- Match starts within 1 ms on the same tag, uniquely in both directions.
  S01 has 2,453 rows, S19A 2,423. Six on each side are ambiguous, 30 S01
  starts unmatched. All 2,417 links agree on onset and wearer status.
  Fifty differ in length. Among valid pairs, 21 differ by more than 1 ms
  in at least one shared interval position. Eighteen of 2,123 five-click
  pairs change the decision sample. In 834 links three recording names reduce to
  one (see [#104](https://github.com/DenisSergeevitch/whales2human/pull/104)).
  F05 uses tag time throughout. No start lies outside the raw series.
  Both tables have 59 starts inside or past the 106a release buffer.
  Pressure and pitch are finite. The sensor files lack an independent
  absolute timestamp to verify the join. The two tables share the
  same tag-onset assumption.
- Reject 12 S19A rows with zero gaps inside the declared sequence or
  insufficient columns. This retrospective check can remove starts.
  Of 2,411 remaining calls (13,738 marks), exclude 846 wearer calls,
  259 short, 136 conflicts, 24 without coverage, 838 deep, 187 underway
  and 83 overlapping. See the [original exclusions](fast-listener.md#who-and-what-counted).
  March 2, 19, 26 and 31 supply 14, 5, 7 and 12 cases versus 13, 5, 7
  and 12 originally. No April 2014 date qualifies. No spent date enters.
- At a .5 threshold both models miss only S01 420 and 904 (S19A 414
  and 893). Holding out March 2 leaves zero positives to train on.
  Deleting one date and refitting gives S19A savings −.000215 to
  +.001382. These are sensitivity ranges on repeated observations.

  *Added 30 December 2026 by @egbred, audits by @sergey-nechaev
  ([#2669](https://github.com/DenisSergeevitch/whales2human/pull/2669),
  [#3765](https://github.com/DenisSergeevitch/whales2human/pull/3765)):*
  with the [drifting posture put
  right](../../experiments/posture-audit/README.md#by-the-letter-only), on
  the published rows, no omission gives a loss either: the least saving is
  +.000281, not −.000215. In the first table of forecasts S01 as published
  then saves .00029 instead of losing .00002, and S19A still loses,
  .00001. The plan asks for .01. The prediction fails as before.

- A separate local calculation used isolated exact starts, a stricter
  one-audio-sample cutoff and floating point intervals. It recovered
  the same 25 rows and 31 gaps. Direct time searches, trailing medians
  and augmented least squares reproduced selection, depth changes and
  both errors to printed precision for each release, both collapses
  and all four shifts. This checks arithmetic on the same observations.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired no omission gives
a loss any more, the savings are 0 to +.0015. With the joined codas cut
apart too the program stops at a check of its own.

A shallow wearer can already be turning or sharing activity with a
caller. Local labels can pool whales, and these tables cannot verify
echoes, direct paths or hearing. Missing marks cannot show silence.
Next, use new synchronized paired tags with independent click marks
and departures on multiple dates. Check the time origin against the
raw audio before interpreting an extra click or a turn.
