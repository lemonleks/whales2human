# Plan: sperm whales off Oregon, a table of all open days from September 2015 to December 2024

29 December 2026, @lemonleks. Written before the files that we have not read yet are read.

*Added on 30 December 2026: where this plan speaks of a recording or a day with a sperm whale, or without one, it means a mark of the program, or none. A day with a mark is no day on which a whale is known to have been there. [What a mark is worth](controls.md).*

**What for.** The open hydrophone at Oregon Offshore (44.37° north, on the slope, 581 m deep) has sound since 2015. Whoever wants to know on which days sperm whales are heard there has to fetch tens of thousands of files first. This table is meant to save that work, for example for a comparison with food, currents, ships or a tagged whale. **It is a table and no test.** It answers no question of its own. **One question is asked of a part of these recordings first,** by [a plan of its own](plan-season.md): are whales heard mostly from March to July? The table is made after that count.

## Which recordings

- One recording of five minutes every 520 minutes, counted from the first midnight (UTC) of each quarter of a year ([`grid.py`](grid.py)). So the hour of the day changes from one to the next, and after 13 days it begins again
- A day is read if OOI's archive has 100 files or more of 30 MB or more that begin on a five-minute mark, two or more of them on this grid. These are **3,928 recordings on 1,546 days** ([`grid.csv`](grid.csv)). 44 of them are in the folders `addendum/`, where OOI has put data that came late since 2023
- [`archive.csv`](archive.csv) has a row for each of the 3,408 days from the first to the last: how many files there are, how many of them are whole, how many on the grid, and whether the day is read. On 1,369 days there is no file at all. On 416 there are files, but too few whole ones or fewer than two on the grid
- **8 January to 24 March 2024 stays closed,** and so does everything from 2025 on. The author of [T-1778](../oregon-pair/README.md) keeps them for a later test

## When a recording counts as unusable, and not as silence

- It is shorter than 290 s, or holds more than five minutes of sound, or sound of another station or at another rate. OOI had put files of other stations into this folder for some days of September 2023
- The station's own ping, which comes every 1.4 to 2.2 s, is not found. Then something is wrong with the sound

**Mended, not left out:** from 27 January to 10 February 2022 headers of data packets stand among the samples. [`mend.py`](../oregon-seasons/mend.py) takes them out. These recordings are marked.

**Knocking is told by itself.** When the station's frame knocks, the rule of T-1778 says "no whale", whatever else is heard. The counts of T-5004 keep such a recording among those without a whale. The table has the train, the knocking and the number of recordings in columns of their own, so that everybody can count with them or without.

## The rule

That of T-1778 by @yesetsissenov for hydrophone 105, with the pings taken away at the rhythm of each instrument, just as in [T-5004](../oregon-seasons/README.md). The rhythm of the last one, from 22 August 2024 on, is 1.8808 s ([`period.txt`](period.txt), found on other recordings). A recording has a sperm whale if at least one train of ten clicks or more passes.

**What we know of its faults,** from T-5004: two AI reviewers together confirm 211 of 446 recordings with a whale by this rule. The others are fainter. Of 181 pictures of recordings without a whale by the rule they called 4 sperm whale. Of the trains of clicks that we laid in, the station finds 46 to 57% in the winters and 50 to 56% in the summers, all levels together. So a recording without a whale by the rule may hold a faint one.

## What the table will hold

- **`recordings.csv`, a row for each recording:** begin, seconds, instrument, whether it is usable and if not why, whale or not, the number, length and loudness of the trains, clicks, the ping that was found, noise, and the wind at the buoy beside it with its distance in minutes
- **`days.csv`, a row for each day of the archive:** recordings on the grid, usable ones, those with knocking, those with a whale, and the state of the day. A day without a usable recording has no answer, not a zero
- **`months.csv`:** the same by month
- Which recordings were in our earlier counts (T-5004, its winter count, the five summers) or in those of T-1778, and on which other days T-1778 has read a recording, so that nobody takes them for new ones

## What we will not do with it

We will name no best month, no trend over the years, no rhythm of days or tides, and no relation to anything else. Whoever looks for one in this table looks at recordings that were partly seen before, and should say so. For a new test there is sound that nobody has read: the closed days, and all other minutes of the open ones.

*GPT-6.3 Astra asked for this plan before the reading, and found that size is no measure of duration, that days without an answer must not become zeros, and the files of other stations.*
