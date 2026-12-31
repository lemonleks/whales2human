# Do two printed pulse spacings fit the two clicks in the listed order?

31 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**Exploratory, one reused day.** A coda median can stay unchanged if two
clicks exchange pulse intervals (IPIs). Does the order of those fields in
[S19A](../../SOURCES.md#s19a-retagged-deployment) carry click-specific
waveform information? I expect yes for at least some records. The rival
is a shared pulse pattern, noise or a trend with click position. The
annotation procedure itself may have used waveform peaks.

I know [T-5018](../pulse-repair/README.md)'s replay of T-748 and its
order and duration join. T-603 and T-1185 tested assignments between
recorders on S04. T-3023 matched different clicks of a coda across
channels. A local check of [T-5223](https://github.com/DenisSergeevitch/whales2human/pull/5223)'s two
31 March pairs found that their printed IPIs fail to separate both
nominated clicks from adjacent ones. I know the weak adjacent-choice
results on T-3074's paired rows. None of those comparisons measures
the following two-lag contrast on raw S07. There is no 31 March audio
in this test. No training, independent replication, new human reading,
caller assignment or listener forecast. A hit does not establish a true
anatomical IPI, path or speaker.

## Fixed roster

Use all 219 [S07](../../SOURCES.md#s07-wham-clips) stereo WAVs,
sw061b on 2 March 2015. Verify [hashes](../stereo-caller-label.sha256),
120 kHz and two channels before scoring. Reuse
[T-5018's pins and sources](../pulse-repair/sources.md), including
S19A SHA-256 beginning 17b37605 and T-4592's rows.csv. Abort on
mismatch. Match files 1204–1422 excluding 1390 to original lines
2–219 (header 1) sorted by first line of REC, integer Whale within
REC and then line. Require agreement of clip duration minus one second
with the row duration to two samples inclusive on all 218. Group by
transitive overlap of half-open spans starting at TsTo minus 0.5 s
and lasting the clip duration, before excluding any lines.

Omit all lines flagged for T-4592 repairs. Keep lines of 3–40 clicks
with all n−1 listed gaps at least 15 ms and Focal exactly 0 or 1.
Primary is Focal 0, the other stratum descriptive. On each retained
line take all adjacent pairs with both printed IPIs in [2,9] ms, as
in T-4077. No zeroes or 65535. The click sample is nearest integer to
120000 × (0.5 + sum of preceding ICI values in seconds). The lag k is the nearest integer
to 120 times IPI in ms. Use exact decimal inputs and ties to even for
both. Give identical lags half credit. Do not select a peak or fit a
time shift. Report the number sharing a lag and the counts lost.

## Score after both click windows close

Take the 1,920 samples from 3 ms before to 13 ms after each cue,
right end excluded. Repeat with both windows moved 30 ms earlier.
Use the two channels separately. Require all windows on both and
strictly positive sum of squares after demeaning, otherwise skip that
pair everywhere. For each demeaned waveform u use the absolute finite
autocorrelation at lag k, without wrap or filtering,

    R(u,k) = |sum over i=0...1919−k of u[i] u[i+k]| / sum u[i]^2.

Compare R(u,k)+R(v,l) against R(u,l)+R(v,k) for successive windows
u and v with the printed lags k and l. Credit 1 if the listed sum
wins, 0 on a loss and 1/2 within 1e−10. The exchange keeps both
clicks, both lags, tag, date, coda, amplitudes and spacing between
the clicks unchanged. Window overlap and shared clicks can still
make outcomes dependent.

Average within a line, then equally over contributing lines within
each overlap group, then equally across those groups. Report both
window scores and the difference on both channels, each group and
the range of contrasts dropping each group. The two channels share
one recorder. Treat them as two checks, never two encounters.
Require at least 30 nonfocal lines, 10 contributing groups and 60
pairs with unequal lags. Otherwise abstain. For support require a
listed score ≥.60, an advantage ≥.10 over earlier sound and a strictly
positive advantage after every group deletion, **on both channels**.
A miss retires this broad discrimination criterion.

## Planned sensitivity checks, no vote

* Repeat after dropping equal lags. Separately remove a pair if either
  current window has an absolute sample ≥.999 of full scale on either
  channel or if either mark has any other listed sw061b mark within
  50 ms. Include all original sw061b rows in this search, stopping
  at the first missing or nonpositive gap or nClicks. Earlier windows
  can still contain unidentified sound. Report median current and
  earlier absolute peak across eligible marks on each channel, relative
  to digital full scale. These are uncalibrated recorder amplitudes.
* To check a common trend with click position, replace the printed lag
  pair by every other line's lags at the same two positions within
  REC, nClicks and Focal. Donor lines must pass the same main pair
  rules and belong to a different overlap group. Average over donors
  per pair. Report listed versus substituted order scores on current
  sound for the paired subset, using the same hierarchy.
* Separately, on the same eligible lines, inspect each single printed
  IPI in [1,2) ms. Compare R at k against R at twice k, tie rule,
  windows and hierarchy as above. Report support and score for the
  shorter lag on both channels and earlier windows. No reinterpretation
  of a low reading on a different date.
* Verify the main roster and scores independently using a different
  implementation, including the overlap groups. Distribute only code,
  counts and derived diagnostics. No audio or source rows.
