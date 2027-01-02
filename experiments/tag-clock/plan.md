# Can another recorder's click times pick out one of two rhythms?

31 December 2026 UTC · @wargoblin with OpenAI Codex · exploratory publication plan.
**All outcomes were already seen.** This is a compact reproduction on selected material.
It includes the correction for a truncated fragment and the timing sensitivity.
No prospective behavioral test, caller assignment, recipient, reply or reaction horizon.
A result becomes available only after reading both calibration fragments and the
test samples. The clock describes both instrument timing and propagation.

## Question and stopping rules

One encounter off Dominica on 2 March 2015. B denotes sw15_061b stereo.
A denotes the external sw15_061a click list, with no second waveform here.
All views stay in one exploratory set. A duplicated signal, a third source or
multipath could all create correspondence. Two tags listing the same events
can mimic coordination ([T-429](../../theories/failed/next-click.md)).
See the [caller-label guide](../../theories/current/caller-label-summary.md),
[missing openings](../../theories/failed/wearer-clock-anchors.md) and
[061b coverage](../id-bandnull-wearer.md). Here the anchors are regular
pressure peaks, without requiring catalogue coda onsets or a caller label.

1. Does a common time map within each recording block predict unusually high
   difference energy elsewhere? Require a unique archive join per block and a
   guaranteed count strictly above the displaced upper bound. Without coverage
   abstain. A tie or overlap of the bounds leaves the comparison open.
2. Within block 7071, expect the selected higher-lag row H to keep more matches
   than L under every admitted map, even where H arrives second. Failure includes
   a tie. Test uniqueness separately by letting **any** energy quartet compete.
   A second feasible row defeats uniqueness. There is one date, no sampling
   interval for generalization and no unexamined day.

The four anchor choices followed inspection including a wider search of 266
candidate strings, multiple lag bands, lengths and timing tolerances. An unrelated
archive label also produced a compelling short match elsewhere. The validation
windows, audio and row labels were inspected before preparing this plan.
No blind detection performance, population frequency or probability of chance
matching will be inferred. The fourfold test, dense shifts, row controls and
error challenge follow earlier fits on these data.

## Pinned inputs and clock

