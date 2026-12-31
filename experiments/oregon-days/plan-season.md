# Plan: are sperm whales heard off Oregon mostly from March to July? Three years that we have not looked at

29 December 2026, @lemonleks. Written before we looked for whales in any recording of these days. GPT-6.3 Astra stopped two drafts of this plan. Its fourteen points are in.

*Added on 30 December 2026, after the count: "with a whale" and "whales are heard" mean in this plan that the program marks a recording, off Monterey that a detector marks a day. A mark is no proof of a whale. [What it is worth](controls.md).*

**Why.** We had predicted that whales are heard more in July to September than in January to March off Oregon. [We did not find it](../oregon-seasons/winter.md). But month by month both counts of [T-5004](../oregon-seasons/README.md) showed something that we had not asked for. In each of three years the detections rise from February to March, and in the mean they are much higher from March to July than from September to February:

| Recordings with a whale by the rule | September to February | March to July |
| --- | ---: | ---: |
| July 2016 to August 2017 | 6% on 122 days | 35% on 112 days |
| August 2021 to August 2022 | 7% on 113 | 49% on 89 |
| August 2022 to August 2023 | 19% on 133 | 34% on 104 |

We saw this after the count, in numbers that we knew. That makes a lead and no result. **This plan asks other years.**

## The question

**In three other years, are sperm whales heard in more recordings from March to July than from September to February?**

| Year, each heard by one instrument | September to February | March to July |
| --- | --- | --- |
| 3 August 2015 to 21 July 2016 | 37 days, 85 recordings | 80 days, 192 recordings |
| 10 August 2017 to 24 June 2018 | 41 days, 99 | 73 days, 184 |
| 25 June 2018 to 10 March 2019 | 119 days, 295 | 26 days, 67: June and July before, eight days of March after |

