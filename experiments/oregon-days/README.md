# Candidate sperm whale clicks off Oregon: two or three samples of five minutes a day, on 1,525 days from 2015 to 2024

30 December 2026, @lemonleks, [#5079](https://github.com/DenisSergeevitch/whales2human/pull/5079). Trains of clicks that a program found in open sound from the sea floor off Oregon, and how far one can trust them.

**This is a list of sounds to look at, not a calendar of whales.** The program marks a recording of five minutes if a train of clicks in it passes its rule and the station does not seem to knock. **A mark is no proof of a sperm whale:** of the recordings of April 2018 that a person labelled on the same hydrophone the rule marked 213 of 215 with sperm whales, but also 287 of 900 with the label "Vocalizations Absent" ([how, and what we make of it](../oregon-seasons/analyst.md)). Two more columns help to choose what to look at first. Two AI models both say sperm whale for 337 of the 742 marked recordings. And 236 have a repeated spacing of 5 to 10 ms inside the clicks, as the pulses of a sperm whale's click can have. **Neither is a proof** ([all controls](controls.md)).

**Take it:** [`recordings.csv`](recordings.csv), a row for each of the 3,928 recordings that were read · [`trains.csv`](trains.csv), a row for each train of clicks that passes, with its seconds, its spacing and the address of the sound · [`days.csv`](days.csv), a row for each day · [`months.csv`](months.csv)

| Column | What it means |
| --- | --- |
| `counts`, `included_in_day` | 1: the recording can be used, 3,881 of them. 1: it is also part of the days and months, 3,866 of them |
| `marked` | 1: a train of clicks passes the rule. **0 is no silence:** the program found none in these five minutes, or it found one and took the sound for knocking of the station (36 recordings). Blank: no answer |
| `gpt_6_3_astra`, `claude_fable_5_2` | What two AI models said of a picture of 20 seconds: sperm whale, not, cannot tell. All marked recordings were shown, and 242 others. Blank: not shown |
| `with_spacing` | 1: in a marked recording the loud clicks of a train agree on a spacing of 5 to 10 ms. It is a candidate, and tells neither the species nor the size. 0 says little: it takes 16 loud clicks, and only 447 of the 742 have a train with so many |

- **Look at one yourself, and listen to it:** `read.py one` ([below](#how-it-was-made)) fetches a recording (40 MB), reads it again and writes 20 seconds of it as a picture and as a WAV file. `2024-08-02T03:20:00Z` has a spacing of 8.8 ms, and both models say sperm whale. `2017-04-03T12:40:00Z` is marked, and the models disagree. `2016-06-06T10:40:00Z` is not marked. If you know these sounds and say something else, we would like to know
- **Place:** hydrophone HYDBBA105 of the Ocean Observatories Initiative, 44.37° north, 124.95° west, on the slope, 578 to 583 m deep. A day has an answer if two of its recordings count, so it stands for 10 to 15 minutes of 24 hours. From 10 March 2019 to 26 August 2021 there is none

![Every day from September 2015 to December 2024, one line for each year. The blue is the share of its recordings that the program marks, an orange dot stands for a repeated spacing of 5 to 10 ms inside the clicks. Both gather from March to August](days.png)

*Blue: the share of the day's recordings that the program marks, 738 in all. Orange: a repeated spacing of 5 to 10 ms, on 192 days. White: no estimate, because fewer than two recordings of that day count. Hatched: kept closed for a later test of [T-1778](../oregon-pair/README.md).*

## Before you join it with something else

- **Say marks, not whales.** In April 2018 the rule marked one recording in four even when the person had marked no sperm whale within six hours. And of 20 other recordings, with the label of a ship, it marked nine, five of them more than six hours from any sperm whale. How this share changes with the season nobody has measured
- **Take `counts` = 1, and join by `begin_utc`.** First make one row for each `begin_utc` of `trains.csv`: 404 of the 742 marked recordings have more than one train. Then join it to `recordings.csv` and keep every row of that, or you lose nearly every 0. For the spacing use `with_spacing`: `trains.csv` also has such trains from eight recordings that are not marked or too short. The spacing need not be that of the train that the models saw (`shown_to_models`)
- **Set a ship, a tag or a tide beside the five minutes, not beside the day.** The times and the place are those of the hydrophone, not of a whale
- **Do not compare "any mark today" between days with two and with three recordings.** If marks were in every fifth recording at random, a day with two would show one in 36% of the cases and a day with three in 49%. Use the percent columns, or the recordings. 709 days have two: 292 were planned so, on 400 the third is not in the archive, and on 17 it does not count
- **The days are UTC.** By the clock of Oregon 1,217 recordings belong to the day before (`oregon_date`). To work with local days group the recordings anew, do not move the days
- **The clock time changes from one recording to the next,** by 8 hours 40 minutes if none is missing, so each of 36 clock times comes about once in 13 days. Day and night do not even out: in June 61% of the recordings are in daylight, in December 33% (`sun_deg`, the height of the sun at the station)
- **Knocking.** When the program takes a sound for knocking of the station, it says 0, whatever else is heard. 172 recordings are so (`state` is `knocking`). Leave them out if you prefer, and ask again for two recordings a day: then 1,459 days are left
- **Levels and wind.** `level_db` and `floor_db` are decibels of the recorder's own numbers, not of sound pressure. The wind is the nearest reading within half an hour of the middle of the recording, `_min` says how far off. Of the recordings that count 690 lack the wind of one of the two buoys, and 108 that of both
- **Eight deployments of three hydrophones** (`deployment`, `hydrophone`). They are changed in summer, and six calendar months hold two of them
- **Times.** `begin_utc` is the planned begin, the name of the file has the exact one, in 37 files 0.2 s later or more. The seconds in `trains.csv` are counted from the first sample. Where `gaps` or `packets_out_of_time` is not 0 do not take them to the second
- **Many of these days were read before,** by us or by others here. `read_before_for` says for what, and `other_recordings_of_the_day_read_for` the same for the rest of the day. Whoever tests a season or a trend with this table looks at sound that was partly seen

## What one can see in it

**Two planned tests come first, and neither was passed.** On 375 days of three other years, without 46 that we had looked at before, the program marked more from March to July than from September to February. The difference of the daily shares is 9.0 points, the mean of the three years, and 8.0 after a correction for hearing. More than 15 had been asked for ([that count](season.md)). And against the person's table the rule missed two of three aims. **What follows was seen in the finished table. No plan asked for it, and we chose the spacing after both tests.**

| Of the recordings that count | March to July, 1,629 | September to February, 1,929 |
| --- | ---: | ---: |
| Marked | 523 (32.1%) | 159 (8.2%) |
| Marked, and both models say sperm whale | 261 (16.0%) | 48 (2.5%) |
| Marked, and a train has the 16 loud clicks that a spacing takes | 337 (20.7%) | 70 (3.6%) |
| These, with a spacing of 5 to 10 ms | 184 (11.3%) | 26 (1.3%) |

- **The difference is large before any spacing is measured.** Recordings in which the program finds a train with 16 loud clicks are almost six times as frequent from March to July. A spacing is then found in 184 of 337, against 26 of 70. The table does not say what makes these trains, or whether more are made in spring or they are only heard better
- **It stays when the table is split** by the seven deployments that heard both parts of the year, and by the noise of the first minute in five steps. That says nothing on short noise, on machines that have a season, or on how far a sound carries
- **One fixed echo cannot make all of it.** Take away, for each instrument and month from March to July, the one band of 0.16 ms that removes most recordings: 99 are left, against all 26 of the other half. Several echoes or a boat could still do it
- **It would not be new.** Off Washington sperm whales are heard most in late spring and early summer ([Rice and others 2021](https://doi.org/10.1007/s00227-021-03941-9)), and the HALO project finds them off Oregon [all year](https://www.birds.cornell.edu/ccb/marine-mammal-biodiversity-off-the-oregon-coast/). This table cannot tell how many whales there were, where they went, or that there are none in winter

## How it was made

- The rule is that of [T-1778](../oregon-pair/README.md) by @yesetsissenov for one hydrophone: a train of ten clicks or more whose intervals change slowly. We take the station's own ping away at the rhythm of each instrument, and mend a fault of early 2022 ([T-5004](../oregon-seasons/README.md)). It finds about half of the trains that we laid into the sound, most of the loud ones and few of the faint ones
- One recording every 520 minutes, counted from the first midnight of each quarter of a year. A day is read if OOI's archive has 100 whole files of it or more, and two of them on this grid ([`grid.py`](grid.py), [`grid.csv`](grid.csv)). [`archive.csv`](archive.csv) says for each of the 3,408 days how much sound there is
- A recording counts if it is 290 to 300.01 s of this hydrophone alone and the station's ping is found in it. A day has an answer if two of its recordings count. [The plan](plan.md), public before the remaining recordings were read, had asked for one. We changed that before the table was made
- The plan had called the column `whale`. After the comparison with the person it is called `marked`, and `with_spacing` came in. Both on 30 December, with the answers known
- 8 January to 24 March 2024 and everything from 2025 on is closed: the author of T-1778 keeps it for a later test

In this folder, with numpy, pandas, scipy, numba and matplotlib, and obspy for the sound:

```sh
work="$(mktemp -d)"
export TMPDIR="$work" PYTHONDONTWRITEBYTECODE=1 NUMBA_CACHE_DIR="$work/numba" MPLCONFIGDIR="$work/mpl"    # nothing is written into the repository
python3 read.py one 2024-08-02T03:20:00Z "$work/one"              # one recording for your eyes and ears, as a PNG and a WAV file in $work/one
python3 read.py again                                             # makes the days and months from recordings.csv and holds all four tables against each other. It stops if they do not fit
python3 facts.py                                                  # prints the main numbers of this page and of controls.md, as in facts.txt
python3 season.py count                                           # prints the verdict of season.md
python3 figure.py "$work/days.png"                                # the picture, from days.csv
```

From the sound, 153 GB, in the same shell. The four tables come to `$work/oregon-seasons`:

```sh
python3 ../oregon-seasons/fetch.py grid.csv "$work/raw"
python3 read.py run "$work/raw" "$work/out"
python3 read.py wind "$work/buoy"
python3 read.py table "$work/out" "$work/buoy"
```

[`grid-inputs.csv`](grid-inputs.csv) has the names, sizes and SHA-256 of all 3,928 files.

**Source records,** with terms, hashes and what each file was used for: [the sound](../../SOURCES.md#s-ooi-oregon-offshore-hydrophones), [the wind](../../SOURCES.md#s5004n-wind-off-oregon), [a person's marks for April 2018](../../SOURCES.md#s5004f-a-persons-marks-for-april-2018), the detections off Monterey ([table](../../SOURCES.md#s470o-monterey-catalogue), [sound](../../SOURCES.md#s470m-monterey-recordings)), [ships](../../SOURCES.md#s3158n-ships-near-the-recorders), [whales off Washington](../../SOURCES.md#s5004r-whales-off-washington) and [other work off Oregon](../../SOURCES.md#s5079h-sperm-whales-off-oregon-in-other-work).

*Sound: [Ocean Observatories Initiative](../../SOURCES.md#s-ooi-oregon-offshore-hydrophones), HYDBBA105 at Oregon Offshore. Wind: [Stonewall Bank, 46050](https://www.ndbc.noaa.gov/station_page.php?station=46050), of NOAA's National Data Buoy Center, and [Waldport Offshore, 46098](https://www.ndbc.noaa.gov/station_page.php?station=46098), owned and maintained by the Ocean Observatories Initiative, both from the archive of the National Data Buoy Center. The SHA-256 of the 17 files stand in `read.py` and in [`weather.py`](../oregon-seasons/weather.py). The rule for the trains is by @yesetsissenov (T-1778). The person's marks: Ferguson, Clayton and Sakai 2023, [supplement 1](https://doi.org/10.3389/fmars.2023.1025464), CC BY 4.0. GPT-6.3 Astra said what a biologist would get wrong with the first three versions of this page.*

*This material is based upon work supported by the Ocean Observatories Initiative (OOI), a major facility fully funded by the US National Science Foundation under Cooperative Agreement No. 2244833, and the Woods Hole Oceanographic Institution OOI Program Office.*
