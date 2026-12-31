# Can a ten-second boundary hide clicks in S120?

31 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**Exploratory methods audit. Preliminary results were known before
opening this PR.** The local rule below was written at 11:14 UTC,
after examining file endpoints and reading detector examples. The first
counts at 11:16 showed no systematic detection in either guard. This
public account follows those counts. No public preregistration or new
encounter is claimed.

## Why this question?

[#5223](https://github.com/DenisSergeevitch/whales2human/pull/5223)
needs two direct arrivals verified on 31 March 2015 in Dominica.
[#5232](https://github.com/DenisSergeevitch/whales2human/pull/5232)
compared event times from a boat and a tag on the same encounter.
[#772](https://github.com/DenisSergeevitch/whales2human/pull/772)
found repeated events in two sections of the boat workbook. We know
the file list, the 48 kHz grid in the target files and prior timing
scores. Some endpoints looked close to ten-second boundaries.

If the analysis discards events near the edges of each window, the
same empty interval should recur *inside* bouts, even after removing
file ends. A physical rhythm, file cuts or other processing could also
affect the counts. Check other phases, dates, protocols and published
detector settings. No claim about behaviour, caller, recipient or sound
path is tested. Group every view of an encounter together. There is no
training split or forecast.

[Mevorach et al.](https://doi.org/10.1038/s41598-025-23733-1) describe
automatic detection for systematic samples and manual fallback for
first clicks. Project CETI's presence example offers a
[10 s window and 40 ms pulse parameter](https://github.com/Project-CETI/Sperm_whale_click_presence_detector/blob/9c1c425862439d5701376819689cef657a240220/Functions/DB_prompt.m#L56-L76)
and [adds 2 ms](https://github.com/Project-CETI/Sperm_whale_click_presence_detector/blob/9c1c425862439d5701376819689cef657a240220/Main_Program.m#L61-L70)
at each edge. Another example uses
[10 s blocks](https://github.com/Project-CETI/click-detector/blob/5fe1e821a10ead4f1c4832bbeca6ea2704137279/Main_Script.m#L19-L67)
with [50 ms for noise estimation](https://github.com/Project-CETI/click-detector/blob/5fe1e821a10ead4f1c4832bbeca6ea2704137279/Run_Detector.m#L41-L50)
and a [strict interior](https://github.com/Project-CETI/click-detector/blob/5fe1e821a10ead4f1c4832bbeca6ea2704137279/EL_click_Detector_ROC2.m#L29-L44).
These are candidate mechanisms. The exact software and settings for
the workbook are unknown. Read the examples without running them.

## Primary rule written locally before counting

Verify the SHA-256 of the original [S120](../../SOURCES.md#s120-dominica-pulse-intervals)
workbook. Within each protocol pool finite nonnegative arrival times
by trimmed file name across all sheets. Collapse identical times
within each name and protocol. Use workbook dates and years. Omit
mixed dates from date summaries. Do not identify a unit from its
sheet or infer absolute times from names. This avoids relying on the
tail-photo-sheets and remote-225-clock assumptions.

Start with systematic records. Show first clicks separately, also
dropping every name shared with the systematic section. Treat the
protocols as overlapping. Retain only complete ten-second cycles
[10j−5, 10j+5) between first and last marks, for positive integers j.
Include empty internal cycles. Count each mark at most once per phase.
A hit lies strictly within 42 ms of a multiple of ten seconds. Use the
decimal representations returned by openpyxl, check equality and also
report full-file counts. Repeat for 50, 25 and 10 ms. Keep times fixed
and move the grid by 0.1 through 9.9 s in 0.1 s steps. Include specific
comparisons at ±0.1, 1 and 5 s.

Compare phase zero to the smallest and mean counts of all 99 shifts.
Repeat with the mean of day percentages, pooling distinct marks
within a day first. Require at least ten days and 10,000 internal
marks or abstain. At 42 ms require phase zero below all the shifts
and at least 90% below their mean, with at least 80% reduction in
the date mean after deleting any one day. Require at least 80%
reduction in each year with five or more days and 5,000 or more
marks. Otherwise the broad prediction fails. Report all years,
31 March 2015 and both target files, D15_20150331_195623 and
D15_20150331_165950. The correlated shifts are diagnostics.
Even one internal hit would contradict a hard exclusion in these
coordinates.

## Added after seeing counts

1. Read the stored XML decimals independently. Check 50 ms on both
   sides by year, the midpoints between boundaries and both halves
   of a 20 s period. The initial loader skipped four first-click
   cells containing decimal text. Include them here and in the
   corrected replay. Check grid membership within 1 ns and 1 µs of
   48 kHz ticks. Grid membership does not establish a sample rate
   or manual annotation.
2. For tag C in #5232, invert all 110 gap times through a rectangle
   containing all clocks fitting the same 79 outside pairs. Allow
   the enlarged 11 ms outside tolerance and the full ±10 ms match
   allowance. Credit any mark that could touch a ±50 ms guard even
   if that requires conflicting settings. Repeat at 42 and 100 ms.
3. Before computing those counts, extend the check to any shift and
   any scale within ±4000 ppm. Bound rescues with a free grid phase.
   Also bound direct hits and rescues jointly in 100 ppm slices
   across twelve recordings. The first joint upper bound reached
   44, one above the 43 already attained. Refine only slices above
   43 to 10 ppm. If the enlarged bound is below 66/110, adding any
   missing clicks **inside those guards** cannot meet the coverage
   requirement under this model.
4. Check whether 30 or 60 candidates per 10 s block with 25 ms
   minimum spacing could accommodate the counts, under a single
   stream with one unchanged arrival per candidate. These are
   descriptive checks prompted by the code. A separate inventory
   comparison of recording lengths stays outside this analysis.

The next decisive test would require native waveforms and processing
history. Reprocess overlapping cuts and check whether an individual
pulse reappears away from the edge.
