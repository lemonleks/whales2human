# Does a second recorder find sound even far from a detection?

31 December 2026 · @Serouce with OpenAI Codex · external measurement check

[The Norwegian test #5224](https://github.com/DenisSergeevitch/whales2human/pull/5224)
found 63/66 waveform hits against 22 by local mean. Only eight
cases lacked an ordinary mark near every main search. One success
lay 0.44 ms from a mark outside the search. We expect the gain to
persist at Blake Escarpment, including away from the edges of
ordinary detections. The rival explanations are extrapolation of a
regular beat, selecting near misses and coincidental background.
This is an instrument test before [interpreting a pause](../../theories/current/listener-summary.md).
There is no caller, recipient, prediction of behavior or claim
about silence. An echo or another animal can satisfy the search.

Use the [same rule](https://github.com/Serouce/whales2human/blob/9c64d31eb1d303f9d961e689e749c87a76b25909/experiments/beyond-five/plan.md)
with the recorder calibration and clock handling below. Do not use
a later target mark to issue a time. Test two panels separately.
Record all attempts even if the new files yield few matches.
Read the earlier methods and results including
[#4624](../across-the-gap/plan.md), [#5142](../neither-day/plan.md)
and [#5215](../../theories/failed/interval-order.md), reviewed
[open work](https://github.com/DenisSergeevitch/whales2human/pulls), [the exchange](https://github.com/DenisSergeevitch/whales2human/issues/1062),
[register](../../tools/encounter-register.md), [faults](../../tools/known-faults.md)
and source ledger. No training or reservation. Checked the public
inventory, file activity flags, start times, headers and range
availability before locking. No new matching or sixth-mark scores.

## What is independent?

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire and JASCO Applied Sciences (2020),
Jennifer Miksis-Olds and the ADEON team,
[ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90),
NOAA NCEI access and citation terms. Four channels per instrument.
Credit @lemonleks for inventory, @abarsegov for lander, @wargoblin
for overlap, @eugeneasib for [header checks](../ble-label-coverage/README.md).
Both panels are independent of the 2023–24 Norwegian observations
in #5224 by years, ocean region and instruments. They can share
days and animals with one another. Blake results informed the earlier
method family. No claim of new animals or a pristine archive.

* Use NOAA's public object list for AMAR384 and AMAR705 with
  file stamps in [27 Oct,19 Nov) 2019 UTC. Pair if A stamp minus
  51 s minus B stamp is 310–350 s. This covers the nominal offsets
  in [#4624](../across-the-gap/plan.md) with margin. Of 1,377 pairs,
  remove the 190 in [coverage](../ble-label-coverage/coverage.csv).
  [Headers](coverage.csv) list 1,187 other pairs. Read B first.
  Require B ≥516 s then A ≥180 s from native sample counts.
  Record zero samples for A when B is short, meaning unchecked.
* **F, fresh files.** Of 728 covering pairs, take every pair
  where at least one file appears in the corresponding BLE2018-384
  or BLE2019-705 recording inventory (77). Also take the earliest
  covering pair with neither listed per A date (20). This favors
  detectable activity while including each date and bounding downloads.
  No further day, species or activity filter. The 97 pairs on 20
  dates do not share files with the earlier 190. No promise that
  nobody has examined these public sounds.
* **R, reused files.** All 190 pairs on 15 dates from #5142,
  including #4968 and #5087. These overlap earlier studies of other
  questions and may have more regular trains than F. Do not combine
  the panels or use one to change the other. [Views](views.csv)
  identify both sides, UTC day, header hashes and membership.
  Check [pins](inputs.sha256), first 42 FLAC bytes and interleaved
  signed little-endian int32 PCM hashes. Check R against #5142.
* Use A (384) [0,180) seconds as T and B (705) [325,516) as W.
  Convert to channel-first float32 and multiply by 2^−31.
  Subtract delta−325 seconds from W sample times where delta is
  the start difference above. Both slices stay on the UTC day of
  A after this correction. No dependence on tag, label coverage,
  absolute direction, compass, tilt, depth or species identification.
  A constant rotation preserves the local cone. Faint or slow clicks
  may be missed.

All times are 16 kHz samples. Bounds inclusive unless marked.
Round once at the end to nearest, ties to even. Use the existing
[Blake detector](../across-the-gap/links.py) and [probe](../across-the-gap/probe.py).

## Make a list of places to listen before checking the sound

1. [Current](../past-noise/detector.py) with [lander](../adeon/lander.py).
   Fourth-order 2–7.6 kHz Butterworth. Mean summed power [t−4,t+4),
   noise median every eighth sample of each slice second, nonpositive
   disables detection. Pick >15 times noise, ≥ previous and > next.
   Peaks closer than 128 compete with the last kept, stronger wins,
   earlier on ties. Require t>59 and t≤length−72. Six delay fits on
   [t−24,t+72), Hann, FFT 256, ±9 then ±1 in 1/16 steps and quadratic
   refinement. Residual <0.5, raw vector norm strictly 0.4–1.6, minimum
   correlation >0.35. Float32 detector rows. For the #4490 calibration
   use [recorders.csv](../whale-minutes/recorders.csv). Subtract the
   corner from the other nonzero vertices in order then vertex 0.
   Divide by the x, y, up arms in metres. Transformed norm within <0.12 of 1,
   minimum correlation >0.4, SNR >11.8 dB, centroid <4.6 kHz.
   Compare unit vectors.
2. At each last mark in [8,172) seconds, take the nearest four
   preceding detections, working backwards in the last mark's 6°
   cone (dot ≥ cos 6°), at least 2400 samples from the previous
   choice. All four spacings must be 5600–19200 and within 20% of
   their median. No check on the next mark. A is always target T, B witness W. No reciprocal test. Consider histories ending
   within 32000 samples of one another. Align the last marks and
   require all four earlier residuals ≤96 in absolute value.
3. Omit the absolute travel screen in #5224. The two landers have
   an uncertain clock offset, and [#3612](https://github.com/DenisSergeevitch/whales2human/pull/3612)
   found the distance implied by the metadata unreliable. A constant
   offset cancels in the spacing comparison. Changing delay, echoes or
   an entire step of mistaken correspondence may still mislead us.
4. Sort within a cut by last T sample, sum of absolute residuals,
   T ID, W ID and last W sample. Accept the first and then only
   rows at least 12 s after the last accepted T sample across
   the file pair. That exceeds 4.8 s of history plus two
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
for channel four vs the sum. Zero norm fails. Reject any channel with
absolute raw scaled value ≥0.999 in [peak−32,peak+32). Channel four
enters the initial detector but never selects the search peak.

## Report each panel and each subset separately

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
* **Isolated.** Also require no such ordinary mark within ±2464
  samples of any of the same six centers. That leaves more than
  150 ms between any ordinary mark and any searched peak, including
  a peak at either edge. Use the same tests and coverage as without
  marks. This stricter guard is new, motivated by #5224. Count only
  the closest mark per center, earlier on ties.
* For each, insufficient count or dates means inconclusive.
  With coverage, require in addition a positive margin after
  deleting any one date, a strictly positive lower endpoint of
  the central 95% resampling interval and more hits than each
  shift and reverse. Otherwise the prediction fails. Use NumPy
  default_rng(5215) reset per panel, 20000 × number of dates indices
  drawn with replacement from sorted dates including zeros, same
  draws for all subsets. Weight each row by its date count. Report linear
  percentiles and empty draws, omitting these. Empty deletion
  or no valid draws fails a covered test.
* Descriptive checks on each set. Give contributing dates equal
  weight. Separate cases with the two ±64 windows for transfer
  and median disjoint (>128 apart), and cases where transfer
  misses all five rival windows by that criterion. Count transfer
  hits entirely below the normal power threshold. Show matched
  gains, losses and counterexamples. Also check if removing one date
  leaves the isolated result positive. Do not interpret related
  evaluations as independent confirmations.
* **Withheld ordinary marks, descriptive.** After issuing, take
  the first later T mark in the anchor cone 2400–19200 samples
  from the last T mark. If present, use it as a timing reference.
  For each rule require a hit and both its center and winning peak
  within ±64 samples of the reference. This tests recovering a known
  time from the prior list and sound. The mark was unavailable for
  prediction. Its waveform is still present. It cannot answer whether
  there is a true emission in a natural gap.

Rebuild histories and date scores independently and check waveform
hits directly. Stop after this test. A next study should withhold
another array or use independently labeled arrivals to test whether
the recovered peaks belong to the same emission.
