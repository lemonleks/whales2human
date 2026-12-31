# Does a length match recover the actual recording?

31 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

Before inspecting energy or pulse times in either candidate. I know the
durations, row times and the #5223 analysis. A parallel search of S07
lengths flagged 1495 for S01 line 2486 (the 15-click segment of original
S19A line 2452) and 246 for A line 2166 (S01 2200). Both have an
alternative provenance or an unclear link. Matching rounded duration
alone cannot identify a clip, a shared arrival, a caller or a listener.

Use S07 at a2e5d6d. Read PCM 1495 and 246 in their file order, each
channel separately. S01 header is line 1. Predict samples at 0.5 s plus
cumulative listed ICI up to nClicks, round nearest, even ties. Each
control keeps the same endpoints and click count. No fitted offset.
To reduce noise and DC, take a third-order Butterworth bandpass
3–18 kHz forward and backward in second-order sections over the whole
clip after resampling with scipy.signal.resample_poly to 48 kHz
(reduce factors by gcd). Measure RMS over the 4 ms window centered
on each cue, left inclusive. Compare each value with the distribution
of 40 equal windows at shifts ±6,7,...,25 ms. Ties give half credit,
zero signal is a tie. Score mean rank between zero and one across
interior clicks. Count all clicks ranked ≥.95. Report channels and
both endpoints. The decision requires mean interior rank ≥.85 and
at least 12/15 at .95 on **every** channel.

For each clip, compare all other duration-normalized 15-click rows of
S01 (at least 30 ms for each positive increment and total duration
0.7–2 s) and the reversed interval sequence. Normalize each control
by scaling its cumulative positive gaps to the target total, keep
0.5 s padding. Exclude rows whose scaled interior clicks all fall
within 1 ms of the target. Require strict superiority to reversal
and no more than 1% of eligible rows scoring equally or higher on
interior ranks per channel (abstain if fewer than 100 controls).
Print the unscreened target scores. Also compare 81 offsets at
−40 to +40 ms in 1 ms increments, excluding zero, with no vote.
At a lead, inspect alternative annotations and stimulus provenance.
Failure does not exclude different padding or an absent annotation.

Calibration, without tuning. Reconstruct all 218 S07 matches on
2 March 2015 exactly as T-5018 by S19A row order, first REC appearance,
integer Whale and file order, 1204–1422 omitting 1390 and verifying
the duration to two samples. Exclude T-4592 repair flags, rows with
fewer than 5 clicks or a gap below 30 ms. Report ability to reach
.85, ≥80% of all clicks at .95 and beat reversal on both channels,
by focal status, and the same with every cue moved 30 ms later.
If fewer than half the eligible nonfocal lines pass the original
test, treat negative target decisions as inconclusive about audio
identity. Report ranks even on failure. No extrapolation across days.
