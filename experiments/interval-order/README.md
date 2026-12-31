# Which outside interval is longer?

[Result](../../theories/failed/interval-order.md) · [Plan before scoring](https://github.com/Serouce/whales2human/blob/b8fa753d394d00bdece2d299c13cedbf8aee6608/experiments/interval-order/plan.md) · [Implementation before matching](https://github.com/Serouce/whales2human/tree/c8d3aefb1b09743e6682b16fb1057a97fdac293a/experiments/interval-order)

Match five regular marks across two recorders at Blake. On each
recorder measure the interval just before and just after those
marks. Transfer only the order of the two durations. Can that beat
extrapolating from the four spacings already on the target?
[Plan](plan.md) gives all thresholds, matching, controls and date
tests. We use complete excerpts. This is a check on acoustic timing,
with no animal labels or inference about a listener.

## Replay the scores

Run from the repository root with Python and NumPy. Keep assertions on.

```sh
python -I experiments/interval-order/score.py
python -I experiments/interval-order/score.py --days
python -I experiments/interval-order/split.py
```

* [flow.csv](flow.csv) counts marks, sequences, targets, candidate
  and unique links and retained cases for **every** pair. `timed`
  requires all five marks. `complete` adds both sides on both recorders.
  `rival` counts timed cases with a qualifying wrong day even if
  a side is missing. `both` requires all six outside measurements.
* [cases.csv](cases.csv) contains the 279 timed cases before
  checking outside lengths. Read a, b and f as target, simultaneous
  and wrong day. Each block contains view ID, five times p,a,m,b,n
  measured from that slice's start, then two positive distances
  in 16 kHz samples. Blank means unavailable. Take the earliest
  eligible m per target separately for each comparison.
* Expect 68 versus 57 points on 82 file pairs and 50 versus 34 on
  57 pairs. Both verdicts are `failed`. The second command prints
  [by-day.csv](by-day.csv) with opportunity counts and points
  grouped by target date. Use [views.csv](views.csv) and the F rows
  of [the earlier roster](../tie-break/views.csv) to recover both
  dates for each control. The third command, added after scoring,
  separates 36 with two close lengths from 46 with one or neither.
  Expect 36 vs 25 and 32 vs 32 against the same trend. The forced
  count is a subset of the first group.

## Rebuild from recordings

Tested with 64-bit Python 3.12.10, NumPy 2.5.3, SciPy 1.18.1 and
libsndfile 1.2.2 on a little-endian system. Use a discoverable
libsndfile or set `SNDFILE_LIB` to its library file. Set
`OPENBLAS_NUM_THREADS` and `MKL_NUM_THREADS` to 1 as in this run.
Use a fresh, writable directory **outside** the repository. Allow
3 GB free and roughly 2.1 GB of downloads for a fresh run.

```sh
python -I experiments/interval-order/test.py
python -I experiments/interval-order/cuts.py ../order-out 5
python -I experiments/interval-order/measure.py ../order-out tails 3
python -I experiments/interval-order/measure.py ../order-out controls 3
python -I experiments/interval-order/match.py ../order-out
python -I experiments/interval-order/verify.py ../order-out
```

1. [test.py](test.py) passes identical, reversed and tied durations
   through the search. It checks missing intervals, boundaries and
   grouping. [cuts.py](cuts.py) verifies [pinned inputs](inputs.sha256)
   relative to `experiments` with LF line endings, rebuilds the
   roster from [coverage](../ble-label-coverage/coverage.csv) and
   reads metadata and seek-aligned FLAC ranges from the public
   [NOAA archive](https://doi.org/10.25921/0ysj-0c90).
   The last number in each parallel command is a worker count.
2. [measure.py](measure.py) decodes the new 380 slices and retrieves
   any missing 181 longer F cuts. Here we reused local headers
   and the earlier F clips. Read sequentially from the selected
   frames with the original header and trim to the listed samples.
   Check the first 42 bytes, then SHA-256 of interleaved signed
   little-endian int32 audio and channel-first little-endian float32
   after scaling by 2^−31. Compare [tails.csv](tails.csv) and
   [controls.csv](controls.csv), including the number of detected
   marks. F must also match [the original hashes](../tie-break/audio.csv).
   The code writes times and local directions to the work directory.
3. [match.py](match.py) reconstructs and compares all 190 flow
   and 279 case rows with the committed tables. [verify.py](verify.py)
   separately enumerates cone marks and uses sorted first spacings
   instead of a spatial index to retrieve controls. It compares each
   cell and recounts the points from the measured marks. Expect
   `All cases and flows agree 279` and the two scores above. The
   detector and inputs are shared. There is no manual event selection.
   A mismatch needs investigation. Keep original receipts unchanged.

## Recordings and credit

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) ·
University of New Hampshire and JASCO Applied Sciences (2020),
Jennifer Miksis-Olds and the ADEON team,
[ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90),
NOAA NCEI. Follow [archive access and citation terms](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ncei.pad%3AADEON_Raw_Data).
Only derived tables and code here. The 190 pairs use new 18 s cuts
from AMAR384 and AMAR705 on 15 dates in 2019. The F controls reuse
the first 180 s of 181 AMAR705 files on 34 dates in 2020.

Credit @lemonleks for inventory, @abarsegov for
[lander](../adeon/lander.py), @eugeneasib for [coverage](../ble-label-coverage/README.md),
@wargoblin for overlap work and @vivogf for the
[delay comparison](https://github.com/DenisSergeevitch/whales2human/pull/4968#issuecomment-8187353673).
Adapted the search and second enumeration from [#5142](https://github.com/DenisSergeevitch/whales2human/pull/5142),
with [#4624 audio and timing](../across-the-gap/README.md)
and [#5099 wrong days](../tie-break/plan.md).
@Serouce is accountable. OpenAI Codex designed this test, wrote and ran
the code, checked the receipts and reconstructed the counts separately.
