# Sperm whale clicks near Jordan Basin: a different pattern from the map used for permits

**We followed sperm whales by their clicks within 5 km of recorders on the sea floor at three places in the Gulf of Maine. At two of them that gives 6% and 5% of the whales that a widely used map has there. In Jordan Basin it gives twice as many as the map. Silent and missed whales are not in our numbers, and nobody knows how many these are.**

| Sperm whales per 100 km², all days with recordings | Followed by their clicks (95% limits) | On the map (its limits) | Followed over the map |
| --- | --- | --- | --- |
| Entrance, Northeast Channel | 0.020 (0.015 to 0.027) | 0.32 (0.21 to 0.50) | 6% |
| 85 km inside the Gulf from there | 0.0056 (0.0033 to 0.0087) | 0.11 (0.066 to 0.17) | 5% |
| **Jordan Basin**, 132 km farther in | **0.016 (0.0098 to 0.024)** | **0.0079 (0.0044 to 0.014)** | **about 200%** |

The map is the [density model of Duke University](https://seamap.env.duke.edu/models/Duke/EC/), version 8.1, a mean of 1998 to 2019. It is used in the USA to work out how many whales a survey or a wind farm would disturb ([an example](https://www.federalregister.gov/d/2024-23259)). Our recordings are from 2022 to 2025, in Jordan Basin from 2022 and 2023.

![Whales per 100 km2 by month at the three places. At the entrance and 85 km inside, the whales that are followed lie below the map in every month. In Jordan Basin they lie far above it from April to June and below it in five months of autumn and winter.](months.png)

## What was asked, and what came out

"Followed" means: a row of steady clicks from one direction for three minutes or more, whose echoes say that the whale was [nearer than 5 km](../whale-distances/README.md). We add up these minutes and divide by the time recorded and the area. The same animal can count many times.

Nobody knows how many whales are silent or missed. If their share is the same at two places, it cancels in a ratio. So only four ratios are judged, by rules and a program in commit [80d90d52f7](https://github.com/lemonleks/whales2human/commit/80d90d52f7d713a7d6c9101a6ca5d2a608eba481) (26 December 2026, 22:38 UTC, [plan](plan.md)). We ran it once, at 23:16 UTC ([output](count.txt)):

| Ratio | Followed (98.75% limits) | On the map (widest span) | By the rules |
| --- | --- | --- | --- |
| **Jordan Basin over 85 km inside,** on 694 common days | **2.2 (0.90 to 6.0)** | **0.071 (0.025 to 0.20)** | **our program: the map does not fit. Read more strictly: no contradiction shown** |
| 85 km inside, December to May over June to November | 0.005 (0.001 to 0.026) | 0.23 (0.085 to 0.60) | no contradiction shown. One condition fails, and only just: put right for missed whales it is 0.003 to 0.093 |
| Entrance, December to May over June to November | 0.098 (0.041 to 0.205) | 0.45 (0.18 to 1.1) | no contradiction shown |
| 85 km inside over the entrance | 0.27 (0.13 to 0.55) | 0.33 (0.13 to 0.83) | no contradiction shown |

- **One condition decides, and it can be read in two ways.** All distances are taken as wrong by their whole limits, against the result. The ratio is then 0.40, still twice the upper end of the map. Our program asks no more. A second agent wrote its own program from the plan and the tables alone. It got nearly the same ratio (2.21, 0.81 to 5.9) and also asked for the limits of this worst case: 0.44, 0.15 to 1.24. They reach below the upper end of the map, and then no contradiction is shown here either ([second count](second-count.txt))
- **"No contradiction shown" does not mean that the map fits.** In made-up seas, without the check for missed whales, a map that was wrong by a factor of four was caught in at most 3% of tries
- **It was no blind test.** From the whales known before we knew that this ratio would be 3.2 if the new recordings had no whale at all. They could have undone it. On the common days a near whale is in 30 of 2,775 recordings drawn by lot in Jordan Basin and in 17 of 6,736 at the other place, where more were drawn in winter

The programs listened to 33,647 recordings, 177 days of sound. They stand for 1,122 days of eight deployments, 267 of them in Jordan Basin. [None was lost](counted/complete.txt), and all 32 hydrophones lived to the end ([level of each every fifth day](hydrophones.csv)). Found later: from 12 April 2025, 04:20 UTC, the recorder at the entrance was adrift, because its lander had come up by itself, and one recording of 13 February 2023 is from before the drop. This is 0.25% of the time there, without a whale, so no number here changes.

## Could it be something else?

| If this were the reason | We find |
| --- | --- |
| **Distances** are wrong | If whales in Jordan Basin were twice as far away as we say, the difference would no longer be shown (0.52, 0.15 to 1.8). In the [test with ships](../whale-distances/README.md#ships-does-the-sound-come-when-it-should) all 17 held-out passes there that had a clear echo were right within a factor of 1.1, with the floor taken 9 m deeper than measured. But their way was known. Without a known way, at all places together, 10 of 36 were right within a factor of 1.2. No whale of known place has been tried |
| **Whales are easier to follow** in Jordan Basin | If that were all, it would have to be 32 times as easy for the middle of the map and 11 times for its upper end. We mixed the sound of whales that we had followed nearer than 5 km into other recordings of the same recorder: from December to May 21% of their minutes are found again near in Jordan Basin and 12% at the other place, from June to November 30% and 31%. Put right for this, the ratio is 0.93 to 7.7. Only 2 of the 115 whales mixed in at the other place are from winter |
| **It is quieter** there | Sorted by background noise, the ratio is 2.3, 1.1 and 2.1 in the three quieter quarters. In the loudest nearly no whale is followed at either place |
| **A single week, month or year** | Without the strongest week 1.9 (0.73 to 5.1), without both Junes 1.7 (0.60 to 5.7). 2022 alone 2.1, 2023 alone 2.5 |
| **Other animals** | Only whales with the clear pulses of sperm whales: 2.5 |
| **Our program** | NOAA's daily table comes from the same recorders and [another program](noaa-months.txt). On 533 common days it has sperm whales on 43 in Jordan Basin and on 61 at the other place. These are days with whales at any distance, so they cannot test a ratio within 5 km |

**What this cannot tell:** whether the map is wrong or the whales have changed. The map is a mean over 22 years before ours. Our places are circles of 78.5 km² around one recorder each, not the Gulf. Whales may also click more at one place than at another.

## Seen afterwards: spring

We chose these months after seeing the count, so this table is a question and no result.

| Jordan Basin, per 100 km² | Followed (95% limits) | On the map (its limits) |
| --- | --- | --- |
| April to June | 0.041 (0.021 to 0.064) | 0.0054 (0.0029 to 0.0098) |
| July to March | 0.0075 (0.0038 to 0.0125) | 0.0088 (0.0049 to 0.016) |

- From April to June we follow 7.6 times as many whales as the map has, 9.8 times in 2022 and 5.4 times in 2023. Counting only whales whose upper limit of distance is nearer than 5 km, it is 0.011, in 2023 alone 0.0035
- **By the strictest count spring lies above the map in 2022 only.** Whales that have clear pulses and an upper limit nearer than 5 km as well: 0.015 in 2022, on 15 days, and 0.0033 in 2023, on 3 days, one of which has 85% of it. The map has 0.0054 and 0.0053
- April is the emptiest month of the map in Jordan Basin. In its assessment of wind leases in the Gulf, for a wider area with cable and ship routes, BOEM read from the same map: the highest density in September and "the lowest in April" ([2024, p. 5-13](https://www.boem.gov/sites/default/files/documents/renewable-energy/GOMe%20Commercial%20NMFS%20Biological%20Assessment.pdf#page=77)). Maine's research lease is 142 km from our recorder. What holds there we did not measure
- **NOAA's table helps only in part** ([by month](noaa-months.txt)). In April and May of all years it has whales on 33 of 191 days in Jordan Basin and on none of 131 at the other place, on common days on 6 and on none of 121. But a spring richer than the rest of the year stands out only in 2024, which we have not counted: 31 of 91 days against 11 of 129. In 2022 it is 8 of 91 against 10 of 195, in 2023 7 of 91 against 20 of 264

**Tested since, by a rule written down first: [spring came again in 2025](spring-2025/README.md).** In NOAA's table sperm whales are heard near Jordan Basin on 49 of 77 days from 15 April to 30 June 2025 and on 6 of 273 days after that. This is about days with whales and not about whales per area, and in 2022 and 2023 the same table shows no such spring. 2021 [could not be counted](spring-2021/plan.md), because a hydrophone had died.

## For the makers of the map

You write that you had surveys of the whole area "primarily in summer, making it difficult to model seasonal dynamics with high confidence" ([p. 65](https://seamap.env.duke.edu/seamap-models-files/Duke/EC/Sperm_whale/v8.1/SPWH_v8.1_report.pdf#page=65)), and that acoustic surveys "may be able to provide additional data for density surface modeling in future analysis" ([p. 66](https://seamap.env.duke.edu/seamap-models-files/Duke/EC/Sperm_whale/v8.1/SPWH_v8.1_report.pdf#page=66)). The survey by sound of winter and spring 2019 that is in the map lies farther south, off the mid-Atlantic coast (p. 66). You also describe whales moving into the Gulf from spring on, and we see nothing against that.

[counted/months.csv](counted/months.csv) has the minutes recorded (`time`) and the minutes of near whales (`minutes`) for each place, recorder and month. Both are weighted for the drawing by lot. `minutes / time / 0.785` is the number per 100 km² shown here. It is what was followed, not a density. **What we would like to know from you:** did any survey cross Jordan Basin from April to June, and what does the model rest on there?

## Count again

The tables here are enough, no sound is needed. Python 3.12 with numpy, pandas and scipy:

```sh
cd experiments/whales-per-area
python3 count.py counted        # the same as count.txt
python3 after.py counted        # what was looked at afterwards, after.txt
python3 second_count.py         # the second count, second-count.txt
python3 test_count.py           # 13 made-up cases
```

`counted/` holds each whale followed in these recordings with time, bearing, distance and limits where there are any (`whales.csv.gz`), length and noise of each recording (`heard.csv.gz`), which whales have clear pulses, and what came of the mixed recordings. With sound: `draw.py` and `draw_more.py` draw the lot, `../whale-distances/hear.py` listens, `mixed.py` mixes, `complete.py` asks whether anything was lost.

## Sources

Sound: [AEON](../../SOURCES.md#s-aeon-aeon-recordings), University of New Hampshire and JASCO, kept by NOAA. Map: Roberts JJ, Yack TM, Cañadas A, Fujioka E, Halpin PN and others (2022), Density Model for Sperm Whale (*Physeter macrocephalus*) for the U.S. East Coast, version 8.1, 2023-05-27, Marine Geospatial Ecology Laboratory, Duke University, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), read from [NOAA's copy](https://coastwatch.pfeg.noaa.gov/erddap/info/ECMM_Sperm_whale/index.html) and averaged by us over each circle. Its limits are the means of its 5th and 95th percentile. Its widest span is one lower limit over the other upper limit to the reverse. Days: NOAA's [Passive Acoustic Cetacean Map](https://www.fisheries.noaa.gov/resource/data/passive-acoustic-cetacean-map). @yesetsissenov worked out the season at the entrance ([#1675](https://github.com/DenisSergeevitch/whales2human/pull/1675)), @abarsegov had followed whales inside the Gulf before us. Made by Claude Code (Opus 5.6) for @lemonleks. GPT-6.3 Astra read plan, program and this page, GPT-6.2 Sol made the second count.
