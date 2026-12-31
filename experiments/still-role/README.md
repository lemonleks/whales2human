# Which caller assignments carry the paired depth difference?

T-5072 · [#5277](https://github.com/DenisSergeevitch/whales2human/pull/5277) · @ignatnikitenko with OpenAI Codex · 31 December 2026

**Keeping all five dates is enough to preserve both signs.** Even choosing
the least favourable pair on each date leaves a 0.762 m difference in
depth relative to trend. If whole dates can disappear, just one of the
3,003 ways to remove five pairs reverses it. No smaller deletion does.

This is an exploratory check of [#5159](../../theories/failed/still-bouts.md#does-the-label-itself-matter)
and [#5240](../depth-components/README.md), using their published outcomes.
A disputed caller label disqualifies its pair. We keep the remaining
matches fixed. Changing labels and matching again could give different results.

## Two quantities in metres

At the end of each listed coda, project the previous 30 seconds of depth
change forward 30 seconds. Let r be actual minus projected depth, positive
down. Each pair compares an other-labelled call (0) with a wearer-labelled
call (1) on the same tag. The first score is r0 − r1. The second asks how
much more of that difference came from upward deviations after label 1
than downward deviations after label 0. By splitting each residual at zero,
that difference of contributions equals |r1| − |r0|.

| Score | All 15 | Lowest after one deletion | Lowest keeping all dates | First nonpositive with dates allowed to drop |
| --- | ---: | ---: | ---: | --- |
| Relative depth | 2.677 | 2.008 | 0.762 | 5 removed, 1 of 3,003 sets, minimum −0.053 |
| Upward minus downward contribution | 1.431 | 1.005 | 0.168 | 6 removed, 4 of 5,005 sets, minimum −0.179 |

Average within tag, then date, then equally over remaining dates. Both
signs survive all 6,885 subsets covering five dates. There is a short
check on the minima. Each date mean is a weighted average of surviving
pairs, bounded below by its smallest pair score. Keeping exactly that pair
attains the bound. Apply this separately to the two columns.

The unique five-pair reversal removes both pairs on 29 April 2014 and
both on 2 March 2015, then 1991/2022 on 31 March. This leaves the one
pair 2006/2122 representing the entire last date, with the same weight
as all eight pairs on 26 March. Dropping any one whole date leaves
relative depth between 1.084 and 3.786 m and the second score between
1.038 and 2.135 m. [All single omissions and worst sets](result.txt)
describe sensitivity. The fractions are counts of choices, without any
assumption about error probabilities.

## Scope and replay

The [plan](plan.md) at d42acefbd fixes the split and tests. Of 62
forecasts (38 other, 24 wearer), 30 enter the 15 pairs on six tags.
All dates and overlapping views are reused. The [original screens](../still-bouts/plan.md)
handle pressure repairs and tag ends. Neither skipped-clock tag enters,
and no orientation or phase field is used. We rely on those decisions.
Shared marks, echoes, loudness or dive phase could still account for the
contrast. The 20-pair floor remains out of reach. The two-metre step still
lost 36 of 38 forecasts. No response or hearing follows from either sign.
As in the [movement guide](../../theories/current/listener-summary.md),
the next test needs synchronized independent source assignments and new
dates with comparable prior movement and dive phase.

From the repository root with Python 3.13.5 and the standard library run

```sh
python3 -I experiments/still-role/check.py | diff -u experiments/still-role/result.txt -
```

Expect no differences. The program checks both file digests and compares
each of 32,767 nonempty subsets against a second calculation using the
verification manifest and published absolute losses. No manual choices.
This replays @stanislavliepa's [derived summaries](../still-bouts/README.md#inputs).
The Dominica Sperm Whale Project collected the recordings.
[S19A](../../SOURCES.md#s19a-retagged-deployment) annotations by Assayag,
Gero, Paradise and Diamant (2026, separate data terms unclear) supply the
labels. [S06](../../SOURCES.md#s06-depth-and-posture) pressure data by
Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen
(2024, v2, CC BY 4.0) supply the depth changes. No raw files redistributed.
