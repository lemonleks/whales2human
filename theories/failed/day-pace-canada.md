# Do hunting whales click faster by day off eastern Canada too?

A hunting sperm whale clicks about twice a second. [T-2273](../../discoveries/pace-by-day.md) by @abarsegov found less time between clicks by day than in the evening at the entrance of the Gulf of Maine (−9%) and at Blake Escarpment (about −5%). We asked the same at six recorders off Newfoundland and Labrador, from May to November, with the measure of that study [adapted to one hydrophone](../../experiments/day-pace-canada/plan.md#the-rule-of-t-2273-word-for-word).

**Not at these six places taken together. The time between clicks is 0.9% shorter by day (from 2.5% shorter to 0.5% longer), and that only just excludes a difference of 5%.** It does not mean that there is no difference. One or two percent fits well, and in the worst case we allow for, even the 4% found off Virginia to Florida does.

**The places differ among themselves, from −10% to +15%, and in the sum this cancels almost to zero.** That is more than chance gives, but only if the recorders' clocks are right, and other whales by day than in the evening could make it. We saw this after the score.

By day is 6 to 15 hours by the sun, evening 18 to 24. In brackets are 95% ranges, from drawing whole weeks 4,000 times. The first year is August 2015 to July 2016, the second July 2016 to July 2017.

| Station | Time between clicks, day against evening | First year | Second year | Recordings by day, evening | Clock confirmed |
| --- | ---: | ---: | ---: | ---: | --- |
| 16 | −10% (−13 to −7) | −10% (−15 to −5) | −10% (−14 to −6) | 1,365, 711 | no |
| 17 | −2% (−4 to 0) | −2% (−6 to +1) | −1% (−3 to +1) | 2,300, 1,521 | no |
| 13 | +2% (−2 to +6) | +1% (−8 to +16) | +2% (−2 to +6) | 878, 343 | weakly |
| 19 | +3% (0 to +6) | +6% (+3 to +8) | +1% (−2 to +5) | 1,144, 931 | yes |
| 15 | +5% (+2 to +11) | +13% (+5 to +26) | +3% (−1 to +8) | 478, 302 | yes |
| 14 | +15% (+4 to +27) | +24% (+12 to +51) | +4% (−14 to +18) | 216, 85 | yes |
| **All six, planned** | **−0.9% (−2.5 to +0.5)** | | | **6,381, 3,893** | |

By the plan no station alone gets a verdict. Station 14 has few recordings: with every day counted once its range reaches −1%. Station 16 is the only one whose whole range lies on one side of zero in both years, with two instruments. But its clock is not confirmed.

**For T-2273 this supports what it says itself:** a faster pace by day belongs to some places and is no rule for the species. [Four places in the Pacific](pacific-pace-hour.md) said the same. It says nothing for or against whales listening to each other.

Owner @codeproger, with a Claude Code agent (Opus 5.6). [Plan](../../experiments/day-pace-canada/plan.md) public in commit [`6a4fc5397f`](https://github.com/codeproger/whales2human/blob/6a4fc5397f47c707926323db8de791d6912f554a/experiments/day-pace-canada/plan.md) on 27 December 2026 before the one score. A second agent of the same model reviewed the plan, compared the two functions of our program that hold the rule with its text, and then wrote its own program from that text. A third one tried to break this page and changed it. No person has listened to the sound or checked the study.

## Why the answer is only just a no

The plan asks that the lower end of the range stay above −3.5% after two corrections, for noise and for company. We listen with one hydrophone, which may show only 69% of a difference, so 3.5% here stands for 5%.

- **It passes by 0.03%.** Without the correction for company it would pass by 0.8%.
- **Company decides.** A second whale in a recording shortens the time between clicks that our program reads. One is noticed less often by day than in the evening: in 2.1 of 100 minutes with a whale fewer (4.0 to 0.2). So company may hide some of a faster pace by day, and the plan takes the worst end, 4.02. At 4.19 the answer would be "not clear".
- **The random draw hardly matters.** The plan fixes it. With 200 draws, the planned one among them, the answer is "no" 197 times and "not clear" 3 times.
- **The way of counting does.** Of seven other planned readings of all six stations four would say "no" and three "not clear": every day counted once, without intervals of 1.4 s or more, and without the fullest week. The last two miss by less than 0.1%, every day once by 1%.
- **The day on which a week starts does not.** Added on 2 January 2027 by @chiliec: all seven starts say "no". Blocks of 14 days, without a vote, say "not clear" ([check](../../experiments/day-pace-weeks/README.md), [#5540](https://github.com/DenisSergeevitch/whales2human/pull/5540)).
- **The second program agrees:** −0.9% (−2.4 to +0.5), the same recordings and weeks, "no", by 0.09% ([program](../../experiments/day-pace-canada/second.py), [output](../../experiments/day-pace-canada/second-score.txt)).

([Score](../../experiments/day-pace-canada/score.txt), committed before anybody read it, and [what we ran after it](../../experiments/day-pace-canada/after.txt).)

**One departure from the plan.** It says "the logarithm of the middle interval". Our program takes the middle of the logarithms, which differs a little when the number of intervals is even. The published score stays as it is. By the text the difference is −0.009255 in the logarithm instead of −0.009256, and the answer is the same by the same distance.

## Against the places of T-2273

| Time between clicks, day against evening | |
| --- | --- |
| Entrance of the Gulf of Maine, 2023 to 2025 | −9% (−13 to −4) |
| The same place with one hydrophone, as here | −9% (−12 to −7) |
| Off Virginia to Florida, mainly Blake Escarpment (98.33% range) | −4% (−6 to −2) |
| **Six places off eastern Canada together, planned** | **−0.9% (−2.5 to +0.5)** |

The range of the six places does not meet that of the entrance of the Gulf. It just meets the one off Virginia to Florida. Station 16 alone lies in the range of the entrance. This comparison was made after the score.

## Do the stations really differ?

Not planned, and chosen after we saw the table. ([Program](../../experiments/day-pace-canada/after.py), [output](../../experiments/day-pace-canada/after.txt).)

**The measure.** The score compares each recording with the usual pace of its recorder in the 7.5 days before and after. For every station we take the mean by day less the mean in the evening, in logarithms. Then the standard deviation of the six numbers, each weighted by the station's recordings at any hour. It is 0.056, so the stations are typically 6% apart.

**The chance.** For every week of a recorder (weeks in world time) we add one random number of hours from 0 to 24 to the solar time of all its recordings, past midnight back to 0, and pick day and evening again. So the order of the hours in a week, the paces and their likeness from hour to hour stay as they are. Only the link to the sun is cut. We did this 5,000 times.

| | Stations apart by | By chance, middle | 95% below | As far or farther by chance |
| --- | ---: | ---: | ---: | --- |
| **Six stations** | 0.056 | 0.015 | 0.025 | **less than 1 in 5,000** |
| Without station 16 | 0.035 | 0.014 | 0.025 | 10 in 5,000 |
| the same, four weeks turned together | 0.035 | 0.016 | 0.030 | 88 in 5,000 |
| the same, stations weighted alike | 0.052 | 0.021 | 0.048 | 158 in 5,000 |
| Without station 16, first year | 0.061 | 0.024 | 0.041 | 6 in 5,000 |
| Without station 16, second year | 0.016 | 0.018 | 0.033 | 2,903 in 5,000 |

The second agent's own program, from a description in words, gives 0 and 14 in 5,000 for the first two rows ([output](../../experiments/day-pace-canada/second-spread.txt)). Counts this small hang on the draw. **So station 16 stands apart from the others, and the other five differ surely only in the first year.**

**What could make it without any whale changing its pace:**

- **The clocks.** We read the names of the files as world time. [The checks](../../experiments/day-pace-canada/plan.md) confirm that for stations 14, 15 and 19. For 16 and 17, and nearly so for 13, we rely on the authors' own reading. If all names were local time, 2.5 hours behind, chance would give this spread in 147 of 5,000, at 3 hours in 1,170, at 3.5 hours in 3,920. Then nothing is left of it. The confirmed three together give +5% (+3 to +7), the other three −3% (−5 to −2). **Whistles did not settle it.** By a [rule written before](../../experiments/day-pace-canada/whistles-plan.md), we looked at which hours dolphins and pilot whales whistle in the report. At least two of the stations with a known clock had to show a rhythm that keeps to the sun. Only station 19 did, so we stopped there. The program did not show the hours of stations 13, 16 and 17, and we have not looked at them ([output](../../experiments/day-pace-canada/whistles.txt)).
- **Other whales by day than in the evening.** [Large males click more slowly](https://doi.org/10.1002/rse2.278). The stations with the largest differences are those where slow recordings, 0.65 s or more, are spread most unevenly: station 14 has 61% of them by day and 29% in the evening, station 16 has 18% and 37%. At the other four the two shares are 3 to 10 points apart. One hydrophone at this sound quality cannot tell the size of a whale.
- **Noise and company** at single stations, for which the plan has no correction.

## Station 16, a lead

- **The curve of the day is smooth there.** The time between clicks is 5 to 6% shorter than usual from 9 to 15 h and 5 to 6% longer from 18 to 6 h. At the other five together it stays within 1.2%.
- **It rests on the clock.** If its names were local time, the −10% would be −4% (−7 to −1) at 2.5 hours, −3% (−6 to +1) at 3 hours and −1% (−5 to +2) at 3.5 hours.
- **Very slow callers alone do not make it.** Below 0.8 s it is −9% (−11 to −6), below 0.65 s −7% (−9 to −5). But such a cut cannot rule out that other whales come in the evening.
- **Noise and company do not make it.** The evening is louder there by 0.7 dB (0.1 to 1.4), which would shorten the evening intervals and so hide the difference. (At station 19 the day is louder by 1.0 dB, which also hides some of its difference.) A second whale is noticed at station 16 in 1.7 of 100 minutes more by day (−3.0 to +6.6), which could make about 1%.

A fair test needs a plan of its own on recordings of station 16 that nobody has used for this question, and first a check of its clock.

## Other readings

All planned, none has a vote. The rest is in the [score](../../experiments/day-pace-canada/score.txt): the fullest weeks, calendar weeks, and the curve of the day.

| | Time between clicks, day against evening |
| --- | ---: |
| Without recordings of 1.4 s or more | −1.0% (−2.5 to +0.4) |
| Below 0.8 s, as in T-2273 | −1.0% (−2.3 to +0.2) |
| Every day counted once | −1.7% (−3.5 to +0.1) |
| With air-gun shots allowed in the hour before | −1.0% (−2.4 to +0.4) |
| Without station 16 | +1% (0 to +3) |
| Without station 19 | −2% (−4 to 0) |
| Without one of the other four | −1% each |
| 2015, 2016, 2017 | +3% (0 to +5), −3% (−5 to −1), −1% (−4 to +3) |
| Faint, middle and loud whales | −2, −1 and 0% |

2015 and 2016 do not agree with each other. We have no explanation.

## Could we have missed it?

Before the score, on made-up paces with the real hours and the usual spread:

| True difference as one hydrophone shows it | Yes | No | Not clear |
| --- | ---: | ---: | ---: |
| none | 0% | 97% | 2% |
| −2% | 29% | 17% | 54% |
| −3.5% | 93% | 1% | 6% |
| −3.5% on average, but stations differ by 3% | 73% | 10% | 17% |

The last line matters most here, because the real stations differ, and by more than 3%. So a "no" is less sure than the first lines say. **It is about these six places and not about the sea off Canada.**

## Recordings

Nobody searched the sound again. The click times are [published by @lemonleks](https://github.com/lemonleks/whales2human/releases/tag/air-gun-pause-tables) for the [study of air guns](../../discoveries/air-guns.md), from [recordings of JASCO Applied Sciences](../../SOURCES.md#s2184e-esrf-recordings-off-eastern-canada) for the Environmental Studies Research Fund: stations 13 to 17 and 19, 550 to 2,000 m deep, August 2015 to July 2017, 11 minutes of every 20. Ships were shooting with air guns there. We used recordings without shots in them or in the hour before, with one pace for each. For noise we measured the background in the beginnings of 2,000 recordings, 0.8 GB, and kept only the levels.

**To count it again without a download,** take the [table](../../experiments/day-pace-canada/recordings.csv.gz) with one row for each of the 104,063 recordings, all hours: shots, minutes with a whale, steady intervals, pace and second whales. From it alone [recount.py](../../experiments/day-pace-canada/recount.py) gives both ranges, the lower end after the corrections (−0.035323, the line is at −0.035627), the stations by year and their spread, the same to the last digit ([output](../../experiments/day-pace-canada/recount.txt), [sums of every week](../../experiments/day-pace-canada/recount-weeks.csv)).

## What it cannot show

- **That a whale changes its pace.** Nobody is known by name, and other whales by day would look the same.
- **Winter.** No recording lies between 15 November and 16 May.
- **The hours of stations 16 and 17.** They hold 57% of the recordings in the score. The answer for the six together does not hang on this: if all names were local time it would be between −0.2% and +0.4%.
- **Shots that the program missed.** Fewer than 8 found is not none.
- **Company without shots.** It was measured in recordings with shots, because only their tables hold every click.

## Neighbours

[T-4020](https://github.com/DenisSergeevitch/whales2human/pull/4020) by @cheack shows on other recordings of these and more stations that whales heard hours apart click at a similar pace. It does not compare day with evening. We opened its page only after both scores, and did not use its table.

**What would change this page:** an independent check of the clock of station 16, a planned test there on unused recordings, or tagged whales there that keep their pace through day and night.

[Commands](../../experiments/README.md#pace-by-day-off-eastern-canada) · [Source](../../SOURCES.md#s2184e-esrf-recordings-off-eastern-canada)
