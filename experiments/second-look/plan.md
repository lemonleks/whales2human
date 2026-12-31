# Does centring the fit rescue clicks without adding false marks?

31 December 2026 · @Serouce with OpenAI Codex · detector experiment

## Scope and split

In [#5229](https://github.com/DenisSergeevitch/whales2human/pull/5229)
the other recorder located 10 + 86 plausible pulses in empty searches.
Of these, 9 + 42 reached the peak picker but failed a later test.
[Failures](https://github.com/Serouce/whales2human/blob/3ecf0e36a69df6792d4a425148b47d6f3e1c47a3/experiments/unmarked-blake/stages.csv)
and earlier results are known. We looked at nearby directions there.
A Hann taper centred almost 1.5 ms after each peak might give too
much weight to the tail. Try a second fit and require two earlier
marks on a compatible course and beat. It might simply admit echoes
and coincidental fits. No outcomes of this change examined yet.

* Development only. Blake Escarpment, AMAR384, Oct 28–Nov 16 2019.
  Replay all 121 transfer searches with no ordinary mark in any of
  six ±4 ms windows in the table above, including the 25 without a
  probe hit. Count additional times within 64 samples of transfer
  centre by F/R panel, hit and failure stage, also within 64 of
  the probe peak on hits. These are proxies, not labelled clicks.
* Test. Savannah Deep, first 180 s of every V row of the
  [#5213 roster](../both-edges/views.csv), verified against
  [receipts](../both-edges/v-audio.csv). All 124 AMAR509 files
  (30 UTC dates Nov 30 2018–Sep 23 2019) and 57 AMAR679 files
  (19 dates Nov 26 2019–Sep 13 2020). From @lemonleks's
  [inventory](../whale-minutes/recordings/) per instrument, start hour
  01–22 UTC, ≥500 s, fit ≥70, whales ≥1. No cut crosses midnight.
  Independent of Blake and the Norwegian #5224 recordings by date,
  site and instrument. Prior use includes false pairing in
  [#5213](../both-edges/plan.md) and detector-based selection.
  Neither unseen by the project nor representative of quiet days.
  No fitted parameters. Group by UTC date, animals may recur.
* Both use [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
  University of New Hampshire and JASCO Applied Sciences (2020),
  Jennifer Miksis-Olds and the ADEON team,
  [NOAA NCEI](https://doi.org/10.25921/0ysj-0c90).
  Follow archive terms. No raw data here. Verify SHA-256 of inputs,
  header and decoded PCM before scoring, stop on mismatch. Four
  channels at 16 kHz, signed int32 to float32 times 2^−31.
  Checked the source ledger, register, known faults, related work
  and #1062. No contact or field playback.

This is offline acoustic measurement after the slice ends. No
forecast horizon, caller or listener attribution, identified direct
path, behavior or translation. The waveforms carry real echoes and
noise. A shared direction does not establish a shared animal.

## Detector fixed for all runs

Times are integer samples, inclusive unless marked. Use
[links](../across-the-gap/links.py) with
[current](../past-noise/detector.py) and [lander](../adeon/lander.py).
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
Compare unit vectors. Round float seconds × 16000 to nearest sample,
ties to even. No compass required.

Keep all ordinary marks unchanged. Refit only picked times that
failed, changing just the fit window to [t−48,t+48), including
spectral measures. Identical tests and original time, power and
noise. For each passing new direction take the last ordinary mark
≥2400 samples before t and then the last ≥2400 before that one,
both within 6° of the new direction (dot ≥ cos 6°). Require both
spacings 5600–19200 and the latest within 20% of the earlier one.
Otherwise abstain. Never seed another addition. Also tally the
unguarded version accepting all passing refits. No search at lower
power or inside the 128-sample exclusion.

## Put the answer into independent audio

For each untouched test cut count ordinary, unguarded extra and
guarded extra marks everywhere. Then select test sites from ordinary
marks only, in time order. Within [8,172) seconds, require SNR ≥18 dB,
minimum correlation ≥0.65, residual <0.2 and no other ordinary
mark within 320 samples. Take the first and then the next ≥48000
samples after the last taken until exhausted. No history requirement
for inclusion. Include dates and files without sites in the ledger.

Make four separate copies of the entire cut. Work from the original
for every edit. At each selected t replace [t−640,t+640) in all
channels by background from 7 s later. Use replacement weight 1
for |offset|≤480, half cosine to zero at 640. This makes the
following paired trials, keeping the real preceding course intact.

1. **Sham**. Just this time shift, channels together. Any new
   detections could be real. This measures accidental agreement.
2. **Pulse**. Same as sham plus the actual four-channel segment
   [t−128,t+128) with weight 1 through ±80 and half cosine to
   zero at 128. One gain for all channels, the square root of
   10^1.6 times original noise in t's second divided by original
   band power at t. Thus 16 dB nominal, not realised. No limiting.
3. **Split**. As sham but use +1,+3,+5,+7 seconds in channel order,
   so there is no shared original event in the central window.
4. **Stagger**. As split plus the same scaled pulse as in 2,
   separately delayed 0,16,32,48 samples. This timing is incompatible
   with a single wave crossing this array. Shared shape and energy
   challenge the delay fit.

Mix in float64 and cast to float32. Rerun the whole detector including
noise estimation in each copy, without passing site times, directions
or labels. Compare baseline, baseline plus all refits and baseline
plus guarded refits. Score a site at most once per version and copy.
For pulse and sham require |mark−t|≤64 and ≤6° from the untouched
direction. Also count time alone. For both constructed negatives
count **any** mark in [t−64,t+64], even with the wrong direction.
Keep failure to find any pulse, including weak and displaced peaks,
in the denominator. No unlabelled natural sound is declared silent.

## Decision

Primary gain per site is the guarded minus ordinary hit rate with
direction on pulse, less the same difference on sham. Report the
extra fraction of previously missed pulses found separately. For
each negative measure the increase in flagged sites separately.
Report pooled values, both instruments, per-day counts, all single
date omissions, and percentile 95% intervals from 20,000 draws of
whole dates with replacement (NumPy default_rng seed 5229, same draws,
pooled rates, linear quantiles, skip empty samples). If zero added
errors, give the one-sided 95% bound 1−0.05^(1/n) on the probability
of a day with any addition among n independent represented days,
with that assumption explicit.

Keep as a candidate only with ≥20 represented dates
overall, ≥500 sites, positive lower interval and every deletion
positive for net gain, positive net gain on each instrument, and
upper interval and all deletions ≤0.5 percentage points extra on
**each** constructed negative (one additional false alarm per 200
opportunities is the engineering tolerance). Otherwise retire this
prediction or mark insufficient coverage. Report even a single new
false alarm. Zero observed is not proof of zero risk. No claim about
field precision without independent annotation of the extra marks.
