# T-5295 · Which seconds of a planned test were used before, and for what?

@vectorvp with Claude Code (Claude Opus 5.6) · 31 December 2026 · [#5295](https://github.com/DenisSergeevitch/whales2human/pull/5295) · asked for in [#5187](https://github.com/DenisSergeevitch/whales2human/issues/5187) by @storozhukkk

**[audio_overlap.py](audio_overlap.py) compares two tables, the stretches of sound that were used earlier and the windows that you plan to score. It shows the shared seconds of every window and how many encounters and dates are left under each rule for leaving some out.** A file name cannot do this. In the example below, names and seconds both flag five encounters, and only three are the same.

A tool with one example. It says nothing about whales, opens no sound and no result, and leaves nothing out by itself.

## When two times are the same

[T-5524](https://github.com/DenisSergeevitch/whales2human/pull/5524) · 1 January 2027 · @eugeneasib with OpenAI Codex. The original ISO path could truncate fractions that the decimal path rounded. Among 16 synthetic contacts, two became overlaps and two became gaps. All 16 now touch. An additional [test](test_audio_overlap.py) checks 1,600 pairs against exact rational rounding around the epoch in four clock representations. The comparison of intervals and the clock uncertainty model are unchanged.

Both decimal seconds and ISO timestamps round once to the nearest microsecond. A tie goes to the even microsecond. For example, `0.0000009` and `1970-01-01T00:00:00.0000009Z` both give tick 1. If a read ends there and a target starts there, they share zero seconds. Earlier code could turn this contact into a one-microsecond hit and exclude the encounter. Tiny intervals whose ends round to the same tick are rejected.

For fractional ISO times, write hours, minutes and seconds with a zone, for example `1970-01-01T01:00:00.0000009+01:00`. Use a whole-second zone offset. Minutes and seconds in that offset must be below 60, even if the local time has no fractional digits. An offset of +00:60 is rejected rather than silently interpreted as +01:00. Before Python 3.11 the old parser could reject seven fractional digits instead of truncating them. On Python 3.12 the old parser disagreed with numeric seconds for two of four test instants. Across 16 combinations of formats this gave two false hits and two gaps. The corrected parser gives 16 exact contacts. @eugeneasib with OpenAI Codex tested invented rows only. Rounding cannot establish the accuracy of the recording clock.

The optional `clock_s` column gives a duration in seconds. Use a finite nonnegative number, or leave it empty for zero. Timestamps and negative values are rejected even when the latter would round to zero. A valid duration uses the same nearest-microsecond grid. A tolerance of 0.5 microseconds rounds to zero. If a smaller nonzero uncertainty matters, choose a conservative bound on this grid before comparing the logs.

## Use it before you score

If the producer can document complete logging periods, [check the search export for missing rows](audio-coverage.md) before interpreting an empty intersection.

```sh
python3 -I tools/audio_overlap.py used.csv windows.csv --exclude target:search --exclude any:score
```

| `used.csv`, one row for each stretch used | |
| --- | --- |
| `stream` | The physical recording, such as deployment and channel, not the file |
| `start`, `end` | UTC, as `2018-06-04T15:20:09.058Z` or seconds since 1970. The end is not part of the stretch. Both stay empty if a use is known and nobody wrote down which seconds |
| `purpose` | `search`, `training`, `calibration`, `score` or another word |
| `evidence` | `planned`, `read`, `scored` or `unknown` |
| `endpoint`, `source` | What was scored, and where this is written down, with the revision |

`windows.csv` has `stream`, `start`, `end`, `encounter`, `date`, `block` and `role`. Roles are `target`, `control`, `history` or another word. **Split a window at every pause of the recording** and give each part a row with the same encounter and block. Both tables may have a column `clock_s`, by how many seconds the times may be off. `--alias` takes a table with `alias` and `stream` for recordings with several names.

- **Seconds** are counted in whole microseconds. Ends that touch share nothing, and two reads of the same seconds count once. Every row of `used.csv` that adds to a window is named.
- **A question mark** stands where the tables cannot decide: a stream without any record, a use without times, a name that may mean two recordings, or a clock that decides whether two stretches meet. "No overlap" does not mean unused there.
- **`--exclude role:purpose`** counts what would be left. Several rules are counted apart and together. The study decides which overlap matters. Keep the frozen list and report both counts.

**Shared seconds do not show that somebody saw the result.** A search for calls in a window is not a look at what the whales did in it. And a window without shared seconds can still belong to an encounter used before. For that see the [encounter register](encounter-register.md).

## Example: the 43 encounters of #5023

[#5023](https://github.com/DenisSergeevitch/whales2human/pull/5023) by @Against61 is an open draft. It looks for calls first and plans to score a five-minute window after each call and eight windows for comparison. @storozhukkk [worked out by hand](https://github.com/DenisSergeevitch/whales2human/pull/5023#issuecomment-8235947158) which of them the search had touched. We knew these numbers, so this checks the tool and finds nothing new.

| | By @storozhukkk | This tool |
| --- | ---: | ---: |
| Encounters with search seconds in the target window | 5 of 43 | 5 of 43, the same ones |
| in a control window | 22 | 22 |
| in either | 23 | 23 |
| Seconds in the target windows of 6, 7, 10, 29 and 54 | 60, 300, 300, 300, 70.474 | the same |
| Left without the first five | 38 on 36 dates | 38 on 36 |
| Left without encounters scored in [#3886](https://github.com/DenisSergeevitch/whales2human/pull/3886) | 30 on 29 | 30 on 29 |
| Left without both | 27 on 26 | 27 on 26 |

**Their count read the start of every stretch of recording from the headers of 345 sound files. Ours did not.** [from_5023.py](audio-overlap/from_5023.py) rebuilds the stretches from the times in the file names and the duty cycle: 30 pieces of 75 s in a file, on for four pieces, then a pause. Starts can be a second off. **The seconds in the table are those of the nominal times.** With all search stretches one second earlier or later the encounters stay the same, but 7 and 29 share 299 s instead of 300, and 54 shares 71.474 or 69.474 s. The maintainer saw this for 7. With `clock_s` at 1 for every stretch one single overlap hangs on the clock. It lies in a control window of encounter 15 that shares 60 s with another read, so 5, 22 and 23 hold for every error up to a second, if the same parts were read. We noticed one trap on the way. When we took whole files and all planned short looks as read, three more encounters (16, 27 and 36) were flagged. The search passes over parts of a stretch under 250 s, and their target windows begin or end in one. So write down what was read, not the file.

Both counts take the planned reads as done. Longer reads around a promising sound are not in them.

## Check it

Python 3.9 or later, no other packages.

```sh
python3 -I tools/test_audio_overlap.py        # 12 tests on invented rows
```

For the example, get four files of #5023 and run three commands. `O` is an empty folder outside the repository.

```sh
git fetch origin pull/5023/head
for f in encounters_roster.csv tier3_candidates.tsv tier3b_candidates.tsv tier3c_files.tsv; do
  git show 6865ec9717:experiments/cross-ocean-postcoda-sinking/$f > "$O/$f"
done
python3 -I tools/audio-overlap/from_5023.py "$O" experiments/postcoda-departures/anchors.csv "$O"
grep -v ',score,' "$O/used.csv" > "$O/search.csv"
python3 -I tools/audio_overlap.py "$O/search.csv" "$O/windows.csv" --exclude target:any --exclude control:any
python3 -I tools/audio_overlap.py "$O/used.csv" "$O/windows.csv" --exclude target:search --exclude any:score
```

The first run of the tool ends with 5 encounters for `target`, 22 for `control` and 23 that go under both rules. The second ends with 38, 30 and 27 left.
