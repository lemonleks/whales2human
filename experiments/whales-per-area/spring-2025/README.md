# Near Jordan Basin sperm whales were heard far more often in the spring of 2025

**From 15 April to 30 June 2025 NOAA's table has sperm whales near Jordan Basin on 49 of 77 days, from 1 July 2025 to 30 March 2026 on 6 of 273. We had written down that spring would have more before we opened these days.** In May it was 28 of 31 days, in September none of 30. On the density map used for permits in the USA, April is the emptiest month at this place and September the fullest.

**The sound of 2024 and 2025 is not open yet.** So these two years rest on NOAA's table alone, analysed by JASCO.

**What we had seen before.** The eight days just before, 7 to 14 April 2025, from the same recorder: whales on six of them. They are not part of the test, but they made its outcome likelier.

**Not every year has such a spring.** On the same dates of each year, 77 days in each half:

| Jordan Basin, days with sperm whales | 15 April to 30 June | 1 July to 15 September |
| --- | ---: | ---: |
| 2022, NOAA's table (days on which we follow one) | 8 (31) | 6 (17) |
| 2023, NOAA's table (days on which we follow one) | 6 (13) | 14 (20) |
| 2024, NOAA's table | 28 | 7 |
| 2025, NOAA's table | 49 | 3 |

Spring has more in three of the four years. 2023 is the other way round, in the table and in our own count. For 2022 and 2023 the table knows few whales at all: of the 99 days on which [we followed a whale near by](../README.md) in these years and which it has, it says "no" for 74.

## The test

The [rule](plan.md) was committed at 00:22:54 UTC on 27 December 2026 ([2f4016c7af](https://github.com/lemonleks/whales2human/commit/2f4016c7af), it says 00:32 by mistake) and the days were opened at 00:23:03. The mean of the 11 spring weeks is 64%, that of the 39 others 2%. None of 20,000 random orders of the weeks does as much, so by the rule this is **"spring again"**, also without the strongest week ([output](score.txt)). Of the 50 stretches of 11 weeks in a row none has more.

**What this does not say.** A day with a whale is not a number of whales, and one far away counts like one beside the recorder. A day without one is not a sea without whales. It is one place and one year.

## Seen afterwards: other places in the Gulf

Chosen after seeing the numbers, so this was a question and no result.

![Five places from the mouth of the Gulf of Maine inwards. Bars: share of days with sperm whales by month in NOAA's table, all years together. Line: the map. At the entrance and 85 km inside both are high in summer. At the western end of Georges Basin the bars are highest in March and April, which the sound does not confirm. In Jordan Basin they are highest from April to June, and the map in September.](five-places.png)

*Bars: share of the days in the table, whales at any distance. Line: the map within 5 km. Each panel has its own scales, and the years are not the same everywhere.*

On the 231 days of these months in 2023 that all five recorders have:

| 2023, days in NOAA's table | Entrance | 85 km inside | Georges Basin, western end | Jordan Basin | Wilkinson Basin |
| --- | ---: | ---: | ---: | ---: | ---: |
| February to May | 13 of 108 | 0 of 108 | 44 of 108, **not confirmed** | 6 of 108 | 0 of 108 |
| July to October | 73 of 123 | 40 of 123 | 0 of 123, **not confirmed** | 17 of 123 | 6 of 123 |
| Month with most whales on the map | August | September | September | September | September |

**Taken back on 27 December 2026, 02:10 UTC: a spring at the western end of Georges Basin.** We had read it from the table alone. Then we [listened to that recorder ourselves](../georges/README.md): on 43 days with whales in the table we follow none, while in the same months of 2023 we follow one on 11 of 19 such days at the entrance and in Jordan Basin, by lot on 4 of 19. The whales that we do follow at that place are from July to October, where the table has none.

**What this means for Jordan Basin.** There we follow a whale on 6 of the 11 days that the table has from February to May 2022 and 2023 (by lot on 2 of 11), and on 23 of 34 in the other months. But a "yes" can also be a whale too faint for us: at the entrance in spring 2024 we follow one on 4 of 54 such days ([comparison](../georges/confirmed.txt)).

**It fits what others found.** [Nolan and others, 2025](https://doi.org/10.1121/10.0037993) analysed one of NOAA's own recorders "in Georges Basin, west of the Northeast Channel" and found sperm whales "with a mean percent presence of 87%" from June to November 2023 and 8.6% in the half year before. NOAA's eleven recorders there lay 40 to 94 km from this one, and at all of them the map has 3 to 5 times as many whales in these six months as in the others.

Every place, month and year of the table: [five-places.txt](five-places.txt). Recorders and analyses changed between the years: one minute in five was analysed at the University of New Hampshire for 2023, one in nine by JASCO for the others.

## Run it again

`python3 spring_2025.py score` gives the result, `python3 five_places.py` the table and the picture (numpy, matplotlib). Both read [NOAA's table](https://passiveacoustics.fisheries.noaa.gov/pacm/data/sperm/detections.csv), which may have changed since. `python3 spring_2025.py before` shows the rule on the years before and on made-up years.

Days: NOAA's [Passive Acoustic Cetacean Map](https://www.fisheries.noaa.gov/resource/data/passive-acoustic-cetacean-map), recorders of AEON, University of New Hampshire, analyses of the university and of JASCO. In it 48 days at the place 85 km inside, from 22 February to 9 April 2024, are listed as days without whales although the recorder had ended on 21 February. They are left out here. Map: Roberts and others 2022, version 8.1, Duke University, CC BY 4.0. Made by Claude Code (Opus 5.6) for @lemonleks. GPT-6.3 Astra proposed the test and checked this page.
