# Do female sperm whales move with the seasons as the males do? The recordings off Monterey leave it open

29 December 2026, @lemonleks, [#4610](https://github.com/DenisSergeevitch/whales2human/pull/4610). A check of published data and of a published model.

**Sperm whales are heard off Monterey, California, on more days in winter than in summer. That stands. Whether the females take part in this, or only the males, the recordings do not show yet.** A [study of 2024](https://doi.org/10.1186/s40462-024-00500-x) favours one of four ideas: all whales, females and males, follow their food with the seasons. We looked at its reasons against the idea that only the males move:

| The study says | What we found |
| --- | --- |
| **Figure 4:** the times from click to click are spread alike in all months. The lowest and the highest of the monthly curves lie close to their mean | These curves are not months. They are twelve overlapping stretches of five to seven years. [Real months differ](#the-twelve-curves-are-not-months) |
| **Every month** has short times, of females and young (under 0.6 s), and long ones, of adult males (over 0.8 s) | One whale gives both. In the rows that the study's rule keeps both were there [within an hour of the first click of a tag](#one-whale-clicks-fast-and-slow) on 17 of 17 large males and on 31 of 37 females |
| **A model** in which only the males move does not fit the recordings. It is 31.9 points off, the favoured one 15.6 | It lets every whale that does not move live in the south. [Small changes turn the order around](#small-changes-turn-the-models-around) |
| **Off Alaska** too, females, young and males are heard "year-round" | True, but [not alike](#off-alaska-the-seasons-differ). In the study it cites the adult males are heard most in summer, the groups of females in spring or autumn |

*Points: how far the model's share of days with whales lies from the recorded one, over all months and both places (root mean square).*

This does not say that only the males move. It says that the question is open. **And there is a lead in the same data: [in winter the clicks come faster](#in-winter-the-clicks-come-faster).**

## In winter the clicks come faster

We took the even trains of clicks of every day from August 2015 to December 2022, without 2016, which was [made with other settings](https://github.com/lemonleks/whales2human/blob/research/monterey-2016/experiments/monterey-2016/plan.md). Days with trains at most two days apart are one visit, and each visit has one vote ([`pace.py`](pace.py), [the days](pace-days.csv)):

| | November to April | May to October |
| --- | ---: | ---: |
| Days with trains | 39% | 22% |
| Visits | 144 | 113 |
| Time from click to click | 0.74 s | 0.83 s |
| Visits slower than 1.2 s | 6 | 17 |

In winter the time is 10% shorter (95% limits 2 to 17%, visits drawn anew). It is shorter in all five years that are nearly complete, May 2017 to April 2022, on both hydrophones (16 and 9%), and in the study's own table of clicks, 0.76 against 0.83 s as means of the months. The study finds no change with the season. It compares twelve months at once, with one number for each of 89 months, and this can miss much.

**Most of the difference comes from a few very slow visits.** Without the 23 that are slower than 1.2 s it is 2.5%. Are they slow, or did the finder miss clicks? We went back to the sound of 463 trains of 1.1 s and slower, from 125 days until 9 December 2018 ([`between.py`](between.py), [every train](between-trains.csv)). Three of them, all in winter, meet our screen for missed clicks: in most of their gaps a sound stands out at both thirds of the way. The other 460 do not, halfway or at the thirds. Five of the 23 slow visits lie in these days, with 27 of the trains. Sixteen more were checked with [the count of the lengths](../monterey-lengths/README.md), with 210 trains. None of these 237 trains meets the screen. The last two slow visits touch days that are kept for others.

**These are mostly trains that stand alone.** The finder keeps a train only if there are few other finds around it. Groups of females that hunt together are hardly seen this way. At Blake Escarpment in the Atlantic, where such groups are heard, it found [one train in 60 recordings](https://github.com/lemonleks/whales2human/blob/research/monterey-lengths/experiments/monterey-lengths/plan.md) with known whales.

**What it means we do not know.** Other whales may come in winter, or the same ones may hunt in another way. And one cannot take summer from winter to find who comes in addition: the visits last longer in winter, and on a day more than one whale can be heard.

**It is not a test yet.** We saw it while we were checking the study. The test is on the sound of 2023 to 2026, in which nobody here has looked at the pace. [Its plan is public.](plan-pace.md)

## The twelve curves are not months

![Left the twelve curves behind the figure, which nearly lie on each other. Right the twelve months of the calendar, which differ. June has the fewest short times, July the most](figure4.png)

*How often each time from one click to the next occurs. Left: what Figure 4 is made of. It shows their mean, their lowest and their highest value. Right: the same clicks by month, without 25 to 28 July 2016, when [something ticked every half second](../monterey-accuracy-card.md).*

All 207 numbers in the authors' file behind the figure come out of these twelve stretches ([`figure4.py`](figure4.py)). We tried every stretch of whole months there is, 4,005 of them. Only these twelve give both the lowest and the highest curve. They share 61% of all clicks, so they must look alike. How it happened we do not know. The authors have not been asked yet, a letter is in preparation.

The real months differ, but a few days can make a month: two days of July 2020 give half of July's highest point. So a season is better sought in many visits, as above.

## One whale clicks fast and slow

Whales that wore a recorder. A train here is 20 clicks or more that follow each other evenly ([`sizes.py`](sizes.py), groups as in [T-4256](../../theories/current/pace-of-males.md)). Mean of the percentages of the tags, each tag with one vote:

| Median time from click to click | 38 tags on females | 17 tags on males of 11 m or more |
| --- | ---: | ---: |
| Under 0.6 s, in the study "females and juveniles" | 92% of the trains | 28% |
| 0.6 to 0.8 s, "mid-size" | 7% | 45% |
| Over 0.8 s, "adult males" | 1% | 28% |

The study does not look at such trains but at rows of six times or more that round to the same quarter of a second. Within an hour of the first recorded click 17 of 17 tags on large males and 31 of 37 on females have rows whose middle time is under 0.6 s and others where it is over 0.8 s.

So a fast train does not mean a female, and a month with both may have had one male. The mean over an hour tells more: it is under 0.6 s on 36 of 37 tags on females and on 4 of 17 on large males. None of these tags is from the Northeast Pacific, and a tag hears more clicks than a hydrophone far away.

## A rule makes three humps out of one

The study reads the humps at 0.5, 0.75 and 1 s as three sizes of whales. Its program rounds each time to a quarter of a second and keeps six in a row that round to the same. A whale that clicks about every 0.62 s crosses the border between two quarters again and again, and most of its clicks are dropped. Move the borders by an eighth of a second, and valleys stand where the humps were ([`humps.py`](humps.py)):

![With the borders of the study there are humps at 0.5, 0.75 and 1 s. With the borders moved there are valleys in their place. Without borders one hump is left at 0.5 s](humps.png)

That the rule favours these three paces [was known here](../monterey-accuracy-card.md#what-the-rule-does-to-pace), by @yesetsissenov.

## Small changes turn the models around

In the model 100 whales swim between two hydrophones, one in the south and one in the north. If only the males move, 50 go north for the summer and 50 stay in the south. So in winter the northern hydrophone hears nobody, while the real one, at Ocean Station PAPA, hears whales all winter.

We took the authors' own simulated tracks and let some of the 50 that stay live in the north, where they swim just as they did in the south ([`model.py`](model.py)):

![The model in which only males move is 31.9 points off if everybody who stays lives in the south, and 13.9 if 30 of the 50 live in the north. The model in which all follow the food is 15.6 points off](model.png)

*Shaded: 95% of 500 choices of whales.*

- With 25, 30 or 35 of the 50 in the north it is 14.9, 13.9 or 14.6 points off, a little better than the favoured model
- The gain is all in the north. Off Monterey it fits worse than the favoured one, 14.6 against 9.9 points with 30 in the north
- The favoured model gains from a small change too. If its northern hydrophone hears a fifth further, it is 13.1 points off

These changes are trials, not estimates of where females live or how far clicks can be heard. **But the order of the models depends on them, so the fit does not decide between the two.**

## Off Alaska the seasons differ

[Posdaljian and others](https://doi.org/10.1371/journal.pone.0285068) sorted the whales of the Gulf of Alaska into presumed groups of females with young and presumed adult males, by the pace of the clicks and with a check of sizes. We counted [their open table](https://doi.org/10.5061/dryad.4tmpg4fg2) at the three places with all months ([`north.py`](north.py)), percent of the days:

| | December to February | March to May | June to August | September to November |
| --- | ---: | ---: | ---: | ---: |
| **Groups of females:** continental slope (CB) | 1 | 3 | 1 | 2 |
| Pratt Seamount (PT) | 4 | 20 | 2 | 4 |
| Quinn Seamount (QN) | 4 | 6 | 9 | 15 |
| **Adult males:** continental slope (CB) | 29 | 59 | 62 | 45 |
| Pratt Seamount (PT) | 10 | 10 | 13 | 9 |
| Quinn Seamount (QN) | 8 | 32 | 37 | 13 |

With places and years put together, both are heard in all twelve months of the calendar. But the males are heard most in summer at each place, the females in spring on the slope and at Pratt and in autumn at Quinn. Females are heard on few days, so this is thin, and different peaks do not prove different routes.

## What would decide it

- **The size of each whale,** from the short time between the pulses inside its clicks. The sound off Monterey is [open](https://registry.opendata.aws/pacific-sound/), also at 256,000 samples a second. On the open days it works for large whales that click alone, and [a plan for a count is public](https://github.com/lemonleks/whales2human/blob/research/monterey-lengths/experiments/monterey-lengths/plan.md). Small whales in groups it does not see yet
- **The same whales in both places:** photographs, tags, genes
- **Hardly the days with the pace of females.** Such days can be told: nine in ten of 20 trains in a row are fast on 81% of the stretches from tags on females and on 2% of those from large males. We had [planned to count days by pace](plan.md) and stopped before the count. In made-up histories with more visits of females in winter, eleven years of such days would leave the question open in 61 to 76% of the cases

## What stands

- More days with whales off Monterey in winter, and in the Gulf of Alaska in summer
- In both places whales are heard in every month of the year
- The authors published their tables, sounds and programs. That is why this could be checked

## Repeat it

```sh
git clone https://github.com/woestreich/cachalot_seasonal && git -C cachalot_seasonal checkout 3b83f194c4
python3 figure4.py cachalot_seasonal/outputs/files/acoustic_outputs figure4.png
python3 model.py cachalot_seasonal model.png
python3 humps.py cachalot_seasonal/data/BLED humps.png
python3 pace.py old cachalot_seasonal/data/BLED pace-days.csv
python3 between.py cachalot_seasonal/data/BLED between-trains.csv
python3 pace.py power
python3 north.py AllSites_HourlyBinaryData.csv
python3 sizes.py tags clall.txt
python3 sizes.py try clall.txt
```

You need numpy, scipy, pandas, numba and matplotlib. Data: William Oestreich and others, MIT licence, [S470O](../../SOURCES.md#s470o-monterey-catalogue). Natalie Posdaljian and others, CC0, [S2672G](../../SOURCES.md#s2672g-gulf-of-alaska-recorders). Tiago A. Marques and the tag teams, [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), no licence, so only numbers for whole groups stand here. Eight of the tags on females are repeats on the same animals. The finder of trains is by @yesetsissenov. GPT-6.3 Astra found what Figure 4 is made of and where the model keeps its whales, and attacked this page three times. We checked both findings with programs of our own.
