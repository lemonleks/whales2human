# Recover the source of the near-field example

31 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

Exploratory follow-up. We already know a match. Our archive search for [#5223](https://github.com/DenisSergeevitch/whales2human/pull/5223) tested exact waveform reuse in the released [near-field example](https://github.com/Project-CETI/Coda-detector/blob/9974e04c0ababe93086583cfce512c27beac28d9/Data/Near-field/Near_field_audioclip.flac). We compared 25 ms PCM16 blocks at 100 ms intervals against all frame positions in 22 available S04 recordings, requiring ≥16 distinct sample values per block. All 300 blocks and the complete 1,800,001-sample recording matched in sw140b_Coda_26 at zero-based frame 9,359,999. We extended the same search to the other eight S04 files. T-2586 had already warned of a possible overlap. This extension and the audit below are post hoc. We have seen no annotation times for the matched recording in this search.

For reproducibility replace the preliminary block test with a direct whole-file containment search in all 30 S04 FLACs. Pin every input. Require a unique exact match of the unmodified full example in native mono PCM16 at 60 kHz, down to the last sample. Check alternate starts, reversed order and a one-sample mutation. Verify the reported offset with an independent decoder. Report any ambiguity. Count this as reuse even if the direction of copying is unknown.

Open the sheet with the matching stem and pin its hash independently. Read the first sheet only. Check how marks are grouped and whether the group size agrees with the available marks. Count fully and partly contained groups and marks in the located excerpt. Summarize the existing annotations only. A single-sample difference in time origin should not affect membership. Report any instability at the crop boundaries. Check nearby energy maxima independently of annotation grouping using the T-5235 primary per-channel detector at ±2 ms and ±5 ms around each mark. Compare fixed time shifts of −50 and +50 ms with identical matching and require one-to-one assignment. Report all three values irrespective of score. No attribution of direct arrivals or individual identity. No validation or correction of the labels from waveform equality alone.

Use the matched clip to identify potential data reuse in prior analyses and specify a grouping rule for future evaluation. A source match cannot establish a clock reading, caller or response. Keep all third-party sounds and tables outside Git.

## Additional comparison prompted by a count

Before scoring, we counted 44 sheet marks in the located excerpt. T-2584 reports 44 energy peaks and 225 slope peaks in its first 30 s. Equal counts say nothing about whether they are the same marks. Reuse both pickers and the exact 30 s slice in [continuous.py](../blind-clip-edges/continuous.py). Compare peak timing to the existing worksheet with the same ±2 and ±5 ms criteria and two fixed shifts. Then run the published T-2584 group procedure (gaps 150, 250 and 400 ms, at least three peaks, away from the file edges). At ±5 ms count complete groups with both endpoints matched to one worksheet group without reusing a worksheet row. Repeat with time shifts. Use the published 250 ms as the primary grouping rule, keeping all gaps. As a diagnostic, apply the same procedure to the sheet times themselves pooled across groups. This comparison is exploratory and uses one recording. It cannot validate group labels or test generalization to other encounters.

## What can a single pooled gap recover?

The first check found 44 energy-to-mark matches within 5 ms and zero
endpoint matches at 250 ms, including for pooled annotations. This
motivates a further post hoc diagnostic. Give the algorithm the 44
annotated marks in chronological order. Ignore the minimum count and
file-edge rules so the gap rule has every advantage. For each worksheet
row ask whether any threshold could recover precisely its members as
one pooled cluster. A foreign mark among its members rules it out. For
a contiguous block the threshold must be at least the largest internal
gap and strictly smaller than either adjoining external gap. Sweep the
intervals, with starts included and stops excluded, to get an in-sample
ceiling for exact rows with one common threshold. Count invalid,
interleaved and individually possible rows separately. A ceiling is
diagnostic and is not an estimate of performance on fresh material.
