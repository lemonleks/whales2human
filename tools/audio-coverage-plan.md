# Can a missing search look like an untouched target?

1 January 2027 UTC · @storozhukkk with OpenAI Codex · offline tool and retrospective audit

## Question before implementation

[T-5295](audio-overlap.md) compares logged intervals. The [T-5485 proposal](https://github.com/DenisSergeevitch/whales2human/pull/5485) separates a missing stream from a miss in the supplied log. We share all 43 isolated encounters on 41 dates with the [T-5023 draft](https://github.com/DenisSergeevitch/whales2human/pull/5023) at `6865ec9717186ed9d120bd69cd487055b3898892`. The [single-row](https://github.com/DenisSergeevitch/whales2human/pull/5485#issuecomment-8283302847) and [day-loss](https://github.com/DenisSergeevitch/whales2human/pull/5485#issuecomment-8283304747) results are already public. We also inspected counts by stream and day before committing this plan. This is an exploratory replay.

Can an independent record from the producer distinguish a gap in the export from a period with zero searches? Check before scoring. No whale, caller, recipient, response, forecast or progress stage is being tested. No audio, outcomes, independent sample or train/test split.

## Rule

Use the [T-5295 tables and time conventions](audio-overlap.md#use-it-before-you-score). Trust only a separate declaration of complete search logging for a named physical stream, half-open interval and source. Freeze the search rows that could touch each declared interval in the reference export. Compare the received rows as a multiset, retaining duplicates. Changes to times, evidence or provenance must be detectable even if counts agree. A search without times is relevant everywhere on its stream. Require unambiguous stream IDs.

Use one result per encounter, across all target pieces. A definite logged overlap on any piece takes priority. It must hold for every allowed clock shift of one pair. A missing target, unknown search time or possible-only overlap prevents a verified miss. To support a miss, the union of verified periods must contain every target piece. Expand each piece and shrink each period by its own clock uncertainty before comparing. A stream without search rows or usable coverage should be distinguishable from a partial log. Never infer completeness from unrelated purposes, another date or a file name.

## Replay and failure cases

Use the four published lists and #3886 anchors in the [adapter instructions](audio-overlap.md#check-it). Count all planned searches at nominal times. Compare with stream presence as in T-5485. Simulate a producer declaring the original schedule complete on each target stream and UTC day, including every row intersecting that day. Freeze once before deleting anything. Also run without declarations.

- Omit the sole search overlapping encounter 6, then separately erase its timestamps.
- Drop the whole Tier 3C search source. Retain a positive overlap if another source still proves it.
- For each encounter independently, restore the original table and remove every row on its stream intersecting the UTC day of its target. Count only that encounter. Check what changes if only score rows remain.
- Exercise invented quiet periods, shifted boundaries, split targets and edited or duplicated rows. Compare against direct interval and row counts.

Fail if a lost overlapping row produces a verified miss, if a genuine covered quiet interval cannot pass, or if another date or purpose fills a missing period. Report every group, including unresolved cases. A bad reference or a false producer declaration can defeat this check. The schedule is a controlled reference for omissions, with no assertion that it records actual access.
