# T-2613 · Hunting whales turn together at other places too

**Not shown.** At nine places away from the Blake Escarpment, a hunting sperm whale did not turn when its neighbour turned, as far as we can see. The common part of their turning is **+0.055 (−0.204 to +0.300)**, where 1 means that all turn as one and 0 that nothing is shared. Whales that copy 80% of their neighbour's turning would give +0.398 on average and are excluded. **Copying of half is on the edge, and of a third is open.**

[T-2229](../current/unseen-turns.md) had found the same at one site, and there copying of half was excluded. It asked for this test at another place. So in two separate sets of recordings, whales that hunt together do not turn together in any strong way.

**In plain words:** when a whale you hear changes its way, that does not tell you that the whale next to it will do so too.

Exploratory: the recordings had been used before for other questions, not for this one. It does not show that whales ignore each other, and no progress check moves.

@sergekzhr with Claude Opus 5.6 · [#2613](https://github.com/DenisSergeevitch/whales2human/pull/2613) · 24 December 2026 · [Plan, committed before the score](../../experiments/turns-elsewhere/plan.md) ([`e358618`](https://github.com/sergekzhr/whales2human/commit/e3586180ca1947f0d0b6e2692882b0cd144731b9)) · [Outputs](../../experiments/turns-elsewhere/results/) · [Replay](../../experiments/README.md#turns-elsewhere)

## How we asked

A recorder on the sea floor hears from which direction each whale clicks. The direction drifts as the whale swims. If it turns, the drift changes. We took bearings that @abarsegov had worked out for recorders of the AEON and ADEON networks, 2017 to 2025, and asked: when the drift of one whale changes, does the drift of the next one change as a common turn would make it?

- **Same side** of the recorder: a common turn changes both drifts the same way round. **Opposite sides:** opposite ways. That separates turning whales from a turning recorder.
- A steady course counts for nothing, so a [shared course](../../discoveries/shared-course.md) cannot pass for a common turn. [Made-up whales](../../experiments/turns-elsewhere/results/straight.txt) with one straight course and no common turns give +0.003.
- 1,943 pairs in 1,297 recordings, 386 days, 185 weeks: Northeast Channel 1,050 pairs, Jordan Basin 363, Virginia canyons 258, Hatteras 108, 85 km inside the Gulf of Maine 96, four other places 68. No recording of T-2229 is among them.

## Result

| Common part of the turning | Value (95%, whole weeks drawn) |
| --- | ---: |
| **Real whales, the planned score** | **+0.055 (−0.204 to +0.300)** |
| Real tracks, each mirrored or not by a coin | −0.289 to +0.280 |
| Same, with 30% of the turning copied a minute later | +0.220 on average |
| Same, 50% copied | +0.316 |
| **Same, 80% copied** | **+0.398** |
| Same, all whales turn as one | +0.741 |

**By the letter of the plan copying of 50% is excluded too: +0.300 lies below +0.316. We do not count that.** With other random draws the upper end runs from +0.283 to +0.330, and the second program gave +0.317. A value as low as ours came up in 4.2% of the runs with 50% copied, 1.8% with 80% and 17% with 30% ([output](../../experiments/turns-elsewhere/results/later.txt)).

| Tried to break it, as planned | Value (95%) |
| --- | ---: |
| At least 25 degrees apart | −0.083 (−0.490 to +0.245) |
| At least 45 degrees apart | −0.027 (−0.451 to +0.319) |
| Without the heaviest week, the two, the five heaviest | +0.066, +0.076, −0.036 |
| AEON recorders, ADEON recorders and Wilmington | −0.011, +0.137 |
| Same side of the recorder | +0.109 (−0.276 to +0.508) |
| Opposite sides | −0.337 (−1.335 to +0.297) |
| Exactly two whales in the recording | +0.123 (−0.355 to +0.599) |
| Days up to three apart as one encounter | +0.055 (−0.203 to +0.300) |

No place alone lies above 0, and one recorder with 16 pairs lies below. Each alone is [too small to say more](../../experiments/turns-elsewhere/results/score.txt). In T-2229 one season of three had stood out, +0.504. Nothing like it shows here, though its unit is not quite ours.

## Is the wandering of the bearings real turning?

This is the weak point. If part of it were an error that lasts for minutes, real copying would look smaller than it is. After the score we looked at single whales.

- **Compared with the course that lasts, its size fits at four places, not at two.** Where distances are known (T-2229), turning has 0.6 to 1.25 times the variance of the lasting course. Here it is 0.76, 0.83, 0.89 and 1.10 at 85 km inside the Gulf, Hatteras, Jordan Basin and the Virginia canyons. At the **Northeast Channel it is 4.4**, and at Wilkinson Basin no lasting drift is left at all. The wandering itself is not unusual there, 0.42 and 0.61 degrees a minute against 0.36 to 0.82 at the four others. The lasting drift is what is small. Either the whales mill about, or the bearings carry a slow error. These data cannot tell.
- **Only the four places that fit:** +0.016 (−0.321 to +0.322), 825 pairs. Scrambled tracks there with 80% copied give +0.381, with 50% +0.326. The same answer.
- **Loudness helps little.** A near whale is loud, and its bearing should wander more. The loudest quarter wanders by 0.51 degrees a minute and the faintest by 0.35, but the two quarters between are out of order.

**A trap for others.** If the vertical of the recorder is set wrong by 10 degrees, six ways of doing so give +0.07 to +0.56. So a wrong vertical makes common turning out of nothing. Whoever finds whales turning together with such a recorder should check this first.

## Could one whale count as a pair?

The pair rule does not ask whether two tracks share clicks, so one whale heard in two directions could pass as two. The maintainer raised this in his review. @abarsegov had already tested many of these pairs for echoes and split click trains, and one whale has one click pace. [Checked after the score](../../experiments/turns-elsewhere/results/twins.txt):

| Pairs | Common part of the turning (95%) |
| --- | ---: |
| Passed the click test, or untested with paces more than 3% apart, 1,336 pairs | −0.088 (−0.362 to +0.197) |
| Could be one whale: failed the test, or paces within 3%, 209 | +0.099 (−0.956 to +1.455) |

The rows share 105 pairs that passed the click test although their paces are within 3%. The answer does not come from doubled whales. For 503 pairs neither check exists. They give +0.348 (−0.280 to +0.861).

## What this does not show

- That whales ignore each other. A weak copy, a turn now and then, or one after a certain call would pass unseen.
- Anything about codas. These are hunting clicks.
- Who leads. A turn copied 60, 120 or 240 s later gives +0.031, +0.187 and −0.406, all with 0 inside.
- Turns in metres. The distance of the whales is unknown.
- Independent whales. The same animals may come back, and the whales of the Gulf of Maine are mostly large males.

## Next decisive test

To exclude copying of 30% this way takes about three times as many pairs, some 6,000. Better are tags with a heading on two whales of one group: they show the turn itself and whether one heard the other. If neighbours there share more than 30% of their turning, this page and T-2229 looked in the wrong place.

## How it was checked

- [check.py](../../experiments/turns-elsewhere/check.py) was written from the plan's text and shares no code with [the first program](../../experiments/turns-elsewhere/elsewhere.py). Same 12,036 whales, 1,943 pairs, 185 weeks and +0.055 (−0.215 to +0.317). Both are by the same agent.
- **@DenisSergeevitch recounted it** with separate code from the ten tables ([#2613](https://github.com/DenisSergeevitch/whales2human/pull/2613)): the same pairs and weeks, +0.055 (−0.203 to +0.305), the cuts by angle and side and the four largest places. In 36 mirrored worlds with 80% copied he got +0.406 on average.
- Corrected after his review: we had written in LOG.md and SOURCES.md that the wandering at the Northeast Channel is larger than swimming would give. The outputs do not show that.
- **The first run stopped after the planned score**, at a recorder with 13 pairs, where some draws could not be solved. We changed only how such draws are treated. The score did not change.
- The clicks were not detected again. We rely on the published bearing tables. Others [checked some of them against the sound](https://github.com/DenisSergeevitch/whales2human/pull/1782).

Bearings by @abarsegov from [AEON](../../SOURCES.md#s-aeon-aeon-recordings) and [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences, NOAA NCEI.
