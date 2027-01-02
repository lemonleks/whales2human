# Can we recover both interleaved click trains from one recording?

1 January 2027 · @eugeneasib with OpenAI Codex · Stage 1, hearing.
Freeze before the first score. One engineering experiment, no behavior forecast.

[Our earlier replay](https://github.com/DenisSergeevitch/whales2human/pull/5529)
found all five marked peaks on both tags for 12/12 examples on 20 May 2018,
but only 2/12 runs survived consecutively and a later delay search recovered
7/12. Withhold **that entire date from this study**. Here we change the task
to recovering *both whole groups* without an anchor from either one. The
closest [stereo comparison](../../theories/current/stereo-caller-label.md)
used this same 2 March day but knew row membership. The distinguishing
observation would be more exact blind partitions with stereo delays than
without them, on both that tag and a different array and encounter.

[Remote splitting](../../theories/failed/overlap-split.md),
[the eight-click test](../../theories/current/id-blindpartition.md) and
[#3292](https://github.com/DenisSergeevitch/whales2human/pull/3292)
show why loudness alone is a serious rival. [Two tags](../../theories/current/overlap-two-tags.md)
did not settle the split. [Mauritius](../../theories/current/optical-times.md)
has interleaved *sparring*, a distinct sound and task. Earlier work including
[#2949](https://github.com/DenisSergeevitch/whales2human/pull/2949)
used that encounter. We know the published results, source formats, channel
layout, labels available by scene, clip joins and coverage counts. No fitting,
no outcome-based choice of cases. These are date-separated tests for this
algorithm on **previously studied** archives. They cannot establish an
independent reference for identity, detection completeness or direct sound.
See the [question guide](../../theories/current/README.md) and
[known faults](../../tools/known-faults.csv).

## Fixed samples

Use the hashes in [inputs.tsv](../coda-in-progress/inputs.tsv) for Dominica.
All times are local to the waveform. Round seconds to samples, nearest even.
Bind all excerpts on each date. No animal or social group generalization.

* S07 stereo 120 kHz, 2 March 2015. Use all 218 pinned WhAM clips 1204–1422
  except 1390, with the first 218 S19A data rows (sw061b), following
  [#748](https://github.com/DenisSergeevitch/whales2human/pull/748)
  and #5529. Order by first appearance of REC, numeric Whale and CSV line
  (header line 1). Check duration + 1 s to two samples. Place first mark
  at 0.5 s, add cumulative ICI1 through ICI(nClicks−1). Join intersecting
  clips by exact agreement of **all** shared PCM within ±1 sample of the
  rounded TsTo difference, preferring zero then −1 then +1 correction.
  Use each connected component once. Reject unresolved joins, over two
  clips, two with the same role, disjoint rows and components touching
  CSV lines 52, 106, 110, 129, 156, 161, 166, 169, 175, 176 or 182
  ([bad rows](../s19a-rows/rows.csv), #2698). Single clips are controls.
  Never feed edges, role, time of day or REC to the splitter.
* S130, Mauritius 4 May 2023, [CSV](../sparring-raw.sha256) and
  [WAV](../optical-times/inputs.sha256) sessions 081356 and 085452 only.
  Take is_focal=1 at T_H0, compare to manually corrected track, never
  predicted_clust. Scenes 3, 4, 8, 9. Split by scene and integer recorder
  second [s,s+1), use every bin with two overlapping tracks. Exclude
  085315 with unresolved attribution. Single-track bins in scenes 1,
  2 and 7 supply controls. Use the first two SQ26 channels, indices 0,1,
  256 kHz. No track continuity across bins assumed. A correct local split
  is easier than whole-scene diarization.
* Mono controls. S04 sw143a, 23 May 2018, all nine clips, first XLS
  sheet after header, nonempty times from column E, verify size in A,
  ignore role including sheet 8. S62R 33 Remote pairs 2022–23, first
  channel even for 027. All first-sheet numeric rows in native seconds,
  no 225 shift. Remove exact duplicate millisecond tuples within a file.
  Group [known days](../reply-profile-plan.md) and keep unknown dates
  unresolved. Also report without them. Never join these panels to stereo.
  For both sets use maximal connected components of intersecting closed
  first-to-last intervals per file, including singletons as controls.
* In all panels require one or two groups, ≥3 clicks per group, ≥6 total,
  overlapping spans for two and ≥4 ms between any consecutive pooled marks.
  For codas require ≥15 ms within each row. Reject entire cases, never
  trim bad clicks. Take waveform from 50 ms before first pooled mark to
  50 ms after last inclusive, reject incomplete flanks. Record exclusions.
  A single listed row does not guarantee silence from other whales.

## Frozen reconstruction

The unit is one candidate window. Analyze after its end. First supply
**only sorted pooled times** and audio. Then replace those times entirely
with a detector on the same waveform. Both tests know the window from the
reference. Neither knows the number of sources, per-group size or identity.

1. Read floating samples in full-scale units. Apply third-order Butterworth
   3–20 kHz bandpass, SciPy SOS forward-backward per channel. Average the
   squared reference channel in a centered box of round(0.25 ms) samples
   (NumPy same convolution). For supplied times recenter on earliest
   maximum in ±1.5 ms inclusive. For detected times use SciPy find_peaks
   at ≥100 times median window power, minimum spacing 6 ms and discard
   centers within the first or last 5 ms. No use of expected count.
2. Center 4 ms [−2,+2) on each peak. Level is 10 log10(mean filtered
   square + 1e−15) on channel 0, divided by 6. Spectrum is square roots
   of fractions of Hann-window FFT power in [3,5,7,9,12,16,20] kHz
   (six bands, left closed, floor total at 1e−30), divided by 0.25.
   For stereo, maximize signed sum of products of channel 0 in [−1,+1) ms
   and shifted channel 1, integer lags ±6 samples on S07 and ±100 on S130.
   Earliest tie. Refine interior maximum with a parabola through neighbors,
   zero refinement for zero curvature. Divide signed lag in microseconds
   by 8 on S07, 40 on S130. This is a relative feature, no clock transfer.
3. Compare level L, spectrum S, concatenation M=(L,S), and on stereo
   D=delay, F=(L,S,D) and P=(L,S,delay circularly advanced by one click).
   Use Euclidean distances. Among all two-medoid pairs i<j choose the
   least sum of distances to nearer medoid (first pair on exact tie,
   assign distance ties to i). Return two groups only if each has ≥3,
   their spans overlap, mean silhouette ≥0.50 and distance between medoids
   ≥1.0. Silhouette uses mean distance to other members of own group a
   and to opposite group b, (b−a)/max(a,b), zero for 0/0. Otherwise
   return one. Also run a gap-only rule with a new group at gaps >550 ms.
   For efficiency, <6 detections produce one group, >50 abstain (miss).
4. Exact success requires two tracks and **every** pooled click assigned
   correctly up to swapping labels. On detected times require equal count
   and sorted one-to-one agreement within 2 ms inclusive before comparing
   membership. A split of a single reference counts against specificity.
   Report marked and detected counts separately, exact-time recoverability,
   wins/losses, sensitivity removing cases with any raw reference-channel
   sample ≥0.999 absolute within ±2 ms of marks. Also show the fraction
   assigned correctly after best label swap on supplied pairs (one group
   gets the larger class). Detection is a separate, harder outcome.

## Decision and stress tests

Expect F to recover at least 10 percentage points more supplied pairs
than **each** of L, M and P separately on **each** stereo date, at most
10% splits on its singles. Require ≥10 pairs and ≥10 singles on each date,
otherwise inconclusive for transfer. Show both dates even then. Require
the same gates on detected times before claiming waveform recovery.
Leave out each Mauritius scene and report the range. With one encounter
per stereo setting no population interval or click-level significance.
On mono compare M to L and S descriptively, no rescue of the primary test.

Add a controlled waveform test using all eligible S04 single controls
in filename and row order, adjacent disjoint pairs, drop odd leftover.
Copy first five 4 ms filtered-peak-centered **raw** snippets per row,
scale each five-snippet set to unit absolute peak. Paste in two channels
in zero background, first train at 0.10 + 0.12 j seconds, second 30 ms
later, opposite channel-1 shifts +2 and −2 samples. Repeat with zero shifts,
with second 2 ms later (collision), or second a half-level copy of first
22 ms later (one emitter with reflection, any split is false). Use 0.8 s,
add independent normal noise SD 0.001 per channel from NumPy default_rng(5529)
in that variant order per pair. Score detector only. These are artificial
positive and negative controls with known paths, never additional whales.
Show failures. No movement, recipient, communicative intent or translation
is being inferred. The next test needs separately established callers and
unselected continuous recordings.
