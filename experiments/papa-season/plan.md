# Plan: are rows of clicks like those of sperm whales more common in summer at Ocean Station Papa, in the same years in which sperm whales are heard more in winter off Monterey?

30 December 2026, @lemonleks. Public before a recording of the summers and winters that are counted was opened.

*Corrections of 30 December, after the count. (1) "Opened" in the line above and in the list below is not exact. Nobody of us had seen a recording or a result of these summers and winters before the plan was public at 17:51:05 UTC. But the program had been started twelve seconds before that, by mistake. It was stopped after a minute, the answers for the 17 days that it had finished were deleted unseen, and the reading began anew at 17:52:03. The tables were public at 18:18:40, before the count at 18:21:16. (2) "Every fourth piece" is one of four, by lot. (3) Kohlman and others give a depth of 900 m for their hydrophone at this station, the archive 475 m. We have not matched theirs to the files of the archive.*

**The question.** Off Monterey, California, sperm whales are heard more in winter than in summer. In the open Gulf of Alaska it is the other way round. [Oestreich and others 2024](https://doi.org/10.1186/s40462-024-00500-x) set the two side by side and find that whales which follow their food with the seasons fit best. But the series are of different years. Those of the open Gulf ended in 2001 and 2012 ([Mellinger and others 2004](https://doi.org/10.1111/j.1748-7692.2004.tb01140.x), [Diogou and others 2019](https://doi.org/10.1016/j.dsr.2019.05.007)), the one off Monterey began in 2015. Our [page on the whole coast](../../theories/current/northeast-pacific-summary.md#what-would-settle-it) names what is missing: a place further north in the same years.

There is open sound for it. NOAA listens at Ocean Station Papa, 50° north, 145° west, with a hydrophone of its [Ocean Noise Reference Stations](https://doi.org/10.7289/V5M32T0D). The archive holds sound of 13 July 2019 to 30 July 2020 and of 16 August 2020 to 24 August 2022 that the makers call good, up to 2,000 Hz. The clicks of a sperm whale reach lower than that. [Kohlman and others 2024](https://doi.org/10.1029/2023JC020167) write that they ran a program for such clicks over a part of these recordings, but tell no result. We looked for a count of sperm whales in them and found none.

## What we have seen so far

- **Spring and autumn, all of it,** March to May and September to November. The programs were made on them, and [learned.txt](learned.txt) tells what they gave. The program marks 3,998 of 13,127 pieces of 200 s, in 1,552 of 3,290 files. In the springs of 2020 and 2021 it marks 39% of the pieces, in that of 2022 26%, in the three autumns 19, 29 and 30%. At 42 dB of noise it marks 73%, at 56 dB 5 to 8%. Half of the rows last under 45 s, and the middle time from click to click is 0.89 s
- **No summer and no winter:** no recording of June to August or December to February was opened. We know their names, sizes and dates
- **Off Monterey, everything.** The authors' table of days is public. In the three winters sperm whales were heard on 56 to 58% of the days that both places have, in the four summers on 24 to 41%
- **Two stations of the same make where sperm whales are not expected,** to see what else the program takes for a row. North of Alaska ([NRS01](pieces-01-days.csv.gz), 11 days of all seasons from 2015 to 2021) it marks none of 264 pieces. In Massachusetts Bay ([NRS09](pieces-09-days.csv.gz), 24 days from 2015 to 2023), some 75 m deep and beside the ships to Boston, 3 of 576, all in one file of 15 October 2022. The ear is not deaf there: laid rows of clicks from Papa that arrive at 64 dB are found in 74 of 76 pieces and in 141 of 175. The three marks are like the calls of a minke whale nearby. Under each click lies a thump of 100 to 250 Hz, and within half a minute the beat slows from 0.33 to 0.72 s ([Risch and others 2013](https://doi.org/10.3354/meps10426) describe such calls in this bay in autumn). So a rule against thumps came in, made on these three. The two stations helped to make the rules. They are no test of them

## What is read

A file holds four hours. **We read its first 800 s, in four pieces of 200 s:** six files a day, 80 minutes of each day ([`read.py`](read.py)).

**A piece is marked** if the program finds a row of ten clicks or more between 1,000 and 1,900 Hz with a score of 15 or more, in the middle 0.4 to 1.5 s from click to click ([`ear5.py`](ear5.py)). The finder is that of [the Perth Canyon](../perth-canyon/README.md), its rows come from [T-1778](../oregon-pair/README.md) by @yesetsissenov. A row may skip clicks, so single gaps can be longer. The score says how much better "the next click of the same animal" explains the row than chance does.

**These pieces are set aside,** because they say nothing about sperm whales:

- **A clock beats in it.** Of its rows that could be a mark, one changes by less than half a percent from one interval to the next, or 80% of its clicks stand within 4 ms of the beat of one clock. The beat is looked for within 3% of the row's middle interval, of half its middle double interval, and of a half and a third of these, down to 0.15 s. The clock may come by two ways up to 60 ms apart, now the one louder and now the other. Of 288 made-up clocks of this kind, 0.8 and 1.17 s apart, 2 got through. Without this rule nearly all did
- **There is a thump under its clicks:** between 80 and 300 Hz the sound swells with them by 6 dB or more, and this swell is no more than 4 dB weaker than the clicks. In the three pieces of Massachusetts Bay it is as strong as they are. Rows of very loud clicks at Papa have a swell, too, but 6 to 25 dB weaker. In spring and autumn the rule sets one piece aside
- **It stands at the end of the scale** with 1,000 or more of its million samples

**A mark is a row of clicks and not a whale that somebody saw.** Nothing here proves the species. A row may last ten seconds. What speaks for sperm whales: they are known from this place, and no other source is known to us in the open ocean that makes long rows of sharp clicks 0.4 to 1.5 s apart, uneven by a few percent.

## The count

**Are marks more common in summer than in winter when the sea is equally loud?** ([`season.py`](season.py))

- **What counts:** June to August against December to February, by the UTC date on which a file begins. Files whose first 800 s are whole, inside the dates that the makers call good
- **The same instrument.** In August 2020 a new one came, 77 m higher. Each winter is compared with the summers of its own: 2019/20 with 13 July to 31 August 2019 and June and July 2020, the winters of 2020/21 and 2021/22 with the summers of 2021 and 2022 (until 23 August) taken together. The new one's 16 days of August 2020 are left out, they are too few to draw fortnights from
- **The same noise.** Wind hides clicks, and winter is louder. So we compare within classes of 1 dB of noise between 1,000 and 1,900 Hz. With n pieces of summer and m of winter in a class, its difference has the weight nm/(n+m) (Mantel and Haenszel). Then the three winters count the same
- **Chance.** Whales stay for hours, so pieces are no independent witnesses. We draw the fortnights of each season again, 4,000 times, and take the 90% limits. A rest of less than a week goes to the fortnight before it
- **These limits are too narrow,** with only four to seven fortnights in a season. So they are widened, by a number that comes from made-up seas: the real noise of these summers and winters, marks as common at each noise and as alike in neighbouring files as in spring and autumn, and no season. In a second kind of sea half of the likeness within a file lasts for weeks. The limits are widened until no more than 5% of 500 such seas are called "more in summer", in either kind. If more than 8% of 500 new ones then are, there is no verdict. This is done before the count, and [wide.txt](wide.txt) tells it
- **"More in summer, as foretold"** if the lower limit is above zero, and the difference is above zero with the old instrument and in the mean of the two winters of the new one. **Else "not shown".** The two older series foretell the direction, so there is only this one way to pass, with 5 in 100 by chance. If both limits are below zero, the page says that it was the other way round
- **It is not shown, either, if the ear does not hear alike.** Into every fourth of the pieces with no clock and no row of 10 points or more, we lay up to a minute of real clicks of this place, at four fixed heights whatever the noise. If with one of the instruments one season gives back 10 points more of these rows than the other, at equal noise and at any height, there is no verdict

**Then the two places side by side,** on the days on which Papa has five files or more and Monterey 23 hours or more: Papa's share of marked pieces and Monterey's share of days with sperm whales, with limits made in the same way. That is no test, as Monterey's days are known.

**The strongest that this can say:** in 2019 to 2022, on days that both places have, the program marked a larger share of equally loud pieces at Papa in summer, and off Monterey a published program heard sperm whales on a larger share of the days in winter. Then the opposite seasons no longer rest on different decades.

**How well can it tell?** On made-up noise, with marks as common and as alike as in spring and autumn, twice the odds of a mark in summer are found in 64 of 100 seas like spring and autumn, and in 37 of 100 with visits of weeks, three times the odds in 93 and in 71. That holds if the ear hears alike. The same with the real noise goes into [wide.txt](wide.txt).

## Beside it, without a verdict

- **Loud rows in a quiet sea.** How far a click carries changes with the season, too, and not only by the noise. By the model of Diogou and others a click made at 500 m is heard over 8 km in summer and 6 km in winter, one made at 50 m over 3 and 11 km, one at 1,000 m over 4 and 4 km. A part of that is the noise, and their hydrophone hung at 190 m. So we also count only the rows whose middle click arrives at 60 dB of counts or more, in pieces with less than 52 dB of noise, in classes of 1 dB again. In spring and autumn it calls 9% of the laid rows of 56 dB loud, 86% of those of 60 dB (834 of 871 were found) and 869 of 871 of 64 dB. A loud click does not have to come from near, and this does not prove that a season is one of the whales and not of the water. **If the loud rows do not show the same direction, the page says so in its first lines**
- Each winter by itself, plain shares, classes of 0.5 and 2 dB, scores of 12, 20 and 30, the quieter and the louder half, the count without each summer
- **For others to use:** every piece with its noise and best row, and a table of the months of the three years with the days that were listened to, the marks and the time from click to click
- **Eighty pictures for two readers** who are not told what is what ([brief](brief.md), [`look.py`](look.py)): 20 marked pieces of summer and 20 of winter, and for each an unmarked one of the same season with like noise. Of a marked piece they see the 20 s with most clicks, of another any 20 s. The readers are two AI agents of different makers. If they take the marked pieces of the one season for sperm whales less often than those of the other, something else may make rows in that season. Forty pictures of spring and autumn ([answers](looks-02-3-4-5-9-10-11.csv)): of the 20 marked pieces the one reader sees a row in 18 and is not sure of 2. The other sees one in 14, is not sure of 4 and sees none in 2. Of the 20 others they call 5 and 3 a row. Three of these had scores of 11 to 14, just below a mark

## What it cannot tell

- **That the same whales go from the one place to the other,** or that any whale travels at all. Opposite seasons in the same years fit a journey. They fit as well whales that stay and click more, or nearer, in one season
- **How many whales.** One whale can mark a whole day
- **What is usual.** There are three winters and four summers, one of them of 50 days, one of 60
- **That a piece without a mark has no whale**
- **That nothing else makes such rows in one of the seasons.** The laid rows tell what is missed and not what is marked by mistake

## Run it again

numpy, pandas, scipy, numba, soundfile and matplotlib. `season.py` reads the tables in this folder and writes its own into it.

```sh
cd experiments/papa-season
export NUMBA_CACHE_DIR="$(mktemp -d)" work="$(mktemp -d)"
# The count, from the tables here
python3 -B season.py learn > "$work/learned.txt" && cmp learned.txt "$work/learned.txt"
python3 -B season.py days "$work"                       # monterey.csv, from two files of the authors
python3 -B season.py laid
python3 -B season.py tell "$work/told"                  # told.txt
python3 -B season.py months                             # months.csv
python3 -B season.py wide "$work/wide" && cmp wide.txt "$work/wide.txt"        # some minutes
# The tables, from NOAA's sound. One day, 45 MB, half a minute: its 24 rows are held against those here
python3 -B read.py whales "$work"                       # the rows that are laid in, 60 MB
python3 -B read.py read 02 "$work" 20201005 1
python3 -B read.py table 02 "$work" 20201005 "$work"
# All of it, 50 GB and some five hours of one processor
python3 -B read.py read 02 "$work" 3,4,5,9,10,11 6
python3 -B read.py table 02 "$work" 3,4,5,9,10,11 "$work"
python3 -B read.py read 02 "$work" 12,1,2,6,7,8 6
python3 -B read.py table 02 "$work" 12,1,2,6,7,8 "$work"
rm -r "$work" "$NUMBA_CACHE_DIR"
```
