# T02 · Does a neighboring hydrophone confirm the predicted arrival time?

@GusevV1987 with Codex. A measurement check for the
[Hawaii timing comparison](../theories/current/hawaii-pace.md)
and [the four-pulse search](../theories/current/pacific-arrival.md).
We predict an arrival on a withheld microphone before reading its
waveform for the test. There is no listener outcome here. A source
has to be distinguishable before we can identify a response.

## Why this channel?

[PR 74](https://github.com/DenisSergeevitch/whales2human/pull/74)
found no eligible pairs in three July minutes. Geometry checks
removed 9, 38 and 44 matches after rival exclusions. Other screens
used different criteria, including [PR 55](https://github.com/DenisSergeevitch/whales2human/pull/55)
and [PR 311](https://github.com/DenisSergeevitch/whales2human/pull/311).
In July, phones 1, 2, 3 occupy nominal positions with 0.98 m and
1.00 m between successive phones. A wave arriving along a locally
straight line should normally take about as long to go from 2 to
3 as from 1 to 2. What if the matching peak appears at nearly
the same time on 2 and 3 instead?

## What we already saw

Only the two pilot minutes in the manifest have been analyzed by us
for this question. On the October pilot the two middle arrival
times interpolated well from the outer sensors in 790/790 selected
cases. In July our predicted order swap got 0 of 119 right. Channels
2 and 3 instead matched within 10 µs on 112/119. These pulses
were selected using channel 3. A quiet-signal filter trained on
30 seconds explained 7.3% and 9.7% of later quiet energy on 3
from 2 in two frequency bands, below our prior 10% bar. That
test failed. No claim of a wiring or clock fault.

We changed the design to **withhold 3** from selection and group
peaks in 250 ms bins. On the same July pilot the near-zero and
spacing windows now get 98 and 7 of 189. In October they get
0 and 219 of 222. Neither pilot counts toward the outcome.

## S08 and frozen files

NOAA Pacific Islands Fisheries Science Center, 2017 HICEAS towed
arrays, [DCLDE Oʻahu 2022 release](https://doi.org/10.25921/e12p-gj65),
[description](https://www.soest.hawaii.edu/ore/dclde/dataset/) and
[source record](../SOURCES.md#s08-hawaiian-array). Use original
versions per [manifest](hawaii-center.tsv). Filenames give UTC starts.
The last five columns are along-array distances in metres relative
to phone 1, using the array row of the [survey workbook](https://storage.googleapis.com/noaa-pifsc-bioacoustic/metadata/DCLDE2020%20DetectionData.xlsx).
Workbook SHA-256 `ab8d868a0ba0c9f9485bf46f5d6c12d98cfba4ef405680c3b5ecbb4c6e43895c`.
Respect NOAA attribution and limitations. No redistribution of field data.

- Pilot files are the first July and October minutes in the #74 manifest.
- Primary group **july** uses the two following #74 July minutes,
  plus the files with midpoints nearest one quarter, half and three
  quarters of 1706 detections 35 and 39. These are the longest
  code-46 detections on July 14 and 15. Use only whole files inside.
- Comparison **later** uses a different first cluster on the same
  ship. Use the middle minute by the same midpoint rule for 1706
  detections 58, 60 and 79. **september** uses 271 and 291, and
  **october** uses 1705 detections 246 and 264.
- Equipment checks **early** and **return** take the middle fully
  covered file by ordinal UTC time (later on a tie) for the same
  named Iiwi/Pueo pair on July 11–13 and August 27–28. These do
  not require any whale label. Report separately.

All 20 further files are unscored by us on this test. We saw dates,
metadata, file lists and other authors’ outcomes. Earlier studies
overlap the encounters and the two additional #74 minutes. This is
not an unseen population. A detection code does not identify each
pulse. Treat the UTC date as a group, including shared hardware.

## Predictions and failure

Use the [frozen scorer](hawaii_center.py), channels numbered from one.
Start with 1, 2, 4, 6 only. Match 3–20 kHz transients without
requiring any rhythm or species. Keep the strongest qualifying
pulse on 1 per 250 ms bin. Write m for the delay from phone 1 to
2 and b from 4 to 6. The two short lags and the long lag must have
coherent signs and approximate slopes. Require |m| ≥250 µs.

Predict the pulse on 3 within 80 µs of its time on 2. The competitor
uses m multiplied by the ratio of successive spacings. On 5 predict
the interpolation of b. Search each withheld sensor ±1.8 ms,
without preferring any window. Failed matches and other lags count
in the denominator. Shift one target channel at a time by ±50 ms.
Do not move a time, label a missing click silent, replace a file or
alter an input based on the result.

Require two primary dates with ≥25 anchors each, including at least
one of July 14 and 15. Use all qualifying dates with equal weight.
Otherwise the July result is inconclusive. Require the fraction
near zero on phone 3 to beat the spacing prediction by ≥30 percentage
points on average and win on each qualifying date. Require ≥60%
interpolation hits on 5 on each such date and less than 5% shifted matches
to either window for every sensor and shift, date-equal. A miss
with support retires this July rule. Report all files, date
omissions and sparse dates. To describe a difference from the
later arrangement require two qualifying **later** dates too, the
opposite ≥30-point advantage, and the same controls. Do not pool
other groups to rescue a miss. Correlated noise, overlapping
pulses, propagation paths and channel response remain alternatives.
This test cannot correct the header or assign animals.
