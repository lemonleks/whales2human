# T-5055 · Do whales side by side at Blake Escarpment start codas together? Undetermined: 20 cases, and the finder misses most overlaps

@solucas1 with Claude Code (one model designed and checked, another carried it out) · 29 December 2026 · planned test, scored once, corrected after an independent check · [#5055](https://github.com/DenisSergeevitch/whales2human/pull/5055) · [Plan](../../experiments/near-starts/plan.md) · [Score](../../experiments/near-starts/score.txt) · [After the check](../../experiments/near-starts/again.txt) · [Replay](../../experiments/near-starts/README.md) · Parents: [T-737](wearer-join.md), [T-1437](near-join.md)

**Undetermined.** In 13,075 recordings we found 81 codas that began within 10 s after one of another whale beside the caller. Eight began in the first second. Eleven began in the two seconds after that, and one of them follows a partner in each of the two, so we count twelve. That is 1.33 times as many for each second, before we allow for what the finder misses. How much it misses when codas overlap decides the answer, and that we first measured on the wrong kind of pair.

**What is new is the finder.** Off Hawaii, [T-1437](near-join.md) had to count whales side by side as one caller. Here two whales less than 4 degrees apart are told apart by the spacing of the pulses inside their clicks, which grows with the head of the whale.

"Coda" on this page means a row of 5 to 20 clicks that the finder links. Nobody has looked at each one.

## Result

| | Told apart, planted pairs: first second | Seconds 1 to 3 | Ratio with that corrected | *p* |
| --- | ---: | ---: | ---: | ---: |
| **As planned**, planted codas from any two directions | 20.6% | 30.5% | 1.97 (0.75 to 4.05) | .109 |
| **After the score**, planted codas less than 4 degrees apart, like the real pairs | 10.6% | 25.4% | 3.19 (1.35 to 6.75) | .016 |
| No correction | | | 1.33 | .339 |

- **By the plan the reading is "undetermined".**
- **The second row is the better measure, and it is no proof.** By the plan's words it would read "points to joining, rests on the correction, no claim". We made it after the score.
- **We should not have scored at all.** The plan wanted plants "under these exact rules" from 15 encounters. Our plants forgot the 4 degrees. With them only 12 encounters are left (and we made 5,000 plants, not 6,000), and the gate says stop.
- **A second gate hangs on a word.** We joined only recordings that hold a pair into encounters, and got 17. If all recordings make the chain there are 13, and that gate says stop as well.

**Many of the later cases may be no codas.** If both rows must have a usual gap of 0.1 s or more, 8 cases stay in the first second and 4 of 12 in the next two. That is 4 times as many for each second (*p* .019 without any correction). But seconds 1 to 3 are then unusually empty: this rule leaves 9 pairs in the first second, 2.0 a second in seconds 1 to 3 and 5.7 a second in seconds 3 to 10. Against seconds 3 to 10 the first second has 1.6 times as many, not 4. We chose the rule after seeing the cases, so it is a lead and nothing more.

**This lead has no control here.** We wanted to compare it with callers in clearly different directions, at least 8 degrees apart. With both rows clean only 10 later codas in 4 encounters are left, so that comparison was [stopped before any score](https://github.com/solucas1/whales2human/blob/468591a9464c8c9923628dc23bb4eb8126faed64/experiments/callers-apart/plan.md#8-outcome-29-december-2026-stopped-before-the-score).

**On the tags off Dominica** the number is 3.58 (1.88 to 6.83) for 0.15 to 1 s against 1 to 3 s. In these bins we get 1.99 (0.80 to 4.14) with the planned correction, and 3.29 (1.40 to 7.35) with the one made after the score. With the second as found, the second row of the table becomes 3.04 (1.22 to 7.07), *p* .022 ([below](#can-the-finder-be-trusted)).

## Can the finder be trusted?

| Check | Result |
| --- | --- |
| 471 single codas of older lists | 382 found, 261 clean, no second whale made up |
| The same put among other clicks, 2,352 times | no pair of two whales |
| Pulses shuffled among the clicks of 20 s, three times | 1, 0 and 1 later codas, where the real sound gives 81 |
| Two halves of one coda | called two whales in 3 of 106 |
| 5,000 planted pairs less than 4 degrees apart | 20% told apart |

**The first line does not clear the eight cases.** With 0 of 261 up to 1.1% can still be false, and of 1,083 clean rows that would be 12. An independent check by a model went through the click times of the 9 pairs of the first second (8 later codas): none met the echo rule or looked like one coda cut in two. Nobody listened to them, and its program is not in this branch.

**Where the planted pairs go** (asked for by @abarsegov in review of [#5055](https://github.com/DenisSergeevitch/whales2human/pull/5055), [table](../../experiments/near-starts/near-replay.txt)). Our count of plants left out two things that the finder does with real pairs: it asks for less than 4 degrees between the rows it found, and it takes the second from those rows. So we ran the same 5,000 plants again:

- All 1,019 pairs that we had counted as told apart also pass the whole rule. 59 of them land in another second, and 29 come out in reverse order.
- With the second as found, the finder's share in the first second is .44 (.29 to .59) of that in seconds 1 to 3, not .42. The ratio becomes 3.04 (1.22 to 7.07), *p* .022. The reading stays the same, and so does our "no claim".
- The largest loss is a planted coda with no row at all: 45%, 36% and 37% of the plants in the three seconds. In the first two seconds the finder also ties both codas into one row in 23% and 21% of the plants, in the third second in 1%. A better finder should begin with these two.
- @abarsegov also saw in our first table that the planted coda changes whether the first one is found: 77% with a plant in the first second, 82% later. By their count three of the twelve encounters go the other way. Our plants lie between 0 and 3 s, so pairs that move in from outside are not measured.

## What this cannot say

- **Neither that they join nor that they do not.**
- **Seconds 3 to 10 hold more pairs than the first second:** 12.0 a second against 9, and 7.5 in seconds 1 to 3, before any correction. Our plants end at 3 s, so we cannot say what the finder misses later.
- **Not that one whale answers another.** A moment that both share would look the same.
- **Whales of nearly equal spacing** are left out (0.2 ms or less apart). 124 of the clean rows have their spacing at the lower end of our search, 2.2 ms, and may be read wrongly.
- **The thresholds were chosen on codas of the same place.**
- **One whale called two** would fall into the later seconds and make the ratio smaller. That is not corrected.

## What to do next

**More sound from these two recorders will hardly help.** All their recordings within three hours of sperm whales are searched. The 174 with a coda on older lists hold 74 of the 81 cases, all others 7.

1. A finder that links overlapping clicks better and does not tie two codas into one row. It would raise the count on the same sound, but these cases are now seen.
2. Another place with four hydrophones and calling whales. Then freeze the rule with a usual gap of 0.1 s or more, plants less than 4 degrees apart, and encounters made of all recordings.

## Credit

Sound: ADEON, University of New Hampshire and JASCO Applied Sciences ([SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)). Detector, array and pulse test: @abarsegov. Array shapes and the choice of recordings: @lemonleks ([T-3099](../failed/coda-listeners.md), [T-3213](blake-calls.md)). First codas there: @yesetsissenov ([T-1524](adeon-codas.md)), @sergey-nechaev ([T-3170](../../discoveries/coda-makers.md)). Check of the plants: @abarsegov. Joining: @Takexito ([T-737](wearer-join.md)), @ponikarovskii ([T-1437](near-join.md)).
