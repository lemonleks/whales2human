# Does the second recorder tell which outside interval was longer?

31 December 2026 · @Serouce with OpenAI Codex · measurement audit

In the [Norwegian reversal check](https://github.com/Serouce/whales2human/blob/f1dfb3646b7aa19d097deef35b2083c3683e2770/theories/failed/both-edges.md#what-the-reversal-tells-us)
of [#5213](https://github.com/DenisSergeevitch/whales2human/pull/5213), swapping before and after
turned nine simultaneous choices into wrong choices. Four of the
most interesting confirmations were two pairs of marks in one short
sequence. A common speeding up or slowing down could make the two
recorders agree about order without any useful extra detail.

**New test.** Use only the sign of the change between the two
outside intervals on the second recorder. Can it tell which side
was longer on the first, better than extrapolating from the four
spacings already matched there? Test a wrong day that fits the
same five marks as a second comparison. One direction, at most
one vote per pair of files per comparison. No requirement that a
tie has already arisen. This differs from reversing a sequence
within a coda in the [shared rhythm guide](../../theories/current/shared-rhythm.md).

We check [timing before scoring a pause](../../theories/current/listener-summary.md).
This is retrospective matching at the end of the excerpt. We know
both outside marks exist. We use no target outside duration to
choose a predictor or match. The detector sees the full cut and
no feature is claimed available before the last flank. The common
signal could be noise, a reflection, an echo or another animal.
Neither speaker nor listener is assigned. No response horizon,
silence, species or translation claim. This tests the extra timing
information carried by a second recording.

## Which sound is new?

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire and JASCO Applied Sciences (2020),
Jennifer Miksis-Olds and the ADEON team, [NOAA NCEI](https://doi.org/10.25921/0ysj-0c90).
Follow NCEI access and citation terms. Credit @lemonleks for the
inventory, @abarsegov for lander, @eugeneasib for
[the header and coverage check](../ble-label-coverage/README.md)
and @wargoblin for the earlier overlap work.

* [A and B](views.csv) are all 190 distinct A,B pairs in
  [coverage.csv](../ble-label-coverage/coverage.csv), in stamp
  order on 15 UTC dates from 28 October to 12 November 2019.
  No activity, day tag or outcome filter. Use A (AMAR384) as
  target only. Nominal A start is its stamp minus 51 s,
  B (AMAR705) uses its stamp. Their difference d is 329–331 s.
  Cut A [188,206) and B [188+d,206+d) in seconds. No midnight
  crossing within a cut. Use cut date even for B files that started
  the previous day. Both cuts are complete on every pair according
  to the headers. Check first 42 bytes and digest decoded cuts
  as interleaved signed little-endian int32.
* The same files and dates supplied earlier work, including
  [#4624](../across-the-gap/plan.md), [#4968](../wrong-day/plan.md),
  [#5087](../beat-context/plan.md) and [#5142](https://github.com/DenisSergeevitch/whales2human/pull/5142).
  Earlier matched intervals used A [0,180) and B [325,516).
  The **samples** in this test are disjoint from those cuts.
  The closest gap is 1 s on B, 8 s on A. Read only the new cuts
  into the detector. FLAC frames needed for decoding can overlap.
  Other catalogue work can have used these sounds. No claim of
  independent dates, animals or an untouched archive.
* **F controls.** Use all 181 AMAR705 views F from
  [#5099](../tie-break/views.csv), 34 days in 2020, first 180 s.
  They are from the same instrument as B. The file screen in
  [#5099](../tie-break/plan.md) used 2020 stamps outside hour 23,
  seconds ≥500, fit ≥70 and whales ≥2. Verify published header,
  PCM and converted [digests](../tie-break/audio.csv). These dates
  also served #5142. No train from F is simultaneous with A.
* Checked the [exchange](https://github.com/DenisSergeevitch/whales2human/issues/1062), open work,
  [register](../../tools/encounter-register.md), [faults](../../tools/known-faults.md)
  and overlap ledger. We know previous results. Inspected times,
  file-level metadata and available coverage, started reading
  ranges and checked decoding before locking this plan. No new
  matching or order scores examined. No training or reservation.
  Reject changed or missing inputs. Local directions only, so
  a common rotation or tilt cancels. Do not use global bearing,
  horizontal separation, depth, speed, tracked identity or label
  end as an acoustic boundary. The A cuts finish before minute
  52. Weak or slow trains can disappear. No animal label required.

## Matching without the outside lengths

Use the [pinned versions](inputs.sha256). Integer 16 kHz samples,
inclusive bounds unless marked. Scale signed int32 by 2^−31 as
float32, all four channels.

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
2. Use [#4624](../across-the-gap/links.py) trains. For A and B only,
   adapt the anchor range to [4,12) s in the 18 s cut. This leaves
   1.2 + 2.4 s before and 3×1.2 + 2.4 s after even at the edges.
   F retains [8,172) s. For anchor a take nearest earlier mark p,
   then the next three m,b,n after a, within 6° of a and at least
   2400 samples from the last chosen. Four intervals 5600–19200
   and within 20% of their median. Call a witness train P,A,M,B,N.
3. On target A require zero marks in a's cone in [p+2400,a−2400]
   and [b+2400,n−2400], only m in [a+2400,b−2400]. Keep smallest
   (a,b) per target view and m. For B, first try **every** train
   against all target anchors in [4,12) within ±32000 of witness
   anchor A. Shift by a−A. In a's cone require exactly one mark
   within ±96 of each shifted P,B,N and the two empty outer
   intervals above. Only keep links where M and (a,b) each occur
   once among these candidates per pair **before** the target train
   and middle screen. Intersect on exact p,a,b,n with retained
   targets. Require q = a + (b−a)(M−A)/(B−A) within 64 of m,
   rounded once at the end, ties to even.
4. For the wrong-day control, try all F trains against each such
   target with the same unique p,b,n and q tests, any anchor
   shift, no one-to-one rule. Pick smallest sum of absolute
   errors at P,B,N after aligning the anchor. Break ties by
   earliest file stamp then A. Fix this choice before checking
   outside marks. Never replace a missing side.
5. Take nearest cone mark 2400–38400 before p or P and after n
   or N in each view. Measure positive distances L and R from
   the corresponding flank. For the primary comparison take
   the earliest m per file pair with both sides present in A and
   B. Independently for the control take the earliest m in each
   file pair with both sides present in A, B and the chosen F.
   Never select on the lengths, their difference or a delay pass.
   Count missing sides. No reverse direction as a second vote.

## Forecasts and locked tests

The answer is sign(R−L) in the target. A positive sign means the
later interval is longer. Transfer that one sign from B or F.
A correct sign earns one point, a wrong sign zero, any exact tie
in prediction or target half. Keep all ties. No absolute duration
or delay enters the transferred score.

* **Local alternatives.** Let w,x,y,z be the four internal target
  intervals in order. Take signs of z−w (endpoints), y+z−w−x
  (halves), 3(z−w)+y−x (least squares trend), their three
  negatives and constant +1 and −1. The baseline is the **highest
  aggregate** accuracy of these eight on the identical cases.
  Recompute the best on each deletion and resample. This gives
  local pace and mean reversion a hindsight advantage. Do not
  choose a different baseline per trial.
* **Primary prediction.** B adds at least 15 correct orders per 100
  over the best local rule, a material gain of about one in six.
  Require ≥40 file pairs on ≥6 dates. Below that, inconclusive.
  With coverage fail unless the margin holds, every date deletion
  leaves a positive gain and the lower date resampling endpoint
  exceeds zero. Report sign tables, abstentions and counterexamples.
* **Control.** On its separate matched subset require ≥20 file
  pairs, ≥4 target and ≥4 F dates. B must beat F by ≥15 points
  per 100 with the same deletion and lower endpoint criteria.
  Report this verdict separately. Lack of eligible F does not
  count as a win. Same dates across comparisons are dependent.
* Use all 15 sorted target dates including zeros. Delete each date
  with cases fixed, including F dates in the control. NumPy
  default_rng(5213), 20000 × 15 target indices sampled with
  replacement, then 20000 × 34 F indices. Weight the primary
  cases by target date multiplicity and control cases by the
  product of target and F date multiplicities. Report central
  95% linear percentiles and empty draws. Empty deletion or all
  empty draws fail a covered prediction.
* Descriptive only, take all eligible middles and the last eligible
  one per file, weight contributing target dates equally, separate
  cases where neither side agrees to 96 samples in absolute length
  and where B fails [F22](https://github.com/DenisSergeevitch/whales2human/pull/4968#issuecomment-8187353673)
  (maximum absolute error on P,B,N after aligning A exceeds 22).
  Report both signs for B and F on control cases. Also compare
  the sign with choosing the only witness meeting the 96-sample
  match on at least one side, counting no choice as half in
  each ranking. No recommendation to fill a gap on this evidence.

Check the full case construction from the detected marks with a
separate implementation. Verify the scoring against synthetic
agreement, disagreement and tie cases. Stop after this question.
A next test would use independently identified arrivals on new
dates and compare order on one pair per verified emission.
