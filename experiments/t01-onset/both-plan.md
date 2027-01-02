# T01 · Rebuild both sides before looking at either worksheet

1 January 2027 · #5529 · @eugeneasib with OpenAI Codex
[Original decision](plan.md) · [Earlier one-way search](recovery.md).

This is exploratory. The four excerpts, prior worksheet comparisons, a16
row 7, and prior offsets and exclusions are known. Previous [#749](../../theories/current/two-tag-labels.md),
[#1712](../../theories/current/course-error.md) and [#5095](../../theories/current/may-next-start.md)
found shared events on one date. Initial inspection of S429C already
indicates no shallow depths on these two deployments. No fresh holdout.

**Prediction.** With both worksheets hidden from both peak detectors,
the two S04 recordings in each pair will still give five-peak matches
above every shifted control. Check if the previously highlighted fast
opening on a16 has the same five peaks on both without a template. A
failure on either file pair rejects the first prediction. No claim
about which animal called. The goal is to establish what can actually
be joined to the original T01 motion screen.

## Waveforms

Use S04 sw140a_Coda_15 with sw140b_Coda_19 and sw140a_Coda_16 with
sw140b_Coda_21, mono PCM16, 60000 Hz. Samples start at zero per file.
Verify [pins](../coda-in-progress/inputs.tsv). For each pair estimate
B minus A from audio alone following #1712. Take absolute differences of
consecutive samples in float64, maximum within each successive complete
block of 60 differences from the first difference. Divide by the median
of all absolute differences on that file. Apply log1p, subtract mean,
divide by Euclidean norm. Use the lag maximizing full linear correlation
of B with A over **all** integer ms, earlier lag on ties. Compare to
the prior approximate centres +1190 and −18280 ms. A disagreement over
30 ms means no trusted pairing. These are excerpt lags, not clock bounds.

Each detector sees one full file only. Fourth-order Butterworth bandpass
3–20 kHz in SciPy SOS, forward and backward, standard padding. Energy
is the centred 15-sample mean square with zero padding of the squared
signal. In successive nonoverlapping blocks of 60000 samples, including
the last partial block, require energy at least 1000 times that block's
median (positive median required). Require maximum energy in ±899
samples over the file before applying the threshold, earliest on ties.
Exclude first and last 900 samples. Flag any PCM16 rail (−32768,32767)
within ±120 samples. Repeat at ratios 100 and 10000 and at 5–15 kHz
with 1000. Save the two primary peak lists before any worksheet use.

Take every consecutive five peaks with all gaps from 900 to 45000
samples inclusive. Match windows whose first times agree within
1800 samples of the waveform lag, whose four corresponding gaps differ
by at most 120 samples each, with the same fast class (<30000 samples
first to fifth). Keep only unique matches in both directions. Count
overlapping windows separately, then greedily retain disjoint matches
in A start order, B start as tiebreaker. Require both starts strictly
after the last retained fifth on their own tag. Repeat with lag moved
by each of ±0.25, ±0.50, ±0.75 and ±1 s. Compare the disjoint counts.
Output both times of all matched windows at primary settings with flags
for disjoint selection, clipping and whether BOTH sides have no other
peak in the preceding 750 ms (require full preceding coverage).

Only after this, use first sheets as in [audio-plan.md](audio-plan.md).
Report individual reference prefix recovery per file, requiring a peak
within ±120 samples of every mark, and recovery as a consecutive run.
Check the 12 earlier reference pairs and a16:7 against the corresponding
previous peaks on B (primary band) and the A worksheet at the same
tolerance. Count five hits separately from a full new match. Overlapping
windows, sources, echoes and later parts of calls can mimic openings.

## Motion and timing

Verify S429C and count finite z values, shallow values (≤10 m), minima,
and presence of pitch on sw18_140a and sw18_140b. Try an anonymous
timing link without labels or depths. From each primary peak train use
floor to 5 ms bins, as for the same tag's distinct S429C sss. Occupied
bins count once. For each file scan all nonnegative offsets in 5 ms
steps through that tag's last bin, counting exact occupied-bin matches
on the first half of the file (peak sample < half the frame count).
Use the earliest maximum. At that offset count matches in the other
half and compare to 40 shifts of that offset (±1 through ±20 s).
Require ≥10 matches and strictly more than every shift in the second
half on **both** tags. Also require the two starts to agree to 100 ms
after adding the waveform B minus A lag to B's estimated file start
and adding [2093.46 s](../course-error/plan.md) to B's local sss clock.
No refitting. This screen can miss drift, sparse detections or timing
near bin edges. Even a pass is a timing lead only.

Check for movement streams on both tags independent of detections.
Apply the [unchanged gates](plan.md) including pitch, pressure history,
180 s follow-up, assignment and dates. Never bridge missing data by
interpolation, map echoes to pitch, join different dates or infer a dive
from a missing click. Repeat the S01 and S19A replays. With no eligible
new synchronized records withhold the biological score. Locate new
recordings by metadata only until the independent inventory passes.
