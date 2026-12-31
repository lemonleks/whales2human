# After two recordings predict the same mark, can an extra beat tell them apart?

30 December 2026 · @Serouce with OpenAI Codex · exploratory measurement audit

[Wrong day, same pulse](../../theories/current/wrong-day.md) found 21
target brackets where simultaneous and impossible links hit the exact
same sample. [@vivogf](https://github.com/DenisSergeevitch/whales2human/pull/4968#issuecomment-8187353673)
then showed that constant delay within 22 samples keeps 888 simultaneous
and 3 wrong-day gap hits on those same files, compared with 887 and 11
for changing delay within 16. The same-date control did not settle
which is preferable. We have read those outcomes and the two parents
[#4624](../../theories/current/across-the-gap.md) and
[#4664](../../theories/current/third-buoy.md).

**New prediction.** On the remaining 62 pairs, give two witnesses the
same four flanks and make both locate the same middle. The first
interval just outside that sequence should agree more often for the
simultaneous witness than for a different date, even when all three
recordings continue. An especially steady local beat or simply having
more recorded marks could let an unrelated witness pass as well.

This concerns [scoring a pause](../../theories/current/listener-summary.md)
in retrospect. We use the next outside mark, up to 2.4 s past the last
flank, plus the full slice for detection. No causal forecast, source or
recipient assignment, claim of an audible response, verified silence
or translation check. Temporal agreement, echoes and shared noise can
all help the simultaneous recording. Even the simultaneous witness may
have the wrong source. A different day rules out a common emission.

## Inputs before scoring

* [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive).
  University of New Hampshire and JASCO Applied Sciences (2020),
  Jennifer Miksis-Olds and the ADEON team, NOAA NCEI,
  [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90).
  Follow archive access and citation terms. Read only the required
  ranges of the two 16 kHz four-channel streams. Credit @lemonleks
  for the inventory, @abarsegov for lander and @eugeneasib for
  [#3835](../ble-label-coverage/README.md).
* From all distinct A,B pairs in [coverage.csv](../ble-label-coverage/coverage.csv)
  remove any file in the Blake [#4968 roster](../wrong-day/views.csv).
  Use the entire [remainder](views.csv), in A timestamp order. 190
  minus 128 leaves 62. No new activity or day label screen. No
  replacement for a missing file. Stop on any bad digest or missing
  coverage. All files come from the previously inspected #3063 panel.
  Header, activity and overlap information known. No extension scores
  on these cuts examined before this plan.
* 37 pairs on six dates absent from #4968 (Oct 29 and Nov 8–12 of
  2019), 25 other pairs on nine shared dates. The table flags two
  pairs in [#3326](../ble-missing-middle/cases.csv), one also in
  [#4350](../../theories/failed/ble-beat-loss.md). Treat simultaneous
  views, repeated marks and all excerpts of each date as dependent.
  The previous 128 pairs serve only as a second, separate decoy bank
  and a check of the published numbers. No training, claimed new
  encounters or reservation. Checked the [exchange](https://github.com/DenisSergeevitch/whales2human/issues/1062),
  open work, [register](../../tools/encounter-register.md) and
  [faults](../../tools/known-faults.md).
* Verify the first 42 FLAC bytes from the pinned headers. AMAR384
  starts nominally 51 s before its file stamp. Cut [0,180) s.
  AMAR705 uses its stamp, cut [325,516) s. On the 384 grid, origin
  equals (325 minus the nominal start difference in seconds) × 16000
  on 705 and zero on 384. Assign by the cut date, check for midnight
  and overlap. Hash the decoded slices as interleaved little-endian
  signed int32 samples. Scale by 2^−31 as float32. Only local relative
  directions. No use of absolute compass, inter-array distance, track
  identity, catalogue end times or label gaps. This avoids relying on
  disputed positions or tilt. The 384 cuts end before the reported
  minute-52 hum. Slow or faint trains may be absent. Some days lack
  a species label. No inference about species on this evidence.

## Fixed base measurements

These rules carry forward [#4968](../wrong-day/plan.md) and
[#4624](../across-the-gap/plan.md) on the [pinned versions](inputs.sha256).
Integer samples at 16 kHz, inclusive bounds, nearest ties to even.

1. [Current](../past-noise/detector.py) with [lander](../adeon/lander.py).
   Fourth-order 2–7.6 kHz Butterworth. Mean summed power [t−4,t+4),
   noise median every eighth sample of each slice second, nonpositive
   disables detection. Pick >15 times noise, ≥ previous and > next.
   Peaks closer than 128 compete with the last kept, stronger wins,
   earlier on ties. Require t>59 and t≤length−72. Six delay fits on
   [t−24,t+72), Hann, FFT 256, ±9 then ±1 in 1/16 steps and quadratic
   refinement. Residual <0.5, raw vector norm strictly 0.4–1.6, minimum
   correlation >0.35. Float32 detector rows. For Blake use #4490's
   transform in calibration from corner and centimetre arms in
   [recorders.csv](../whale-minutes/recorders.csv). Subtract the
   corner from the other nonzero vertices in order then vertex 0,
   divide by x, y, up arms in metres. Transformed norm within <0.12 of 1,
   minimum correlation >0.4, SNR >11.8 dB, centroid <4.6 kHz.
   Compare unit vectors. Use raw vectors for steering.
2. On each witness W mark A at [8,172) s take the
   nearest preceding P then next three M, B, N in the 6° cone about A,
   ≥2400 from the last chosen mark. Four intervals 5600–19200 and
   within 20% of their median. Match each target T anchor a in the
   same time range within ±32000 of A. Require exactly one mark in
   the 6° cone of a within ±96 of each of P, B, N shifted by a−A.
   Call those p, b, n. No extra cone mark in [p+2400,a−2400] or
   [b+2400,n−2400]. Keep only links where M and (a,b) each occur
   once among all candidates for that ordered pair of files and
   devices. No selection on the middle at T.
3. Count T marks in that cone in [a+2400,b−2400]. Zero is a gap,
   one a visible control, more an abstention. Predict the time
   q = a + (b−a)(M−A)/(B−A), rounding only at the end. Count a
   visible mark within ±64 of q as timed.
4. On gaps use the fixed four-channel probe from #4624. Align each
   filtered channel j at t − 16000 VERT[j]·v/1500 with linear
   interpolation, mean raw delay fit v at a and b. In ±64 about
   each suggestion pick the earliest maximum of the eight-sample
   mean (x1+x2+x3)²/3. Require ≥4 times the positive median of the
   unsteered eight-sample mean (x1²+x2²+x3²)/3 every eighth sample
   in the prediction's second. In [peak−12,peak+20) require signed
   normalized dots ≥0.35 for each side pair and ≥0.50 for channel
   four against the side sum. Fail a zero norm. Veto any absolute
   scaled raw value ≥0.999 in [peak−32,peak+32).
   The fourth channel never selects the peak but enters the detector.
   Probes can overlap. No silent padding of gaps.

## Comparisons fixed before extraction

**Clock-restricted replay.** First run both simultaneous directions
on each new pair and all 6,460 different-date file directions among
the 62 pairs. No shift search beyond the stated ±2 s. Within each arm
drop duplicate (target file, a, b) after uniqueness, first witness
in file order. Show counts through all stages, visible controls within
4 ms and gap hits, for both timing rules below. This reports transfer
at the original settings. Do not tune tolerances. Sparse accidental
matches cannot rank methods.

**Challenge on an identical middle.** Start with the retained
simultaneous visible marks within 4 ms of q. Separately start with
the simultaneous waveform hits in gaps. Within each group keep each
(target file, middle sample) just once, smallest (a,b) first, before
seeking replacements. Here the middle sample is the ordinary mark
or the measured peak respectively.

For each, consider all trains on the witness device on any different
UTC date in the new panel. As in the [earlier challenge](../wrong-day/plan.md#same-bracket-challenge-and-checks)
allow arbitrary alignment at a. No ±2 s or one-to-one rule for these
replacements. Require the **identical** p,a,b,n, including the unique
cone tests within ±96. Require q within 64 samples of the target middle.
In gaps also require the probe to accept and return exactly that peak.
The real and replacement projections can differ. This is an adversarial
comparison, not the rate such a replacement would occur in the field.

Choose the first qualifying replacement by file then A before looking
outside. Also report the replacement minimizing the sum of the three
absolute errors after alignment at a, ties by file then A. Count all
qualifying trains and keep failures explicit. Repeat separately with
the previous 128 pairs as the replacement pool, still excluding the
target date. Never pool banks. No substitution based on screen scores.

## Screens

1. **Changing delay D16** from #4968. Map P,N linearly to p,n and
   require the unrounded predictions of a,b at A,B both within 16
   samples. **Constant F22** from @vivogf. Require P,B,N shifted by
   a−A to be within 22 of p,b,n. Also retain constant F16 for the
   historical correction. No middle enters these checks.
2. **Outside interval E.** In each recording stay in the existing
   6° cone around a or A. Take the last mark 2,400 through 38,400
   samples before p or P, and the first mark 2,400 through 38,400
   after n or N. The lower bound is the original competition spacing,
   the upper allows two maximum train intervals. Use unsigned distances
   from the respective endpoint. Do not skip a nearer mark in range
   for a better fit. On each side separately require an interval in
   **all three** recordings (target, simultaneous, replacement).
   With neither side available abstain for both. On the common
   sides pass a witness if any interval differs from the target by
   at most 96 samples, the original link tolerance. Use the same
   available sides for −1,920 and +1,920 sample shifts of the
   witness intervals. Also report earlier and later separately.
3. Each trial compares passing the simultaneous witness and passing
   the replacement. A win is simultaneous alone, a loss replacement
   alone, both and neither are distinct ties. Score = (wins − losses)
   / all eligible trials. Evaluate D16 and F22 on those same trials.
   Also report the intersection of each with E. This compares fixed
   rules. It cannot identify an optimal cutoff or establish an error
   rate for actual shared clicks.

## Decisions and checks

Primary group is **visible marks, new panel only, first replacement,
at least one common side**. Require ≥100 trials, ≥15 per target
device, ≥5 target files, ≥3 UTC dates in each role. Otherwise
inconclusive. A useful E needs ≥50% simultaneous retention, a score
of at least 20 percentage points and at least 10 points more than
the stronger shifted score. Require positive score on each device
and after deleting each date in both roles, and a positive lower
endpoint in the resampling check below. This requires rejecting
meaningfully more false links than simultaneous ones while retaining
at least half the simultaneous controls. With coverage, any missing
criterion fails the prediction.

A separate stricter claim that E beats the two fixed inner screens
requires the first decision and ≥5 points over the better D16 or F22
score on the same trials, strictly positive gain for each target
device and each date deletion, and a positive lower resampling
endpoint on that gain. Otherwise report the limit. No primary claim
from the smaller gap test, nearest replacement, older bank or any
subset.

Show stage losses, denominators, per-date outcomes and counterexamples.
For every deletion keep the chosen links fixed. Resample all 15 dates
in sorted order with replacement 20,000 times (NumPy default_rng
4968, draw integer indices in a 20000 × 15 array). Weight a trial by
the product of its two date multiplicities. Recompute better
comparisons within each subset and draw. Use linear 2.5 and 97.5
percentiles of nonempty draws, report empty draws. These describe
panel sensitivity. They cannot account for the same whale returning.
Also report dropping pairs flagged #3326 or #4350 in either role,
restricting both roles to dates outside #4968, and thinning repeated
sequences. For thinning, within target file in order of middle sample,
keep a case only when its [p−38400,n+38400] is strictly after the last
kept interval. Apply to eligible primary trials, no replacements.

Check the old F16 minimum over targets and date deletions from the
original tables. The printed 76.67 in #4968 should be 75.99 as
@vivogf noted. Verify the fixed F22 gap counts independently. Compare
the new indexed matches with a second calculation using direct timeline
lookups, repeat decisive waveform checks from decoded samples, test
constructed boundary cases and publish a small offline recount using
`python -I experiments/beat-context/score.py`. Stop after these checks.
An unresolved or negative result will keep its original score.

**Pre-score arithmetic correction, 30 December 2026.** Counting the
frozen table gives 21 + 1 + 1 + 6 + 5 + 3 = 37 pairs on the six
non-overlapping dates and 25 on shared dates. The first commit said
36 and 26. No file, date assignment or decision changed.
