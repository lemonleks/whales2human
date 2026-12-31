# Will the extra interval also choose when both recordings are wrong?

30 December 2026 · @Serouce with OpenAI Codex · measurement audit

[Our Norway test](https://github.com/DenisSergeevitch/whales2human/pull/5099)
asked which of two recordings to prefer when both predict the same
visible mark. Its [rule](https://github.com/Serouce/whales2human/blob/7d15a291423f0778d80562d1161d3bc85705f1c3/experiments/tie-break/plan.md)
always had a simultaneous recording in the pair. If two other days
both miss [@vivogf's fixed delay test](https://github.com/DenisSergeevitch/whales2human/pull/4968#issuecomment-8187353673),
will one more interval still pick one of them? A shared local pace
might persist beyond the five marks we matched. A wide window or
two chances to pass could also give accidental matches. Shift just
those outside intervals on the identical opportunities to check.

This tests abstention in retrospective matching for the
[listener guide](../../theories/current/listener-summary.md).
The unit is a visible target middle, with fixed before and after
marks. Detection sees the full excerpt, including up to 2.4 s
past the last flank for the extra check. No forecast of behaviour,
gap recovery, absence, whale identity, caller, listener, hearing or
translation. Echoes, shared noise and other animals remain possible.
A match across years cannot be the same emission. Even simultaneous
recordings could match different events.

## Recordings and reuse

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
at Blake Escarpment. University of New Hampshire and JASCO Applied
Sciences (2020), Jennifer Miksis-Olds and the ADEON team, NOAA NCEI,
[ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90).
Follow the archive terms. Thanks to @lemonleks for the inventory,
@abarsegov for lander and @eugeneasib for [#3835](../ble-label-coverage/README.md).
Use the [entire roster](views.csv), UTC. No fitting. Stop on a
missing or changed input. Read inventories, prior outcomes and FLAC
ranges before locking this plan. No matching results on the new
targets or on this two-wrong-days task inspected. Checked the
[exchange](https://github.com/DenisSergeevitch/whales2human/issues/1062),
open work, register, faults and overlap notes. No reservation.

* **E, primary.** From [BLE2018-384](../whale-minutes/recordings/BLE2018-384.csv.gz)
  take stamps before October 2019 outside hours 00 and 23 with
  seconds ≥500, fit ≥70 and whales ≥1. Of 367 files take the largest
  catalogue click count per date, earliest stamp on ties. 63 files
  on 63 dates from 7 November 2018 to 25 September 2019, first 180 s.
  New target dates for this method. Activity screens apply to whole
  files, deliberately favouring crowded recordings. Other catalogue
  studies can use the same sounds.
* **F, two alternatives.** Same AMAR705 in both slots. All 181
  [BLE2019-705](../whale-minutes/recordings/BLE2019-705.csv.gz)
  stamps in 2020 outside hour 23 with seconds ≥500, fit ≥70 and
  whales ≥2, first 180 s. 34 dates, 13 January to 24 October.
  Reused from #5099. No claim of wholly independent replication.
* **T and S, paired diagnostic only.** Use all 190 distinct A,B
  pairs in [coverage.csv](../ble-label-coverage/coverage.csv) ordered
  by A then B, 15 dates from 28 October to 12 November 2019.
  We know results on these files from [#4624](../across-the-gap/plan.md),
  [#4968](../wrong-day/plan.md) and [#5087](https://github.com/DenisSergeevitch/whales2human/pull/5087).
  128 pairs in the first two, 62 others in the last. T on 384
  takes [0,180) s, S on 705 takes [325,516) s. 384 nominal start
  is file stamp minus 51 s. 705 uses its stamp. On T's grid set
  S origin to (325 minus start difference in seconds) × 16000.
  Other origins zero. No cut crosses midnight. Treat all views,
  reannotations and overlapping events on one date as dependent.
  Different dates need not be different animals.

Verify FLAC headers (first 42 bytes) and decoded little-endian
interleaved signed int32 samples. Scale by 2^−31 as float32.
Use local angular differences alone. No reliance on global direction,
inter-array distance, track identity, end labels or species. 384
cuts end before minute 52. Missing or distorted trains remain possible.

## Exact rules

Use the [#4624 detector and links](../across-the-gap/links.py).
Integer 16 kHz samples, inclusive endpoints unless marked, nearest
ties to even. Name target times p,a,m,b,n and witness times P,A,M,B,N.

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
   Compare unit vectors.
2. In every view take each anchor a or A in [8,172) s. Take the
   nearest preceding mark then the next three after the anchor in
   its 6° cone, each ≥2400 from the last chosen. Four intervals
   5600–19200 and within 20% of their median. Unlike #5099 we need
   a target defined without a simultaneous witness. On E and T
   require in that cone zero marks in [p+2400,a−2400] and
   [b+2400,n−2400], only m in [a+2400,b−2400]. Keep the smallest
   (a,b) per target view and m before searching for any witnesses.
3. A witness must match p,b,n. Add a−A to P,B,N. Within ±96 of
   each shifted time require exactly one target mark in a's cone,
   the corresponding flank. Predict q = a + (b−a)(M−A)/(B−A),
   rounding once at the end. Require |q−m| ≤64.
4. For T only, first reconstruct all simultaneous links. For each
   S train try **all** target anchors in [8,172) s within ±32000
   of A. Apply step 3's flank search and the two empty outer
   intervals before checking the middle or target train. Keep only
   links where M and (a,b) each occur once in this file pair.
   Intersect those exact p,a,b,n with step 2 and require q as above.
5. For each remaining E or T target try every F train, any shift,
   no one-to-one constraint. Take the first that passes step 3 by
   file stamp then A, then the first on a **different** UTC date
   from that one. Call them F1 and F2. Retain at most one pair
   per target. For sensitivity instead sort by the sum of absolute
   errors at P,B,N after aligning A, then stamp and A. Fix choices
   before checking any outside intervals. Never replace a missing
   side by trying another candidate.

## What counts as a mistake?

Reuse the [#5087 comparison](https://github.com/Serouce/whales2human/blob/e23f902844ebf7b6b1e0d391e61c64c8ce5b2df0/experiments/beat-context/plan.md).
Take the nearest mark in each anchor's cone 2400–38400 before
p or P and after n or N, using unsigned distances. Compare a side
only if available in **every** view of this case (E,F1,F2 or
T,S,F1,F2). Without such a side set all decisions aside and count
the loss. Hold this mask fixed even when swapping S for F2.

* F22 passes a witness with maximum absolute error at P,B,N ≤22
  after aligning A. Choose the sole pass. Two passes and two
  rejections are distinct ties.
* On a tie only, choose the sole witness with an interval within
  96 of the target on at least one common side. Otherwise abstain.
  Also shift both witnesses' outside distances by −1920 or +1920
  samples, separately, before comparing. Keep the flanks and
  availability fixed. Compare also simply picking the lower F22
  error, abstaining on equality. As a conservative diagnostic,
  grant an outside pass only for agreement on **both** sides
  with both available. Another diagnostic leaves double rejections
  unresolved even when an interval agrees.
* Primary prediction on E with first replacements and common
  sides. Among **double rejections** by F22, expect ≥10 additional
  false choices per 100 and ≥5 per 100 above the larger shifted
  count. One avoidable error in ten rejected pairs and one excess
  in twenty would warrant a warning even for manual review. Require
  ≥100 such ties over ≥10 target and ≥10 alternative dates (union)
  or call the rate test inconclusive. With coverage, fail if either
  threshold is missed, if excess over the stronger shift is not
  positive after deleting each date or if its resampled lower end
  is not positive. An individual false selection can still refute
  guaranteed abstention. These rates condition on engineered near
  matches and do not measure field prevalence.
* Delete each date from all roles with chosen pairs fixed. Draw
  sorted E date indices with replacement, NumPy default_rng(5099),
  array 20000 × 63 then 20000 × 34 for sorted F dates. Weight each
  case by target multiplicity times both F multiplicities from the
  **same** F draw. Recompute the stronger control each time. Central
  95% linear percentiles on nonempty draws, report empty draws.
  An empty deletion or no usable draws cannot pass.
* Report full flow, decisions across both tie types, day counts,
  closest choices and first disjoint [p−38400,n+38400] cases
  in middle order within view after common-side selection.
  Separately on T tabulate choosing S, choosing F1 or abstaining
  against F1, then choosing either F or abstaining when F2 replaces
  S. Include the subset where all three fail F22. This paired
  diagnostic cannot estimate correctness of S or undo selection
  on S. Never pool E and T.

Check the key counts independently from the detected marks, including
the sample boundaries on synthetic cases. Stop after this question.
The next useful check would put an independent physical constraint
on which candidates could have been recorded together.
