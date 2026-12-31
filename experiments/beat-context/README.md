# Check the next interval outside a matched sequence

[Plan and thresholds](plan.md) · [New file roster](views.csv) ·
[Decoded slice receipts](pcm.sha256) · [Source versions](inputs.sha256)

## Recount without audio

From the repository root, with Python and NumPy and assertions enabled,
run

```sh
python -I experiments/beat-context/score.py
```

This reads the three CSVs here and [#4968](../wrong-day/README.md).
Expect 152 primary comparisons. The outside interval passes 138
simultaneous and 28 different-date witnesses. The constant-delay check
at 22 samples passes 136 and 1. The program should print
`outside timing supported / beats fixed inner screens failed`.
The historical minimum is 75.99281 points without 4 November 2019.

To check a single case by hand, take `id=33` in [links.csv](links.csv)
and the `C` replacement marked `first` or `both` in
[pairs.csv](pairs.csv). Check that `m` is within 64 samples of
both `q` values. The previous intervals on target, simultaneous and
other-day recordings are 8,732, 8,724 and 8,967 samples. Their
differences from the target are 8 and 235. Only the first is within 96.
Neither matches on the right. All times use 16 samples per millisecond.

## Rebuild from the archive

Tested on a little-endian host with Python 3.12.10, NumPy 2.5.3,
SciPy 1.18.1 and libsndfile. When the loader cannot locate libsndfile,
set `SNDFILE_LIB` to its library path. Use the repository revision of
this contribution, including the parent directories. No notebooks,
trained models, private labels or manual choices are needed.

Start with an empty working directory **outside** the checkout, here
`../context-out`. The default first audio command uses HTTP byte ranges
from the NOAA public archive. It downloads 124 new excerpts (1.09 GB)
and 256 parent excerpts (about 2.56 GB) once. Allow extra room for
intermediate files. The retained FLAC metadata and complete frames
serve only for sequential decoding of these cuts. Never seek in a
partial file as if it were the original recording.

```sh
python -I experiments/beat-context/test.py
python -I experiments/beat-context/panel.py ../context-out
python -I experiments/beat-context/run.py ../context-out
python -I experiments/beat-context/crosscheck.py ../context-out
python -I experiments/beat-context/score.py ../context-out
```

If you have the original [#4624 clips](../across-the-gap/README.md),
the commands below read both caches offline. Pass separate paths for
the 124 new and 256 earlier `.clip` files. The same path twice also
works with a combined cache. To fetch only the new files, run
`python -I experiments/beat-context/panel.py ../context-out C`
and use `../context-out/audio` in place of `../context-audio` below.

```sh
python -I experiments/beat-context/panel.py ../context-out ../context-audio ../gap-audio
python -I experiments/beat-context/run.py ../context-out ../context-audio ../gap-audio
python -I experiments/beat-context/crosscheck.py ../context-out ../context-audio ../gap-audio
python -I experiments/beat-context/score.py ../context-out
```

We used range retrieval for the new files, the earlier clip cache for
the separate replacement pool and reprocessed all 380 from sound.
[panel.py](panel.py) checks [source versions](inputs.sha256) with LF
endings, the assignment of files and dates, FLAC headers and decoded
samples. A mismatch stops the replay. Its optional last argument `C`
or `B` processes only the new or the old group. Both are required before
matching. The detector and geometry are shared with the parent studies.

[run.py](run.py) asks which witness trains fall in the allowable
three-dimensional interval box for each set of target marks. It uses
the [#4968 interval bounds](../wrong-day/match.py) and the
[#4624 pulse search](../across-the-gap/probe.py).
[crosscheck.py](crosscheck.py) redetects every file and checks all
retained marks. It builds trains a second way, uses the original
[direct candidate search](../across-the-gap/links.py), computes the
projected time as a weighted sum, checks the waveform by
[direct interpolation](../across-the-gap/check.py), and enumerates
[other-day candidates](../wrong-day/verify.py) against the local
timeline. It verifies the chosen replacements, counts and outside
intervals without importing the new search or its scoring routine.
Expected last line starts `All marks, clocks, pulse decisions,
alternatives and outside intervals agree.`

Expect 1,860 flow rows, 1,651 link rows and 3,312 replacement rows.
Compare the regenerated tables with the checked-in ones, allowing for
line endings.

```sh
python -I -c "from pathlib import Path as P; assert all((P('../context-out')/n).read_text()==(P('experiments/beat-context')/n).read_text() for n in ['pcm.sha256','flow.csv','links.csv','pairs.csv'])"
```

## Reading the tables

* [views.csv](views.csv) gives the evaluation group, `C001`–`C062`
  in chronological order, followed by device 384 or 705. `start` and
  `seconds` are source seconds. For grid time k, use
  `start + (k − origin)/16000` in the named file. `header` is the
  digest of the first 42 FLAC bytes. `panel_day` flags a date shared
  with #4968. The two prior flags mark specific overlaps. The separate
  `B001`–`B128` pool uses [the earlier keys](../wrong-day/views.csv)
  and [digests](../across-the-gap/pcm.sha256).
* [flow.csv](flow.csv) counts files, witness trains, candidate
  and unique links for every target `t` by witness date `wday`,
  including zeros. Unique links split into repeated brackets,
  crowded middles, visible controls and gaps. Matching dates here
  mean only the simultaneous file. We count each witness train
  again for each different target file.
* [links.csv](links.csv) lists every retained visible or gap case
  in the clock-restricted search. `w` is the witness. `P,A,M,B,N`
  are its marks. `p,a,b,n` are the four target flanks. `m` gives an
  ordinary target mark, zero in a gap. `q` is the projected sample.
  For a visible case `sample` equals `m` and `hit` means within
  4 ms. In a gap `sample` is the selected peak, even on a miss, and
  `hit` means the waveform passed. Use the [plan](plan.md) for
  the exact filter, delay and waveform rules.
* [pairs.csv](pairs.csv) joins to the simultaneous row by `id`.
  The uppercase times, `q` and `w` here describe the replacement.
  `bank` indicates the new or prior pool. `offers` counts trains
  matching those four flanks, `timed` also requires the 4 ms window,
  `exact` also requires the same accepted peak for gaps.
  `choice=none` records no replacement, `both` means first and
  nearest coincide. Otherwise there is one row for each choice.
  Never count both rows as two trials. The `left` and `right`
  fields measure outside intervals in target `t`, simultaneous `s`
  and replacement `d`. Zero means no ordinary mark in that range.
  Only sides with all three nonzero can contribute.

## Archive credit

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive).
University of New Hampshire and JASCO Applied Sciences, 2020.
[ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90).
Jennifer Miksis-Olds and the ADEON team, NOAA National Centers for
Environmental Information. Blake Escarpment, 28 October–12 November 2019,
accessed 30 December 2026. [Archive access and citation terms](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ncei.pad%3AADEON_Raw_Data).
Selection reuses @eugeneasib's [#3063](../../theories/current/two-track-minutes.md)
and [#3835](../ble-label-coverage/README.md), @lemonleks' inventory,
@abarsegov's lander, the parent detector, pulse and wrong-day methods,
and [@vivogf's fixed comparison](https://github.com/DenisSergeevitch/whales2human/pull/4968#issuecomment-8187353673).
Only derived timings, counts, input locators and checksums are included.
