# Can we place a boat recorder on the clock of two checks?

31 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

This is an exploratory, offline search in one reused deployment on
31 March 2015. [#5223](https://github.com/DenisSergeevitch/whales2human/pull/5223)
needs two specific pairs confirmed as direct arrivals. An independent
recorder might help find them. Its pulse estimates and times alone
cannot verify a path, source or listener. There is no forecast of
behaviour. A different whale clicking near the same time, echoes,
gaps in detection and an unknown clock are live alternatives.

Before this plan I knew the two tag sequences, the file inventory
(including 431 rows for 165950), the two clock readings below, and
the lack of nearby S429C entries on A and B. C has many marks near
this time. A parallel auditor has separately tested the target rows
alone and withheld the results. I have not seen boat timing matches
for these windows. [#4620](https://github.com/DenisSergeevitch/whales2human/pull/4620)
searched dive openings and later windows using first-click recordings.
[#5081](https://github.com/DenisSergeevitch/whales2human/pull/5081)
tested two bands in one such match. The present test uses systematic
files, including close marks, with a fixed holdout on the tag clock.
It cannot supply an independent day or prove any clock convention.

## Files, origins and exclusion

* [S120](../../SOURCES.md#s120-dominica-pulse-intervals), sheet F&U.
  Get all systematic recordings (column B starts with S ignoring case
  and outer spaces) named D15_20150331_ in D. Group by full name,
  sort unique finite nonnegative times E in seconds. Report overlap
  by name and time with other recording types, as in
  [#772](https://github.com/DenisSergeevitch/whales2human/pull/772).
  Never pool these as extra observations. No thinning.
* [S19A](../../SOURCES.md#s19a-retagged-deployment), original order
  with header on line 1. For A use sw090a004_29065, for B use
  sw090b004_27614. Reconstruct separate marks from TsTo and successive
  ICI fields up to nClicks, stopping before any missing or nonpositive
  increment. Early marks are no. 13 on 2163 and 2451. Late marks are
  no. 1 on 2166 and 2453. In each view measure time from that view's
  early mark. Hold out all four rows in their entirety and exclude
  2164, 2165, 2452 and everything from −20 through +30 s from fitting.
  Use other marks from these REC within 120 s on either side of zero.
* [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales).
  Independently take sw15_090c sss within the same ±120 s, measured
  from A's early camera time minus 10:14:00. Exclude [−20,+30] s.
  A fit here is a clock lead on C only. It may estimate the right file
  yet leave A and B uncalibrated.
* The primary file is D15_20150331_195623. Use filename clock minus
  3 h with 08:54:11 and 09:18:20 as A and B origins per #4620. The
  alternative D15_20150331_165950 uses the printed A origin and the
  printed B plus one hour per [#4543](https://github.com/DenisSergeevitch/whales2human/pull/4543),
  with no boat correction. For C on this alternative only, carry over
  the A-to-C difference from the camera origins. Do not select the
  clock by target agreement. Compare all other systematic names on the
  date, including the alternate candidate, as wrong-file controls.

## Scoring before looking at either check

Represent time in milliseconds, rounding once after scaling, nearest
integer with even ties. Thin only the external tag marks chronologically,
keeping the first and then each at least 40 ms after the last retained
one (on rounded times). Let t be this tag time relative to its origin
above. A hit is at least one boat mark within ±10 ms inclusive of t
after multiplying the original boat seconds by 1 + r/1,000,000,
rounding to ms and subtracting d ms. Thin spacing prevents one boat
mark serving twice. Search r = −4000 to 4000 ppm in steps of 100 and
all integer d from 0 through the last unscaled rounded boat time.
For each file and tag maximize the number of hits, choosing least
absolute r, then smaller signed r, then smaller d. Record the extreme
d among all tied optima. No use of wall time for fitting.

Report all external scores, the best reversal (negate the retained
relative tag times) and upper score among all other names including
both orientations. Report how many marks before and after were hit.
Require ≥40 retained tag marks and ≥10 on each side, ≥60% hits overall
and ≥40% on each side, a ≥20 percentage point lead over both the
reversal and all other names, and the winning d within 120 seconds of
the nominal position. This adapts #4620's screen to a denser list.
Failure means no supported clock transfer by this method. Report
fixed r=0 separately. If a file of fewer than 2 marks or an empty
tag set occurs, mark unavailable. Missing detections are not silence.

For each fit in the two candidate files only, count hits at ±10 ms
in the two held rows of that tag, with the two named positions also
reported separately. Use each boat and tag mark at most once, earliest
feasible first. Show sensitivity at ±3 and ±30 ms. C has no such
targets. A lead for waveform inspection requires both A and B to
pass independently of the withheld rows in the same file, recover
both named positions using the same two unique boat marks and hit
at least 18 of 29 in each view at ±10 ms. Report all failures.
A positive result would still permit reflections and common context.
Do not infer a calibrated A or B clock from the C fit.

An independent upper bound will also search without wall time,
requiring both named positions under one translation. Enumerate all
ordered pairs of distinct boat marks with gap within 10 ms of the tag
gap (±5 ms per endpoint), without drift or rounding. Count the
compatible pairs and the largest simultaneous one-to-one support
among the full 29 at the same tolerance, separately for A and B.
Use original times rounded to 0.1 microsecond before this bound.
Free translation and reuse of these rows make this a diagnostic only.
