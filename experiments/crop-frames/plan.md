# Can overlapping stereo clips be placed exactly on one sample grid?

31 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**Exploratory reconstruction on one reused date.** This page consolidates
local notes. It was prepared after examining the first results. The
one-frame rule below was chosen after seeing the mismatches. There is no
forecast, sealed test or independent replication. The last section names
additional checks to run before finalizing the audit.

## What is known

[T-83](https://github.com/DenisSergeevitch/whales2human/pull/83)
found copied audio in WhAM.
[T-1583](https://github.com/DenisSergeevitch/whales2human/pull/1583)
found all 71 predicted overlaps within one frame of the expected
displacement. We ask which displacement gives *exactly* the original
stereo sequence through each overlap. A cue assigned at one frame
instead of the next would differ by 8.33 microseconds. The two channels
share a recorder. No caller, direct path, listener or response is inferred.

Use 2 March 2015, sw061b of the Dominica Sperm Whale Project.
Verify the original [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
and [Paradise et al. S07](../../SOURCES.md#s07-wham-clips) clips 1204–1422
against [the existing manifest](../stereo-caller-label.sha256).
Keep 120 kHz stereo PCM16, counting one simultaneous pair as a frame.
Use the original 218 rows (lines 2–219, header first). Order by first
appearance of REC, integer Whale and line, pairing to ascending file
numbers without 1390 as in
[T-748](https://github.com/DenisSergeevitch/whales2human/pull/748).
Verify that each length minus one second agrees with its Duration
within 2.5 frames. Use the original crop labels even where click
counts subsequently changed. Only TsTo, Duration and the pairing keys
are used. There is no inter-tag clock conversion.

## First check and observations

Predict each start as 120000 × (TsTo − 0.5) using exact decimals.
Each is an integer. For each pair whose projected intervals, from
TsTo − 0.5 to TsTo + Duration + 0.5, intersect for at least one
frame, test all shifts within three frames either side of the
predicted difference. Require exactly one placement where all
overlapping interleaved PCM samples are identical. Count failures
and ties. Compare the unadjusted position with offsets of ±24
frames and reversing the second clip in time, requiring at least
1 ms of actual overlap for these controls. Group by REC and connected
components of intersecting clips.

Only 48 of 71 pairs aligned at the printed displacement. In the
other 23 pairs the error was one frame, in either direction.
We first compared exact decimal and binary64 starts and ends,
including subtraction of the integer REC suffix, with truncation
or rounding to nearest. Also check Duration + 1 rounded or truncated
as a length. One complete explanation must account for all 71
positions and all 218 lengths.

## Rule chosen after inspecting the 23 offsets

Let N be the frame count in the file and L = 120000 × (1 + Duration)
in exact decimal arithmetic. Subtract one frame from the predicted
start if N > L. Otherwise leave it alone. Compare to anchoring on
the end instead, using floor, ceiling or nearest integer of L minus N
as the correction. Repeat after rounding Duration to seven decimals,
with even ties. Score all overlaps, including the 48 originally
correct. Reverse the sign, and rotate the corrections within each REC
in increasing TsTo order with clip number breaking ties. Use every
nonzero rotation and average over rotations within a REC before
summing correct pairs. This comparison tests the position of file
corrections on the same recording. It supplies no sampling probability.

An independent calculation searches for exact audio *before* using row
timing. Find every occurrence of the first 50 ms of each clip on whole
frame boundaries in every other clip. Compare the entire implied
intersection and require at least 16 distinct first-channel levels in
that intersection. Check the mapping independently by length. Compare
the two possible one-frame shifts of the adjusted prediction and an
exchange of stereo channels on just one clip. For each connected
component count solutions if each clip can move only −1 or 0 frames.
Do not assign an absolute origin or assume correctness for isolated
clips. A uniform translation of a whole component is unobservable.

## Further checks specified after the initial reconstruction

* Compare floor, ceiling, nearest (ties to even and half up) of both
  boundaries, also with a common ±0.5-frame phase before rounding.
  Use exact decimals, binary64 absolute seconds and binary64 after
  subtracting the integer REC suffix from TsTo. Define the end by
  adding Duration, then 0.5 s. A whole-frame difference tests exact
  reconstruction even when an averaged error is small.
* Separate possible source rounding from a true correction. Report
  how many length decisions could change with a duration error of
  ±0.05 microseconds and whether the overlap count changes at either
  endpoint. Keep original results. The printed difference need not
  describe the actual cutter.
* Report the outcome without using length to link rows, i.e. on the
  predetermined order above, and the result if every nominal part is
  translated by one frame. Absolute time is not observed in these
  differences. The rule explicitly uses the WAV length. It is only a
  way to place supplied crops and cannot predict anything before a
  file ends.

Credit the DSWP field team and both releases. Keep all source rows and
audio outside the repository. Work on the same bench date as T-1583
cannot supply the missing March 31 recordings for
[T-5223](https://github.com/DenisSergeevitch/whales2human/pull/5223).
