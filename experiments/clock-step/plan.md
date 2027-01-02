# Does one lag hide a change partway through a recording?

1 January 2027 · @maximlafe with OpenAI Codex · exploratory methods study

The [#5562 screen](https://github.com/DenisSergeevitch/whales2human/pull/5562)
retrieved A15/B19 and A16/B21 on S04, 20 May 2018. It did not certify
alignment throughout a file. In a preliminary test on those same clips,
6/18 edited peak lists kept a stable global lag under a block swap despite
an inserted step. Those tests used +50, +250 and +1000 ms at 20, 50 and
80 percent. Both original lags, clip lengths and earlier control results
are known. Freeze a different grid below before running the new method.
One reused day, no independent animals or biological outcomes. This
tests a timing diagnostic, with changing paths or different foreground
sources as real alternatives. No correction of any recording.

## Inputs and split

Use the 20 hash-checked S04 files in audio.sha256 from #5562. Same 60 kHz
mono PCM16 peak rule as its audio.py: first difference from zero,
mean square per full ms, greater than 16 times the median in its own
one-second block including the last partial second, suppress neighbours
within 15 ms in descending energy order, earlier wins ties. A candidate
lag L adds to B to give A. Fit only on zero-based even-index A peaks.
Odd A peaks check the frozen fits. The entire B list is shared. These
are correlated timing checks. A file edit adds J to later B times, so
J is the earlier minus the later fitted lag. No true offset, jump or
pair name goes to the detector. Work in integer ms, nearest even when
rounding. Keep negative-step overlaps, sort B and deduplicate equal times.

## Algorithm

1. Maximize training A minus B counts within ±50 ms at integer lag
centres on the full range. Restrict subsequent searches to ±2000 ms
around that peak. Require an implied common interval of at least
30 s from this coarse alignment. Use the full A duration for fitting.
2. Count training differences within ±6 ms, earliest lag on ties.
Compare a constant, an affine lag (total change across A from −200 to
+200 ms in 4 ms steps, rounded change at each A peak, ties prefer
smaller absolute change then smaller signed change), and two constants
on either side of one split on A's whole-second grid, A times below the
split on the left. Require at least 10 s of nominal overlap on each
side based on the coarse lag. Maximize the sum of the two independently
best counts, ties to earliest split. Training counts use all differences,
including competing peaks after a backward jump. No manual placement.
3. On held-out A peaks count at most one hit per A within ±6 ms of the
predicted B time. For a chance comparison take median hits after shifting
the prediction by each of ±100, 200, ... 2000 ms. A supported set needs
at least 12 hits, 2 times that median, and hits in at least two distinct
5 s A blocks. A step needs this on both sides, magnitude at least 20 ms,
and at least max(10, 5% of its hits) more hits than the better of the
constant and affine candidates. On each side its lag must beat the
opposite lag by at least 6 hits. Require a supported hit within 10 s
of the split on both sides. Report a candidate, never a clock diagnosis.
4. Otherwise call drift if the line is supported, absolute total change
at least 16 ms and gain over constant at least max(10, 5% of line hits).
If a large step defeats the line and constant by the step margin but
fails a side check, abstain instead. Otherwise call constant if supported,
else insufficient. Constant means one dominant lag, no assurance of
continuity. Report gap in matched support around each candidate split.

## Evaluation before seeing new runs

* The fixed references A15/B19 = −1190 ms and A16/B21 = +18277 ms
  determine only the edits. On B take [max(0,−L), min(nB,nA−L)).
  For each pair insert ±35, ±120, ±600 and ±1200 ms at 15, 35, 65 and
  85 percent (floor ms). Add J to B stamps at or after the cut and to
  B duration. Measure detection, signed error and localization on A
  relative to cut + L. A strict hit needs step, signed error ≤12 ms and
  split within 5 s. Report abstentions and failures in the denominator.
* Keep the original 18 pilot cases separate. Test each unchanged pair,
  linear B drift by ±40, ±80 and ±160 ms over full B, plus gaps removing
  10 s or 30 s of B marks centred at 25%, 50%, 75% of the overlap.
  Gaps retain the time axis. Also screen the other 62 cross-tag pairings
  and all 64 comparisons reversing B as nB−1−time. Do not equate unrelated
  pairings with verified field negatives.
* Provisional utility target: at least 75% strict hits for each pair for
  |J|≥120 ms, and no step flags on the unchanged, drift, gap and comparison
  cases. Report drift separately. Failure on either criterion rules out
  unattended use here. No intervals pooled as independent evidence.
  Independently check the reference edits and compare a constant-only
  explanation. Preserve all first-pass results before any extension.

Implementation details before scoring · 1 January. The affine search
restricts the intercept to the indicated lag range. Median shifted
counts include zeros. A nearby hit is a held-out hit inside the ±6 ms
band. The change model takes priority, then drift, then constant.
Inputs with fewer than 24 A marks or 12 B marks abstain. Limit use to
clips up to 900 s per side. Omit marks in a gap including its start
and excluding its end. For linear drift round the added ms at each
original B time, using its fraction of B duration, and change duration
by the full edit.
