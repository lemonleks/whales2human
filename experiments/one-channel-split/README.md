# Replay the one-channel split ranking

[T-5291](../../theories/current/one-channel-split.md) · [Plan and numerical audit](plan.md) · [PR](https://github.com/DenisSergeevitch/whales2human/pull/5291)

## Recount without downloading audio

From the repository root with Python 3.12 and assertions enabled run

```sh
python3 -IB experiments/one-channel-split/check.py
```

[Windows](windows.tsv) are the supplied benchmark. Each row, starting
from 1 after the header, matches the same ID in [ranks](ranks.tsv).
Times and delays use µs from sample zero and positive lag means
channel 0 is later than channel 5. The program rebuilds the reference
groups, checks eligibility, and counts all winners, top-ten hits,
median ranks and pair agreement. The two tuples on file, reference
and block lines are Pacific followed by acoustic.

Expect 3 vs 9 exact and 14 vs 22 top ten on the 27 windows of 19 July,
then 1 vs 1 and 2 vs 6 on the seven of 16 July. Requiring a unique
acoustic win gives 9 and 0 respectively.

Each method cell gives the chosen split, the best rank occupied by
the target, and how many candidates share that target score,
including itself. A and B have no persistent identity. `-` means no
target or unavailable check. `profile` uses autocorrelation,
`plusPacific` and `plusSmooth` average ranks with a timing rule,
`lowBand` uses the full acoustic method over 2–8 kHz. `contrast`
is the best mean of the three raw acoustic contrasts rounded to six
decimals. `strict14` and `ungated14` are second-pair assignments.
[Ties](ties.tsv) records all changed ranks or tie sizes between
the first float calculation and the exact rank arithmetic.

## Recompute from recorded pressure

Put the 13 original files in [inputs.sha256](inputs.sha256) in
one directory. Original data retain their archive terms. This
contribution contains only derived times, delays, scores and code.

* [S08](../../SOURCES.md#s08-hawaiian-array). NOAA Pacific Islands
  Fisheries Science Center, [HICEAS 2017, DCLDE 2022 release](https://doi.org/10.25921/e12p-gj65),
  [workshop and attribution](https://www.soest.hawaii.edu/ore/dclde/dataset/).
  Use the 12 FLAC objects at
  `https://storage.googleapis.com/noaa-pifsc-bioacoustic/NNNN_FLAC/FILENAME`,
  replacing NNNN with the first four digits of each listed filename.
  [Example on 16 July](https://storage.googleapis.com/noaa-pifsc-bioacoustic/1706_FLAC/1706_20170716_044821_568.flac).
  The [workbook](https://storage.googleapis.com/noaa-pifsc-bioacoustic/metadata/DCLDE2020%20DetectionData.xlsx)
  is context only, SHA-256 `ab8d868a0ba0c9f9485bf46f5d6c12d98cfba4ef405680c3b5ecbb4c6e43895c`.
* [S02](../../SOURCES.md#s02-pacific-codas). [Hersh, Gero, Rendell,
  Cantor, Weilgart and colleagues](https://doi.org/10.1073/pnas.2201692119)
  and the Pacific field and archive teams. Save the original
  [version 2 table](https://osf.io/download/9hwmj/?version=2) as
  `pacific_coda_data.csv`. The timing bank omits the coarse-clock
  period noted in [#3399](https://github.com/DenisSergeevitch/whales2human/pull/3399).

Use Python 3.12.16, NumPy 2.3.5, SciPy 1.18.1 and SoundFile 0.14.0.
From the root replace the directory below with your input directory.

```sh
python3 -IB experiments/one-channel-split/rebuild.py /data/split
```

[Rebuild](rebuild.py) checks all hashes before scoring, refits the
timing bank, reads the 500 kHz recordings, measures waveform features
and the 1–4 check, then tests all 91 result rows. Expect the two
co-leaders BABBAABB and ABBABBAA with equal rank sums of 442 at
25,718,812 µs and `All 91 rows match`. No network access is required
once the files are local.

The remeasurement starts at the given channel-5 times. It does not
regenerate the original multi-channel detector, earlier coverage
survey or the supplied channel 0 minus 5 delays. Those are selection
inputs. The single-channel score, timing comparisons and receiver
1–4 checks can all be recomputed without using a reference delay
as a feature.
