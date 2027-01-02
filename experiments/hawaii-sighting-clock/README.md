# T-1539 · Recheck the clock of three HICEAS group sightings

[Result and per-encounter limits](../../theories/current/hawaii-sighting-clock.md) · [Plan](plan.md) · [S08](../../SOURCES.md#s08-hawaiian-array) · @Anatolt with OpenAI Codex, 2027-01-01

## Replay

From the repository root with Python 3.11+ and openpyxl 3.1.5, using a
directory outside the checkout. The first run downloads the public workbook,
two ship logs and the first 42 bytes of 401 FLAC files. Reuse the same
directory offline. Interrupted requests can resume by rerunning the command.

```sh
D=$(mktemp -d)
python3 -m venv "$D/env"
"$D/env/bin/python" -m pip install openpyxl==3.1.5
"$D/env/bin/python" -I experiments/hawaii-sighting-clock/audit.py "$D"
```

[Inputs and SHA-256 checks](inputs.py) pin the workbook, the GPS logs,
the [#55 manifest](../pacific-arrival.sha256), three T-1539 tables and
the concatenation of the 42-byte headers sorted by file stem. These checks
cover the metadata used here. We did not download complete recordings,
decode samples, identify callers or repeat coda detection.

## Expected counts

[The audit](audit.py) converts ship local time to UTC (+10 hours on all three
dates), adds the filename fraction to each endpoint on its own file clock,
and checks the [planned windows](plan.md#before-counting). Each cell gives
**all / screened** candidate rows. The screen requires likely ≥0.5 and no
endfire flag. It looks ahead and could bias a forecast.

| Detection | Rows under key | In detection | With 60 s either side | Also fits #55 files | Visual time in full window |
| --- | ---: | ---: | ---: | ---: | ---: |
| 53 | 232 / 42 | 232 / 42 | 232 / 42 | 7 / 0 | 0 / 0 |
| 291 | 392 / 122 | 348 / 89 | 317 / 73 | 0 / 0 | 0 / 0 |
| 420 | 1 / 0 | 1 / 0 | 1 / 0 | 0 / 0 | 0 / 0 |
| Total | 625 / 164 | 581 / 131 | 550 / 115 | 7 / 0 | 0 / 0 |

All 625 rows map to files. The September key includes another detection,
so 44 rows fall outside the specified time bounds. The 550 buffered rows
represent three reused field encounters. No inference treats them as
independent observations.

All 401 headers give six channels at 500 kHz. The final July file starts at
05:26:21.568, 0.568 s past the array row's printed end, and lasts 56.864512 s.
It fails the planned metadata check. The remaining 116, 270 and 14 files
make 2, 13 and 2 spans. Each date includes all five [Pacific arrival](../../theories/current/pacific-arrival.md)
files.

**Post hoc sensitivity.** Some consecutive filename times are 60.001 s
apart. Such a boundary need not mean lost samples. Bridging gaps of up to
1 ms raises September coverage from 317 to 348 rows (73 to 89 screened).
Even dropping the coverage requirement entirely gives zero nearby candidates
among all 581 in the linked detections. No planned count changed.

## Independent check

A second calculation read the raw workbook XML, used integer microseconds
and checked consecutive file edges for each window. It agreed on the counts
and distances. The decisive comparison also works without parsing FLAC.

| Cruise | Odontocete sheet row | Visual sheet row | GPS fixes relative to visual time | Closest catalogue start–end (s) | Filename fraction (s) |
| --- | ---: | ---: | ---: | --- | ---: |
| 1706 | 30 | 18 | −2, +9 s | 13830.0089–13830.9744 | .568 |
| 1706 | 143 | 80 | −7, +4 s | 73815.5745–73816.1230 | .615 |
| 1705 | 131 | 80 | −4, +6 s | 9132.1839–9133.1489 | .428 |

Take columns B and C of each detection row as UTC bounds. Add B minus A
to visual columns A and B combined. This gives 13,500, 74,100 and 8,700 s
after UTC midnight. In [the catalogue](../hawaii-codas.csv), take the
[specified keys](plan.md#fixed-sample) and compare the intervals to those
points. Even granting a whole second for the omitted filename fractions,
no row within the detection is within 120 s. For the closest September end,
74,100 − (73,816.1230 + 0.615) = 283.262 s.

## Data credit and access

NOAA Pacific Islands Fisheries Science Center (2022), HICEAS 2017 towed
array data edited and annotated for DCLDE Oʻahu, NOAA NCEI,
[10.25921/e12p-gj65](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ncei.pad%3ADCLDE_2022_Raw_Data),
accessed 2027-01-01. The [workshop archive](https://www.soest.hawaii.edu/ore/dclde/dataset/)
provides [public access without login](https://www.soest.hawaii.edu/ore/dclde/google-cloud-tools/).
Follow NOAA's citation and use constraints. No source files or positions are
redistributed. @vezmenov selected the groups in [#55](../pacific-arrival-plan.md).
@yesetsissenov produced the [candidate, minute and encounter tables](../hawaii-codas-card.md)
in #1539, table version 1.1 with the v1.3 documentation from #1764. This
audit adds the time comparison and nominal coverage calculation.
