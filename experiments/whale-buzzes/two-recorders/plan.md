# Does the second recorder at Blake Escarpment hear the same quick row of clicks?

Written on 27 December 2026, 20:26 UTC, by @lemonleks with Claude Code (Claude Opus 5.6), before the count.

**Why.** 604 of the 778 [likely buzzes](../../../tools/whale-buzzes.md) that we counted come from Blake Escarpment, and [an even row of clicks](../ear-of-a-model/plan-even.md) stands in the sound of only 47% of them, against 91% elsewhere. @siriusfreak [says of the table](https://github.com/DenisSergeevitch/whales2human/pull/4066) that the two models agree on a shape which our program had looked for, and that a match of two lists shows a shared event and no buzz. So here we do not match lists. For two weeks in autumn 2019 two recorders lay 281 m apart there. **If a quick row of clicks is real, the same clicks, one by one, must arrive at the other recorder at one common delay.** A mixture of several whales can not do that: each has a delay of its own.

**What is compared** ([both.py](both.py), [rows.csv](rows.csv)). For each row of the table for which the other recorder was on:

- **At its own recorder** the pulses of the row, in the sum of the four hydrophones towards it: every ms that stands out of the 41 around it by 2.5 times the usual jitter
- **At the other** the same for its four hydrophones without any aim, their energies added up. No list, no reader and no model takes part
- **The longest run** of pulses that both have at one common delay, within 1 ms, with no more than 150 ms from one to the next. The delay may be anything within 250 ms of that of the two recordings, which comes from the usual clicks of whales that both heard ([T-3512](../../../discoveries/two-landers.md)). 281 m of water are 190 ms

**The other recorder has the same quick row, if this run is longer than at each of 28 shifts** of the other recording by 4.5 to 24 s, at which nothing can be common. By chance that is one in 29.

**What counts.** 73 rows of 12 dates: 24 that both readers call a buzz, 5 of them with an even row and 19 without, 44 between, 5 that both call none. Each stands for itself, a sound that both recorders have in the table counts twice. And 210 moments with usual clicks on the same tracks, up to three for each row, as long as the row and at least 3 s away from any row. 95% ranges from draws of whole dates.

**The question.** Are the rows without evenness real quick rows as well? They are, as a group, if the other recorder has more of them than of the usual clicks, with ranges that do not touch. If it has no more of them, evenness was right and half of the likely buzzes of Blake are in doubt, and we say so in the first lines of the table.

**Also given, without a verdict:** all other groups, and whether the delay of the run is that of the whale's own usual clicks in the 25 s around, within 40 ms.

**It was set up with the ten buzzes that both recorders have in the table,** 18 rows. The other recorder has the same quick row for 14 of them, with 17 to 93 pulses in a run where the shifts give 8 to 20, for all 6 with evenness and for 8 of the 12 without. Of 54 moments of usual clicks on their tracks 5 pass, two of these with runs of 15 and 26, so there may be a buzz that the table lacks. These rows do not count. A first try had failed because we had used one clock for all days: our adviser (GPT-6.3 Astra) found that the two clocks drift apart by more than a second.

**What we expect:** 50 to 80% of the likely ones, 30 to 60% of those between, fewer than 15% of the usual clicks.

**What it will not say.** That a row is a buzz of a sperm whale: any animal with quick clicks passes. That a row which the other does not have is none: without aim it hears faint rows worse, and a buzz points away from most places. And nothing on the likely buzzes of Blake from other times.

## Outcome, 27 December, 20:41 UTC

([output](both.txt), one line for each row and moment: [both.csv](both.csv))

| | The other recorder has the same quick row | |
| --- | ---: | ---: |
| **Both readers flag it, no even row** | **5 of 19** | **26%** (11 to 50) |
| Both flag it, with an even row | 5 of 5 | |
| Between | 24 of 44 | 55% (41 to 82) |
| Both call it none | 0 of 5 | |
| **Usual clicks on the same tracks** | **30 of 210** | **14%** (8 to 26) |
| By chance | 1 of 29 | 3% |

**By the rule it is not shown that the flagged rows without evenness are real quick rows.** The other recorder has more of them than of usual clicks, but the ranges touch. We had expected 50 to 80% of all flagged ones, it is 10 of 24, 42% (20 to 69). So about half of the flagged rows of Blake Escarpment have the word of the two models and nothing else, and the page of the table says so in its first lines.

**Looked at afterwards, no verdict:**

- **Four of these five are no chance find.** Their runs have 79, 73, 51 and 22 pulses, where the best of the 28 shifts has 18, 15, 12 and 12. So single rows without evenness are real. The measure of evenness misses some
- **Usual clicks pass more often than chance,** because two or three whales click at once, each with echoes, and both recorders hear them. Most of these runs are short. But six of the longest, 39 to 71 pulses, come from one recording, of 28 October 2019, 23:40 UTC, in which both recorders hear something quick for minutes
- **The test is weak for faint rows.** The other recorder is not aimed, so a row that it does not have is not refuted. The ten buzzes on which it was set up are those that both had in the table, the louder ones
- **The rows between do better than the flagged ones, 55 against 42%.** The ranges are wide and overlap. It does not speak for the words of the two readers as a measure of what is real there

*Corrections, 21:10 UTC. Our adviser (GPT-6.3 Astra) went through both recordings:*

- *One of the five passes is not its own. The row of 5 November at 353.92 s lies wholly inside another row, at 350.42 s, with which the test was set up, and 48 of the 51 pulses of its run are the same. Without it 4 of 18 pass*
- *A pass means a longer common run of energy peaks than at the shifts. It does not say that these are the clicks which our program had picked, nor that they belong to one animal. Usual clicks with echoes at equal distances can pass: one run of 14 is made of clicks 0.4 s apart, each with peaks some 119 and 268 ms later*
- *All five even rows come from the dates of the set-up*
- *22:40 UTC: the text above says 28 shifts and the whole row, the program takes 20 shifts or more and at most the first 8 s of a row. 16 of the 283 rows and moments that count had 22 to 27 shifts, because a recording ended, and 2 of the 73 rows are longer than 8 s. With exactly 28 shifts it is 5 of 19 without an even row, 28 of 202 of the usual clicks, 5 of 5 with an even row, 19 of 37 between and 0 of 4 that both call none. The reading stays: not shown*
