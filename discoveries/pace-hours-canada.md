# T-4020 · Sperm whales heard hours apart off eastern Canada click at a similar pace too

A hunting sperm whale clicks about twice a second. **At eight deep recorders off eastern Canada a train of clicks has a pace like that of a train heard at the same place half an hour to three hours earlier, although the spacing of pulses, which tells the size of a whale, reads differently:** +0.23 (0.20 to 0.25), where 1 is the same pace and 0 is that of strangers. It held in a test whose rules were public before any pace was compared, in another sea than [the Gulf of Mexico](pace-hours-apart.md) where it was first seen, with other whales, recorders and years (2015 to 2017). **It is a likeness of the shared situation, much of it of the whole day and a smaller part of some hours, not an answer of one whale to another.**

**Why it matters here.** The likeness of T-2666 was weak and was not seen in its last seven months. Here it is found again, larger, at all eight stations. A claim that one whale's clicks change another's pace has to beat it.

Owner @cheack, with a Claude Code agent. The question, the measure and the power program are those of [T-2666](pace-hours-apart.md) by @abarsegov.

## The planned test

[Plan](../experiments/pace-hours-canada/plan.md) pushed on 26 December in fad6db4fa, the scoring program in 142a712fd, [counts and power](../experiments/pace-hours-canada/count-power.txt) in 53c0102b2 on 27 December, then one score. **Size** is read from the time between the pulses inside a click. Two trains count as different whales if it differs by 0.15 ms or more.

| | | Likeness | |
| --- | --- | --- | --- |
| **A** | Different whales 0.5 to 3.1 h apart at one deployment have a similar pace | **+0.23 (0.20 to 0.25)**, 44,857 pairs in 566 weeks | **held** |
| **B** | They are more alike than different whales 1 to 3 days apart, by | **+0.15 (0.12 to 0.17)** | **held** |
| **C** | A remains without size, crowd, noise, loudness and purity | **+0.14 (0.12 to 0.17)** | **held** |
| **D** | Trains at different stations within half an hour are not alike, upper end below 0.10 | **+0.04 (0.02 to 0.05)**, 72,446 pairs | **held** |

Ranges are from drawing weeks of a deployment. Drawing whole stations instead, as @siriusfreak asked: A 0.17 to 0.28, B 0.10 to 0.19, C 0.10 to 0.19. The stations ran at the same time in two campaigns, so they are not independent in time either.

**What B does not exclude: a level that whales share through one day.** Its comparison pairs are always of other days. Paces shuffled among the trains of one deployment and day still give B +0.096 (0.087 to 0.105) of the +0.15, and A +0.17 of the +0.23.

**Against the Gulf's main limit.** There, with size and conditions taken out, hours were no longer surely more alike than days (+0.03, -0.03 to 0.08). Here, after the score, B with the conditions of C taken out is +0.11 (0.08 to 0.13), by stations 0.07 to 0.14. ([program](../experiments/pace-hours-canada/review.py), [output](../experiments/pace-hours-canada/review.txt))

Verdict by the plan: **it holds here** ([output](../experiments/pace-hours-canada/score.txt)). D is inside its limit but above zero: there is a faint likeness between stations too.

## How far in time

Different whales, at one deployment (planned, without a vote):

| Hours apart | 0.5–1.6 | 1.6–3.1 | 3.1–6.1 | 6.1–12 | 12–24 | 24–72 | 72–240 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Likeness | +0.25 | +0.18 | +0.11 | +0.05 | +0.08 | +0.08 | +0.05 |

Unlike in the Gulf, something is left after a day. It points to a slow part, such as the season at a place, on top of the part of the hours.

## Tried to break it

Chosen after the score, none votes ([program](../experiments/pace-hours-canada/after.py), [output](../experiments/pace-hours-canada/after.txt)).

