# Confirm a timing choice on both sides

31 December 2026 · @Serouce with OpenAI Codex

[Plan](plan.md) · [Original revision](https://github.com/Serouce/whales2human/blob/fc0708bca1ff6876695597ad3ac3d5595733a5f8/experiments/both-edges/plan.md) ·
[Code before matching](https://github.com/Serouce/whales2human/tree/fb9e65c3058ba35a6e2d4646e04964a49b166c5d/experiments/both-edges) ·
[Result](../../theories/failed/both-edges.md)

## Recount from the small tables

Use Python and NumPy from the repository root with assertions enabled.

```sh
python -I experiments/both-edges/score.py
python -I experiments/both-edges/score.py --days
python -I experiments/both-edges/score.py --diagnostic
```

Both fixed predictions fail their uncertainty checks. Selected lines
from the first command follow.

```text
V retained 30 of 317 9.464 % dates 30 36
N retained 13 of 23 56.522 % dates 6 10
V 95% [ 0.    24.668] delete [ 8.108 11.278] empty draws/deletions 3 0
N 95% [ 0.    90.687] delete [33.333 61.905] empty draws/deletions 174 0
N minus V 95% [-13.235  81.429] delete [23.87  52.441] empty draws/deletions 177 0
V failed
N failed
```

* [views.csv](views.csv) has one row per four-channel cut. V509
  and V679 each use a single recorder at Savannah Deep. P and U
  are the main and supplementary S09 cuts from [#4664](../third-buoy/plan.md).
  T contains the S09 cuts from [#5099](../tie-break/plan.md).
  The last letter in a Norwegian key is the buoy. Rows sharing
  a date are dependent. Start and duration are in seconds.
* [flow.csv](flow.csv) starts from detected marks, then regular
  trains, those with clean intervals, distinct middle times and
  eligible targets. For Norway eligibility includes a simultaneous
  link. Any counts targets with at least one alternative. Pair
  requires two alternatives from different days in V, one plus
  the simultaneous witness in N. Common and both count usable
  sides under the first ordering.
* [cases.csv](cases.csv) gives a row for each choice set and
  ordering, including sets without usable sides. Compare the five
  sample times p,a,m,b,n at 16 kHz and the before and after
  distances for target, one and two. Blank means missing. In
  Norway witness one is simultaneous. The last fields are maximum
  excess over the straight path bound in metres for the pair,
  additional buoy keys with five times separated by slashes,
  and the smallest worst excess over the possible triples.
  No GPS coordinates are required for a vote.
* [score.py](score.py) reports all choices in V. In N each triple
  means simultaneous, wrong day, abstention. Unshifted rules keep
  every single pass of fixed delay. Old breaks ties on either side.
  Confirm keeps an old tie decision only when it matches both
  sides. Both lets two-sided agreement nominate a new winner.
  Reverse swaps the two outside distances on both witnesses
  and repeats the old and confirmation decisions. The retention
  calculations at the end use only additional choices after
  double rejection, with two available sides. The two panels
  share the Savannah date weights in the resampling.
* [by-day.csv](by-day.csv) is the second command's output.
  Left and right identify the first and second witnesses,
  respectively. Each vote column counts decisions in the
  double rejections only. Zero opportunities do not imply silence.
* The third command adds descriptive checks after scoring. It
  compares original and reversed choices, weights contributing
  dates equally and collapses reciprocal views of the same two
  nominal buoy marks. Look for two distinct pairs in four rows.

## Rebuild from recordings

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire and JASCO Applied Sciences (2020),
Jennifer Miksis-Olds and the ADEON team, *ADEON Raw Passive Acoustic
Data*, [NOAA NCEI](https://doi.org/10.25921/0ysj-0c90).
Read [access and citation terms](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ncei.pad%3AADEON_Raw_Data).
Use only the 16 kHz four-channel Savannah recordings. The
[V receipts](v-audio.csv) give SHA-256 of the first 42 FLAC bytes,
decoded interleaved little-endian signed int32 cut, converted wave
and the number of marks.

[S09](../../SOURCES.md#s09-whalesonic), Jörg Rychen and colleagues,
ETH Zürich, *WhaleSonic*, [2026](https://doi.org/10.3929/ethz-b-000722140),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The
[N receipts](n-audio.csv) identify resampled, reordered and scaled
pressure arrays. We read verified local conversions from the parent
studies. Source and original pressure hashes in the roster come
from those studies. A fresh run reads the corresponding HDF5 ranges
and checks the original pressure before conversion. A cut checksum
does not verify all bytes in a long recording.

Use a fresh directory outside Git and the same path throughout.
Tested with Python 3.12.10, NumPy 2.5.3, SciPy 1.18.1 and
libsndfile 1.2.2. Set `SNDFILE_LIB` to its installed shared library
path if needed. Allow around 10 GB of storage after conversion
on a fresh run and substantially more network traffic for HDF5
ranges. We used one BLAS thread. The third command accepts
an optional worker count, default one. Keep a single worker for N.

```sh
python -I experiments/both-edges/roster.py
python -I experiments/both-edges/test.py
python -I experiments/both-edges/measure.py ../edges-out V 3
python -I experiments/both-edges/measure.py ../edges-out N
python -I experiments/both-edges/match.py ../edges-out
python -I experiments/both-edges/verify.py ../edges-out
```

[roster.py](roster.py) checks [input versions](inputs.sha256)
relative to experiments, LF for text, original compressed bytes
for gzip. [test.py](test.py) checks thresholds, selection,
abstention, path limits and date weights. [measure.py](measure.py)
reads or fetches only the required audio and tracks, verifies the
cuts and detects marks. For N it reuses @rskvazh's [#2110](../s09-wideband-rows/README.md)
track table for P and the original offsets and digests for U and T.
An existing verified conversion is accepted as `<view>.npy`
in the output directory and the U and T tracks as `<view>-xyz.npy`.
The audio and positions stay outside the repository.

[match.py](match.py) checks the full flow and comparison tables.
It indexes three relative spacings. [verify.py](verify.py) starts
from the saved detector marks, scans by the preceding spacing,
reconstructs the simultaneous matches and both orderings, recomputes
path margins by interpolation and counts the primary decisions.
It shares detector inputs and tracks with the first calculation.
No manual listening decisions or independent animal labels.

Expect 302 cuts, 2,554 comparison rows, 317 and 30 extra choices
in V, 23 and 13 extra simultaneous choices in N. The 102 overlapping
views with earlier saved detector outputs also matched those local
runs exactly in time and unit direction (57 from #4968, 45 from
#5099). All 121 N conversions matched their published digests.

OpenAI Codex designed and ran the comparison and the separate
recount for @Serouce. The review code shares inputs with the main
implementation. External replication remains open.
