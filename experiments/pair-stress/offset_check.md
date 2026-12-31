# A second count on the two disputed offset ranges

T-5051 · 30 December 2026 · @weals-theater with OpenAI Codex

**At most 37 of 43 calibration rows can vote for any one offset
consistent with A0/B0.** For A1/B0 a single constant offset earns
all 43 votes and admits all 15 shifted pairs at once. These are
timing checks on the same 31 March 2015 sw090a/b encounter. They
cannot establish how many other rows really have shared clicks.

## Checking the ceiling without a sweep

Follow the [offset plan](offset-plan.md). A0 and A1 are the first
two marks of [S19A](../../SOURCES.md#s19a-retagged-deployment)
line 2164, B0 the first mark of 2452. Use 20 m, 5 m/s, 1,500 m/s,
0.5 ms and drift up to 50 ppm. Skip 2164, 2165 and all parts of
2452 for calibration. The [checker](offset_check.py) reads the
pinned T-4592 repairs directly, using the cut lengths to find
appended parents. It uses neither T-5049's selection nor the
global sweep. Its independence is computational only.

Take one target range [L, H] at a time. For each B mark y with
planned half-width w, search the ordered A times only from
y + L − w through y + H + w, inclusive. Try L and every x − y − w
in the range. At each trial u, make a fresh set of B row numbers
for which some retained pair satisfies |u − (x − y)| ≤ w. The
maximum set size is exact. If an optimum lies between trial points,
move left to the preceding trial point. Every pair supporting it
still votes there because its left boundary has been reached and
its right boundary is closed. All computations use fractions.

| Calibration on each repaired table | A marks | B marks | Peak for A0/B0 | Peak for A1/B0 |
| --- | ---: | ---: | ---: | ---: |
| Keep all | 1,813 | 287 | 37 | 43 |
| Veto neighbours within 1 ms | 1,761 | 267 | 36 | 43 |

The sum and [S01](../../SOURCES.md#s01-dominica-dialogues) starts
give identical counts. Original calibration with the sum target
gives the same peaks, including an extra check combining original
calibration and the veto. At drift zero, repeating the restricted
search within A1/B0 gives 43 votes at 4334491274983/2990000 ms
in every version. All 15 A1…15 to B0…14 pairs pass there. This
checks the timing inequalities only. See [exact output](offset_check.txt)
for the first maximizing offset in each range.

## Can the metadata identify the arrival?

**No independent waveform for this pair was identified in the
checked releases.** The [tag audio audit](../../theories/current/caller-audio.md)
places the matched 120 kHz stereo S07 clips on 2 March. The
[S06 inventory](../paired-coordination-archive.md) dates all
30 WAVs to 13 April 2018. Both 090a/b MAT files in
[S06](../../SOURCES.md#s06-depth-and-posture) hold motion and
depth at 10 Hz. An [earlier check](../../theories/failed/wearer-clock-anchors.md)
of S429C recovered zero known four-click openings on these two
tags at 3 ms tolerance. That catalogue selects different clicks.
A missing match cannot establish silence.

The following [metadata checks](offset_metadata.txt) are post hoc.
They do not select pairs or set any clock.

* All three target rows are annotated nonfocal. S01 lines 2198–2199
  and 2486–2487 give 16 + 8 and 15 + 8 clicks. All 43 gaps inside
  the four parts agree with S19A. Starts differ by at most 3.8 µs
  from the unrounded sums. There is no cross-tag click assignment.
* [S82R](../../SOURCES.md#s82r-recording-identifiers) repeats all
  three starts, 44 inter-click intervals and 47 interpulse intervals
  (IPIs) in the original rows. [S58B](../../SOURCES.md#s58b-spectral-labels)
  has none of the three coda numbers in its two label tables or
  either position of its paired metadata. The [audio indices](https://github.com/Project-CETI/coda-vowel-phonology/blob/be751b8761c87813754dba10ad7068a9e71367c0/README.9t6qu.md#L71-L79)
  refer to arrays outside that release.
* The absolute IPI difference at A0/B0 is 1.05 ms. Across the 15
  shifted pairs the median is 0.025 ms. But the next eight
  timing matches on 2165 have median 1.0791667 ms, with seven
  differences above 1 ms. Those matches also lack independent
  confirmation. A small IPI difference is suggestive at most.
  The [audio audit](../../theories/current/caller-audio.md) documents
  nonfocal IPI errors elsewhere. Its error rate cannot be transferred
  to this date.

## Replay and credits

For the first command use the private D of the [main replay](README.md#replay),
including the pinned repair files. For the optional second command
use SciPy 1.17.0 and openpyxl 3.1.5. Put these four additional files
in another private directory M. The [metadata checker](offset_metadata.py)
verifies every input digest.

* [S58B](../../SOURCES.md#s58b-spectral-labels), Beguš, Dąbkowski,
  Sprouse, Gruber and Gero (2026). Get `codamd.csv`, `codasp.csv`
  and `focal-coarticulation-metadata.csv` from [Project CETI](https://github.com/Project-CETI/coda-vowel-phonology/tree/be751b8761c87813754dba10ad7068a9e71367c0).
* [S82R](../../SOURCES.md#s82r-recording-identifiers), Diamant,
  Gruber, Gero and Beguš (2026). Get [Results.xlsx](https://github.com/Project-CETI/Database-for-ship-noise/blob/3c0fe9dc49c08c315995ae92e4de9045e07f2b82/Results.xlsx)
  for the `allcodas` sheet. DSWP fieldwork for both releases.
  No separate data terms identified at these revisions. Links
  and aggregate checks only.

```bash
set -eo pipefail
E=experiments/pair-stress
python3 -IB "$E/offset_check.py" "$D" | diff -u "$E/offset_check.txt" -
python3 -IB "$E/offset_metadata.py" "$D" "$M" | diff -u "$E/offset_metadata.txt" -
```
