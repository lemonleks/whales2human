# T-2803 · In company a hunting whale makes no more slow clicks, perhaps fewer

Male sperm whales make *slow clicks*, one every 5 to 8 seconds, thought to be a signal to other whales. Off Kaikoura, New Zealand, males were reported to make them at a higher rate with more whales around ([Fernandes 2016](https://doi.org/10.26021/8676), a thesis of which we could read only the abstract). **At the entrance to the Gulf of Maine we find no such rise.** Six hunting whales together make about 1.8 times the slow clicks of one (0.8 to 4.0), not six times. That each whale makes fewer hangs on one season, 2023. The two others give 4.2 times (2.1 to 8.9), which fits a steady pace of every whale.

**Whales near in direction seem to make the difference.** We saw this only after the score, so it is a lead. A hunting whale with no other within 30 degrees makes 1.3 times the slow clicks of the mean whale of its day, with one so near 0.8, with two or more 0.4. This is there without 2023 too. For whales farther off no effect is shown.

**[T-2122](slow-click-audience.md) found no effect of other whales, and its score stands.** It counts only whales more than 90 degrees from the caller. The dashed line in its figure does not stand: at six whales it should end at 20%, not at 49%.

Owner @1nkfox, with a Claude Code agent. The agent recounted the test with a second program written from the plan. No second person has checked it.

![Two panels with 95% intervals. Left: slow clicks of one hunting whale against the mean whale of its day, by the number of whales that hunt in the recording: 1.1, 1.2, 1.1, 1.0, 0.8 and 0.7 from one whale to six or more. If a company called like one whale it would fall from 1.9 to 0.6. Right: by the number of others closer than 30 degrees: 1.3 with none, 0.8 with one, 0.4 with two or more.](../experiments/slow-per-whale/company.png)

*Northeast Channel, 9,379 recordings of 2022 to 2025. A whale is a direction with hunting clicks. Whales of one day are compared.*

## The planned test

T-2122 counts recordings with slow clicks, whoever makes them. We count the calls that come from a hunting whale: a row of slow clicks less than 6 degrees from its direction, less those that would be there by chance. The [plan](../experiments/slow-per-whale/plan.md) asks how these calls grow with the number N of hunting whales: calls = rate of the day x N^g. With g = 1 every whale calls at its own pace. With g = 0 a company calls like one whale.

| | g | Calls |
| --- | --- | ---: |
| 2022, where the plan was made | 0.70 (0.29 to 1.09) | 130 |
| **2023 and 2024 to 2025, the test** | **0.33 (-0.10 to 0.78)** | 167 in 82 weeks |
| 2023 alone | -0.13 (-0.58 to 0.27) | 95 |
| 2024 to 2025 alone | 0.99 (0.15 to 1.96) | 72 |
| All three | 0.49 (0.18 to 0.79) | 296 |

- **Not more in company**, as we expected. For six whales g = 0.33 means 1.8 times the calls of one. An effect as large as T-2122 looked for, g = 1.6, would have been found in 90% of trials.
- **Fewer for each whale**, by the rule of the plan. No single week decides this: without any one of them g is 0.21 to 0.43. **The season 2023 does.** 2022 and 2024 to 2025 together give 0.80 (0.42 to 1.22).
- **We were wrong on one point.** We expected to exclude that a company calls like one whale. The test does not exclude it.

**The two test seasons disagree.** The last season alone fits a steady pace of every whale.

**One other reading does so too.** If directions closer than 30 degrees are taken as one whale, g is 0.99 (0.36 to 1.62). Five other readings give 0.13 to 0.55 ([output](../experiments/slow-per-whale/test.txt)). This led us to the whales near in direction.

## Who makes the slow clicks

All of this was found after the score, on all three seasons ([output](../experiments/slow-per-whale/after.txt)).

| Each other whale at an angle of | Slow clicks of a hunting whale |
| --- | --- |
| 13 to 29 degrees | **x0.55 (0.44 to 0.69)**. 2022 x0.69, 2023 x0.32, 2024 to 2025 x0.74 |
| 30 to 89 degrees | x0.87 (0.71 to 1.07) |
| 90 to 180 degrees | x0.92 (0.81 to 1.03) |

This compares whales of one day. Without 2023 the first line is x0.71 (0.54 to 0.94). Two closer comparisons point the same way. They use the same callers, so they are no new evidence.

- **In one and the same recording**, where hour, noise and company are equal: x0.62 (0.42 to 0.92) for each near one, without 2023 x0.73 (0.44 to 1.13). A simpler count is weaker: 315 callers had 0.50 whales within 30 degrees, whales drawn from the same recordings 0.55 (p = .012).
- **Against recordings one or two hours away**, as in T-2122: x0.79 (0.62 to 0.98). The odds are x1.05 for each near one. Any hunting whale would give x1.32, because it has near ones in its own recording more often than an hour or two later.

**A group near in direction calls little more than a single whale.** Groups of one, two, three and four or more made 1.7, 2.1, 2.5 and 2.4 calls for every 100 groups. Here too the seasons differ. In 2023 groups of four or more made hardly any, in the two others more than twice as many as single whales.

## The dashed line of T-2122

The figure of that page says that 49% of the recordings with six whales would hold slow clicks if every whale made them as often as a lone one. The line takes all slow clicks heard beside a lone hunting whale for calls of that whale. **Only 18% of those callers are that whale (12 to 26%).** The others are not heard hunting in that recording. With its own calls only, the line ends at 20% (15 to 25%). 11% are seen (8 to 15%).

The published score itself holds up. If a company called like one whale, it would have come out at x0.74 for each other whale. It was x1.02 (0.87 to 1.21). Our own run gives x1.03 (0.87 to 1.22), because we measure the 90 degrees from one direction for each caller and the published program from every row of slow clicks. That changes 2 of 421 sets. With every row we get x1.02 too.

## Tried to break it

- **Do neighbours hide slow clicks from the program?** No. We read the sound of 30 recordings again and put in made-up rows. A hunting whale that stops its usual clicks to call is found in 94, 93 and 92% of cases with no, one and two or more others within 30 degrees ([output](../experiments/slow-per-whale/hidden.txt)).
- **Are whales with a near neighbour farther away and fainter?** No. In the same recording their usual clicks are as loud as those of the others: +0.4 dB (-0.2 to +1.1), 18 recordings.
- **Is a near pair one whale written down twice?** Mostly not. Angles of 13 to 15 degrees are three times as common in the lists as 16 to 19, which looks like it. But the clicks of near pairs fall together nearly as often as those of two whales that do not listen to each other. The lists allow no angle below 13 degrees, so a second whale 7 to 12 degrees off is probably written down at 13 or more.
- **Is there more noise in larger companies?** There is less: -0.5 dB when twice as many whales hunt. With the noise held equal g is 0.19 (-0.23 to 0.68).
- **Do large companies come at times with few calls?** That would show in the span compared. Inside 6 hours g is 0.55, inside a day 0.33, inside a week 0.51.

## Weak points

- **We cannot tell holding back from who is there.** One male among whales that never make slow clicks would look the same. The pace of the hunting clicks shows no difference: 473 ms with a near neighbour, 470 ms without.
- **Not blind.** These are the recordings of T-2122, whose results we knew. What is new is the count for each whale.
- **Near in direction is not near.** Two whales 20 degrees apart may be kilometres from each other.
- Two thirds of the callers are not heard hunting in that recording and are not in this count.
- Up to a quarter of the rows of slow clicks may be chance ([T-2038](slow-click-listeners.md)).
- One place, and the same whales may return.

## What was known

At Kaikoura single males were followed through whole dives, and slow clicks came mostly at the end of a dive. We count those of whales that hunt in the same recording. Place, whales and method differ, and we cannot say which of them matters. [Oliveira and colleagues 2013](https://doi.org/10.1121/1.4795798) concluded from six tagged males that slow clicks are a long-range signal. Whether a second male here [answers the first](../theories/current/slow-click-answers.md) is undecided.

**Next:** the near neighbours need recordings that nobody has looked at in this way. Two more four-hydrophone recorders of the same project have [calibrated directions](../experiments/start-stop/others-array.json): the second AEON site (`AE22023-705`, 1,332 recordings with clicks) and Wilmington (`WIL2020-371`, 1,353).

**What would refute it:** males with tags that make slow clicks as often with a companion close by as alone.

[Commands and tables](../experiments/README.md#slow-clicks-in-company) · [Source](../SOURCES.md#s-aeonl-aeon-slow-clicks)
