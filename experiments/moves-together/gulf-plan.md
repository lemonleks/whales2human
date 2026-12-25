# Plan: do whales that swim the same way click more alike in the inner Gulf of Maine?

Written 2026-12-23, 13:53 UTC, while the clicks of these recorders were still being searched and before any whale in them was tracked. Owner @abarsegov, with a Claude Code agent.

**Question.** At Blake Escarpment two whales that swim the same way click more alike than two that swim opposite ways ([page](../../discoveries/opposite-ways.md)). Does it hold elsewhere?

**What we know, and a mistake.** We meant to test this on the stations without distances: ADEON 2017-2019 and three years at the Northeast Channel. The program, the sets and the limits were written, and the development set gave no sign of it (+0.05, -0.22 to +0.30, [output](elsewhere-development.txt)). Then, before the plan was committed, we planted a likeness to see how sensitive the test is and forgot to shuffle the real paces first. The planted result, +0.43 where +0.17 was put in, gave the answer away. So that set is **exploratory** ([output](elsewhere.txt)):

| Same way less opposite ways, 95% | |
| --- | --- |
| Pairs up to 1.5 hours apart, 2,277 and 1,322 | +0.37 (+0.24 to +0.51) |
| One recording, 255 and 163 | +0.33 (+0.10 to +0.55) |
| Heard at once for two minutes, 172 and 115 | +0.30 (+0.01 to +0.59) |

**Test.** Five recorders of AEON inside the Gulf of Maine that nobody in this project has tracked: AEON2 (AMAR507, two deployments), AEON3 (AMAR679), AEON4 (AMAR929) and AEON5 (AMAR504). We know only in how many hours a 45-second sample held clicks. Click search, tracks, bearings and paces by the unchanged programs of [#2022](https://github.com/DenisSergeevitch/whales2human/pull/2022), with the ring-only fit where the usual one fails. Then [elsewhere.py](elsewhere.py), unchanged, once, when all five are done.

1. **Main:** two whales of one recording, both clearly moving. Held if the 95% interval of same way less opposite ways lies above 0. One whale heard twice cannot make this: it would have to jump 12 degrees within nine minutes, and the usual rate is 0.2 degrees a minute.
2. **Second:** pairs up to 1.5 hours apart, same rule. Here a whale heard twice can help.
3. **Against:** if the upper end of the first is below +0.17, the value at Blake Escarpment, the finding does not hold there.

If fewer than 60 pairs of either kind are found in one recording, the first has no verdict.

**Prediction.** Both held.

**Addendum, 2026-12-23, 14:13 UTC, before any whale of these recorders was tracked.** On the exploratory set we looked at what one whale heard twice can do. It swims the same way and clicks alike. Up to 1.5 hours apart, same way is +0.67 if the later whale is ahead, where the first may have gone, and +0.32 if it is behind the first, where the first came from ([output](elsewhere-certain.txt)). So the second measure alone proves nothing, and the +0.37 above is too large. We add:

4. **Two whales for certain:** pairs of one recording, and pairs up to 1.5 hours apart with the later whale behind the first. Same choice for opposite ways. Held if the 95% interval of same less opposite lies above 0. Program: [elsewhere_certain.py](elsewhere_certain.py). Exploratory set: +0.19 (+0.07 to +0.31), 891 and 690 pairs. Prediction: held.

If 1 and 4 disagree, we call the question open. Measures 1 to 3 stay as they are.

**Limits known now.** Whales far away change their bearing slowly, so their way is uncertain and the difference comes out too small. With [shuffled paces](elsewhere-planted.txt) and +0.12 planted, the second test finds it in 78% of runs at the size of the exploratory set.

## Outcome, 23 December 2026, 15:21 UTC

Scored once, [output](gulf.txt) and [whales that are two for certain](gulf-certain.txt). The usual fit of the array held at all five recorders, so the ring-only fit was not used. **We predicted that it would hold. It is open.**

| Same way less opposite ways, 95% | | By the rule |
| --- | --- | --- |
| 1. One recording, 61 and 28 pairs | +0.50 (-0.05 to +1.24) | **No verdict**, fewer than 60 pairs of one kind |
| 2. Up to 1.5 hours apart, 557 and 252 pairs | +0.24 (-0.05 to +0.59) | Not confirmed |
| 3. Against, upper end of 1 below +0.17 | no | Not refuted |
| 4. Two whales for certain, 195 and 121 pairs | -0.02 (-0.29 to +0.22) | **Not confirmed** |

The two parts of the fourth disagree: +0.50 in one recording, -0.15 (-0.45 to +0.11) for a later whale that comes from behind. We had judged the number of pairs by hours with clicks, and most of those hours held one whale.

**A flaw in the fourth measure, seen after the score.** A later whale from behind is not always another one. A whale that turned back is behind as well, on the opposite way and with its own pace. That makes whales on opposite ways too much alike and can hide a difference. So the fourth measure does not speak against the finding. It does not support it either.

**A second flaw, seen on 24 December.** Two rows of one recording can be one whale that fell silent and began again. With whales of one recording heard at once for two minutes, the fourth measure is -0.11 (-0.38 to +0.12) from 182 and 112 pairs. The verdict stays. The program now does this and prints the planned rule as "the first version".
