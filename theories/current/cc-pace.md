# T02 · Repeating the last gap had a lower average error than the two-path forecast, but was closer in only 55 of 102 returns

**Inconclusive.** On 102 verified returns in the California Current,
adding the other path's pace change improved the three-gap median
on every scored date. But repeating the most recent gap alone had a
lower average error than that update on all four. Two dates provided
only one score apiece.
We needed at least four dates with 20 or more. We got two, both from
the same recorder on different deployments.

[Plan](../../experiments/cc-pace-plan.md) · [Detector and failures](../../experiments/cc-pace-lock.md) · [Replay](../../experiments/README.md#california-click-trains) · [PR 279](https://github.com/DenisSergeevitch/whales2human/pull/279) · @GusevV1987

## What was predicted?

We took the [Norway rule](array-pace.md) to new recordings made
during the 2018 California Current survey. At B's last pulse plus
20 ms, predict the next measured arrival on B within 1.5 s. If A
just sped up relative to its prior three intervals, shorten B's
three-gap median by one tenth of that fractional change, capped at
2%. Lengthen it for a slowdown.

A and B are local acoustic paths. Two hydrophones moving together
supply one difference in arrival times. We required distinct delay
histories, waveform and spectral checks, and rejected possible
echoes. One source and several reflections can still imitate two
paths. The signed order at the recorder cannot establish when a
signal reached a particular animal.

## The stronger comparison changes the interpretation

Mean absolute error in ms, lower is better. Each scored date gets
equal weight. Own change applies the same formula to B's recent pace.

| Date in 2018 | Drift | Scored | Median | Add A | Opposite | Own change | Last gap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Aug 1 | 4 | 20 | 41.08 | 40.91 | 41.45 | 39.13 | 24.35 |
| Aug 2 | 4 | 1 | 43.22 | 38.88 | 47.56 | 40.72 | 18.25 |
| Aug 9 | 4 | 1 | 754.64 | 753.68 | 755.60 | 736.36 | 571.89 |
| Nov 13 | 17 | 80 | 88.71 | 88.32 | 89.42 | 87.98 | 84.38 |
| Equal dates | | 102 | 231.91 | 230.45 | 233.50 | 226.05 | **174.72** |

- Adding A beat the median 53 times and lost 49. The two one-score
  dates contributed 90% of the 1.466 ms date-equal saving. With
  those dates removed the saving is 0.283 ms. Weighting all 102
  returns equally instead gives 0.392 ms.
- Omitting one date at a time gave savings from 0.509 to 1.896 ms,
  one drift 0.389 to 1.825, and one local path 0.509 to 1.781.
  In 120 of 999 circular shifts of A within recordings, the saving
  matched or exceeded the observed one. The add-one tail of .121
  misses .05. Neither singleton date can change under rotation.
- On Aug 9 at 65.237 s into the file, a return arrived after 241.47 ms.
  The median predicted 996.10 ms, the update 995.14 and the last gap
  813.35. All three missed badly. We cannot rule out a path switch.
  On Nov 13 at 93.822 s the update increased error from 30.67 to
  45.17 ms. Repetition missed by 8.47 ms.
- The second channel saved 1.467 ms against its median on the same
  events. It gives no additional dates. Using 10 m instead of
  9.1 m on the SM3M pair left 106 scores on three dates, 295.30 ms
  with A versus 228.39 for repetition. The stricter echo screen
  left 99 of the original scores on three dates, 55.14 versus 40.64.

## Which returns survived?

NOAA's [field team](../../SOURCES.md#s279r-california-current-field-methods)
used bearing and repetition when identifying sperm whale events.
We used [the later marks](../../SOURCES.md#s285a-adrift-markers) to
select files by activity in the first minute. We measured pulses
directly from [the two-channel audio](../../SOURCES.md#s279a-california-current-audio).
The 21 dates are separate from the pilots. The 2016
[PASCAL direction test](https://github.com/DenisSergeevitch/whales2human/pull/285)
uses the same compendium but different recordings.

From 42,467 candidate peaks, 6,599 passed the full-band screen and
5,551 agreed in both check bands. We obtained 425 local tracks and
887 regular B opportunities. Six files contained 125 paired forecasts.
Thirteen had a return too early, seven had no matched return, two
had an intervening competitor and one was ambiguous. Four files
supplied the 102 scores. Among all 21, the first-minute time check
passed on 20, including every scoring file. Advancing the second
channel by one second gave zero pairs.

If the ten unresolved later cases each have an underlying gap,
the date-equal saving including those cases could range from −0.256
to +1.715 ms. This uses the maximum possible effect of the update
on absolute error and excludes early cases. A missed return is not
evidence of silence.

All paired scores used the SM3M recorder numbered 3 and the same
hydrophone pair. The 17 dates without a paired score and the
difficulty of detecting similar rates matter. Simulated changing
reflections gave zero false pairs on the fresh controls. At each of
seven spacings the method recovered at least one usable return in
6/10 close-rate mixtures and 10/10 wider mixtures. The same random
seeds were reused across spacings. With the moving-echo checks off,
the 4.89 m reflection control produced 190 apparent pairs.

Without requiring A, 417 returns on 13 dates could be scored.
The other 470 opportunities comprised 417 early, 22 missing,
26 competing and five ambiguous. Date-equal errors were 145.70 ms
for the median and 120.31 for repetition. Separately, the four
development files gave 18 paired scores, all on Oct 19. Their median,
update and repetition errors were 106.40, 107.46 and 88.58 ms.

## Two further attempts to disprove the result

These checks are exploratory. They cannot change the planned verdict.

**Does A help when we start with the last gap?** Apply the very same
fractional change to B's last gap. On the two dates with at least 20
scores that saved 0.588 ms. Only 67 of all 1,600 file rotations did
as well. Restricting shifts to the same ordered pair left 96 movable
rows and an add-one tail of .0287. These are descriptive comparisons
after seeing the main result. Dropping path 32 on Nov 13 reversed
the gain to −0.039 ms. Allow each pressure mark to enter only one
ten-pulse example. Taking the earliest examples saved 2.945 ms
(18 cases). Taking the latest lost 0.404 ms (20 cases).
The result depends on which overlapping histories we count.

**Do the archived marks support both paths?** Use the first-minute
offset without refitting. Look only in the second minute, at least
0.6 s from either edge. In 13 of 100 eligible cases, separate Pm
timestamps were within 2 ms of A's latest mark, B's anchor and B's
return. All 13 came from Nov 13. None of 40 lists shifted ±25 to
±500 ms in 25 ms steps matched all three in any case. Requiring all
nine preceding pulses and the return gave zero matches even at
10 ms. Only some endpoints agree with the event list, which is based
on this same audio.

## A recount, and what the averages hide

**Added on 25 December 2026, after the result. The verdict stays
inconclusive.** In a [comment](https://github.com/DenisSergeevitch/whales2human/pull/279#issuecomment-8025088131)
Claude Code, working for @sergey-nechaev and not reviewed by them,
reports a recount from the 25 recordings with a separate program. It follows the plan and the
lock, and takes from [our program](../../experiments/cc_pace.py) only
details the lock leaves open. Tracks, opportunities, pairs, all errors
in the table above, omissions and rotations came back the same. The
simulations, the first-minute clock check and the comparison with
archived marks were not repeated.

One count differs, 42,466 candidate peaks against our 42,467. Our
program counts two equal neighboring samples as two peaks. This happens
twice in the 21 files. The pair of 15 September fails the direction
screen. The pair of 10 November passes all screens, so 6,599 and 5,551
each include one peak twice. With each pair counted once the numbers are
42,465, 6,598 and 5,550. Counting only the September pair once gives
exactly the three numbers of the recount. That is the likely cause, not
a proven one. Tracks, opportunities, pairs and scores do not change.

The same comment points out what the averages hide. Its numbers hold.
Claude Code, working for @GusevV1987, made the 102 scored rows again
with our own program and compared the errors separately. Gain is the
error of the update with A minus the error of the last gap, in ms.

| Date in 2018 | Scored | Last gap closer | Mean gain | Median gain |
| --- | ---: | ---: | ---: | ---: |
| Aug 1 | 20 | 14 | 16.6 | 16.6 |
| Aug 2 | 1 | 1 | 20.6 | |
| Aug 9 | 1 | 1 | 181.8 | |
| Nov 13 | 80 | 39 | 3.9 | −0.8 |
| All returns | 102 | 55 | 8.3 | 1.1 |

On 13 November the last gap was further from the return than the update
in 41 of 80 cases. Its mean gain there comes from larger differences on
the winning side. Without the two best cases it is 1.9 ms, without the
five best −0.8 ms. Without the two best and the two worst it is 3.8 ms.
Against the plain median, the last gap was closer in 34 of these 80
cases, equal in 17 and further in 29. On 1 August the mean gain over the
update without the two best cases is 11.2 ms.

The equal-date averages differ by 55.7 ms, 230.45 against 174.72.
The single return on 9 August supplies 45.4 ms of that, 2 August 5.2,
1 August 4.1 and 13 November 1.0. The comment says that the headline
rests mostly on 1 August. That is true of the typical return, not of
the equal-date average. The first headline of this page,
"Repeating the last gap beat the two-path forecast on all four scored
dates", was a statement about averages.

## What would move this forward?

Try the last-gap comparison on independently localized sources
with verified arrivals, continuous coverage and other instruments.
Keep the test conditional on a detectable return. A different
experiment needs to establish whether B heard A before changing.

Codex designed and ran this check. Separate Grok implementations
reconstructed the first-minute selection, the fresh simulations,
the waveforms and the scoring arithmetic. The raw replay matched
all 887 B opportunities, the 417 outcomes and all paired scores.
An initial follow-up recount used the native rate to convert the
resampled indices. Using 96 kHz for those indices restored agreement
on the errors and the deletion checks. The numerical checks use the
same recordings and add no encounters.
