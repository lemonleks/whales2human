# Recovery control on sound from a different day · #5529 · 1 January 2027

[Recovery plan](recovery-plan.md). Added before this acoustic run.
The two simultaneous pairs from 20 May 2018 in [S04](../../SOURCES.md#s04-may-recordings)
have real recordings on B and estimated relative offsets. They lack the
synchronized movement series needed here. Keep this as an acoustic
control, outside every T01 count. The earlier [#1087 matches](../../theories/current/paired-snr.md),
[#1712 timing](../../theories/current/course-error.md) and [disputed
a15 row 14](../../theories/current/two-tag-order.md#replay-on-20-may-2018)
were known. The sheets helped establish the offsets in prior work.
A masked replay on a used date cannot validate generalization.

Use all first-sheet A rows in sw140a_Coda_15 and _16 (ignore role).
Count the header as row one. Read seconds from column E onward, drop
empty cells, round each mark to the nearest 60 kHz sample. Require
count agreement with column A and five clicks with first four gaps
each at least 15 ms. Predict the first five on sw140b_Coda_19 and _21
at B minus A = +1.190 and −18.280 s respectively (rounded search
centres as in [the earlier audit](../coda-in-progress/other_tag.py)).
Use only file time. Require coverage from 0.5 s before predicted
click one to 0.5 s after predicted click five. No gaps filled.

Without loading B's labels, filter the whole mono B excerpt with
a fourth-order Butterworth bandpass, 3–20 kHz forward and backward.
Take the mean squared output over 15 centred samples. Divide by the
median of that energy over the covered window above (inclusive).
For every common lag from −30 through +30 ms in one-sample steps,
at each of the five predicted marks take the highest energy within
±0.75 ms. Maximize the weakest of the five, with ties going to the
smallest absolute lag and then the earlier lag. At that lag take
the earliest maximum per mark. Require all five ratios ≥100,
a minimum resulting gap of 15 ms, gap errors ≤2 ms and the same
tempo class as A. Retain the five sample estimates as candidates.
Repeat at offsets moved by −1 and +1 s. Repeat the main analysis
at 5–15 kHz. Flag any full-scale PCM16 sample within 2 ms of any
accepted peak. No inference about direct paths from loudness.

Only then compare to B. Count a five-mark reference if an eligible
B row has first mark within 30 ms of the prediction, corresponding
gaps within 2 ms, same tempo. Count accurate recovery if all five
estimated peaks fall within 2 ms of those respective labels in one
such row. Report weaker or unlisted candidates separately, including
how many peaks are within 2 ms of any B mark. Check fifth-mark timing
separately. Never promote a peak to an attributed coda. A reflection,
a later pulse, a clipped peak or a different whale may fit. This
retrospective method uses later samples, so it cannot supply a live
forecast or establish hearing. Keep estimates separate from originals.

## Post hoc continuation check

After the 23 detections, the 12 slow references and the pattern of
missing marks were known, especially a16 row 7. Before running the
continuation check, specify this diagnostic on every surviving A row
with at least six clicks. In each band take the median signed offset
of the five recovered peaks from the A marks. Predict clicks six
through the last using this offset and their A times. Require the
strongest centred energy within ±45 samples to reach 100 times the
same background for every remaining click. Retain the earliest tied
maximum. Repeat on 40 local shifts of the entire continuation by ±10,
±20, …, ±200 ms. Require support for all 40 searches in the file.
Report how many shifts pass and compare the weakest true peak with
the strongest of the 40 minima. These are dependent diagnostics on
the selected excerpts. No p-value. Report local sample numbers for
review. Check if a missing initial mark could renumber click five.
