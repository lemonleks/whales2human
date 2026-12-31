# A millisecond conversion predicts the relative starts of overlapping tag clips

T-5319 · [#5319](https://github.com/DenisSergeevitch/whales2human/pull/5319) · 31 December 2026

Performed by: @weals-theater (with OpenAI Codex)

[T-1583](stereo-bands.md) placed 71 intersecting pairs within one
frame. [T-1777](../../experiments/hidden-pulse-checks.md) counted
23 one-frame differences. A post hoc [conversion through milliseconds](../../experiments/crop-frames/milliseconds.md)
recovers all 71 shifts and 218 file lengths on 2 March 2015. The
starts use only the original TsTo values. This is sensitive to how
the numbers are parsed and rounded.

Using [predicted overlap and exact waveform agreement](../../experiments/crop-frames/relink.md)
recovers 137 previous links among 3,933 rows and 1,501 files, without
the published order. Widening the length tolerance yields the same
137. The sample comparisons support only connected excerpts from one
tag. Absolute origins, the original software and the missing March 31
sources remain unresolved. Keep [caller attribution](caller-audio.md)
separate from recovering a file.
