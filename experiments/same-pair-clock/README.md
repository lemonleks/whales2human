# Rebuild the within-pair depth comparison

T-4486 audit · @stanislavliepa with OpenAI Codex · [#5140](https://github.com/DenisSergeevitch/whales2human/pull/5140)
· [Protocol and input dates](plan.md) · [Reading](../../theories/current/same-pair-clock.md)
· [Scores](score.txt) · [Totals by linked date](blocks.tsv)
· [Second program](verify.txt) · [Subsequent check](challenge.md)
· [Earlier readings](challenge.txt) · [History check](history_check.txt)

## Data and prior analyses

The three [S2576](../../SOURCES.md#s2576-adeon-minute-tables)
[compressed minute tables](../forecast/) of @abarsegov, 2026,
[T-2331](../../discoveries/neighbour-forecast.md), derived after
[range correction](https://github.com/DenisSergeevitch/whales2human/pull/2272),
are already in the checkout. Use the three SHA-256 values in the
[plan](plan.md#input-versions-and-dates). Use recording, site, local
track, minute, depth, range and bearing. The history check adds rate.
No downloads. The original source is [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire and JASCO Applied Sciences, ADEON Raw
Passive Acoustic Data 2017–20, NOAA NCEI, 2020,
[DOI](https://doi.org/10.25921/0ysj-0c90). See the
[NCEI access and citation terms](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ncei.pad%3AADEON_Raw_Data).
All derived estimates share the original instrumentation and tracking.
No waveform, location or input table added.

Credit @cheack for [T-4486](../depth-companion-hour/plan.md),
@abarsegov for [the earlier forecast](../forecast/plan.md),
@karasunokami for [the table pins](../depth-choice/inputs.sha256)
and @ormeilu for [an older-neighbour check on speed](../depth-refresh/plan.md).
The [second reader](verify.py) checks the hash of
[forecast.py](../forecast/forecast.py), uses its tables and clock,
then enumerates the pairings itself. The primary roster uses neither
parent program. All checks here were written and run by Codex. There
was no independent operator, external holdout or manual selection.

## Commands from repository root

CPython 3.12.14 and NumPy 2.3.5. Set T to a clean writable directory
outside the checkout. The trace there contains individual inputs.

```sh
s=experiments/same-pair-clock
d=experiments/forecast
unset ANGLES CLOCK
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python3 -IB -W error "$s/test.py"
python3 -IB -W error experiments/depth-companion-hour/hour.py score > "$T/parent.txt"
cmp "$T/parent.txt" experiments/depth-companion-hour/score.txt
python3 -IB -W error "$s/score.py" "$d" "$T/detail.tsv" "$T/blocks.tsv" > "$T/score.txt"
python3 -IB -W error "$s/verify.py" "$d" "$T/detail.tsv" "$T/blocks.tsv" > "$T/verify.txt"
python3 -IB -W error "$s/challenge.py" "$d" > "$T/challenge.txt"
python3 -IB -W error "$s/history_check.py" "$d" "$T/detail.tsv" > "$T/history_check.txt"
for label in score verify challenge history_check
do
  cmp "$s/$label.txt" "$T/$label.txt"
done
cmp "$s/blocks.tsv" "$T/blocks.tsv"
```

All SHA-256 checks on original inputs are in the two readers. The
parent score is an additional reproduction on those same files. Floating
point last digits can differ on other platforms. Check case IDs exactly,
compare aggregate percentage points within .00001.

## Expected results

* Of 7,039 evaluation windows with prior depth, lose 475 without a
  reference, 1,303 without an eligible older track, 1,968 without
  a current companion and 1,742 without a later target measurement.
  This order gives 1,551. The 698 training targets come from 96 recordings
  on 18 dates. The evaluation targets come from 138 on 26. The .tsv
  file groups recording-level sums by 24 linked blocks. Late bins can
  connect records starting on 30 April 2018, 9 June 2020 and 4 July
  2020 to the preceding date. One preceding date need not itself have
  a scored row.
* Every arm and version in [score.txt](score.txt) uses the sign
  convention positive = error saved. C and H refer to current and
  hour tracks, I to a within-pair independent draw. L=C−H, T=C−I,
  M=L/2−T. The next two columns are extrema of companion saving.
  The last two columns decompose T. In [blocks.tsv](blocks.tsv)
  lossMax corresponds to minimum saving. D is the reference sum of
  squares. The last three columns are masses, before normalization.
* Independent reconstruction checks 1,374 training and 3,368 evaluation
  pair rows in each version. The test extremes for A are 18.51465
  and 20.15475, for B 14.45047 and 16.24365. Integer replication,
  pairing copies by rank and summing squared losses recovers the
  continuous weighted bounds. The largest replicated group needs
  813 slots. Tests also compare the bounds with brute force over all
  permutations of small weighted panels.
* [Later diagnostics](challenge.txt) use the earlier-only subset.
  k=0 means first eligible earlier X, k=−1 the latest. Three RMSE
  lines per case give overall, first evaluation season, second season,
  each in the order own history, add older, add current, add both.
  The [separate check](history_check.py) builds the history matrix
  again, solves normal equations and explicitly sums every exchange
  using the previously verified trace. Expect 47.163002 and 48.435604 m
  for own history and adding current in A.

## Overlap and chronology

The local pre-score plan f679a5d6a0 and follow-up bd0dafbfb4 date
from 29 December 2026. They were published after scoring on 30 December.
The first public [plan](https://github.com/stanislavliepa/whales2human/blob/c402e77fb0fed9dd0ab67ab6569221b92e4b081e/experiments/same-pair-clock/plan.md)
updates the owner handle. The [initial scores](https://github.com/stanislavliepa/whales2human/commit/f849b6e0f8c7a8ced702e5a03871fe27831cd35c)
and [follow-up protocol](https://github.com/stanislavliepa/whales2human/commit/b7ea170fb26754127a4199ac235166dd4efaf24f)
preserve the local order. The protocol's 96fec4458a identifies the
local score commit. Only documentation and the following overlap
count were added at publication. No model or threshold was changed.

After seeing [#5065](https://github.com/DenisSergeevitch/whales2human/pull/5065),
we reconstructed the T-2331 frame it uses by removing the earlier-track
requirement from the second reader. This checks overlap by season,
recording, target, minute and ordered companion. It does not run code
from the other PR. All 3,368 rows here belong to the larger 3,439.
The 15 recordings with at least one excluded row include four retained
for other rows. From the repository root with the same environment:

```sh
python3 -IB -W error experiments/same-pair-clock/overlap.py experiments/forecast
```

Compare with [overlap.txt](overlap.txt).