Use [these hashes](inputs.sha256). [S07](../../SOURCES.md#s07-wham-clips),
DSWP via WhAM, [S19A](../../SOURCES.md#s19a-retagged-deployment),
[S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) and
[S01](../../SOURCES.md#s01-dominica-dialogues) overlap on this deployment.
Keep all originals local. Reproduce the crop mapping used in
[T-2946](https://github.com/DenisSergeevitch/whales2human/pull/2946).

* Take the first 218 S19A data rows. Stable sort by REC in order of appearance,
  then numeric Whale. Assign S07 numbers 1204–1422 skipping 1390.
  Use only REC suffix 124 or 7071. For stereo int16 at 120,000 Hz set zero-based
  crop origin to nearest frame of TsTo minus 0.5 s, ties to even.
  Check length against Duration plus 1 s within 2.01 frames. In start then
  clip order, join when the first 32 stereo frames have a unique aligned
  match in the current component and **all** shared samples agree. Append
  the new tail, keep the first origin and count each component once.
  Across gaps the origins depend on the table.
* Energy E at frame i is the sum over both channels at i−30…i+30 of squared
  differences from the previous sample. In each of 1243+1218, 1244,
  1377+1384 and 1385 use the complete named audio. Joined pairs must have
  one exact suffix-prefix overlap of at least 1,024 frames. Take the first
  point of each local maximum plateau with E ≥2,000 and at least 180 frames
  to both ends. In decreasing E, ties earliest, block ±1,200 frames around
  each unblocked maximum **before** filtering. Require E ≥10 times the median
  in ±3,600 frames, clipped to frame 61 and file end, median floored at one.
* Filter both channels with a symmetric 241-tap Hann-windowed ideal 4–30 kHz
  bandpass, zero padding. Kernel at j = −120…120 is
  `(sin(πj/2)−sin(πj/15))/(πj) × (1+cos(πj/120))/2`, limit 13/30.
  Maximize signed normalized dot product of channel one at i±120 with
  channel two shifted −5…+5 frames (first tie). Interpolate delay at a
  concave interior maximum by the parabola through its three samples.
  Keep integer-peak correlation ≥0.8 and interpolated delay +21…29 µs.
  Take the first qualifying peak and each one at least 18,000 frames after
  its immediate qualifying predecessor.
* In clall.txt convert seconds via binary64 to nearest ns, sort and deduplicate
  per label. Test **every** consecutive window of matching length across 150
  labels. A time y in ns and B frame x must obey
  `|y−a−b x| ≤ 500000`, `8250 ≤ b ≤ 25250/3`, free intercept.
  Intersect pairwise slope intervals after eliminating a. No label, date or
  epoch filter. Within REC require the first string unique, the second on that
  label later and nonoverlapping, allowing marks in between. Require a unique
  joint placement using the table separation and one map. Fit each REC separately.
  Use every allowed map. For each fixed validation mark, extrema of (y−a)/b
  occur at polygon vertices since b is positive.

## Test on other components

Take all marks whose inverse predictions stay within ±30 s of the first
string's endpoint midpoint, in one component outside both calibration components
with at least 25,380 frames to either edge under every map. Scanning ±45 s
around the first mark more than covers this range. Use exact closed gates.

* At each predicted center take maximum E in ±600 frames. Require strictly
  more than four times the median of the equivalent maxima displaced by every
  integer 20…200 ms either way (362 values, average the middle two).
  Evaluate integer centers and intervening open cells for the full inverse
  range of each mark. Count a guarantee only if all pass.
* Translate all centers by a common **real** 20…200 ms either way per REC.
  Retain the reference at the unshifted prediction. For every closed
  one-frame shift bin grant each mark the union of possible peak locations
  and its smallest possible reference across the clock range. Sum successes
  by bin and take the largest sum for each REC. These conservative bounds
  allow incompatible clocks. Also sum separate maxima per component and
  check the loss of discrimination when shifts can vary by event.
* For the stricter subset drop a component if any S19A row has nClicks
  outside 2…41, gap <10 ms, duration disagreement >1 ms, nonzero trailing
  gaps or CSV line 52, 129 or 156 counting the header. Drop marks if any
  same-REC S01 click (TsTo plus cumulative ICIs) lies within 20 ms of any
  possible gate. Training stays fixed. Missing labels cannot establish silence.
* Keep the earlier comparisons separate. Least squares on the first string
  alone allows the second component in evaluation. Compare to the median
  and maximum of shifts ±25, 50, 100, 150, 200 ms. For the later ±180 µs
  check apply that error both to calibration and validation list marks,
  excluding both training components. Use the common intersection of all
  central gates versus the union for each displaced competitor.

## Competing quartets in the same audio

These are fixed examples chosen after prior waveform inspection, expressed as
zero-based B frames from each component start. No list observations are supplied.

| Root | H | L |
|---|---|---|
| 1378 | 48386 103106 155869 206869 | 51617 104455 158344 212190 |
| 1374 | 28128 78893 130444 182192 | 6198 61970 117315 173649 |
| 1380 | 137503 192548 246690 300998 | 117545 171207 224875 277689 |

Verify the stereo lag ordering at each rank using the filter above.
Count hits within ±300 B frames (2.5 ms), also 120 and 600 frames.
Use the same 7071 map for all. For these fixed rows each peak can reach
at most one mark and the reachable marks within each row are distinct and
ordered. Report guarantees and possibilities separately. For the 1378
interpolation also search both rows **without** anchors, with the original
±0.5 ms archive rule. The other two cases extrapolate on opposite sides.

As a selection check repeat peak suppression with ±240 frames and no lag,
correlation or cluster rule. Find **all** increasing four-peak rows with
each gap 48,000…60,000 frames. A full match requires consecutive marks and
one feasible map. Enumerate intersections of closed linear strips
`b(x−r) ≤ y−a ≤ b(x+r)` with the calibration polygon. Test vertices for
the largest simultaneous set and for disjoint peaks. On the two outer
components allow a fresh choice of row per component under a common real
translation of 10…100 ms either way. Bound the total by allowing each peak
any map independently and any mark. Test interval starts including clipped
endpoints, since the sets are closed. Use the full 1380+1387+1359 sequence.
Also report what was lost when 1359 was omitted.

Finally allow independent errors of ±30 B frames (0.25 ms) throughout.
Expand the training strips by 30b and shrink the unavoidable test gate
from 300 to 270 frames. Seek a common map missing **both** outer rows
even under the original 300-frame gate after moving picks away from their
nearest prediction. This challenges time registration with membership fixed.
No measured error bound or constant propagation rate is claimed.
