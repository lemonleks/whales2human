# Does the program mark more recordings off Oregon from March to July? Three other years leave it open

29 December 2026, @lemonleks, [#5079](https://github.com/DenisSergeevitch/whales2human/pull/5079), with [the table of all days](README.md). [The plan](plan-season.md) was public before the count. Counted once.

**Added on 30 December: what the program finds are marks, and no proof of a sperm whale.** We changed the words of this page, and none of its numbers. Against a person's marks for April 2018 the same rule [missed two of its three aims](../oregon-seasons/analyst.md): it also marks a third of the recordings that the person's table calls empty. How many of the marks below are sperm whales is not known. Where the rule and the person disagree, we cannot say who is right.

**A screen that we chose after the count does not rescue it.** Does a train have a repeated spacing of 5 to 10 ms inside its clicks, as the pulses of a sperm whale have ([`pulses.py`](../oregon-seasons/pulses.py))? Of the 920 recordings of this count none of 479 from September to February have one, and 17 of 441 from March to July: 6 of 190, 9 of 184 and 2 of 67 ([`season-pulses.csv`](season-pulses.csv)). But that takes 16 loud clicks, and only 2 of the 479 had a train with so many, against 31 of the 441. So the none says little.

**In three years we had seen marks in 29 points more of the recordings from March to July than from September to February. In three other years it is 9 points more, and our rule asked for a larger difference.** After a correction for how well clicks are found in the recordings of each season the three years differ by +11.9, +14.3 and −2.1 points, 8.0 in the mean. We had asked for more than 15. Of the three parts of the rule only the one with two reviewers is passed, so the question stays open. That is no proof against a season: on made-up data the rule missed one as strong as in the first three years in one of four cases.

![Six years, two points for each: the mean share of a day's recordings that the program marks, from September to February and from March to July: 6 and 18% in 2015 to 2016, 6 and 36% in 2016 to 2017, 4 and 20% in 2017 to 2018, 6 and 5% in 2018 to 2019, 7 and 49% in 2021 to 2022, 19 and 34% in 2022 to 2023](season.png)

*The share of a day's five-minute recordings that the program marks, averaged over the days, before the correction. Left: September to February. Right: March to July. Full line: all marks. Dashed: those that both AI reviewers call sperm whale. Below: the number of days. The left does not always come first: 18 of the 26 days of March to July in 2018 to 2019 lie before that winter. One place, 581 m deep, and a new or changed instrument in each of these years. A year goes from August to July. So 2016 to 2017 has 36% on 109 days here, and 35% on 112 where [T-5004](../oregon-seasons/winter.md) takes the time of one instrument.*

## What came out

| Year | September to February | March to July | Difference, points | Corrected | Corrected, only what both reviewers call sperm whale |
| --- | ---: | ---: | ---: | ---: | ---: |
| August 2015 to July 2016 | 5.9% on 37 days | 17.7% on 79 | +11.9 | +11.9 | +7.5 |
| August 2017 to June 2018 | 4.1% on 41 | 19.9% on 73 | +15.8 | +14.3 | +5.8 |
| June 2018 to March 2019 | 5.7% on 119 | 5.1% on 26 | −0.6 | −2.1 | +1.9 |
| Mean, and what we asked for | | | +9.0 | **+8.0,** more than 15 | **+5.1,** more than 5 |

1. **From year to year: not passed.** One of the three years is not above 0, and the mean is too small
2. **Within a calendar year: not passed.** March to July is above January and February by 3.3 points in 2016, by 14.6 in 2018 and by −0.2 in 2019, 5.9 in the mean. We asked for more than 12.5. In 2018 only nine days of February stand against March to July, and in 2019 only eight days of March stand for it
3. **With two reviewers: passed, but only just.** Of the 98 marked recordings of these days GPT-6.3 Astra and Claude Fable 5.2 both call 39 sperm whale. With these alone March to July is higher in each of the three years

- **The correction.** We laid trains of clicks into 24 other recordings of each season, two of eight trains at four levels into each. The shares of March to July are taken times the least favourable of the ratios of trains found: 1.00, 0.92 and 0.72. This tests how the program finds clicks in the recorded noise. It does not test the hydrophone, or how far a whale can be heard
- **No single week decides it.** Without any seven days in a row the rule stays open, in all 569 ways. The third part alone fails in 134 of them
- **What counts:** 920 recordings on 375 days. On 2 July 2016 the ping of the station was not found in one of two recordings, so this day is out

## What a biologist can take from it

*Seen after the count, in all six years. It has no rule of its own.*

- **The years differ a lot.** From March to July the program marks 5 to 49% of the recordings of a year. The three years that gave us the idea have the three highest shares
- **One year can mislead.** A survey that rests on one of these years could draw quite another season than one with the next. Take several years before you call a pattern typical of this place
- **From September to February it is 4 to 7% in five years and 19% in one.** One hydrophone cannot tell whether fewer whales are there then, or they click less, or are heard less far, or how much of it is whales
- **The opposite months of Oregon and Monterey did not come again.** In the first three years the months with more marks here had fewer detections off Monterey (r = −0.49 over 33 months, [`mirror.py`](../oregon-seasons/mirror.py), with the detections of [Oestreich and others](../../SOURCES.md#s470o-monterey-catalogue), our recount of 2016, and [MBARI's sound of 2023](../../SOURCES.md#s470m-monterey-recordings)). In the other three it is r = +0.37 over 22 months, and −0.15 when the usual value of each month is taken away. **So we take back that this pattern hints at whales that move between the two places.** Whether they do, it cannot tell

## Can we trust it?

- **How wide is it?** If the days are drawn again in blocks of seven that follow each other in the count, the mean difference without the correction lies between 4.6 and 13.5 points in the new years, and between 22.4 and 36.2 in the first three. With the correction it is 3.9 to 12.2 in the new ones. This speaks of other days in these years, not of other years (`python3 season.py ranges`, added after the count)
- **The reviewers** saw 20 seconds of each recording as a picture, blind, and mixed with 48 recordings without a mark. Each called two of these 48 sperm whale. In all 132 marked recordings, those with August and the 46 days set aside too, both say sperm whale in 59. They had been told that ships give no rows of clicks, and that is not so: a propeller can. We left it, because the first three years were judged with the same words. No person has listened
- **Other recordings of the same days,** 24 of each season, whatever they hold: 7 of 72 are marked from March to July and 3 of 72 from September to February. By year 2 and 1, 4 and 0, 1 and 2
- **Noise, wind, hour.** At the same noise the differences are +10.4, +15.5 and −1.3 points, at the same winds +7.8, +15.4 and −1.5. In the first year 84 of the 190 recordings of March to July have no wind. From 03:00 to 12:59 UTC they are +17.0, +13.2 and −1.9, at other hours +8.5, +17.1 and +2.2
- **The age of the instrument.** At like winds the noise between 3 and 8 kHz is 3.9 dB lower to 2.6 dB higher in the recordings of March to July. Our line was 3 dB higher. That does not rule out that an instrument changes in another way
- **The 46 days that we had looked at before** were set aside by the plan. With them the corrected means are 9.7 and 7.5 points, and with the reviewers 6.4
- **What was added to the plan, and when.** At 18:17 and 18:27 UTC what is told beside the count: the instrument's age, single weeks, other minutes, Monterey. At 19:16 we saw by accident that 26 recordings had been tried to find 24 without a mark in March to July of 2015 to 2016, so one could guess that marks were rare in it. At 20:30, before the count: which weeks are taken away, what "louder" means, and what would stand first here. The three parts of the rule were never changed
- **A machine's rhythm** is in three of the 132 recordings ([`season-strict.csv`](season-strict.csv)). One lies on a day set aside, and the other two are not called sperm whale by both

Every month, and all that the plan promised beside it: [`season-told.txt`](season-told.txt). It was printed before we changed the words, so "whales" and "with a whale" in it count marks. The test with the trains: [`season-pilot.txt`](season-pilot.txt).

## What it cannot tell

- That the same whales come and go, or where they are from September to February
- How many whales there are, or how far away
- Anything about another place on this slope

## Repeat it

```sh
work="$(mktemp -d)"
export TMPDIR="$work" PYTHONDONTWRITEBYTECODE=1 NUMBA_CACHE_DIR="$work/numba" MPLCONFIGDIR="$work/mpl"
python3 season.py count                      # the table and the rule, from season.csv, season-files.csv, season-judged.csv and season-pilot-plants.csv
python3 season.py ranges                     # the days drawn again
python3 season_figure.py "$work/season.png"  # the picture
```

From the sound: 43 GB for the 1,096 recordings, and more for the test with the trains. [The commands](plan-season.md#the-commands) stand at the end of the plan.
