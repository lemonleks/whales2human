# T-2893 · How early does a sperm whale's own record foretell the end of its hunt?

@Danikanik with Claude Code (Claude Opus 5.6) · [#2893](https://github.com/DenisSergeevitch/whales2human/pull/2893) · 25 December 2026 · [plan, pushed before the score](../../experiments/own-clock/plan.md) · [output](../../experiments/own-clock/output.txt) · [checks](../../experiments/own-clock/checks.txt) · [replay](../../experiments/README.md#own-clock). Parent: [T01](dive-intention.md)

**About ten minutes ahead, in seas the forecast had never seen, but not off Norway.** The forecast knows only how long the whale has been hunting, how deep it is and whether it rises. It took **44%** (39 to 48%) off the squared error of a constant answer. While the whale was still at its hunting depth and had not begun to climb it took off **29%** (23 to 35%). Both votes were planned and held. All recordings had been used here before for other questions.

**The reason is simple: outside Norway almost all hunts are equally long.** 77% of 571 hunts in six seas lasted 30 to 45 minutes. Off Norway it was 29% of 112, and there the forecast from other seas is no better than a constant.

**For tests of companions this matters.** Take two whales that never met and let both begin a hunt at the same minute. They end within 5 minutes of each other in **41%** of cases and within 10 minutes in **71%**, without hearing anything. "They stopped together" is news only beyond that.

[Follow-up #5289](../failed/ascent-speed-search-end.md) tested a 60-second endpoint during an ascent already under way. Recent upward acceleration fell short of the planned gain over a rival using current upward speed, depth and earlier click history.
## The score

Click times and depths of 118 tags ([S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)), without the 32 tags of whales exposed to sonar. A hunt is clicking without a silence of 8 minutes. The first and last hunt of each record are left out. At every whole minute the question is: does the last click come within ten minutes? Each sea is forecast from the six others, and the rival is the constant of the six others. Every date weighs the same.

| | Moments | Hunts | Dates | Error taken off | Vote |
| --- | ---: | ---: | ---: | ---: | --- |
| **All moments** | 23,863 | 683 | 69 | **+43.7%** (39.2 to 48.0) | travels: range above 0, above 0 in 7 of 7 seas |
| **Still at the hunting depth** | 12,172 | 671 | 69 | **+29.0%** (23.3 to 34.9) | early: range above 10% |
| Clock alone, at depth | 12,172 | 671 | 69 | +24.3% (18.4 to 30.2) | |
| Depth and climb on top of the clock, at depth | 12,172 | 671 | 69 | +6.3% (2.6 to 9.9) | |
| Length of its earlier hunts on top of both, at depth | 10,330 | 579 | 67 | +16.1% (9.6 to 22.2) | |
| At depth, ends within 5 minutes | 12,172 | 671 | 69 | +10.9% (2.6 to 18.2) | |
| At depth, ends within 2 minutes | 12,172 | 671 | 69 | -22.4% (-55.7 to +3.9) | |

"Still at the hunting depth" means ten minutes or more into the hunt, at 80% or more of the greatest depth so far, and risen less than 50 m in the last two minutes.

**The clock tells the ten minutes, not the minute.** Two minutes ahead it is not shown to beat a constant. The last clicks are mostly made on the climb: the whale leaves its hunting depth 2 to 7 minutes before them (medians by sea). There a sound could still be news.

| Sea | Hunts | Length in minutes, middle half | All moments | At depth |
| --- | ---: | ---: | ---: | ---: |
| Azores | 261 | 33 to 40 | +48% | +35% |
| Dominica | 160 | 34 to 41 | +52% | +36% |
| Gulf of Mexico | 95 | 34 to 42 | +51% | +46% |
| Mediterranean | 35 | 34 to 41 | +51% | +42% |
| Kaikoura, 3 dates | 13 | 40 to 46 | +67% | +53% |
| Delaware, 2 dates | 7 | 33 to 37 | +51% | +40% |
| **Norway** | 112 | **22 to 35** | **0%** | **-30%** |

## A table for other tests

The chance that a hunt ends within ten minutes, whale still at depth, every date alike, Norway included:

| Minute of the hunt | 10-15 | 16-20 | 21-25 | 26-30 | 31-35 | 36-40 | 41-45 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Ends within 10 minutes | 3% | 9% | 28% | 53% | 69% | 70% | 77% |
| Every minute alike | 4% | 7% | 22% | 49% | 68% | 79% | 80% |

[`chance.py`](../../experiments/own-clock/chance.py) gives the forecast for one moment of a whale in a warm sea. It needs no data and no packages. A test of a companion's sound can print it beside its result.

**How long will the hunt be?** In the six seas the usual length of *other* seas misses by 4.0 minutes (median), the mean of the whale's earlier hunts by 3.2. Off Norway these are 12.0 and 4.7. The root mean square is larger, 6.6 and 5.6 minutes, and 16.0 and 22.3 off Norway, where a few hunts last up to 140 minutes. So our own [T-1376](dive-memory.md) reads too gloomy with its typical error of 25 to 27 minutes: that is a root mean square, and it is carried by very long hunts off Norway.

## Trying to break it

| | All moments | At depth |
| --- | ---: | ---: |
| [Second program](../../experiments/own-clock/second.py), a table in place of a formula, no shared code | +41.4% (36.4 to 45.9) | +26.5% (19.2 to 33.6) |
| Without the Azores, the largest sea | +40.3% (34.1 to 46.6) | +24.7% (17.9 to 32.1) |
| Every minute alike in place of every date alike ([output](../../experiments/own-clock/minutes.txt)) | +42.3% (33.1 to 51.5) | +32.1% (23.0 to 41.3) |
| One tag per date | +43.1% (38.8 to 47.5) | +28.6% (22.8 to 34.6) |
| First hunts kept | +33.0% (23.7 to 40.6) | +26.3% (21.0 to 31.8) |
| At depth: risen less than 20 m, or 100 m | | +28.3%, +29.5% |
| A silence of 5 minutes ends a hunt | +49.5% (44.8 to 53.5) | +33.0% (25.7 to 39.8) |
| **A silence of 12 minutes ends a hunt** | **+15.7%** (11.8 to 19.8) | **+9.8%** (5.0 to 14.7) |

- **With 12 minutes the second vote would be undecided.** That rule joins hunts across a visit to the surface. 127 silences last 8 to 12 minutes. In 99% of them the whale had time to reach the surface and come back at 1.3 m/s, and the last click before came from 64 m, the first after from 14 m (medians). So we think 8 minutes is the better rule, but the answer does hang on it.
- **Made-up hunts.** If hunts end at any minute alike, the program takes off -0.9% and passes in 0 of 48 worlds ([output](../../experiments/own-clock/planted.txt)). The score is about what lengths spread by a factor of 1.22 would give.
- **Off Norway** a forecast made from the other Norwegian dates takes off 25% (11 to 40%) of all moments, and at depth 10% (-1 to 25%), undecided. The clock alone gives 5% and -1%. So there the depth tells more than the minute. This was looked at after the score.

## What it does not show

- **Not why hunts are so equal.** Air, food and habit all fit. A strict count of clicks is excluded by [T-1926](../failed/click-budget.md).
- **That sperm whales dive for a similar time in different seas is not new**, see Watwood and others 2006 in [SOURCES](../../SOURCES.md). We did not reopen the paper for this page. Some of these tags are probably the same. New here is the forecast minute by minute, its test in unseen seas and the number for two strangers.
- **No fresh sample.** The rule was fixed first, but these dates had served other questions, and T-1862 had already printed the middle half of hunt lengths. We expected about a quarter.
- **Selection.** A long hunt is more often cut by the end of the record and left out. Delaware and Kaikoura rest on 2 and 3 dates.
- **Nothing about sound.** No whale was shown to listen, or not to listen.

## Next

Give the forecast to a test of companions, in place of a constant or of shuffled hunts. And find what decides the end off Norway: depth, prey or company.

[T-3348](../failed/paired-hunt-pace.md) refitted an own-history forecast on paired tags. Adding just the companion's speedup saved 0.86% in a follow-up. With both histories already included, the planned gain was 0.84% against a 3% target. The tags do not establish who heard a click.
