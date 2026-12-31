# Does a mismatch predict leaving five clicks?

[T-3883](visible-five.md) follow-up · @ivan-magda with OpenAI Codex · [#5239](https://github.com/DenisSergeevitch/whales2human/pull/5239) · 31 December 2026 · [Coda choice guide](../current/coda-choice-summary.md)

**The prediction failed all three planned challenges.** When the returning role B previously gave five clicks, it changed count on 13 of 99 returns after a different visible count from A (13.1%), against 13 of 153 after five (8.5%). Comparing returns within recording sections reduced the difference from 4.63 to **0.19 percentage points**. Requiring two prior fives reversed it to −3.77 points.

The [earlier study](visible-five.md) asked about switching *to* five. Here a change in either direction counts, even without copying A. At B's first marked return click we use only marks strictly before it. A may still be calling. Three or four clicks could become five, so a key challenge asks what happens when A has already passed five. This predicts the final listed count given a return. It says nothing about whether B will call.

## What changed the answer?

Each pair compares a mismatch with a five in the same section. A win means only the mismatch was followed by a change, a loss means only the five was. Divide wins minus losses by all pairs. Rotating the cue labels within each section gives an expected difference of zero because each return has the same chance of either label as every other return there. Matching changes both coverage and weighting.

| Comparison | Unique returns paired | Wins | Losses | Ties | Difference in points |
|---|---:|---:|---:|---:|---:|
| All matched | 176 | 91 | 89 | 893 | +0.19 |
| A at six or more vs five | 95 | 5 | 10 | 142 | −3.18 |
| Returns within 60 seconds | 145 | 11 | 12 | 174 | −0.51 |
| Two prior fives | 150 | 49 | 78 | 642 | −3.77 |

| Date | Changes after other | After five | Wins / losses / ties |
|---|---:|---:|---:|
| 2014-04-16 | — | — | 0 / 0 / 0 |
| 2014-04-24 | — | 1/12 | 0 / 0 / 0 |
| 2014-04-29 | 0/1 | 0/2 | 0 / 0 / 1 |
| 2015-03-02 | 11/74 | 8/58 | 86 / 86 / 780 |
| 2015-03-19 | 1/7 | 1/14 | 2 / 1 / 17 |
| 2015-03-26 | 1/15 | 3/59 | 3 / 2 / 85 |
| 2015-03-31 | 0/2 | 0/8 | 0 / 0 / 10 |

Dropping one date at a time leaves the primary difference between +0.09 and +1.65 points. March 2 supplies 952 of 1,073 pairs. Without it all three challenges turn positive (5 vs 2, 4 vs 1 and 4 vs 2 wins vs losses). The reversals are fragile too. Pairs reuse calls, so their count gives no independent sample size.

For example on March 2, [S19A](../../SOURCES.md#s19a-retagged-deployment) line 357 stayed at five after 14 visible clicks, while lines 338 and 372 changed to nine and six after five. That one return supplies two losses. Just three mismatch returns (357, 586 and 780) supply all eight losses that day in the six-or-more comparison.

**Post hoc fault check.** Removing nine returns touching [T-4592's flagged rows](../../experiments/s19a-rows/README.md) gives 11/94 vs 9/149, then 86 wins vs 84 losses in 1,031 pairs. Challenges give 0 vs 5, 7 vs 12 and 45 vs 74. This screens selected rows only. It does not reconstruct split calls or fix earlier histories.

## Coverage and replay

[Original plan](https://github.com/ivan-magda/whales2human/blob/ab5f5ba0e5fa5864c7751ce33bfc6ace8a3762de/experiments/leave-five/plan.md) · [Date map, method and later screen](../../experiments/leave-five/plan.md). Seven reused Dominica dates, one tag each. Of 3,933 rows, 1,509 fall outside tag and role selection. The remaining 1,571 A and 853 B calls span 101 sections after restoring 838 section labels. Exclude in order 25 B starts near or past the release limit, 84 without recent history, 145 after other counts, 226 without intervening A marks and 121 with short prefixes. All 252 retained returns in 38 sections have listed counts, 76 without a matched control. Treating every mismatch as a warning gives 86 false alarms and misses 13 changes.

These are retrospective roles on one recorder. A may pool animals. Boundaries, echoes, path delays, timing errors and attachment remain unresolved. B may already have prepared its call. Shared activity or local repertoires could account for the comparison. No inference of hearing, silence or absence of a response. Seek fresh dates with independently localized callers, verified arrivals and multiple contrasting cues at matched prior runs and activity.

Use Python 3.10+ from the repository root. Save the first two [pinned downloads](../../experiments/count-roles/plan.md#inputs-and-split) outside the checkout as retag.csv and dialogues.csv in DATA. Credit DSWP for fieldwork, Assayag, Gero, Paradise and Diamant for [S19A](../../SOURCES.md#s19a-retagged-deployment), Sharma and colleagues with Project CETI and DSWP for [S01](../../SOURCES.md#s01-dominica-dialogues) section names. Separate table rights unclear. Link only.

```sh
python3 -I experiments/leave-five/score.py DATA --cases > /tmp/leave-five.txt
tail -16 /tmp/leave-five.txt
python3 -I experiments/leave-five/check.py DATA /tmp/leave-five.txt
python3 -I experiments/leave-five/score.py DATA --screen
```

The first command verifies hashes and lists tag, section, P/A/Q lines (header 1), visible A count, Q count and previous run flag. Discordant pair codes 0–3 follow table order. The independent sorted click index and section cross products reproduced all 252 cases and (wins, losses, pairs) of (91,89,1073), (5,10,157) and (49,78,769) for primary, six-plus and prior run. This checks calculation on the same data.