- **The recordings** ([`season.csv`](season.csv)): one of five minutes every 520 minutes on all days with enough sound ([`grid.py`](grid.py)), picked by [`season.py`](season.py). 922 on 376 days. In March 2019 a gap of the archive begins
- **What was known before.** Off Oregon sperm whales are seen in every season except winter (Green and others 1992, by [an application to NOAA](https://www.fisheries.noaa.gov/s3/2025-07/SIOCascadia-2025IHA-App-OPR1.pdf), page 18), and off Washington, 300 km further north, most clicks are heard in late spring and early summer ([Rice and others 2021](https://doi.org/10.1007/s00227-021-03941-9)). So a season like this would be no surprise. How often whales are heard at this hydrophone in these years we have found nowhere, with two searches of the web.
- **What we have seen of these days before.** Our count of [five summers](../oregon-summers/plan.md) has read days of July 2016 and 2018, its answers are not opened yet. *(They were opened at 18:30 UTC, after this plan was public: [the page](https://github.com/DenisSergeevitch/whales2human/pull/5040).)* In April 2018 [an analyst's marks](../oregon-seasons/analyst.md) show sperm whales on many days. **So these 46 days are left out of the verdict,** and counted once more with them beside it. On 19 of the other days we have opened recordings to find the rhythm of the station's ping, none that is counted here or used for the test of hearing
- **August is left out,** because it changed from year to year (0 to 49%). August 2023 to December 2024 is left out as well: T-1778 has read the most of it

## The rule

A recording has a whale by the rule of T-1778 for hydrophone 105, as in T-5004, with the station's ping taken away at the rhythm of each instrument (2.1500, 2.1500 and 1.8808 s). Knocking counts as no whale. A recording counts if it is 290 to 300 s of this hydrophone alone and the ping is found in it, a day if it keeps two. The share of a season is the mean over its days.

**It holds if all three parts hold,** each with the shares of March to July made smaller first, as if they had been heard with the ears of September to February (see below):

1. **From year to year.** March to July is above September to February in all three years, and by more than 15 points in the mean
2. **Within a calendar year.** March to July is above January and February of the same year and instrument by more than 12.5 points, in the mean of 2016, 2018 and 2019. Without this good and bad years could look like a season: most of our days from March to July lie in 2016 and 2018
3. **With two reviewers.** GPT-6.3 Astra and Claude Fable 5.2 look at every recording with a whale, blind and mixed with 48 without. With only those that both call sperm whale, March to July is above September to February in two of the three years or more, and by more than 5 points in the mean

If not, it is open, not proved wrong. Counted once: `python3 season.py count`.

- **The ears.** Into 24 other recordings of each of the six seasons in which the rule hears no whale we lay the same eight trains at four levels as in [T-5004](../oregon-seasons/README.md#can-we-trust-it). They lie an hour or more from every recording that is counted, on the same days ([`season-pilot.csv`](season-pilot.csv) is the order in which they are tried), and must count by the same rule. We take the smallest of these ratios, trains found in September to February over trains found in March to July: that of all levels together, and that of each level at which March to July finds half or more. The shares of March to July are taken times it, at most 1. If fewer than half of the loudest trains are found in one season, there is no ratio and the rule stays open
- **The reviewers.** Of the 48 recordings without a whale 24 have no train of clicks, and 24 are rejected by the rule although they knock or have many clicks, four of each kind from each season or, if one has fewer, more from the others. The number stands in each picture. First we only look how many of the 48 each reviewer calls sperm whale ([`season.py controls`](#the-commands)). If one calls more than eight so, all pictures go to a new session of the same model once more, and we say so. If it happens again, part 3 is open
- **Nothing missing.** The program stops before it prints anything if an answer is missing or does not fit the others. If a season or a part of a year has no day left, the rule stays open

**How often would it hold?** We filled these days with the days of the three known years, whole months as they were, with one of our six tests of hearing drawn for each year ([`season-power.txt`](season-power.txt)):

| If in truth | Part 1 | Part 2 | Part 3 | All three |
| --- | ---: | ---: | ---: | ---: |
| each year is like one of the known years | 82% | 83% | 93% | **75%** |
| half of the months are so, the others like any known month | 33% | 49% | 58% | 25% |
| no season: a known year that begins in any month | 5% | 13% | 19% | **3%** |
| no season: every calendar year is as one known month, good or bad | 2% | 0.4% | 14% | 0% |
| no season: every month is like any known month | 3% | 15% | 13% | 2% |
| no season: 2016 and 2018 are good years with 45%, the others bad ones with 5% | 58% | 0.3% | 90% | 0.2% |
| no season: the same, in weeks of 20 or 70% and weeks of 0 or 10% | 48% | 6% | 82% | **4%** |

The last two lines are made to deceive this rule. We chose the 12.5 points so that none of the five without a season passes in more than 5%, and the 5 points of part 3 because fainter whales are often not confirmed. The 15 points are those of T-5004. So the rule misses a season as strong as that of the known years in one of four cases, and a weaker one mostly. An open result will say little.

## Told beside it, without a verdict

- Every month of every year, with its days, and the step from February to March, as far as the archive has them: 7, 9 and 24 days of February in 2016, 2018 and 2019, and 12, 28 and 8 of March
- All recordings that count, those of the five summers and of April 2018 too
- What was left out and why, by season. The shares without the ears, at the same noise, from 03:00 to 12:59 UTC and at other hours, at the same winds, and trains with a rhythm like a machine's

*The next four were added at 18:17 and 18:27 UTC, while the recordings were being measured and before any answer was read, the last three on the advice of GPT-6.3 Astra:*

- **The age of the instrument.** The hydrophone is replaced every summer. So in the first two years March to July is heard by an older instrument than September to February. (They are the same hydrophone, put in again in 2017.) If its ears grew better, the sea itself would be louder in its recordings at the same wind. In the known years it is not, it is 1.3 dB quieter to 0.8 dB louder ([page](../oregon-seasons/winter.md#can-we-trust-it)). We tell the same for the new years. If March to July is more than 3 dB louder in an instrument at the same winds, we will say that its season can be the instrument's. **In the third year it is the other way round for 18 of the 26 days:** June and July 2018 come at the beginning of the instrument's time, and only March 2019 after the winter. We tell both parts by themselves. The winds are those of [NDBC 46050](https://www.ndbc.noaa.gov/station_page.php?station=46050), Stonewall Bank, 46 km away, because the buoy beside the station has none before October 2016. In 2017 to 2019 the two have r = 0.85 to 0.88
- **One visit.** A few days of March 2019 can carry part 2 by themselves. So we take away every seven days in a row, one after the other, and tell how often the rule still holds and what is left of each part at the least. If it hangs on one week, we will say so in the first lines
- **Other minutes.** All recordings that count begin on a full hour or 20 or 40 minutes after it, and in the known years four trains with a machine's rhythm began on a full hour. So we tell the three kinds apart. And the test of hearing tries 24 other recordings of each season before anything else, whatever they hold, 103 of these 144 at other minutes. We tell in how many of them the rule hears a whale
- **Do the two places still go against each other?** In the known years the months with more whales off Oregon had fewer off Monterey (r = −0.49 over 33 months, but −0.28 without 2016 to 2017, [`mirror.py`](../oregon-seasons/mirror.py)). The same program is run once with the new years, the days of the verdict and August, and once more with all days. [Monterey's table](https://pmc.ncbi.nlm.nih.gov/articles/PMC11421108/) is known, Oregon is not. Months with 5 days or more here and 10 there, no Decembers. We will give r, its place among the 336 ways to deal the eight years of Monterey, r without each year, and r after the usual month is taken away

*The next three were written at 20:30 UTC, after the test of hearing ([`season-pilot.txt`](season-pilot.txt)) and before any answer was read, on the advice of GPT-6.3 Astra. The three parts of the rule stay as they are:*

- **One visit:** we take away every seven days of the calendar that hold one of our days or more, also those that begin on a day without sound, and name the weeks without which the rule fails
- **The age of the instrument:** "louder at the same winds" means by more than 3 dB in any band of wind that both parts of a year have
- **What will stand first on the page:**
  - All three parts hold: that in each of three more years whales were heard in more recordings from March to July, by how many points with the ears of September to February, and that it holds within calendar years and with both reviewers. If it fails without one week, the second sentence names the week
  - Parts 1 and 2 without the reviewers, or 1 and 3 without the calendar years: what the program hears, and in the same breath which part fails and that the question stays open. A good or a bad year is then as likely as a season
  - None: that these years do not show it, the smallest and the largest difference of the three, and that our rule misses a true season in one of four cases
  - The other way round: by how many points fewer. We asked for more and not for fewer, so that is open too

The table of all days is made in each case. It is no second try.

## What it cannot tell

- That the same whales come and go, or where they are from September to February
- Whether there are fewer then, or they click less, or are heard less far. The trains that we lay in show how the hydrophone hears, not how sound travels
- One hydrophone, 581 m deep, on one slope

## The commands

*Written out in full on 30 December 2026.* In this folder. New tables come into the folder `oregon-seasons` of `TMPDIR`, `count` reads those of this folder. Give the names in capitals: `ARCHIVE`, [OOI's list of files](../../SOURCES.md#s-ooi-oregon-offshore-hydrophones), which is not here. `RAW2024`, a folder with the eight files of [`plants.csv`](../oregon-seasons/plants.csv). `A` and `B`, the answers of two reviewers, `number,answer` for every picture. `PRESENCE` and `YEAR2016`, [the two tables of Monterey](../../SOURCES.md#s470o-monterey-catalogue).

```sh
work="$(mktemp -d)"
export TMPDIR="$work" PYTHONDONTWRITEBYTECODE=1 NUMBA_CACHE_DIR="$work/numba" MPLCONFIGDIR="$work/mpl"
python3 season.py files "$ARCHIVE"                                                                      # season.csv and season-pilot.csv
python3 season.py lay "$RAW2024" "$work/raw" "$work/pilot" && python3 season.py pilot "$work/pilot"     # the test of hearing
python3 ../oregon-seasons/fetch.py season.csv "$work/raw"                                               # 43 GB
python3 season.py run "$work/raw" "$work/out" && python3 season.py table "$work/out"                    # each recording, prints no result
python3 season.py draw "$work/raw" "$work/out" "$work/blind"                                            # the pictures
python3 season.py controls "$work/out" "$A" "$B" && python3 season.py answers "$work/out" "$A" "$B"     # first only the 48 without a mark
python3 season.py count                                                                                 # once
python3 read.py wind "$work/buoy"
python3 season.py beside "$PRESENCE" "$YEAR2016" "$work/buoy" "$work/out" "$work/pilot/tried.txt"
```
