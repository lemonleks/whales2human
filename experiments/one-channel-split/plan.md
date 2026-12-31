# Which of 88 ways to split eight arrivals should a reader check first?

31 December 2026 UTC · @wargoblin with OpenAI Codex · exploratory
publication copy after scoring. The 19 July timing results and some
individual waveforms were known before the acoustic ranking was
specified locally. The seven 16 July cases were known to exist
before applying the same waveform rule there. Both scores were
known when writing this document. Neither date is a blind trial.

[Shared rhythm](../../theories/current/shared-rhythm.md) needs a
source assignment. [Two calls at once](../../theories/failed/overlap-split.md)
and [a paired test](../../theories/current/overlap-two-tags.md) study
timing on different recordings. [Who clicks](../../discoveries/who-clicks.md)
and [choosing a bearing](../../theories/current/id-soundaudit.md)
use sound for attribution. Here the task is to rank complete
interleavings without supplying reference calls for either group.
Assume possible reuse of all S08 dates. Two 19 July development files
include the minute in [#5093](../../theories/current/quiet-interval.md).

## Decision and rival

After all eight arrival windows are recorded, use one channel to
order the candidate splits. Compare with timing on exactly the same
eight marks. Ask whether the array split ranks higher, whether it
appears in a ten-item shortlist and separately whether it comes
first. Keep both timing rules and both fusions even when they lose.
If only the shortlist improves on a second day, credit only ranking.
A path or recording condition shared by clicks in the same delay
sector can explain success. Test reference coverage on a separate
receiver pair and force a split within narrow single sectors too.
No named caller, listener, forecast of behavior or language claim.
This audit cannot advance a listener check.

## Fixed benchmark

Use every row of [windows.tsv](windows.tsv) as supplied. These are
derived inputs from [S08](../../SOURCES.md#s08-hawaiian-array), 2017
UTC. Filenames are relative to the NOAA archive. Each row gives
eight channel-5 file times and eight corresponding channel 0 minus 5
delays in µs. Channels start at zero. No other detection or editing
is part of this benchmark. [Input hashes](inputs.sha256) cover the
recordings used here and the Pacific comparison. Do not select by
waveform score, date performance or the availability of a second
delay estimate.

The earlier surveys used multi-channel triggers. July 19 used
cross-arm and adjacent waveform matches on a 10 µs grid. The other
dates used mutually selected matches at native 2 µs resolution,
retaining the earliest centre and suppressing others less than
25 ms later, with ambiguous identical times ineligible for labels.
Both lists favor arrivals with detectable counterparts. The published
comparison starts at the frozen lists of eight, without attempting
to reconstruct all unselected triggers.

* Each original window comprises eight consecutive detections in
  a minute, spanning at most 2.1 s with every gap at least 25 ms.
  Sort their delays. If total span ≤700 µs label as a control.
  Otherwise split after 3, 4 or 5 values if both spans are ≤700 µs
  and the gap between groups is ≥2000 µs. Require at least two
  group changes in arrival order. Omit serial groups, missing lags
  and other patterns. Keep earliest disjoint windows per file within
  each category separately. Categories can share marks.
* `jul19` is the prior July test list, all 27 qualifying disjoint
  splits from four minutes. `earlier` is the 11 development splits in
  004046 and 004146, always separate. `control19` contains 25 narrow
  windows from test files. In the wider survey exclude all of 19 July.
  The only remaining qualifying mixtures are the seven in `jul16`.
  `controlX` keeps all 21 other-day narrow windows including the two
  from that same encounter. One additional date supplies mixtures.
* Within each test date, also keep the first window per block. In
  chronological order start a block if the gap from the previous end
  exceeds 3 s or either sorted mean delay differs from its previous
  counterpart by more than 700 µs. Use UTC minute starts including
  filename milliseconds. Report counts by date and file. No
  independent-window confidence intervals.

## Candidate order and predictor

Index the eight arrivals in time order. First choose each triple
in lexicographic index order, then each quadruple containing index
zero. Take the complement as the other group, skipping splits with
disjoint time spans. This gives 54 + 34 candidates. Group names
are interchangeable. Use the first maximum in this order.

1. Read signed PCM16 at 500 kHz. Filter channel 5 with a symmetric
   1001-tap Hann FIR bandpass, 2–18 kHz, SciPy firwin defaults with
   pass_zero false, centred linear convolution. Use 80 ms padding
   around each one-second block limited to the file. Repeat with
   2–8 kHz for a sensitivity. Treat sample ranges as half-open.
2. For each of 28 pairs use the core [−0.4,+0.4) ms and tail
   [+0.8,+12) ms about each given centre. Hold one window fixed,
   take the largest signed cosine over full-length shifts of the
   other by every native sample from −200 to +200 inclusive. Average
   both comparison directions separately for core and tail.
3. For each mark use the linear autocorrelation of [−1,+16) ms.
   For lag k from 1000 to 4000 samples by five take the mean of
   values at k and 2k divided by energy. The third pair score is
   cosine between these 601-element profiles. No amplitude gate.
4. For each feature score the mean over same-group pairs minus
   the mean over different-group pairs. Rank each of the 88
   contrasts from low to high by midrank. Subtract one and divide
   by 87. The mean of the three ranks is the acoustic score.
   Separately average this score with each normalized timing rank.
   Compare individual features and proximity (negative time gap
   divided by the eight-mark span, same contrast). For the control
   diagnostic take the maximum over splits of the mean of the three
   raw acoustic contrasts before ranking.

## Timing rules

For each group take natural log successive gaps in seconds, z of
length d. Sum group scores then subtract log(2 times the number of
candidates of that size), using 54 for triples and 34 for quadruples.

* **Pacific.** Use [S02 v2](../../SOURCES.md#s02-pacific-codas)
  in file order. Keep ten-character dates with first four characters
  before 2017, excluding 1992-06 through 1993-04 inclusive by the
  first seven characters. For group lengths 3, 4, 5 in order, slide
  that many clicks by one through each row using nclicks and ICI1
  onward. Keep all-positive windows. One NumPy default_rng(81428)
  successively draws up to 12,000 indices per length without
  replacement. Use Euclidean distance to neighbor 32 in log-gap
  space with floor 0.06 sqrt(d) as radius r. With N drawn windows
  the score is log(32/N) − (d/2) log π + log Γ(1+d/2) − d log r
  − sum(z).
* **Smooth.** Use −0.5 times the sum of squared deviations of z
  from log(0.2) scaled by 0.6, minus 0.5 times the sum of squared
  consecutive differences of z scaled by 0.2. Divide before squaring.

## Checks and reporting

Match the reference up to exchange of the two groups. Rank for top
ten is one plus the number strictly better. Use midrank for median
rank. Pair agreement is the fraction of the 28 pairs classified
together or apart as in the reference. Never use a delay to choose
a candidate. A narrow control has no target split.

For a separate reference filter channels 1 and 4 as above, 2–18 kHz.
Recenter channel 4 within ±500 samples of the time cue at the first
maximum of 300-sample mean square. Use its centred 800 samples to
search channel 1 within ±13750 samples by maximum signed cosine.
Repeat in reverse from the winner. Require both scores ≥0.75,
both margins ≥0.10 over the best candidate at least 250 samples
away from the maximum, and return error ≤20 samples. Require all
eight to pass and apply the original sector rule to the eight
forward delays. Also report omitting all three quality cuts.
If unavailable abstain only from this check. No second-pair
measurement can undo shared event selection.

## 31 December 2026 UTC · retrospective numerical audit

The local survey read a padded second at a time. The compact replay
reads 80 ms on either side of each centre instead. Even both search
legs, recentering, template and FIR support fit inside. With the
original float64 scores the replay reproduced all 450 reference
rank and winner entries and all 91 contrasts to six decimals.

A final check exposed floating-point tie breaks. In the published
replay compare the exact sums of double midranks for the three
acoustic components. For fusion add six times the timing midrank
to this sum. For proximity use the signed negative time gap in µs
with integer weights obtained by multiplying each within and across
weight by lcm(13×15,12×16). The span is constant within a window.
Keep the original candidate order for ties. Also count uniquely
first references by requiring exactly one candidate at rank one.
This last diagnostic was added after inspection. [All changed tie
entries](ties.tsv) retain the original reading. [Effect on the
results](../../theories/current/one-channel-split.md#the-tied-first-place).
