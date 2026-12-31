# Do evenly spaced clicks predict alignment of nose angles?

[T-1361](https://github.com/DenisSergeevitch/whales2human/pull/1361) ·
@SergeyRolich with Codex · 2026-12-22 · exploratory T01 ·
[Plan and follow-up](../../experiments/even-pitch-plan.md) ·
[Replay](../../experiments/README.md#t-1361-even-pitch)

**Retire this adjustment.** Moving the forecast one fifth toward
the presumed caller's previous pitch after a regular opening raised
mean absolute error from 9.23° to 10.69°. It hurt on every date.
The best common fraction even in hindsight was zero. Only 12 of
142 openings were irregular, so this tells us little about the
difference between rhythms in general.

[Earlier work](pace-adjustment.md) tested fast openings and vertical
speed. Here the cue is regular spacing regardless of speed, and
the prediction concerns the second whale's angle above or below
horizontal four seconds later. Both animals could already be moving
together, or a whale could simply level out. Compare also
[one whale's pitch](recipient-pitch.md), [shared codas](paired-swing.md)
and [travel timing on these dates](early-travel.md).

## One event seen from two tags

I found no accessible unused pair with verified direct arrivals
and synchronized movement in the sources checked, including the
[Gulf trio lead](../../experiments/buzz-history/availability.md).
Reuse the Dominica Sperm Whale Project recordings annotated by
[Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
and continuous pressure and pitch from
[Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture).
These were all previously examined. No fitting or reserve. Keep all
views together, including other tags, S01, S07 clips and S429C where
they overlap. Exclude uncertain dates. The final two dates share
one vote in case a common encounter crosses midnight.

| Date | X/Y tags | Seconds Y−X | Gap matches / clock matches / eligible | Scored X→Y / Y→X | Regular | Improved | History ° | With cue ° |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 119a/b | −1870.161 | 77 / 75 / 24 | 8 / 10 | 17 | 7 | 7.684 | 8.056 |
| 2015-03-19 | 078a/c | −2466.838 | 9 / 9 / 8 | 4 / 2 | 5 | 2 | 16.495 | 19.085 |
| 2015-03-31 | 090a/b | −1449.715 | 179 / 176 / 78 | 59 / 14 | 70 | 28 | 4.818 | 6.706 |
| 2015-04-01 | 091a/b | −2000.202 | 88 / 60 / 48 | 23 / 22 | 38 | 10 | 2.184 | 3.155 |
| 2016-05-12 | 133a/b | −109.238 | 9 / 9 / 0 | — | — | — | — | — |

Use [#436 matching](../../experiments/paired_swing.py) with
[T-244 offsets](vowel-move.md). Same 3–41 clicks, positive gaps
each agreeing within 2 ms, first and last local marks within
0.5 s of offset, unique links. Of 329 clock matches, 167 lacked
compatible roles (including all of 133), four had competing wearer
credits and none had multiple clock links. Require A credited on
its own tag (Focal 1, Whale 1), nonwearer on B (Focal 0, other
number) and wearer examples on both. These labels and clock estimates
use retrospective metadata. The cue uses only B's first two gaps,
and both tags agree on all 142 classifications. That agreement is
partly built into matching. Maximum retained timing residual was
90 ms rounded, so tightening to 0.1 s changed nothing.

Matching supports a common series. Raw waveforms, clipping, masking,
echo alternatives, independent drift bounds and propagation time
remain unresolved. We cannot assign a direct path, establish hearing
or guarantee who called. We use local mark times on each recorder
and abstain on causal order. No inference from unmarked periods.

## Forecast and challenges

Regular means the first two gaps differ by at most 20% of their
mean. Issue one second after B's last marked click. Average the
ten pitch samples ending at each indicated time rounded down to
10 Hz. History carries B's issue angle forward plus one quarter
of its preceding four-second change. For regular openings move
this estimate 20% toward A's pitch one second before A's first
mark. Score against B's pitch four seconds after issue. Earlier
processed samples may incorporate smoothing. Removing later sensor
samples leaves every forecast unchanged given fixed archival links.

Require continuous finite pitch and pressure from ten seconds before
each first mark through the samples used. Apply #436 cutoffs 30 s
before flagged releases, otherwise assume attachment through recorded
coverage. This cannot rule out tag slips. Keep the first eligible
issue every four seconds per B before checking outcomes. Drop 16
of 158 for spacing, zero for history or follow-up in either class.
The remaining 284 annotations describe 142 paired series with 739
clicks counted once. Of 130 updates, 47 helped and 83 hurt.

Average absolute errors within date, then average the last two
dates and weight each of the resulting three groups equally.

| Forecast | Error ° |
| --- | ---: |
| Continue B's trend | 9.226 |
| Update toward A on regular openings | 10.690 |
| Hold B's angle | 10.187 |
| Always update toward A | 10.451 |
| Update toward horizontal on regular openings | 11.949 |
| Rotate regular flags forward one case per date and direction | 10.500 |

Only 20 rotated forecasts change. The cue missed the required
0.10° saving. Omitting any group leaves a penalty of 0.900–2.010°,
including 1.481° without the last two dates. Three groups give little
information about population uncertainty. Applying the same rule
five seconds before first marks to predict one second before them
also hurt (8.614° → 10.203°). Neither comparison controls for prey
or shared dive phase. Removing 17 forecasts with competing marks
within 3 ms on either recorder leaves 125 (5.609° → 8.629°).

On S19A lines **1474→1333**, B ended at −17.27°. History predicted
−16.84°. Moving toward A's +74.58° gave +1.44°, even reversing
the sign. On **1356→1482** the update helped, from 59.16° to
43.98° against 16.75°, but competing marks weaken that assignment.

## Could timing or the adjustment size rescue it?

Offsetting B's measurements −1 s changed 28 win decisions and raised
error from 13.472° to 14.239°. At +1 s, 24 changed. Error fell from
8.762° to 8.692°, still above holding at 8.627°. Line 1333 changed
win status at −1 s and 1478 at +1 s. These are stress tests with
fixed links, outside the nominal forecast.

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev
([#3765](https://github.com/DenisSergeevitch/whales2human/pull/3765)):*
with the [drifting posture put
right](../../experiments/posture-audit/README.md#every-line-not-only-the-one-that-decides)
the error at +1 s falls from 8.851° to 8.476°, which is below holding at
8.733°. At the planned time the forecast still loses, by 1.15°, so it
stays retired.

After seeing that reversal, Codex recorded a follow-up and rebuilt
the errors from each pair of source lines and sensor arrays with a
second calculation. All 142 nominal forecasts agreed within 1e−9°.
None of 21 offsets in 0.1 s steps from −1 to +1 s saved 0.10° and
beat holding. At nominal timing any common fraction from zero to
one gives piecewise linear absolute loss. Checking endpoints and
every target crossing gives a minimum of 9.226460° at zero.
Clipping predictions at ±90° and checking those crossings too
preserves both results. This checks arithmetic on the same links.

Next test new pairs with synchronized continuous posture, directly
matched incoming pulses, independent caller attribution and enough
irregular openings at comparable depths and dive phases.
