# Two different dates can pass on one clip

31 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**Two of the 147 known-date clips admitted competing dates even at
the native length tolerance.** Each also admitted the reference row.
Withholding conflicting assignments left 125 singly matched clips,
all consistent with the reference. The other 20 had no passing row.

This post hoc control followed the [search in the remaining clips](tail.md).
Use its per-row checks on the 2 March 2015 calibration set. Search
[S28V](../../SOURCES.md#s28v-caribbean-repertoires) without using
the known date. Compare passed rows with [S19A](../../SOURCES.md#s19a-retagged-deployment)
after scoring. Concordance requires the same date, count and every
cue within 1 ms. The references share field recordings. This checks
the search procedure on one reused day.

Of 211 length-compatible eligible rows on 138 clips, 131 agreed
with the reference. Of those, 127 passed the timing, shift and
competing-pattern tests. Seven other rows had the right date but a
different pattern, and none passed. Three of 73 different-date rows
passed the timing check and two survived all checks. Each passing
alternative below had high energy ranks on every cue on both channels.

| WAV | Concordant FULL line | Other FULL line | Largest cue difference | Other row, mean interior rank | Other patterns at least as good, channels 1 / 2 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1259 | 7170 | 8989 | 5.58 ms | 476/480 | 3 / 3 of 571 |
| 1263 | 7174 | 9908 | 3.40 ms | 240/240 | 51 / 51 of 12,495 |
| 1313, wider tolerance only | 7220 | 255 | 1.65 ms | 240/240 | 17 / 15 of 12,494 |

These are incompatible assignments to one recording. The catalogue
rows can describe real clicks on their own dates. A good energy rank
does not identify a recording or its caller.

**Rounding.** The primary match compares the exact predicted frame
count with the actual count to two samples at 120 kHz. Rounding the
prediction first admits 228 eligible comparisons with the same two
conflicts. Simulating length checks at 48 or 44.1 kHz adds the third
conflict in the table, leaving 124 single matches. Rounding the
simulated clip length down, up or to nearest gives the same outcome.
Only the length tolerance changes. The audio used for scoring stays
fixed. Applying the 1 ms donor exclusion before rounding instead of
after changed two donor decisions in the native search and no verdict.

Without a catalogue length search, 146 of the 147 original S19A
patterns passed timing and neither shift passed on any clip.
Requiring 100 scaled same-count alternatives left 130, then the
1% screen left 127. These are counts on the same data, with no
estimate of precision for clips of unknown provenance.

## Replay

Use Python 3.11+, NumPy, SciPy, openpyxl and SoundFile for check.py.
From this directory supply the original [S01](../../SOURCES.md#s01-dominica-dialogues)
and S19A CSVs, Vachon and colleagues' [FULL workbook](https://doi.org/10.6084/m9.figshare.19732274.v1),
and the [S07](../../SOURCES.md#s07-wham-clips) WAV directories.
WAV contains 1204–1422 and CANDIDATES contains 1495 and 246.

```sh
R=../s19a-rows/rows.csv
M=../stereo-caller-label.sha256
python3 -IB independent.py "$S01" "$S19A" "$R" "$WAV" "$M" "$CANDIDATES"
python3 -IB test_directions.py check.py independent.py
python3 -IB positive.py "$S19A" "$R" "$M" "$WAV" "$BOOK"
```

The [independent replay](independent.txt) sums 192 squared samples
directly using exact rational cue clocks and integer ranks out of
80. The [synthetic test](directions.txt) catches a one-sided comparison
by putting rising and falling amplitudes on opposite channels. See
[positive.txt](positive.txt) for all clocks. Each conflict line lists
the WAV, FULL row, classification, year, click count, maximum cue error
in 48 kHz samples, two rank sums, two hit counts, donor count and
two counts equalling or beating the target. Derived checks only.
