# Do all 219 stereo lengths fit the earlier tag workbook?

31 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**One consecutive block predicts all 219 frame counts.** [T-748](../../theories/current/caller-audio.md)
by @egbred mapped 218 clips to S19A. [Zer0dot](https://github.com/Zer0dot/sperm-whale-coda-labels/blob/f5f7a5ba19589efa341e7a33c80b3a32bff3042c/out/join.csv)
had also proposed a key for the remaining clip, 1390.
[T-1583](../../theories/current/stereo-bands.md) already established its
containment in 1366. We check the earlier assignments using predicted
lengths and relative positions from [S81A](../../SOURCES.md#s81a-april-annotations).

This is a post hoc consistency check. We knew the earlier mappings,
saw the extra single-mark candidate in [S01](../../SOURCES.md#s01-dominica-dialogues)
and selected the [arithmetic](milliseconds.md) on the same 2 March 2015
material. The workbook preserves earlier annotations of this encounter.

- [Without clip order](relink.md), compare all 3,948 keyed S81A entries
  with the 219 files at 120 kHz. Three blank worksheet rows are skipped.
  Of 235 candidate links by frame count, 138 have support from a full
  sample match at the predicted displacement within a REC. There are 73
  matching pairs at 1 ms, 72 at 50 ms. Moving the displacement one frame
  either way gives zero. The two matches involving 1390 cover 120,000
  and 92,777 frames. Reversing that file gives neither. Both comparisons
  use the same second of audio.
- **Using order**, slide the 219 lengths in file-number order against
  every consecutive window of 219 numeric codaNUM2018 keys. Of 3,730
  windows one gives 219 correct lengths. The runner-up gives one.
  Shifting by one slot either way gives 0/218 in the common span.
  The winning block agrees with all 218 T-748 assignments, all 199
  Zer0dot assignments in this block and all 138 overlap links.
  The other 81 placements rely on order and lengths.
- Nine entries in the workbook have zero duration. The proposed key
  for 1390 has one mark and zero duration. Its placement agrees with
  both overlaps. This provides no evidence about the sound's origin,
  a caller or a response. The clip adds no new recording interval.

## Inputs and replay

Run from this directory with the [S07 and S19A inputs](README.md#replay)
and 1204.wav–1422.wav. No workbook, audio, source rows or mapping
redistributed. Checksums are verified before use.

- BOOK is the S81A tag workbook by Shane Gero and the Dominica
  Sperm Whale Project. Use an authorized local copy matching the
  SHA-256 in the script. Read only the AllCodas key, REC, nClicks, Duration and TsTo fields.
- JOIN is [Zer0dot's pinned join.csv](https://github.com/Zer0dot/sperm-whale-coda-labels/blob/f5f7a5ba19589efa341e7a33c80b3a32bff3042c/out/join.csv),
  normalized to LF for hashing. See [S207R](../../SOURCES.md#s207r-artifact-audit)
  for the mapping's scope and caveats. Separate redistribution terms
  for the workbook and mapping are unclear.
- Audio by the DSWP field team, WhAM release by Paradise et al.,
  CC BY 4.0. S19A retagging by Assayag, Gero, Paradise and Diamant.

```sh
python3 -IB source81.py "$BOOK" "$WAV" ../stereo-caller-label.sha256 "$TABLE" "$JOIN" | diff -u source81.txt -
```

[Code](source81.py) · [Expected counts](source81.txt)
