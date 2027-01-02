# Is the search log complete over this target?

[T-5528](https://github.com/DenisSergeevitch/whales2human/pull/5528) · @storozhukkk with OpenAI Codex · 1 January 2027 UTC · [plan](audio-coverage-plan.md) · [source](audio_coverage.py) · [tests](test_audio_coverage.py)

[Audio overlap](audio-overlap.md) finds shared seconds. What if an export lost the only row that touched the target? For encounter 6 of [#5023](https://github.com/DenisSergeevitch/whales2human/pull/5023), deleting one planned minute leaves ten other searches on that stream. A producer's inventory for that day catches the loss. Without an inventory the remaining rows cannot settle the question.

This optional check covers **target windows and search logs**. It leaves the original tables, exclusion rules and [#5485](https://github.com/DenisSergeevitch/whales2human/pull/5485) untouched. It works offline on Python 3.11+ with the standard library.

## Run it

Use the [T-5295 CSV columns](audio-overlap.md#use-it-before-you-score) for the reference and received logs (`used.csv` format) and the windows. Run from the repository root.

```sh
# A reviewer with only the received log can still identify positive overlaps.
python3 -IB tools/audio_coverage.py check received.csv windows.csv

# The producer runs this on the original log, before transfer or filtering.
python3 -IB tools/audio_coverage.py freeze reference.csv periods.csv manifest.csv

# The reviewer obtains that manifest separately and checks the received export.
python3 -IB tools/audio_coverage.py check received.csv windows.csv --manifest manifest.csv
```

Only the producer can tell whether logging was active and complete. Declare a period only when **every search that could intersect it** was logged, including searches that began earlier. Give a source such as an immutable export ID with a record of logger uptime. A gap in the recorder and a gap in logging are different. Split windows at recording pauses. Omit periods of uncertain logging. A period with zero searches can be declared complete if there is independent evidence for it.

Example `periods.csv` for a producer with a documented two-minute outage:

```csv
stream,start,end,purpose,source,coverage_status,clock_s
A,2018-06-04T15:00:00Z,2018-06-04T15:12:00Z,search,run-42,complete,0
A,2018-06-04T15:14:00Z,2018-06-04T16:00:00Z,search,run-42,complete,0
```

Use one logging scope per run and the same canonical stream IDs throughout. Resolve aliases first and abstain if a mapping is uncertain. Use exact lowercase `target` and `search`.

Before relying on `covered_no_match`, check the two diagnostics at the end of the report.

- `Not counted as searches` lists the number of received rows for each other purpose. If a producer uses `scan` for a search, confirm its meaning and normalize the label before freezing and checking the export.
- `Declared complete, no search logged` lists each declared stream with no `search` row anywhere in the received log. Check for differences such as `WAT_BP_02` versus `wat_bp_02`. A genuinely quiet stream can also appear here.

These messages leave the classification unchanged. Supply the listed headers only. Optional `clock_s` defaults to zero. Use decimal seconds since 1970 or zoned ISO timestamps as above, with at most six fractional digits. Both search times may be blank. A declaration needs both times and `coverage_status=complete`. Invalid input exits 2. A successful report exits 0 even with gaps. The producer command creates a new file and refuses to overwrite it.

Treat the manifest as sensitive metadata. Keep an independent, trusted copy. Rebuilding it from a damaged file can reproduce the damage perfectly. A digest verifies agreement with the reference. It cannot authenticate the producer, find omissions already in that reference or prove that the target roster is complete.

## Read the output

Each line gives the encounter, date, state and reasons. Totals count encounters once, and dates separately within each state. Dates may appear in more than one group.

| State | Meaning, in decision order |
| --- | --- |
| `overlap` | A received search and target piece on the same stream intersect under every allowed clock shift. Other warnings remain visible. |
| `missing_search_log` | A target piece has neither search rows anywhere on its stream nor verified coverage over any part of the expanded piece. A score row cannot fill this gap. |
| `incomplete` | A target is missing, a search has unknown times, clocks could change the answer, an inventory differs or coverage has a gap. |
| `covered_no_match` | Every target piece has verified coverage, and no received search can intersect it. This is conditional on the declared scope. |

The first state concerns logged intervals, including planned intervals. An overlap can survive damage to other rows. Look for `changed_export` beside it. The last state can describe a verified schedule with no planned searches. Neither establishes actual access, exposure to outcomes, biological independence or silence.

For each declaration, the manifest records the count and SHA-256 of the sorted multiset of potentially intersecting search rows and the declaration itself. It preserves duplicates. Times are integer microseconds. The digest binds the stream, period, clock allowance, purpose, coverage status, source, and each search's times, uncertainty, evidence, endpoint and source. Untimed searches count in every period on their stream. Reordering rows has no effect. A mismatch invalidates that period even if the row count agrees. Changes elsewhere in the same period can therefore cause conservative abstentions.

For half-open intervals compute `m = min(search_end − target_start, target_end − search_start)` and total clock error `e` as the sum of the two bounds. One pair with `m > e` establishes overlap. If `−e < m ≤ e` the pair is uncertain. Exact contact with zero error is disjoint. Apply the same possible-overlap rule to inventory membership. For a verified miss, expand each target by its own error and cover it with the union of verified periods, each shrunk by its own error **before** merging. A single uncovered microsecond suffices to abstain.

## Replay the schedule

This is a retrospective check of [T-5295](audio-overlap.md#example-the-43-encounters-of-5023) by @vectorvp, prompted by [#5187](https://github.com/DenisSergeevitch/whales2human/issues/5187). The [row](https://github.com/DenisSergeevitch/whales2human/pull/5485#issuecomment-8283302847) and [day](https://github.com/DenisSergeevitch/whales2human/pull/5485#issuecomment-8283304747) omissions were known before implementation. Reuse @Against61's four public lists at [6865ec9717](https://github.com/Against61/whales2human/tree/6865ec9717186ed9d120bd69cd487055b3898892/experiments/cross-ocean-postcoda-sinking), @rskvazh's [#3886 anchors](../experiments/postcoda-departures/anchors.csv) and the existing [adapter](audio-overlap/from_5023.py). [Credits](../SOURCES.md#use-log). The [replay](audio-overlap/coverage_5023.py) checks SHA-256 after normalizing line endings on the five inputs and both generated tables. It never reads audio or outcome scores.

```sh
python3 -IB tools/test_audio_coverage.py
git fetch origin refs/pull/5023/head
O=$(mktemp -d)
for f in encounters_roster.csv tier3_candidates.tsv tier3b_candidates.tsv tier3c_files.tsv; do
  git show 6865ec9717186ed9d120bd69cd487055b3898892:experiments/cross-ocean-postcoda-sinking/$f > "$O/$f"
done
python3 -IB tools/audio-overlap/coverage_5023.py "$O"
```

There are 645 window pieces, 1,604 planned searches and 16 prior score rows. The 43 isolated encounters span 41 dates and 14 streams. Each has one target within a UTC day. **Simulate** a complete producer export by freezing the original nominal schedule once on each of the 41 distinct target stream-days. No producer has certified actual access. Start each change from the intact tables.

| Received log | Overlap | Incomplete | Missing search log | Covered no match |
| --- | ---: | ---: | ---: | ---: |
| Original, no manifest | 5 | 38 | 0 | 0 |
| Intact relative to the reference | 5 | 0 | 0 | 38 |
| Drop the search at [line 528](https://github.com/Against61/whales2human/blob/6865ec9717186ed9d120bd69cd487055b3898892/experiments/cross-ocean-postcoda-sinking/tier3b_candidates.tsv#L528) | 4 | 1 | 0 | 38 |
| Keep it but erase both times | 4 | 5 | 0 | 34 |
| Remove all 280 Tier 3C intervals | 3 | 4 | 1 | 35 |
| Keep only the 16 score rows | 0 | 0 | 43 | 0 |
| Withhold the target day separately for each encounter | 0 | 41 | 2 | 0 |

The original hits are 6, 7, 10, 29 and 54. An untimed search affects all five encounters on its stream (1, 2, 3, 4 and 6). Removing Tier 3C leaves 7 without search rows and affects coverage for 10, 16, 27 and 30. Encounter 29 still has a 46.266 s hit from another source.

For the last row, remove all entries intersecting one target's UTC day on its stream, classify just that encounter and restore the original log before the next trial. Under [the supplied-log comparison](https://github.com/DenisSergeevitch/whales2human/pull/5485#issuecomment-8283304747), 41 had no matching row and 2 were unresolved. With the separate inventory, 41 have a damaged day and 2 (8 and 22) have no searches left on their stream. **None of the 43 omissions supports a verified miss.**

A separate count using interval intersections and row identities agreed on the affected encounters. The synthetic tests also enumerate 13,950 two-period coverage cases and 900 search pairs against direct clock shifts. These are deterministic checks on reused inputs. Next, compare a producer's declared periods with independent access records that include retries and extended reads.
