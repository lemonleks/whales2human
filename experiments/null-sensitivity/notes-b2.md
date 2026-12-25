# B2 notes · delayed-buzz (`b2.py`, shared code `s160.py`)

Test number 10. All bullets 24 December 2026.

## Choices the plan leaves open

- 2026-12-24 · Displacement, missing minutes and sonar mask as in `notes-b1.md`. The four training tags are never touched.
- 2026-12-24 · Latency L of 10, 11 or 12 minutes = the listener minute that starts 60 L to 60 L + 60 s after the caller's minute ends. The program's cue covers L = 11 and 12, not 10.
- 2026-12-24 · Each caller buzz minute answers with probability r. An answered minute gets a buzz mark if the listener's depth at its start is above 100 m. Minutes that already have one stay as they are, so the realised rise is below r. Two cues that hit one minute act independently.
- 2026-12-24 · Only original marks are cues. Planted marks draw no answers, though the program then reads them as cues and as history.
- 2026-12-24 · `change` = extra share of buzz minutes over all cases the program scores with cue = 1. `planted` = minutes that turned from 0 to 1. `answers` in the note counts all answers that fall inside the record.
- 2026-12-24 · Dominant date: pair 241a/b (1,809 of 3,644 cases).
- 2026-12-24 · Cell names: `r.02` to `r.40`, `vary_r.20` (r = .20 times a date share with mean .8), `real_r.20`, `drop_r.20`. The rule names no step, so there is no extra cell.
- 2026-12-24 · Rule: "both subset checks" = first stretch and quiet. "Beating recent" is read on the common-case line. "Incremental gain over expected-A" = expected+cue scores below expected. "Lose" = pair gain below 0.

## Problems in the plan

- 2026-12-24 · G3 as written cannot be applied: 8 × S is above 1. Used r = .2 and r = 1 on the real alignment instead. Even at r = 1 the realised rise stays below half, because a third of the answers fall in the minute the program does not look at, and many cue cases are shallow or already have a buzz. The lead must decide.
- 2026-12-24 · Amendment 2 asks for "half" and "one in five" of the headline cell, but B2 has no share dimension. Half is the same as r = .10. One in five would be r = .04, which is not on the grid.

## Order of work

- 2026-12-24 · S was stored from 200 zero-dose worlds before any planting and not changed since.
- 2026-12-24 · Pass rates seen: 25 worlds each of `r.20` and `r.40`, 40 of `zero`, and the 40 mixed worlds of the short-run check (run twice). Nothing was tuned to them.
- 2026-12-25, after the internal review · Answers come 10, 11 or 12 minutes after the buzz minute, as planned. The program scores the minutes 11 to 13 after it, so a third of the answers fall outside. Not changed.
