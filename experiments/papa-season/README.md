# Do sperm whales peak in summer at Ocean Station Papa? Not shown: matched for noise, the difference in rows of clicks shrinks from 32 to 8 points

30 December 2026, @lemonleks, [#5170](https://github.com/DenisSergeevitch/whales2human/pull/5170). Counted once by [a plan](plan.md) that was public before anybody of us had seen a recording or a result of these summers and winters ([the times](plan.md)).

**A program finds rows of clicks like those of sperm whales in 52% of the pieces of sound from the summers of 2019 to 2022 at Ocean Station Papa, and in 20% from the winters between them. But the sea is some 6 dB quieter there in summer. Between pieces with the same noise the difference is 8 points, with limits from −4 to +19.** By the rule of the plan a summer peak is not shown. It is not excluded either.

| Winter | Marked in the winter | Marked in the summers of the same instrument | Plain difference | At equal noise |
| --- | ---: | ---: | ---: | ---: |
| 2019/20 | 24% of 2,177 pieces | 44% (2019), 49% (2020) | +22 points | −2 |
| 2020/21 | 20% of 2,158 | 52% (2021), 59% (2022) | +35 | +7 |
| 2021/22 | 16% of 2,157 | the same two | +40 | +20 |
| **Mean** | | | **+32 (22 to 43)** | **+8 (−4 to +19)** |

*A piece is 200 s of sound, a mark is a row of ten clicks or more in it. The limits are 90%, drawn from fortnights and widened 2.07 times. This aims at 5 false answers in 100 made-up seas without a season, and new ones gave 5.2 ([output](told.txt), [widening](wide.txt)).*

![Above: the share of pieces with a row of clicks falls from 75 or 85% in a quiet sea to nearly nothing in a loud one, in summer and in winter. With the first instrument the two lines are much alike, with the second one summer lies higher. Below: the winters are some 6 dB louder than the summers](noise.png)

*Above: marked pieces at each noise. Below: how often each noise comes. Orange summer, blue winter.*

**The program hears more of the same clicks in summer.** Into one of four pieces, by lot from those without a strong row, we laid up to a minute of real clicks of this place, always at the same height. Of those that arrive at 60 dB of counts it finds 84% in summer and 41% in winter, at 56 dB 44% and 10%. At equal noise the largest difference between the seasons is 4.3 points, and the plan allowed 10.

**What the matching says, and what not.** It makes the difference 74% smaller (limits 49 to 109%, over 100 it turns round). That is not the share that comes from hidden clicks. If whales leave or click less in storms, the matching takes away a part of a true season, too ([after the count](after.txt)).

## What it means for the journey between Alaska and California

Off Monterey, California, sperm whales are heard more in winter. In the open Gulf of Alaska older series found more in summer. [Oestreich and others 2024](https://doi.org/10.1186/s40462-024-00500-x) set the two side by side, and of four models whales that follow their food with the seasons fitted best. The series were of different years, so we looked at a place in the north in the same years.

![Month by month from July 2019 to August 2022. Papa as it was heard is high in each summer. If every month were equally loud, the first winter is as high as the summers, and January to March of the next two winters are low. Monterey is high in each winter](months.png)

*Above: Papa, pale as it was heard, dark if each month had the noises between 40 and 58 dB as often as all three years together, by the noises that the month has often enough. Spring and autumn helped to make the program. Below: Monterey, all days with 23 hours of sound or more, by the published table.*

- **Monterey's peak in winter is there on the same days.** On the 523 dates that both places have, sperm whales were heard off Monterey on 56 to 58% of the days of the three winters and on 24 to 41% of those of the four summers. The authors modelled slightly longer ranges of hearing for July than for January, the opposite of what they heard. At Papa the matched difference on these dates is +8.5 points (−3 to +19). The two places have other programs and other units
- **At Papa the winters differ from each other.** From January to March of 2021 and 2022 few pieces are marked even in a quiet sea, in the same months of 2020 as many as in summer ([the months](months.csv))
- **This cannot tell how much noise there is in the older series.** [Diogou and others 2019](https://doi.org/10.1016/j.dsr.2019.05.007) heard sperm whales at Papa on 85% of the days in summer and 48% in winter (means of the months, 2007 to 2012). They had another instrument at 190 m, short samples that a sound sets off, and people who checked them. They compared the noise of January and July 2009 at 3 kHz, found 4 dB and took it for very low. Our days look alike: 267 of 282 days in summer and 198 of 270 in winter have a mark, of the days with all six files. With four pieces of like noise, drawn from each day that has them, it is 89 and 69% at 44 to 48 dB, 68 and 52% at 48 to 52 dB, and 39 and 35% at 52 to 56 dB

**So a season of clicks should be told together with its noise.**

## Beside the count

None of this has a verdict ([output](told.txt), [after the count](after.txt)):

- **Loud rows in a quiet sea.** Rows that arrive at 60 dB or more, in pieces with less than 52 dB of noise, are 3 points more common in summer (−8 to +13). How far clicks carry changes with the season, too, and equal noise does not take that away
- **The last winter carries what is left.** With classes of 0.5 or 2 dB, or a score of 12, 20 or 30, the difference stays between +7.0 and +8.5 points. Without the summer of 2019 it is +10.5, without that of 2020 +4.5, without that of 2021 +9.8
- **The two summers of the first instrument point opposite ways.** Against the winter between them and at equal noise, 2019 has 14 points fewer marks and 2020 has 4 points more
- **Counted again.** @cheack wrote an own program from the plan and [got the same numbers](https://github.com/DenisSergeevitch/whales2human/pull/5170#issuecomment-8232187676) from the table. Without any one of the 40 fortnights the difference stays between +6.8 and +9.7 points
- **Airguns.** A low thump under the clicks sets a piece aside, because minke whales can make one. Of the 30 such pieces 27 fall into 21 July to 20 August 2021. In these weeks the ship Marcus G. Langseth shot [59 lines](https://www.marine-geo.org/tools/events/4478) near the Queen Charlotte fault, 717 to 1,047 km from Papa, and by the time that sound needs the middle of 26 of the 27 falls into a line. So does that of 77% of the 734 pieces of these days that no clock and no end of the scale sets aside ([output](ship.txt)). In three that we looked at, low pulses come every 21, 24 and 65 s. So the rule probably met airguns. With these pieces the difference is +8.5 points
- **Do two readers see the rows?** Two AI agents of different makers judged 80 pictures without knowing which pieces were marked ([answers](looks-02-12-1-2-6-7-8.csv)). Of the 20 marked pieces of winter they called 17 and 15 a row, of the 20 of summer 18 and 17. Of 20 unmarked ones of winter they called 1 and 1 a row, of summer 6 and 4: the program also misses rows. This does not prove that it is equally right in both seasons

## Are they sperm whales?

![Left: 20 seconds of 5 October 2020 with a row of clicks, sharp lines above 1.3 kHz. Right: a second signal follows the clicks, 17 ms behind them at first and 12 ms three minutes later](row.png)

*Left: 20 s of sound. Right: what follows each click of the same row for 200 s. A second signal comes 17 ms after the click at first and 12 ms at the end. A source that moves would do that. It is no proof.*

**The rows fit the clicks of sperm whales, but nobody has checked the species.** Sperm whales are known from this place, and we know of no other source in the open ocean that makes such rows. At a station of the same make north of Alaska the program marks none of 264 pieces, although it finds 74 of 76 loud laid rows there. In Massachusetts Bay it found 3 rows in 576 pieces, like the calls of a minke whale. The rule against thumps was made on them, and none is left. [Kohlman and others 2024](https://doi.org/10.1029/2023JC020167) ([open copy](https://repository.library.noaa.gov/view/noaa/61847)) write that they searched for sperm whale clicks at this station from 2018 to 2020, but tell no count to compare with.

## What is in the count

Of the 3,450 files of these summers and winters 18 lie outside the dates that the makers call good. The other 3,432 give 13,728 pieces, the first 800 s of each file of four hours. 68 were set aside: 6 at the end of the scale, 33 that fit a steady beat, 30 with a thump, one of them for two reasons. 379 of August 2020 are not compared, 16 days with a new instrument. That leaves 13,281.

Two rules that the plan does not say clearly: the summer of 2022 ends on 23 August, a day before the good sound does, and a noise is rounded down to its class of 1 dB. Rounded to the nearest the difference is +8.4 points.

The steady beat was meant to find clocks. But a short even row fits one, too, [as we saw later](../perth-canyon/README.md#what-the-rows-are-like). With the 33 pieces in the count the difference is +8.4 points as well.

## What it cannot tell

- **That there was no season.** In made-up seas like these the plan finds twice the odds of a mark in summer in 36 to 60 of 100, three times the odds in 66 to 94
- **That whales travel, or that they stay**
- **How many whales there were.** One whale can mark a whole day
- **What is usual.** There are three winters and four summers, and they differ

## For others to use

- **26,960 pieces of three years,** [summer and winter](pieces-02-12-1-2-6-7-8.csv.gz), [spring and autumn](pieces-02-3-4-5-9-10-11.csv.gz): `begin` of the file and number of the `piece`, `noise` in dB of counts, and the best row: `score`, `clicks`, `interval` in s, `start`, `end`, `over` (height over the noise) and `level` (height as it arrives). **First take those that count,** 26,787: between the dates that the makers call good (`GOOD` in [`season.py`](season.py)), all four pieces of the file there with `seconds` 200, `full` under 1,000, `clock` 0 and `thump` under −4. **Then a mark** is a `score` of 15 or more with `clicks` of 10 or more, 8,993 of them. `season.pieces(NAME)` does both
- **[The months](months.csv):** days that were listened to, pieces, noise, marks, marks in a quiet sea and pace, without 16 August 2020, a day of 27 to 33 dB on which the new instrument may not have been at its place yet
- **The program reads the eleven other stations of the same make,** from 2014 on, from the open archive ([`read.py`](read.py)). For another place the ear needs its own test first

## Do it again

Python with numpy, pandas, scipy, numba, soundfile and matplotlib, in this folder. The outputs go into the work folder, only `season.py days` writes here (monterey.csv, the same as before).

```sh
cd experiments/papa-season
export NUMBA_CACHE_DIR="$(mktemp -d)" work="$(mktemp -d)"
python3 -B season.py tell "$work/told" > /dev/null && cmp told.txt "$work/told.txt"    # the count, some seconds
python3 -B sample.py                                   # the ear on the sound itself: 90 MB from NOAA, a minute, none is kept
python3 -B after.py | cmp - after.txt
python3 -B after.py ship | cmp - ship.txt              # fetches one page
python3 -B season.py days "$work"                      # monterey.csv, from two files of the authors
python3 -B figure.py months "$work" "$work/months.png"
python3 -B read.py whales "$work"                      # 60 MB from NOAA, keeps 0.7 MB of clicks in $work/whales.npz
python3 -B read.py read 02 "$work" 20200115 1          # one day of winter from the sound, 45 MB, none is kept
python3 -B read.py table 02 "$work" 20200115 "$work"   # stops if one of its 24 pieces or 28 trials is not the same as here
rm -r "$work" "$NUMBA_CACHE_DIR"
```

[The end of the plan](plan.md#run-it-again) has all commands, also those for the whole 50 GB.

**A sealed sample of the sound.** [`sample.csv`](sample.csv) has the exact bytes and the SHA-256 of the parts of twelve files that `read.py` takes, 7.5 MB each, and for each of their 48 pieces what must come out. Four files were drawn by lot, one for each season and instrument, from those with a marked piece, an unmarked one and laid rows. The other eight hold the clicks that are laid into all other sound. [`sample.py`](sample.py) checks each hash before anything is decoded. Then all 48 pieces, 31 of them marked, and the 32 trials with laid rows come out as in the tables, and every field of `sample.csv` as it stands there. Piece n is the 1,000,000 samples from n × 1,000,000 on. When we made the list we fetched these files whole, and each has the MD5 of the archive.

**Source records,** with terms and what was used: [the sound of NOAA](../../SOURCES.md#s5170n-noaas-ocean-noise-reference-stations), [Monterey](../../SOURCES.md#s470o-monterey-catalogue), [papers and the ship](../../SOURCES.md#s5170p-papers-on-sperm-whales-at-ocean-station-papa). The finder of rows is that of [T-1778](../oregon-pair/README.md) by @yesetsissenov.
