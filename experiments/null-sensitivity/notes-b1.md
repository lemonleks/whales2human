# B1 notes · buzz-depth-target (`b1.py`, shared code `s160.py`)

Test number 9. All bullets 24 December 2026.

## Choices the plan leaves open

- 2026-12-24 · Displacement: whole minutes, integer uniform on 10..40, random sign, per pair, second tag of the pair. Clock, tag name and row name stay; every other column and the control mask move together. Minutes with no source are missing and outside the mask. `deployments.csv` has no 2019 tag, so the span is the tag's rows in the table.
- 2026-12-24 · Cue: every caller minute with BUZZ_pres = 1, also when the program does not select it. The 10 s bout gap cannot join two minutes, so each buzz minute is its own bout.
- 2026-12-24 · Latency: "first or second minute after" = the first listener minute that starts at or after the end of the caller's minute, or the next one. The program scores only the second. A caller minute that ended a minute or more before the listener's record is skipped.
- 2026-12-24 · Deeper than 100 m is read at the listener's first sample after the cue. Depths and direction are the current, already moved ones; both directions of a pair are planted together. Caller layer = mean depth at start and end of the cue minute, as in the program.
- 2026-12-24 · Overlapping responses add up. No response goes past the caller's layer. Alternatives not used: one response at a time.
- 2026-12-24 · Shape on the minute grid: full offset at the end of the moving minute, kept for five minutes, raised cosine back over five.
- 2026-12-24 · Limits: net planted step 90 m a minute (1.5 m/s); total step not above the record's own largest; depth not above the surface. Return that a limit blocks is made up in later minutes.
- 2026-12-24 · Sonar mask is applied to pairs 241, 244/245 and 255 (each has a tag in `exposed.txt`): outside the mask the depth is the original one and a running response ends there.
- 2026-12-24 · `change` = extra next-minute movement toward the caller's layer, mean over all scored cue = 1 cases of the planted world, rows weighted equally.
- 2026-12-24 · `planted` counts responses that moved the listener. The note column has cues, capped, reach (would have passed the layer), shallow, floor.
- 2026-12-24 · Dominant date: pair 241a/b, 29 August 2019 (740 of 1,737 cases).
- 2026-12-24 · Rule: "all guards" read as the four refitted deletions and the three subsets, each with a positive saving. The one-minute shifts are printed but not required. "Lose" = saving below 0. Support is read per experiment from the group lines plus one line per direction.
- 2026-12-24 · Extra cell `q1_5m` (5 m, the step the rule assumes).

## Problems in the plan

- 2026-12-24 · G3 as written cannot be met. 8 × S is 558 m in one minute, against a limit of 90 m. Half of the responses also fall in the minute before the scored one, so half of the planted size is the ceiling for a lone cue. Reported against nominal size and against metres moved per response. The lead must decide which counts.
- 2026-12-24 · S is large (69.8 m) because a next-minute change is ordinary diving. m = 2 and m = 4 (140 and 279 m) both run into the 90 m limit and the layer, so they are nearly one cell. Order these cells by realised change, not by m.

## Order of work

- 2026-12-24 · S was stored from 200 zero-dose worlds before any planting and not changed since.
- 2026-12-24 · After the first check run one bug was fixed: caller minutes from before the listener's record were keyed to its first row. Found by reading the code, not from pass rates. All checks were run again.
- 2026-12-24 · Pass rates seen: 25 worlds each of `q1_m1` and `q1_m4`, 40 of `zero`, and the 40 mixed worlds of the short-run check (run twice). Nothing was tuned to them.
