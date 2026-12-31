# Can the other recorder still pick out a missing train?

27 December 2026 · @ormeilu with OpenAI Codex · exploratory audit for the
[listener question](../../theories/current/listener-summary.md)

Closest is [#3725](https://github.com/DenisSergeevitch/whales2human/pull/3725):
on its same eleven one-sided Blake pairs, three more beats in the right phase
and four-channel waveform at 705 would challenge a stop and distinguish
loss of labels from a fall in received level. [#3724](https://github.com/DenisSergeevitch/whales2human/pull/3724)
already recovered case 7 on the same October 31 file pair. Test that warning
with earlier templates alone. [#3739](https://github.com/DenisSergeevitch/whales2human/pull/3739)
changed labels at one or both stations. Change received samples here.
[#3354](https://github.com/DenisSergeevitch/whales2human/pull/3354) forecast
one-sided collisions. We know the catalogue outcomes and select on them.

## Fixed sample

Use [these locators](panel.txt), all rows marked listed or missed in
[the published table](https://github.com/ormeilu/whales2human/blob/92512826d73da598f841de3ca3872228f86d3138/experiments/ble-angle-loss/discordant.csv),
local IDs from its pairs calculation. Of 48 disagreements, 24 inactive,
12 both and one neither are outside this question. On all eleven both
tracks have ≥3 marks in the next ten seconds at 384, one or both have <3
at 705. The missing *minute list* is distinct from this later count.
Try both ways round with the other direction as A. Retain the first
occurrence of each B within a minute, reporting duplicates. Analyse all,
primary denominator all B with <3 at 705, the rest positive comparisons.
No selection by new outcome.

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
four-channel 16 kHz, both T-2986 Parquets with [these hashes](../ble-missing-middle/plan.md#sha-256).
Verify decoded slices (record hashes before scoring), case 7 files also against
[full pins](../ble-missing-middle/audio.sha256) when available. Group both
views, extracts, annotations and repeats by date, Oct 28, 30, 31 and Nov 2,
5, 6 of 2019. All spent, no training or reserved recordings. No current
other-day flags allowed. Use local IDs without comparing absolute bearings,
range or depth given the changing 384 tilt and [geometry failures](../../theories/current/ble-link-reliability.md).
No inference about source species from track number.

## Prediction and clock

At minute end predict B continues at 705 despite the list deficit. This is
a retrospective prediction of recorded sound conditional on 384 follow-up.
As a listener check, on 384 compare the last B plus 1.5 periods with the
first later B (on or before is continuation). Period is the median of the
last three intervals. At cutoff require period 0.25–1.6 s inclusive and
age in [0,1.5 periods). Own clock predicts continuation. If the last A
arrived after last B and within 250 ms before cutoff, predict a skip instead.
Report errors and pre-existing lateness (age ≥ one period) by cue. Check
decisions with later marks including equality removed. Whole-file assignments
and selection leak future information. No movement or exposure data. For
case 7 alone issue at 705 sample 7512418, as in #3724, with the same period
and age screen except age ≥0.75 periods. Challenge the apparent skip by
searching ±16 samples about 7512314 at 705 and 2250878 at 384, also A at
7512418 and 2250069. Use templates strictly before each pair, check order
with ±32 samples per pick. No new case if this fails.

Zero-based file samples, round nearest even. Subtract 51 s from 384 filename
UTC, leave 705 unchanged. Minute starts at corrected 384 plus 60 times m.
Use finite bearing and loud, non-echo marks of specified IDs, half-open
minute and next 10 s. Fit delay separately to each B in that minute via
[T-3326 clock](../ble-missing-middle/score.py). Sort all 705 minus 384
differences of magnitude <2 s. First densest [d,d+480) must have ≥12
and at least twice any such count starting >1600 samples away. Greedily
pair earliest available marks in that band, advancing earlier side on a
miss. Require ≥12 pairs and use median delay rounded to samples.
Abstain on failure, incomplete cuts, or fewer than six earlier marks
of either path per device. Do not equate this delay with travel time.

## Waveform test

Use last six of each track before cutoff (before the earlier peak minus
64 samples in case 7). First three are donors. Last three are templates.
Cut [t−24,t+24) and difference consecutive samples in each channel. Slide
all four together. At each sample take maximum absolute normalized dot
product over B templates (zero for zero norm). Pick earliest maximum.
Require ≥0.50 and ≥0.10 above the A template score at that sample.
Also report how many channels individually reach 0.50 against that winning
template at that shift. Flag clipping at absolute full-scale fraction ≥0.999.
These are similarity screens, not calibrated source probabilities.

For every 384 follow-up B time search ±16 samples there and ±480 at 705
about its delayed time (inclusive, same width as #3725 tolerance).
Repeat moving the 705 window ±120 ms. Require both picks, no clipping,
and no reuse of a winning 705 sample (first wins). A series needs ≥3
such pairs whose residuals (705 pick minus corrected 384 pick minus
fitted delay including any shift) fit within 160 samples peak to peak.
Use largest such set, earliest lower residual on ties. Compare to the
same rule at both wrong clocks. Predict a series in a strict majority of
deficits and more than either shift, also dropping each date. Otherwise
fail this measurement prediction, inconclusive if no deficits or fewer
than half of deficit tracks recover the full-strength plant below.

Among accepted beats report the count within ±32 samples at 705 of own
track, else any catalogue peak including echoes or unassigned, else none.
Measure received amplitude by the norm of the differenced cut relative
to the median norm of that station's three B templates, 20 log10.
A selective fade candidate needs a series with median ≤−6 dB at 705
and median of paired changes (705 minus 384) ≤−6 dB, roughly half
amplitude both ways. Report competing A geometry by repeating with A
and B templates exchanged at 705 only. Also repeat reversing channel
order of the 705 data only. Withhold fade interpretation if either
gets a series, either shift gets one, or the remaining signal could
be a common outage. Even a clean differential could reflect multipath,
noise, a different source or relative motion. No beam angle measurement.

## What could this study detect?

In the same windows moved +240 ms at both stations insert the three
earlier B donors in time order cycling once per 384 mark (unchanged
predicted delay). Add their 47 differences to the local differences
at the exact centre. Use fresh windows per beat. Compare no inserts
(joint absence), 384 only (selective loss), both full strength,
705 half and quarter amplitude with 384 full, and only first two 705
channels with 384 full. Check 384 alone too (≥3 passing picks).
These controls leave actual interference in place. Donors are separate
pulses, not independent animals. A real stop and simultaneous loss of
the same emissions leave identical samples. Neither can be distinguished
from these data alone. No null about listener response, no progress check.
Six reused dates permit at most a local measurement test. Give date
counts and leave-one-date range. One surviving case can challenge one
skip. Losing Oct 31 removes case 7. Run python3 -I experiments/ble-fade/run.py
DATA and independently recompute the primary counts.

## Implementation note · 27 December 2026 before scoring

[Slice manifest](pcm.txt) gives SHA-256, file and half-open sample bounds,
interleaved little-endian signed 32-bit words with the 24 bits left aligned.
The day digest is the #3725 version 9a61e5c8…4d308. Use all finite labelled
marks as defined above, check against the published subsequent counts.
The cue includes exactly 250 ms, excludes equality with B. Clip screen on
actual unmodified 48-sample winning cuts. Synthetic sums stay floating point.
A label match takes precedence over any other catalogue mark within 32
samples. Hold back the beam explanation throughout, even if a series passes.
