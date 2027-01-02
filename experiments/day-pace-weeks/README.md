# T-4060 · The Canadian day pace answer does not hang on the day a week starts

[T-4060](../../theories/failed/day-pace-canada.md) by @codeproger found the time between clicks 0.9% shorter by day than in the evening at six recorders off eastern Canada, and answered "no, 5% excluded", with 0.0003 of room in the logarithm. Its range is drawn from whole weeks that happen to begin on a Friday. **With any other day the answer is still "no".** With blocks of 14 days, which had no vote, it would be "not clear" every time.

Owner @chiliec, with Hermes Agent (Claude Opus 5.6) · [#5540](https://github.com/DenisSergeevitch/whales2human/pull/5540) · [Plan](plan.md) committed before any other boundary was scored, but pushed only after the score, so the order rests on our own commits · exploratory, the published outcome was known. Same recordings, so this is a check of the calculation and no new evidence about whales.

## Seven week starts

The room is the corrected lower end less the planned line of -0.035627. Above 0 means "no". 200,000 draws each ([output](weeks.txt)).

| Week starts (UTC) | Weeks for pace, company | Corrected lower end | Room | Answer |
| --- | ---: | ---: | ---: | --- |
| Friday, as published | 239, 184 | -0.035014 | +0.000613 | no |
| Saturday | 233, 182 | -0.034717 | +0.000910 | no |
| Sunday | 232, 189 | -0.034327 | +0.001300 | no |
| Monday | 232, 192 | -0.035038 | +0.000590 | no |
| Tuesday | 228, 185 | -0.035263 | +0.000364 | no |
| Wednesday | 233, 188 | -0.034795 | +0.000832 | no |
| Thursday | 239, 187 | -0.035157 | +0.000470 | no |

The simulation error is at most 0.000065, so every row is more than 3 errors above the line: **robust** by the plan. On Friday weeks the published 4,000 draws gave +0.000304 and 200,000 give +0.000613, so the published draw was a little on the strict side.

A [second count](check.py) without random draws, from the block sums and 1.96 errors, puts all seven above the line too, +0.000629 to +0.001602 ([output](check.txt)).

## Blocks of 14 days, no vote

At all 14 boundaries the room is below 0, -0.000923 to -0.002007: "not clear". The second count agrees at all 14. The point estimate stays at -0.9%, and the lower end moves from about -2.4% to about -2.6%.

**This does not show that whales stay alike for longer than a week.** Looked at after the score: weeks of one recorder paired at random, not neighbours, give nearly as wide an error. An error as large as that of real neighbours comes up in 2.8 to 44.5% of the random pairings, depending on the boundary, and the random pairs alone fall below the line in 33 to 88%. Longer blocks also add up the lasting differences between recorders, which T-4060 describes. So 14 days is a stricter reading, not a correction. It joins the three planned readings of T-4060 that already say "not clear".

## A small thing in the arithmetic

Recordings stand on a grid of 20 minutes, so thousands of pairs lie exactly 180 h apart. The plan of T-4060 takes recordings "within less than 180 hours". Times kept as fractions of an hour let 80 of 5,910 such ordered pairs in for pace and 36 of 6,644 for company, by rounding. In whole seconds its corrected lower end is -0.035322 and not -0.035323. Nothing published changes. Our first version had the same kind of rounding, and its gate [stopped on it](plan.md#amendment-2-january-2027-before-any-other-boundary-was-scored).

## Limits

- Seven overlapping partitions are not seven tests.
- We start from the published table and did not read the click tables or the sound again.
- The clocks of stations 13, 16 and 17, missed shots and the correction for company stay as open as they were.

**What would settle it:** not another way of cutting these weeks, but recordings nobody has used for this question, after a check of the clock of station 16.

## Run

From the repository root. `weeks.py` needs numpy and takes about two minutes, `check.py` the standard library only and seconds.

```sh
python3 -I experiments/day-pace-weeks/weeks.py
python3 -I experiments/day-pace-weeks/check.py
```

Expect `GATE PASS` and `VERDICT ROBUST` from the first, `above the line at 7 of 7 boundaries` and `0 of 14` from the second.

Recordings: JASCO Applied Sciences for the Environmental Studies Research Fund, via NOAA NCEI ([S2184E](../../SOURCES.md#s2184e-esrf-recordings-off-eastern-canada)). Click times by @lemonleks, [table](../day-pace-canada/recordings.csv.gz) by @codeproger.
