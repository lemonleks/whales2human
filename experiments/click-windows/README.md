# A 100 ms gap every ten seconds in the S120 detection list

[T-5320](https://github.com/DenisSergeevitch/whales2human/pull/5320)
· 31 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**None of 101,055 distinct systematic arrival times falls within 50 ms
of a ten-second boundary.** This spans 209 files in four years. Treat
these intervals as gaps in coverage when using the
[S120 workbook](../../SOURCES.md#s120-dominica-pulse-intervals).
The table cannot tell us what sounds occurred there.

**Could those gaps explain the failed timing check in
[#5232](https://github.com/DenisSergeevitch/whales2human/pull/5232)?**
Even if arbitrary clicks could be added inside every such gap, the
best possible agreement with tag C stays at **43/110**. The test
required 66. The two paths on A and B in
[#5223](https://github.com/DenisSergeevitch/whales2human/pull/5223)
remain unverified. No audio was available for those checks.

[Plan and chronology](plan.md) · [Counts](windows.txt)
· [XML replay](xml_check.txt) · [Clock bounds](rescue.txt)
· [Independent bounds](inverse.txt)

Preliminary results were known before opening this PR. This is an
exploratory audit on reused recordings. The shifts and individual
detections are dependent. No new encounters or significance tests.

## Does the gap recur inside files?

Within each recording protocol, combine sheets by trimmed file name
and count an arrival time once per file. This removes 354 repeats
among 101,409 systematic rows and 27 among 25,190 first-click rows.
Retain complete ten-second cycles centred at 10, 20, 30 s and so on
between a file's first and last marks. This leaves 207 systematic
files on 51 dates. Compare the boundary count with the same count
after shifting the grid by 0.1 through 9.9 s in 0.1 s steps.

| Internal marks | Radius | Marks near boundary | Lowest shifted count | Mean shifted count |
| --- | ---: | ---: | ---: | ---: |
| Systematic, 97,466 | 42 ms, primary | 0 | 557 | 825.90 |
| Systematic, 97,466 | 50 ms | 0 | 668 | 984.35 |
| First clicks, 21,759 | 50 ms | 52 | 165 | 219.19 |
| First clicks, 21,272 after dropping shared names | 50 ms | 52 | 162 | 214.27 |
| Systematic, 5,669 on 31 March 2015 | 50 ms | 0 | 33 | 57.25 |

The 42 ms rule passes. The day mean is zero against a shifted mean
of 0.847%. Deleting any day leaves the full reduction. The table
below shows variation across years. Only 2016 falls below the
five-day threshold for the annual check.

| Year | Dates | Internal systematic marks | Hits at 50 ms | Smallest shifted count |
| ---: | ---: | ---: | ---: | ---: |
| 2015 | 13 | 26,994 | 0 | 179 |
| 2016 | 4 | 6,605 | 0 | 40 |
| 2022 | 10 | 13,153 | 0 | 79 |
| 2023 | 24 | 50,714 | 0 | 343 |

With all marks included, the nearest systematic times are 50.042 ms
after and 50.396 ms before a boundary. None lies exactly at 50 ms.
Both halves of a 20 s period show the gap. Halfway between adjacent
ten-second boundaries, 1,148 marks lie within 50 ms. A five-second
exclusion would therefore fail. In the target files 195623 and
165950 there are 528 and 409 internal marks. Some shifted phases
also have zero hits in either file alone.

## A clue about the measurement process

[Mevorach et al.](https://doi.org/10.1038/s41598-025-23733-1)
describe automated detection for systematic recordings and manual
fallback for some first clicks. In the latter section 60 of 25,163
marks fall inside a 50 ms guard. All 60 are more than 1 ns from a
48 kHz tick. With a 1 µs tolerance, 57 still are. This cannot label
a row as manual. The clock grid alone cannot identify a recorder.

Two [Project CETI examples](../../SOURCES.md#s5320d-ceti-click-detector-examples)
suggest why a gap could arise. One checks a
[50 ms noise window](https://github.com/Project-CETI/click-detector/blob/5fe1e821a10ead4f1c4832bbeca6ea2704137279/Run_Detector.m#L41-L50)
and keeps at most [60 candidate peaks](https://github.com/Project-CETI/click-detector/blob/5fe1e821a10ead4f1c4832bbeca6ea2704137279/EL_click_Detector_ROC2.m#L28-L51).
Another defaults to a [42 ms guard](plan.md) and
[30 candidates](https://github.com/Project-CETI/Sperm_whale_click_presence_detector/blob/9c1c425862439d5701376819689cef657a240220/Functions/Transient_selection.m#L4-L37).
Assuming one stream and at most one unchanged arrival per candidate,
30 is too few. Of 5,791 occupied systematic ten-second blocks, 196
across 98 files have more than 30 marks. The maximum is 39. Keeping
sheets separate still gives 193 such blocks. The shortest spacing
is 25.083 ms, compatible with 25 ms peak separation. These checks
cannot establish the software version, configuration or cause.
File cutting or another processing step could also select times.

## Could missed clicks change the alignment decision?

Follow #5232 on 31 March 2015. Measure tag C times from A's
camera origin at 08:54:11 plus the time of click 13 on line 2163
of S19A, minus 10:14:00. Use all 110 C marks from −20 through
+30 s. A boat time x can explain a tag time t if

    |s x − d − t| ≤ 0.010 s,     0.996 ≤ s ≤ 1.004

Count each tag mark at most once. Give the alignment every possible
boat time within **or exactly at** 50 ms of a boundary in addition
to the observed marks. Use one scale s and shift d for the full gap.
No extrapolation to nonlinear clocks, path changes or other missed
detections is justified.

* **Outside fit.** Round the #5232 projections for all 79 outside
  pairs outwards to whole ppm and milliseconds. Even for ±11 ms
  outside, allow −375 to −121 ppm and 97.165 to 97.177 s. Inverting
  each inside mark with ±10 ms tolerance over that entire rectangle
  puts **zero** intervals within 50 ms of a ten-second boundary.
  At 100 ms just one interval could touch.
* **Free shift.** A hypothetical extra hit requires −d/s modulo ten
  within 50 ms plus 0.010/s of t/s modulo ten. Enlarge each arc to
  cover the full scale range. At most five arcs overlap. Even adding
  five to the previous maximum 43 cannot reach 66.
* **Joint bound.** For a tighter check, split the scale range into
  100 ppm slices. For every tag mark and every observed time or
  allowed edge interval, bound the possible shifts by taking extrema
  of s x − t at the corners and adding ±10 ms. Round measured times
  to nanoseconds with 2 ns extra padding. Count overlapping closed
  shift intervals, allowing incompatible scales and even repeated
  votes per tag. This can only inflate the maximum. Include edges
  through 1,100 s. With at least one observed match and every last
  detection below 1,000 s, no eligible time exceeds 1,060 s. With
  no observed match the five-arc bound applies.

For D15_20150331_195623 the joint upper bound was 44. Dividing
slices above 43 into 10 ppm slices reduced the bound to 43.
Scale 0.999710 and shift 97.171 s already give 43 observed matches
using the XML decimals. Thus the maximum is exact under these rules.
Across the other eleven files this method gives an upper bound
of 42, including at most 25 for D15_20150331_165950.

**Independent check.** [inverse.py](inverse.py) reads the openpyxl
decimals, uses integers and works in boat seconds. It bounds
h = d/s in x − (t ± 0.010)/s. Within a scale slice the extreme
values occur at endpoints. Merge all intervals for each tag mark
before counting overlapping intervals of h. The scale now multiplies
short tag times through its reciprocal. Start with 1,000 ppm slices
and split any above 43 by ten, down to 1 ppm if needed. The result
again gives exactly 43 for 195623. For the other eleven files it
tightens the upper bound to **29** and for 165950 to **21**.
These are [upper limits](inverse.txt), with no claim that a single
clock attains them. All results concern timing alone.

## Replay and credit

Use Python 3.12, openpyxl 3.1.5 and NumPy 2.3.5. Set D to a local
directory with the three pinned files. Run from the repository root.

```sh
E=experiments/click-windows
set -- "$D/IPI_dataset.xlsx" "$D/dswp-2014-2016-retagged-maor-2025.csv" "$D/clall.txt"
python3 -IB "$E/test_windows.py"
python3 -IB "$E/windows.py" "$1" | diff -u "$E/windows.txt" -
python3 -IB "$E/xml_check.py" "$1" | diff -u "$E/xml_check.txt" -
python3 -IB "$E/rescue.py" "$@" | diff -u "$E/rescue.txt" -
python3 -IB "$E/inverse.py" "$@" | diff -u "$E/inverse.txt" -
```

[windows.py](windows.py) reads cell values, including four first-click
decimal strings omitted in the initial local pass. [xml_check.py](xml_check.py)
uses the underlying XML decimals and a separate search of sorted
phases. Both methods give the same internal totals and control sums.
[Synthetic tests](test_windows.py) caught an equality counter that
missed the lower edge at 9.950 s. The fix leaves observed counts
unchanged. [rescue.py](rescue.py) recomputes the relaxed bounds.

* [S120](../../SOURCES.md#s120-dominica-pulse-intervals), Mevorach
  et al., [workbook](https://github.com/Project-CETI/Predicting-Mesoscale-Movements-of-Sperm-Whale-Units-in-the-Caribbean-Through-Social-Dynamics/blob/547f93d41a4d0c8fc4fa2dc1bd36a9dd1d3aef0c/IPI_dataset.xlsx).
  Gero and Mevorach collected observations. Use arrival times,
  dates, years and protocols, with no unit inferred from a sheet.
  Drop the seven overlapping names for one check per
  [#772](https://github.com/DenisSergeevitch/whales2human/pull/772).
  Exclude CETI23-171 from date means because it spans dates.
* [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero,
  Paradise and Diamant, [retagged table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
  Count the header as line 1. Use TsTo and the first twelve intervals
  solely for the time origin.
* [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales),
  Marques and the contributing tag teams, [supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/tree/f35af43d1978877a95bf832dc5c2b2725512b377).
  Use sss for sw15_090c. Credit the Dominica Sperm Whale Project for
  field work. Separate terms are unclear. No source files distributed.

The next test needs native audio. Reprocess overlapping cuts and see
whether the same pulse reappears away from a window edge. Before
assigning any voice, check direct paths and echoes as in the
[caller guide](../../theories/current/click-maker.md).
