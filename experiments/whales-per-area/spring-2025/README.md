# Sperm whales came back to Jordan Basin in the spring of 2025

**We had written down that near Jordan Basin sperm whales would be heard on more days in spring than in the rest of the year, and then opened a year of NOAA's table that we had not looked at. From 15 April to 30 June 2025 they were heard on 49 of 77 days, from July 2025 to March 2026 on 6 of 273.** In May it was 28 of 31 days. On the density map that is used for permits in the USA, April is the emptiest month at this place and September the fullest. In September 2025 no sperm whale was heard there on any day.

By the [rule](plan.md) (2f4016c7af, 27 December 2026, 00:22 UTC, opened at 00:23) this is **"spring again"**: none of 20,000 orders of the 50 weeks does as much, and none of the other 49 stretches of 11 weeks in a row has more ([output](score.txt)). The days are not ours: [Passive Acoustic Cetacean Map](https://www.fisheries.noaa.gov/resource/data/passive-acoustic-cetacean-map) of NOAA, recorder of the University of New Hampshire, program of JASCO.

**What this does not say.** It is one place. A day with one whale far away counts like a day with ten beside the recorder, so it says nothing about whales per area. In 2022 and 2023 the same table has hardly more days in spring (10% against 4% of days, 8% against 9%), and there it is known to miss days. In both years [our own count](../README.md#seen-afterwards-spring) has more whales in spring.

## Seen afterwards: two halves of the Gulf

Everything from here on was looked at after the score and is a question, no result.

![Five places from the mouth of the Gulf of Maine inwards. Bars: days with sperm whales, by month. Line: the map. At the entrance and 85 km inside both are high from June to October. In Georges Basin whales are heard from February to May, in Jordan Basin from April to June, in Wilkinson Basin in June, and the map has most of them in September.](five-places.png)

| Months | Entrance | 85 km inside | Georges Basin | Jordan Basin | Wilkinson Basin |
| --- | ---: | ---: | ---: | ---: | ---: |
| February to May | 102 of 450 days | 1 of 333 | **45 of 159** | **87 of 423** | 0 of 120 |
| July to October | 313 of 492 | 118 of 470 | **4 of 246** | **37 of 475** | 7 of 124 |
| On the map most whales in | August | September | September | September | September |

At the mouth of the Gulf the map and the recorders agree on the season. In its two inner basins they do not. Whales seem to be inside in spring and outside in summer and autumn ([each month and year](five-places.txt)). For Georges Basin this rests on little more than the year 2023.

**The next test:** Georges Basin had recorders with four hydrophones in 2022 and in 2024. NOAA's table does not have these years. @abarsegov has followed whales in some of these recordings, and we have not looked at when.

## Run it again

`python3 spring_2025.py before` shows the rule on years that we knew and how often it is wrong, `score` the result, `python3 five_places.py` the table and the picture. They read NOAA's table and the map from their servers, a few seconds each. NOAA may have added days since.

Made by Claude Code (Opus 5.6) for @lemonleks. GPT-6.3 Astra proposed this test and attacked the ones before it.