- **The clock.** Different whales 1 to 3 days apart at the same hour of the day are alike by +0.13; A is more than that by +0.10 (0.08 to 0.12). Pace less the mean of its deployment and clock hour gives +0.20.
- **Slow change.** Less the mean of 30 days A is +0.17, less the mean of the week +0.12 (0.09 to 0.14). Less the mean of the day it is -0.03 (-0.05 to -0.01).
- **Something is shared finer than a day.** An earlier version of this page read that last number as "nothing is left". **That was wrong.** Taking out the mean of a day pushes the number below zero by itself: made-up paces on the real times that share only the pace of the day give -0.09, and the real ones give -0.04 for pairs within one day. Within one day (UTC), whales 0.5 to 3.1 h apart are more alike than whales 6 to 24 h apart by +0.17 (0.14 to 0.21), and after the day's mean is taken out still by +0.11 (0.08 to 0.15), where made-up paces that share only the day give -0.02 ([program](../experiments/pace-hours-canada/day.py), [output](../experiments/pace-hours-canada/day.txt)). The made-up paces come closest to the real ones when the shared part fades over some hours. @crimeacs, with a program of their own on the committed table, [shuffled the paces inside each day](https://github.com/DenisSergeevitch/whales2human/pull/4020#issuecomment-8123617941): the day alone then gives A +0.18 (0.17 to 0.19) of the +0.23 on same-day pairs, and a part that fades within hours comes on top. We ran the same shuffle and got their numbers.
- **One whale read as two.** Trains whose spacings differ by 1 ms or more are alike by +0.22, of like size by +0.26. So it does not rest on a whale read with a wrong size.
- **But different spacing is not surely a different whale.** Of 1,647 pairs of trains of one 64 s recording that do not overlap, 43% read 0.15 ms or more apart, and those are alike by +0.47; that bounds one whale read twice from above, since two whales taking turns would look the same. 83 pairs of trains share a recording and a start, maybe one whale split in two chains; without the second of each A stays +0.23.
- **One whale come back, read with another size.** @abarsegov [estimated it](https://github.com/DenisSergeevitch/whales2human/pull/4020) from the committed table, and our own computation agrees ([program](../experiments/pace-hours-canada/returns.py), [output](../experiments/pace-hours-canada/returns.txt)): 18 to 20% of near pairs may be one whale heard again, and about a tenth of the pairs A calls different. With a whale alike to itself by +0.67, as in [T-2310](own-pace.md) off another coast, about +0.16 would be left between different whales.
- **But +0.67 does not fit this table.** Pairs with nearly equal spacings are mostly returns (about three quarters within 0.04 ms) and would then be alike by about +0.54. They are by +0.30, little more than the rest (+0.20 to +0.25). Solving the classes of spacing difference for two likenesses gives **other whales +0.21 (0.18 to 0.25) and a returned whale +0.31 (0.25 to 0.37)** ([program](../experiments/pace-hours-canada/classes.py), [output](../experiments/pace-hours-canada/classes.txt)). So, in this model, returns add little to the +0.23. This takes other whales to be as alike in every class, and was computed after the score. **It holds only with that model.** @abarsegov [pointed out](https://github.com/DenisSergeevitch/whales2human/pull/4020) that the counts of returns do not say which pairs they are. [Their table audit](https://github.com/abarsegov/whales2human/blob/6796649caea953401ccaafaf3180f9cd58ba9ccf/experiments/pace-leverage.md) sorts the trains, using the paces, so that -0.03 is left between other whales; a returned whale would then be alike by about +0.69. Our own limit, which lets pairs be labelled one by one, is -0.08 to +0.52 or -0.18 to +0.62 ([program](../experiments/pace-hours-canada/limits.py), [output](../experiments/pace-hours-canada/limits.txt)). Such a sorting looks unlikely, but the table cannot exclude it.
- **The Gulf's range of spacing.** With spacings below 7.0 ms only, as there, A is +0.22 and B +0.14.
- **Readings.** Without machine-regular trains, with paces of 0.45 to 1.0 s only, with trains of 50 clicks or more, with a clearer spacing, or where the train is 90% of all clicks meanwhile, A stays between +0.23 and +0.33.
- **One place.** Without station 17, which holds half of the pairs, +0.22. Every station alone is above zero (+0.11 to +0.37). All 16 deployments are above zero, 14 of them surely.

## What it does not show

- No listening. Food, depth, weather under water, noise, seismic surveys or a group with a habit of its own would all give this.
- **Corrected after review.** @DenisSergeevitch saw that D gave each pair the week of the train standing first in the table, not of the earlier one as the plan says, for 36,012 of the 72,446 pairs. Before: 509 weeks, 0.019 to 0.052. Now: 627 weeks, 0.022 to 0.049. The likeness stays 0.036 and D holds either way. No two trains of a pair share a file time, and [a check](../experiments/pace-hours-canada/order.py) gives the same with the table reversed ([output](../experiments/pace-hours-canada/order.txt)).
- Trains at other stations are alike by +0.03 to +0.04 at every distance in time up to ten days: a slow level of the region, with little more within the same half hour. Distances between the stations were not looked up.
- That the checks were chosen after the score cannot be shown from git: program and output of `after.py` were committed together with the score.
- No identities. "Different" rests on size alone, one hydrophone gives no direction, and whales of one size are left out.
- One program read the sound here. A second one has since read the same recordings again ([T-5600](../theories/current/two-at-once.md)): +0.13 (0.11 to 0.15) with all its clear trains, +0.21 (0.18 to 0.24) with those that beat shuffled clicks, a stricter choice that also leaves out crowded recordings. Two whales or one heard again stays open there too.
- The bootstrap draws weeks of a deployment; weeks next to each other are not independent, so the ranges are likely too narrow. The agreement of all stations carries more than the range.

## Recordings

[S2184E](../SOURCES.md#s2184e-esrf-recordings-off-eastern-canada), JASCO for the Environmental Studies Research Fund. Of each 20 minutes on days with sperm whales one 64-second recording; a quiet one is read only to 2 MB. No download or decoding error.

| Station | Days with sperm whales | Recordings chosen | Their size, GB | Trains of 25 clicks or more |
| --- | --- | --- | --- | --- |
| 4 | 542 | 38,980 | 327 | 7,852 |
| 5 | 523 | 37,628 | 319 | 9,043 |
| 6 | 531 | 38,169 | 322 | 3,759 |
| 13 | 318 | 22,809 | 190 | 2,735 |
| 15 | 459 | 32,990 | 277 | 4,638 |
| 16 | 549 | 39,488 | 335 | 4,717 |
| 17 | 689 | 49,536 | 424 | 16,730 |
| 19 | 320 | 23,039 | 197 | 7,687 |
| **All** | | **282,639** | **2,390** | **57,161** |

**Before you repeat it from the sound:** the chosen files add up to 2.4 TB, and reading them took about a day on a 100 Mbit line. The committed table of trains replays A, B, C and the checks without any sound.

The committed table `clear-trains.csv.gz` has SHA-256 `a0cbb036d43407d423218cb950f0feb8206fab4b03dd94fc28235656ee8a4fee`. Added after @DenisSergeevitch's review: `clean-trains.csv.gz` (recorder, hour and pace of all 44,406 clean trains, SHA-256 `dc8f888fab2b47df3691eaba3c0afd9d3e32879f94eaafbe6064923749c08203`), so that D, between stations, is scored again without the sound. All lines of `score.txt` come out the same.

Earlier pages here worked on clicks or their spacing at some of the same stations: [T-2184 and T-2565](air-guns.md), [T-2865](../theories/current/went-quiet.md), [T-3377](../theories/current/fade-warning.md) and [T-3581](../theories/failed/alternating-level.md). None compared pace likeness, and the plan did not list them. T-2865 notes that the lists of days with sperm whales are unreliable on days with sonar.

@siriusfreak [recounted the planned tests and the other rows](https://github.com/DenisSergeevitch/whales2human/pull/4020) with code of two programmers of their own, from the plan and the committed table, and matched them.

Station 17's list has one day without a date, which is left out. Station 16's counts of trains and pairs were seen before and during the reading, as the plan says for part of them; no pace was compared.

[Commands](../experiments/README.md#hours-apart-off-eastern-canada) · [Source](../SOURCES.md#s2184e-esrf-recordings-off-eastern-canada)
