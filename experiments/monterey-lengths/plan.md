# Plan: how long are the lone sperm whales off Monterey, and does the pace of their clicks tell it?

29 December 2026, @lemonleks. Public before the length of a whale after 2018 was looked at.

A click of a sperm whale is a series of pulses, and the time from one to the next grows with the head and so with the body. We call it the **spacing**. It has been used for body length [since 1991](https://doi.org/10.1111/j.1469-7998.1991.tb04807.x), also with [a hydrophone on a cable in the Ionian Sea](https://doi.org/10.1371/journal.pone.0144503). Off Monterey [Oestreich and others 2024](https://doi.org/10.1186/s40462-024-00500-x) told females and young from grown males by the **pace**, the time from click to click. We found no lengths from this hydrophone.

In the open sound, 16,000 samples a second, the spacing can be seen in many even trains of clicks. We tried this on the days from August 2015 to 9 December 2018, without 2016. Now it is counted once on days that are new for it.

## What we saw in the open days

| | |
| --- | ---: |
| Even trains, at most 24 a day | 2,975 on 295 days |
| with 16 loud clicks or more | 1,879 |
| of these with a spacing | 608 |
| with a spacing of 7 ms or more | 342 |

| | November to April | May to October |
| --- | ---: | ---: |
| Two trains of one day with 7 ms or more have the same spacing, within 0.15 ms | 69% | 81% |
| the same if the spacings change places between the days | 19%, at most 26% in 97.5% of the drawings | 19%, at most 30% |
| Visits with a measured whale of 7 ms or more | 17 | 11 |
| their spacing | 8.0 to 9.2 ms, mean 8.40 | 7.5 to 9.0 ms, mean 8.52 |

Winter less summer is -0.12 ms (95% limits -0.44 to +0.23).

7 ms is a length of 14.5 m by the line of [Growcott and others 2011](https://doi.org/10.1121/1.3578455) and 14.9 m by that of [Dickson and others 2021](https://doi.org/10.1111/mms.12795), 9 ms is 17.1 or 16.7 m. Both lines were made with males off New Zealand. [Females reach about 12 m](https://www.fisheries.noaa.gov/species/sperm-whale), so these are grown males.

**Why we think that it is the whale and nothing else:**

- **It stays the same for hours.** On 27 May 2017 15 trains in 16 hours lie within 0.22 ms, on 25 February 2018 five trains in 11 hours within 0.08 ms. An echo from something near the hydrophone would change while the whale swims on
- **There is a third pulse.** In 95 trains from 33 days there is 1.06 times as much energy two spacings after the loudest pulse as beside it. With the spacing of another day this comes out in none of 1,000 drawings. A single echo gives no third pulse
- **Other loud sounds do not have it.** On days without whales we took 105 stretches with 16 loud sounds or more. None has a spacing of 7 ms or more. Of the trains of whales 18% have one
- **It is not the hydrophone.** On the first hydrophone, until June 2017, many trains have 7.9 to 8.05 ms. The other whales there show no trace of it

**What it cannot see: females and young in company, and small whales in general.** The finder keeps trains with few other clicks around, so it finds whales that click alone. At Blake Escarpment in the Atlantic, where groups are heard, we took 60 recordings with 112 whales whose spacing is known. The same program finds one train in them. If company is let in, 10 trains have a spacing, and 7 of these fit a known whale ([`blake.py`](blake.py)). Off Monterey many trains have their highest peak at 2 to 4 ms, but it does not come again on the same day, and the long spacing of the day often stands second. We take none of them for a small whale.

So this plan is about large whales that click alone. It says nothing of females and young, and not that they are missing.

## The questions

1. Are large whales measured again in the next four years, in winter and in summer?
2. Are their spacings shorter in winter than in summer?
3. Does the pace of a train go with a large spacing? The study takes a pace under 0.6 s for females and young, over 0.8 s for grown males, and between them for large females and young males

## The measure, as `lengths.py` does it

- **Trains:** the authors' public tables of finds, the finder of [T-1651](../../theories/current/monterey-pace.md). Of a day with more than 24 trains we take 24, evenly by their order
- **Spacing of a train:** we take the clicks that are more than 12 dB louder than the sound 60 ms before, and need 16 of them. The mean cepstrum of the odd clicks and that of the even ones each have a most prominent peak between 1.9 and 12 ms. If the two lie less than 0.08 ms apart, their middle is the spacing, else the train has none
- **A whale is measured on a day** if at least three trains lie within 0.3 ms. The largest such group of a day counts, at a tie the one with the shorter spacing, and its median is the whale's spacing
- **Large** is 7 ms and more
- **The spacing of a visit** is the median of its days with a large whale
- **Visits** are days with trains at most two days apart. A visit belongs to winter if most of its days with a large whale lie in November to April

## The days

1 January 2019 to 30 December 2022. Their visits are [reserved](../monterey-accuracy-reserved.csv) for tests with a plan. The four visits of December 2018 are left out, because other work has looked at them. The pace of the clicks was used by [T-1651](../../theories/current/monterey-pace.md) and by [T-4610](https://github.com/DenisSergeevitch/whales2human/pull/4610), the lengths by nobody that we know of. One hydrophone was in the water all the time.

## The rules

1. **Large whales are measured again, in winter and in summer,** if in each of the two seasons both hold, else **open**:
   - Two trains of one day with 7 ms or more have the same spacing, within 0.15 ms, more often than in 97.5% of 1,000 drawings in which the spacings change places between the days. It is the share of all pairs of a day, and every day with two such trains or more counts once
   - A large whale is measured in at least five visits
2. **Shorter spacings in winter, longer spacings in winter, or open:** the mean of the visits in winter less that in summer, visits with a large whale only. We draw the visits 10,000 times, and the 95% limits must lie on one side of zero. With fewer than ten visits in one season we do not judge
3. Trains with 16 loud clicks or more, all counted together. Whole visits are drawn 1,000 times:
   - **Large spacings are less common in fast trains** if their share under 0.6 s, over that above 0.8 s, has 95% limits below 1. Open days: 16 of 260 against 233 of 1,088, 0.29 (0.07 to 0.51)
   - **Large spacings are often found at 0.8 s and faster** if the lower 95% limit of the share of such trains, among all with a large spacing, is above 10%. Open days: 32% (22 to 41%)

We count once: `python3 lengths.py tell TABLES OUT 2019-01-01 2022-12-30`. The seed is 1230. The program stops if the table of a day is missing.

**Told beside it, not decisive:** the first part of rule 3 on days on which the other trains measure a large whale. If a fast train of the same whale shows its spacing less often, the pace itself hides it. Open days: 15 of 61 against 164 of 533, 0.80 (0.34 to 1.13). And whether slow trains are slow, or clicks were missed, by [`between.py`](../monterey-sizes/between.py) on the same days.

## What the answers mean

- **Rule 1:** the open days were no accident. Grown males are heard off Monterey in winter and in summer, so not all of them leave California in summer. How many leave, or whether they are the same whales, it does not tell
- **Rule 2:** the grown males that can be measured differ in size between the seasons. The reason it does not tell
- **Rule 3, first part:** fast trains are less often those of a large male whose spacing we can see. This would speak for the study's reading of fast clicks on its own hydrophone, but it does not show that they are females: distance, angle and the hunt itself can hide a spacing. **Second part:** a pace of 0.6 to 0.8 s does not show that a whale is of middle size
- A length can be wrong by about a metre. Differences between whales are safer

Later we count the same on 2023 to 2026, whose finds are being made now.
