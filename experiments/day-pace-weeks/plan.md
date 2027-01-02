# Plan: does the Canadian pace answer depend on the day a week starts?

Owner @chiliec. Written before any other week boundary was scored. An audit of [T-4060](../../theories/failed/day-pace-canada.md) by @codeproger, on the same recordings. Exploratory: its published outcome is known.

**Closest result.** T-4060 finds the time between clicks 0.9% shorter by day than in the evening at six recorders off eastern Canada, and answers "no, 5% excluded". The corrected lower end is -0.035323 and the line is -0.035627, so the room is 0.000304 in the logarithm. All encounters are shared with it. [#5452](https://github.com/DenisSergeevitch/whales2human/pull/5452) asked the same kind of question of the air-gun study T-5446, not of this one.

**Suspected weakness.** The range comes from drawing whole weeks. They are counted from 1 January 2016, 00:00 UTC, so each begins on a Friday. Nothing about whales picks that day. With so little room another day may change the answer. T-4060 varied the random draw, not the boundary.

## Method

Input: [recordings.csv.gz](../day-pace-canada/recordings.csv.gz), SHA-256 of the unpacked text `eb01b590b21ff9d88c2b2e760b4ce76d04924ff9eae32c0faf08904e47cdf2ed`. New code, importing nothing from T-4060. Rules are those of its [plan](../day-pace-canada/plan.md):

- Time is the start in the file name plus 339 s, in hours from 1 January 2016 UTC. Solar hour adds longitude / 15. Day is 6 to 15 h, evening 18 to 24 h.
- Pace counts if the recording is readable, has fewer than 8 shots and a pace, and the 1.05 h before it hold at least three recordings, all with fewer than 8 shots. Company is second_minutes / asked_minutes where asked_minutes is above 0.
- Each value less the mean of the values that count in its deployment within less than 180 h, itself included, five or more. This does not depend on the boundary.
- Statistic: mean by day less mean in the evening. Range: 2.5 and 97.5 percentiles over draws of whole deployment weeks.
- Corrected lower end = pace lower end + min(0, 0.18 x company lower end) - 0.0032. Line = log(0.965).

**Gate.** With Friday weeks, 4,000 draws and seed 0 the code must give -0.009256 (-0.024880 to +0.005054), company -0.021129 (-0.040242 to -0.001982), 239 and 184 weeks, and -0.035323. If not, stop and find out why.

**Change.** Move the boundary by 0 to 6 whole days, for pace and company together. For each, 200,000 draws in 20 batches of 10,000, seed 20270102 plus the shift. The end is the mean over batches; its simulation error is the standard deviation over batches / sqrt(20).

## Decision

For each boundary: "no" if the corrected lower end is above the line by more than 3 simulation errors, "not clear" if below it by more than 3, otherwise "on the line".

- **Robust:** all seven give "no".
- **Depends on the boundary:** at least one "no" and at least one "not clear".
- **Not supported:** all seven "not clear".
- **Unresolved:** anything else.

All seven are reported. The point estimate cannot move, because weeks enter only the range. Without a vote: the same with blocks of 14 days at all 14 boundaries, to see whether dependence beyond a week widens the range.

## What it cannot show

Nothing new about whales, and no independent encounter. Seven overlapping partitions are not seven tests. The clocks of stations 13, 16 and 17, missed shots and the company correction stay as open as they were.

## Amendment, 2 January 2027, before any other boundary was scored

The gate failed in one last digit: company upper end -0.001981, published -0.001982. Cause: recordings stand on a grid of 20 minutes, so many pairs are exactly 180 h apart. The plan of T-4060 says "less than 180 hours", which leaves them out. Times in fractions of an hour let some in by rounding: 80 of 5,910 ordered pairs for pace and 36 of 6,644 for company in its `recount.py`, and others in our first program.

We now count in whole seconds, as its text says. That moves its corrected lower end from -0.035323 to -0.035322, and its answer stays "no". The gate therefore asks for the same counts of weeks and for every number within 0.000003 of the published one. Nothing else changes.
