# Predicting exact WhAM crop displacements from printed times

31 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**A conversion through milliseconds predicts all 71 known displacements
and all 218 lengths on one 120 kHz recording.** A direct conversion to
frames recovers only 48 displacements. Searching all 1,501 files with
no date, caller or order in the match recovers 137 previously known
row-to-clip links by testing the predicted overlaps sample by sample.
All 137 come from the same tag on 2 March 2015.

Start with the [working calculation](milliseconds.md) and the
[test without file order](relink.md). The arithmetic is a post hoc
reconstruction chosen after comparing 585 variants, some equivalent.
The data cannot identify the original cutter or establish an absolute
clock. An extra or missing frame lasts 8.33 microseconds here.

A [check with the earlier Gero workbook](source81.md) adds the
remaining one-mark clip. All 219 lengths agree in just one of 3,730
consecutive key windows. With the order hidden, 138 of those links
have audio support. These are overlapping views of the same date.

## How we found the correction

The first [plan](plan.md) records our exploration of the 23 errors.
Initially we used file length to correct relative placement. The
millisecond calculation followed this analysis. It does not need
that length. Both checks use the same recordings.

The mismatch counts are a replication. [T-1777](../hidden-pulse-checks.md)
reported the 48, 11 and 12 split. [T-2366](../s07-grid-cue-coverage/README.md)
joined overlapping crops using waveform matches, and
[T-4249](../second-pairing/README.md) checked uniqueness. Here we recover
those relative positions using only printed fields and file lengths,
compare rounding rules and count how many absolute choices remain.

## Using the correction

For the 218 mapped sw061b clips only, read the original CSV fields as
decimal strings. Count stereo frames (one pair of samples per frame).
Use `start_frame(row, frames)` from [align.py](align.py). Equivalently,

```text
nominal = 120000 × (TsTo − 0.5)
L       = 120000 × (Duration + 1)
start   = nominal − 1  if WAV frame count > L
          nominal      otherwise
```

All 218 nominal positions are integers. Compare the unrounded decimal
lengths strictly. Changes of less than a frame can change the comparison.
To locate clip B in clip A, subtract A's start from B's. A positive
difference means B starts later. Use this within a connected set of
overlapping files to identify shared samples, check for repeated windows
or merge overlapping clips. Keep isolated files separate.

The rule was chosen **after seeing the misses**. It uses the finished
file's length and an annotation of the whole coda. It can leak information
from the end of a clip into any attempted prediction from the beginning.
The checks establish relative placement on supplied files. They leave the
original cutter, absolute time, first arrivals and caller identity open.

## What was tested

[T-748](../../theories/current/caller-audio.md) supplies the ordering.
Pair S19A lines 2–219 (header on line 1) by first occurrence of REC,
numerical Whale, then line with files 1204–1422, omitting 1390.
Do this before reading the lengths. A second calculation uses length
alone. Each line has exactly one candidate within 2.5 frames and all 218
links agree. Use the original crop annotations even where later work
revised click labels.

[T-1583](../../theories/current/stereo-bands.md) by @ZabelinK found
the same 71 intersections to within one frame. We tried all seven integer
offsets within three frames of each nominal displacement. Exactly one
offset matched the **entire** shared interval in both channels for each
pair. For the later clip the observed offset minus the nominal was −1
in 11 pairs, zero in 48 and +1 in 12. One frame is 8.33 microseconds.
The correction moves 35 clips earlier. Of these, 21 share audio with
another mapped file and 14 have no such check.

| Placement or control | Exact pairs of 71 |
|---|---:|
| Nominal placement | 48 |
| Corrected placement | 71 |
| Reverse the sign of the correction | 48 |
| Shift the corrected displacement by −1 or +1 frame | 0 each |
| Swap one clip's channels after correction | 0 |
| Reverse the later clip in time at nominal placement | 0 |
| Shift nominal displacement by −24 or +24 frames | 0 each |
| Subtract observed length from floor, ceiling or nearest frame of predicted end | 69, 53, 33 |

All seven REC groups with overlaps improve. Rotating corrections among
clips in time order within each REC gives 37.81 correct on average.
This sums within-group means over every nonzero rotation. Pairs share
files and this comparison gives no probability of a chance result.
See [group counts](align.txt).

**Independent search on the same PCM.** [blind.py](blind.py) indexes
four-frame prefixes, tries them at every whole-frame offset before
reading annotations, and verifies full intersections with at least
16 distinct first-channel levels. This searches for complete overlapping
crops, leaving purely internal partial copies outside scope. At 50 ms it
recovers the 72 pairs reported by [T-83](../waveforms-report.md)
and checked by [T-1011](../s07-join-audit/README.md). Two involve unmapped
1390. That leaves **70** mapped pairs. After seeing this shortfall we
lowered the minimum to 1 ms. One more pair appears. Clip 1382 starts
223,079 frames into 1362 and shares 4,621 frames (38.51 ms). All 71
mapped displacements agree with the rule. See [counts](blind.txt).

**What is identifiable?** Adding a frame to every start still gives 71
matches. Even if each clip can move only −1 or 0 relative to nominal,
only 45 positions in 21 connected groups are fixed by the differences.
Another 92 positions in 46 groups allow either common shift and 81 clips
are isolated. Thus 2^127 binary assignments agree with all pair offsets.
An unknown translation per component remains possible outside this model.

**Rounding sensitivity.** We compared 36 combinations of rounding both
edges, including half-frame phases, binary64, exact arithmetic and times
relative to the REC suffix. Within this initial search the best counts were 48 correct displacements
and 181 of 218 lengths. Rounding Duration to seven decimal places preserves
71 matches under the rule. Perturbing every printed Duration by −50 ns
or +50 ns instead gives only 39 or 67. At least one decision can change
on 35 pairs across these bounds. See [models](edges.py) and
[full scores](edges.txt). No other date has confirmed the rule. These
files cannot verify the 31 March events in
[T-5223](https://github.com/DenisSergeevitch/whales2human/pull/5223).

## Replay

From this directory with Python 3.10+ (tested on 3.12, standard library).
Set TABLE to the unmodified S19A CSV and WAV to the directory containing
the original S07 WAVs. Preserve release bytes, including LF in the
[manifest](../stereo-caller-label.sha256). The scripts verify SHA-256
pins. Compare stdout with the three text files.

```sh
python3 -IB test_align.py
M=../stereo-caller-label.sha256
python3 -IB align.py "$TABLE" "$WAV" "$M"
python3 -IB blind.py "$TABLE" "$WAV" "$M"
python3 -IB edges.py "$TABLE" "$WAV" "$M"
```

Credit to the Dominica Sperm Whale Project field team and both releases.

- [S07](../../SOURCES.md#s07-wham-clips), Paradise et al.,
  [WhAM, CC BY 4.0](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be).
  Stereo PCM16 files 1204.wav–1422.wav. Only derived results here.
- [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero,
  Paradise and Diamant. Use the
  [original CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
  Separate data terms unclear. No rows redistributed.
