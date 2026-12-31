# Can another buoy locate sound beyond the last matched click?

31 December 2026 · @Serouce with OpenAI Codex · exploratory instrument test

At Blake [#5215](https://github.com/DenisSergeevitch/whales2human/pull/5215)
gained eleven correct orders, all in a group identified by agreement
on **both** outside durations. Would a cue still work when the target
recorder has given us **neither** a next mark nor a return flank to
match? A local regular beat, an accidental pulse or a shared echo can
look convincing. Our discriminator is the signed departure from local
pace and a four-channel check in the recording, including windows
without a normal detection.

[The gap study](../third-buoy/plan.md) and @raphaelorlev's
[buoy votes](../../theories/failed/buoy-votes.md) and
[disagreements](../../theories/current/eight-ms-veto.md)
use some of these same Norwegian recordings. Their middle has
two sides. [#4908](https://github.com/DenisSergeevitch/whales2human/pull/4908)
tests warning time on other sections with a separate target pick.
We test a waveform search after the last matched mark even where
the filtered target list has no such pick. This is a check before
[scoring a gap as a pause](../../theories/current/listener-summary.md).
It cannot assign a direct path, animal, listener, response or
meaning. No prediction of silence.

## Inputs and reuse

[S09 WhaleSonic](../../SOURCES.md#s09-whalesonic), Jörg Rychen and
colleagues, [ETH Zürich 2026](https://doi.org/10.3929/ethz-b-000722140),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
[Views](views.csv) give the entire evaluation set, offsets in
seconds from UTC file start, original release and raw and converted
slice hashes. The same 121 views as [#5213](https://github.com/DenisSergeevitch/whales2human/pull/5213)
but without any rival or outside-interval selection. P and U
are all 11 and 8 four-minute cuts on 13 dates from [#4664](../third-buoy/README.md).
T gives all 13 S09 cuts on 7 further dates from [#5099](../tie-break/plan.md).
Keep previous exclusions for unavailable or faulty channels and
files. No use of unobserved channels. P overlaps @rskvazh's
[#2110](../s09-wideband-rows/README.md). Keep all views of a
date together. No cut crosses midnight. Dates can share animals.
We know earlier results. No outcomes for this test seen. No new
encounters, training, tuning or reservation. Checked the
[register](../../tools/encounter-register.md), [faults](../../tools/known-faults.md),
source log, open work and [exchange](https://github.com/DenisSergeevitch/whales2human/issues/1062).
No dependence on a global bearing, species or annotation boundaries.

Verify [input versions](inputs.sha256). Fail on a missing or
changed receipt. Channels Side A,B,C then Top. Use the listed
converted audio or take original float32 Pa at 100 kHz and
resample each as float64 via scipy.signal.resample_poly 4/25,
Kaiser 5.0, zero padding. Divide by 512 and cast to float32.
All times below are integer 16 kHz samples inside the cut.
Bounds inclusive unless stated. Round centers once to nearest,
ties to even. Use [#4664's detector and probe](../third-buoy/pulse.py).

## Make a list of places to listen before checking the sound

1. [Current](../past-noise/detector.py) with [lander](../adeon/lander.py).
   Fourth-order 2–7.6 kHz Butterworth. Mean summed power [t−4,t+4),
   noise median every eighth sample of each slice second, nonpositive
   disables detection. Pick >15 times noise, ≥ previous and > next.
   Peaks closer than 128 compete with the last kept, stronger wins,
   earlier on ties. Require t>59 and t≤length−72. Six delay fits on
   [t−24,t+72), Hann, FFT 256, ±9 then ±1 in 1/16 steps and quadratic
   refinement. Residual <0.5, raw vector norm strictly 0.4–1.6, minimum
   correlation >0.35. Float32 detector rows. On S09 multiply the
   raw vector by 0.589×1468/(0.385×1500). Transformed norm within <0.12 of 1,
   minimum correlation >0.4, SNR >11.8 dB, centroid <4.6 kHz.
   Compare unit vectors.
2. At each last mark in [8,232) seconds, take the nearest four
   preceding detections, working backwards in the last mark's 6°
   cone (dot ≥ cos 6°), at least 2400 samples from the previous
   choice. All four spacings must be 5600–19200 and within 20% of
   their median. No check on the next mark. For each pair in one
   cut the alphabetically earlier buoy is target T and the later
   one witness W. No reciprocal test. Consider histories ending
   within 32000 samples of one another. Align the last marks and
   require all four earlier residuals ≤96 in absolute value.
3. At **all five** corresponding times require 1468 m/s times
   absolute delay minus buoy separation ≤10 m, the screening
   allowance from [#5213](https://github.com/DenisSergeevitch/whales2human/pull/5213).
   Linearly interpolate 1 Hz positions for each buoy at its
   own arrival times. Use [#2110 rounded tracks](../third-buoy/paths.py)
   for P, original x,y,z slices for U and T. This rejects some
   impossible matches. It cannot resolve paths or clocks.
4. Sort within a cut by last T sample, sum of absolute residuals,
   T ID, W ID and last W sample. Accept the first and then only
   rows at least 12 s after the last accepted T sample across
   **all** buoy roles. That exceeds 4.8 s of history plus two
   possible 2 s offsets and 2.4 s of future search. This costs
   coverage but removes reciprocal votes and overlapping mark
   windows. Fix these choices even when W then has no continuation.
5. Only now take W's first mark in the same cone at least 2400
   samples later. Its spacing d must pass the same 5600–19200
   and 20% screen against the previous W median. Missing, too
   early or too late means abstain. No substitute. For target
   spacings w,x,y,z and their median h, probe at last T plus
   each of the following offsets.

| Rule | Offset |
| --- | --- |
| Transfer | d |
| Last, median, mean | z, h, (w+x+y+z)/4 |
| Trend | least squares at index 5 after indices 1 to 4, (−w+y+2z)/2 |
| Mirror | 2h−d |
| Shifts | d−1920 and d+1920 |
| Reverse | d with negated steering vector |

Trend uses the four weights −0.5, 0, 0.5, 1.
The strongest single aggregate among last, median, mean, trend
and mirror is the rival. Repeat the maximization for each subset,
deletion and draw. Do not pick the winner per row.

Commit the table of proposals, including abstentions, before
evaluating target sound. No later target mark, bidirectional
match, return time, target duration or score enters that table.
The recording is already complete. W can arrive later, and the
detector shares the cut and second-level noise estimates. No
claim of real-time operation or complete masking of raw audio.

## One search per rule

Steer using the mean raw delay vector of the last two T marks.
Align each filtered channel j at t − 16000 VERT[j]·v/1500
using linear interpolation in float64 and the lander vertices.
In ±64 samples choose the earliest maximum of the eight-sample
mean [t−4,t+4) of (x1+x2+x3)²/3. Require ≥4 times the positive
median unsteered eight-sample mean of (x1²+x2²+x3²)/3 every
eighth sample in the proposal's second. In [peak−12,peak+20)
require signed normalized dot ≥0.35 for each side pair and ≥0.50
for Top vs the side sum. Zero norm fails. Reject any channel with
absolute raw scaled value ≥0.999 in [peak−32,peak+32). Top
enters the initial detector but never selects the search peak.

## Two questions with separate verdicts

* **All proposals.** Does transfer gain ≥15 hits per hundred
  over the best rival (about one more useful search in seven)?
  Require ≥40 issued across ≥6 dates. A missing proposal earns
  no transfer hit. Also report hits per accepted history and
  how often the local median hits in abstentions.
* **Without ordinary marks.** Among those same proposals keep
  cases with no ordinary filtered T mark in **any direction**
  within ±64 of **any of the six** transfer and rival centers.
  A mark in a shifted control does not exclude a case. Require
  ≥20 such cases across ≥4 dates. Require the same ≥15 point
  gain. This is a retrospective subset and cannot select where
  to listen in advance.
* For each, insufficient count or dates means inconclusive.
  With coverage, require in addition a positive margin after
  deleting any one date, a strictly positive lower endpoint of
  the central 95% resampling interval and more hits than each
  shift and reverse. Otherwise the prediction fails. Use NumPy
  default_rng(5215), 20000 × 20 indices drawn with replacement
  from all sorted dates including zeros, same draws for both
  tests. Weight each row by its date count. Report linear
  percentiles and empty draws, omitting these. Empty deletion
  or no valid draws fails a covered test.
* Descriptive checks on both sets. Give contributing dates equal
  weight. Separate cases with the two ±64 windows for transfer
  and median disjoint (>128 apart), and cases where transfer
  misses all five rival windows by that criterion. Count transfer
  hits entirely below the normal power threshold. Show matched
  gains, losses and counterexamples. Check how many transfer
  hits violate the same 10 m bound against W's sixth mark.

Rebuild histories and date scores independently and check waveform
hits directly. Stop after this test. A next study should withhold
another array or use independently labeled arrivals to test whether
the recovered peaks belong to the same emission.
