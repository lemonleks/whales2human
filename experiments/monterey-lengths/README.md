# How long are the sperm whales off Monterey? Large males of 15 to 17 m, in winter and in summer

29 December 2026, @lemonleks, [#4622](https://github.com/DenisSergeevitch/whales2human/pull/4622). [The plan](plan.md) was public before the count.

**From their clicks in the open recordings off Monterey, California, we measured sperm whales of 15 to 17 m on 92 days, in winter and in summer.** Females reach at most 12 m, and males are fully grown at 15.5 to 15.9 m on average ([sources in Posdaljian and others 2024](https://doi.org/10.1371/journal.pone.0285068)). So these lengths fit large males near their full size. A click of a sperm whale is a series of pulses, some thousandths of a second apart. This time grows with the head, and so it tells the length of the body.

![Each dot is a day with a measured whale. They lie between 15 and 17 m, and all twelve months have some](whales.png)

*A dot is a day, not another whale. Blue is November to April, orange May to October. The years are laid over one another.*

**Males near Antarctica have such lengths too.** Near Heard Island, at 53° south, where almost all sperm whales are grown males, [Miller and others 2024](https://doi.org/10.1121/10.0026242) measured 15.1 to 16.0 m from the pulses in 34 sessions, 15.8 m in the middle. Off Monterey, at 37° north, the same equation gives 15.2 to 16.9 m on 92 days, 16.1 m in the middle, and 16.3 m on the 15 days in June to August. This is no comparison of the two populations. We kept only the long times, and the whales were not chosen in the same way.

## If you read size from the time between clicks

[Oestreich and others 2024](https://doi.org/10.1186/s40462-024-00500-x) studied the same recordings. They told the whales apart by the time from one click to the next: under 0.6 s for females and young, over 0.8 s for grown males, between them for middle sizes. They found all groups in all seasons. The pulses inside the clicks are a second measure from the same hydrophone, and for the grown males they say the same. In 2019 to 2022:

- **Fast trains of clicks showed the pulses of a large male less often:** 18 of 498 trains under 0.6 s, 292 of 1,463 over 0.8 s. This speaks for the study. It does not show that the fast ones are females, because the pulses may also be harder to see in fast trains
- **A quarter of the trains that showed them, 99 of 391, had 0.8 s from click to click or less.** So a middle time does not mean a middle size

**Females and young in groups cannot be measured this way.** It needs trains of clicks with few other clicks around. So nothing here says how many females there are, or when.

## The count

We tried the method on 2015, 2017 and 2018. Then we wrote down the four questions, the measure and the limits, made them public, and counted 2019 to 2022 once, on 29 December at 03:24 UTC.

| Question | August 2015 to 9 December 2018, without 2016: tried out | **2019 to 2022: the count** | Answer by the plan |
| --- | --- | --- | --- |
| Are there large whales in winter? Visits | 17 | **18** | |
| Do two trains of one day with a large whale give the same length? | 69%, by chance up to 26% | **72%, by chance up to 22%** | **Yes, large whales are measured again** |
| Are there large whales in summer? Visits | 11 | **20** | |
| Do two trains of one day with a large whale give the same length? | 81%, by chance up to 30% | **76%, by chance up to 34%** | **Yes, large whales are measured again** |
| Is the time between pulses shorter in winter? Winter less summer | −0.12 ms (−0.44 to +0.23) | **−0.18 ms (−0.45 to +0.09)** | **Open** |
| How often do fast trains show large whales, compared with slow ones? | 0.29 times (0.07 to 0.51) | **0.18 times (0.09 to 0.32)** | **Less often** |
| Of the trains that show large whales, how many have 0.8 s between clicks or less? | 32% (22 to 41%) | **25% (19 to 32%)** | **Often, more than 10%** |

- **Large** means 7 ms from pulse to pulse and more, 14.5 to 14.9 m. **The same length** means within 0.15 ms, about 0.2 m
- **A visit** is a row of days with trains, with at most one day without between them. Winter is November to April
- **By chance:** we let the lengths of the trains change places between the days of a season, 1,000 times. In 97.5% of the drawings the share was no higher than this
- Only trains with 16 loud clicks or more count. In brackets are 95% limits, from drawing whole visits

**On the fast trains, with care.** On days when other trains showed a large whale, the fast ones showed one 0.67 times as often as the slow ones (0.24 to 1.14). So a part of the 0.18 may only mean that fast trains are harder to measure.

## The pulses

![Four days, one row for each train of clicks. In each day a loud band stands at the same number of milliseconds, hour after hour](pulses.png)

*The four days with the most measured trains. We took up to 24 trains of a day. Each row is one of them with 16 loud clicks or more, the earliest on top. Dark means more energy than the middle of the row between 3 and 20 ms. The arrows show the time that we measured, and twice this time.*

For each train we looked for a time that comes back inside its clicks, once in the odd clicks and once in the even ones. It counts if both agree within 0.08 ms. A whale is measured on a day if three trains or more agree. The method is that of [@abarsegov](../adeon/length.py) for the Atlantic, here with one hydrophone ([`lengths.py`](lengths.py)). Why we think that this is the size of the whale:

- **It stays for hours.** When a whale does not point at the hydrophone, [another pulse comes before the second one](https://doi.org/10.1121/1.2082707), and its place changes as the whale turns. The time that we measured stays. If two trains of one day both gave 7 ms or more, they agree within 0.15 ms in 91 to 92% of the pairs less than 5 minutes apart, and still in 77 to 78% of those 6 hours and more apart. Counting each day once this is 71 and 73%, by chance it would be 18 to 19% (`python3 lengths.py hours`). So it is hardly the pulse that changes, but we do not know where the whales pointed
- **There is a third pulse after twice the time.** In 95 trains from 33 days we compared the energy there with the energy beside it: 1.06 times on average. With the time of another day it never came out so high in 1,000 drawings. A single echo has no third pulse
- **Other loud sounds do not have it.** On days without whales we took [105 stretches](quiet.csv) with as many loud sounds. None has 7 ms or more, but 16 to 18% of the trains do
- **It is hardly the hydrophone.** The most common times on its two instruments, 7.97 and 8.6 ms, do not show in the trains with another large one
- **The original sound agrees.** For one train of each of 33 days we took the minute of sound at 256,000 samples a second, and another method ([`original.py`](original.py), [each minute](original.csv)). 30 minutes have enough loud clicks. In 25 of them the highest peak between 7 and 9.6 ms lies within 0.1 ms of our time, with the times of other days it would be 4. But the highest peak of all was mostly a shorter one, at 2 to 5 ms. So one minute alone would often take a large male for a small whale

**It mostly fails for groups.** At Blake Escarpment in the Atlantic we took 60 recordings with 112 whales whose pulses are known, most of them small and in company. The same program finds one train in them that stands alone. With company let in it measures 10 of 100 trains, and 7 of these fit a whale that is known ([`blake.py`](blake.py), [each train](blake.csv)).

## What it does not tell

- **How many males there are.** The time is no name. [In one whale it can vary by some 0.2 ms](https://doi.org/10.1121/1.5047657), and two whales can have the same. Alike times lie in the same years here, but within a year they are not closer together than others (`python3 lengths.py again`). So we cannot say whether a male came back
- **Whether the males of summer are those of winter,** or how many go north. It only says that not all grown males are away in summer
- **The exact length.** [One equation](https://doi.org/10.1121/1.3578455), from 33 males off New Zealand, gives 14.9 to 17.3 m for our whales, [a newer one](https://doi.org/10.1111/mms.12795), as Miller and others use it, 15.2 to 16.9 m. A single whale can be off by about a metre
- **Whether smaller males are missing.** Times between 3 and 7 ms were measured on 5 of 112 days, but quieter whales are harder to measure

## Take the data

- [`whales.csv`](whales.csv) has one row for each of 112 days with a measured time: the time that most trains of the day share, how many share it, and the length by both equations. On 20 days it is shorter than 7 ms. These may be no small whales, so they have no length. On 13 days three other trains share a second time, `also_ms`. This can be another whale. On four of these days only the second one is large, and they are not among the 92
- [`trains.csv`](trains.csv) has 6,840 trains of clicks, at most 24 a day: the day, begin and end in seconds from the start of MBARI's file of that day, the time from click to click, the number of loud clicks, and the time between pulses if it could be measured. The names of the 822 files that we read, with size and ETag, are in [`sound.csv`](sound.csv). To listen to the largest length: 25 March 2017, second 15,064
- [`slow-trains.csv`](slow-trains.csv) is a check of [another page](../monterey-sizes/README.md#in-winter-the-clicks-come-faster), where the faster clicks of winter hang on 23 very slow visits. Did the finder miss clicks there? We looked at the sound between the clicks of 841 slow trains of 2019 to 2022. In three of them clicks may be missing, in none of the 210 trains from the 16 slow visits of these years

*Cite:* the sound, MBARI, [Pacific Ocean Sound Recordings](https://registry.opendata.aws/pacific-sound/), CC BY 4.0. The times of the clicks come from the tables of Oestreich and others 2024, [repository](https://github.com/woestreich/cachalot_seasonal), MIT. The lengths, this page with the commit that you used.

**Others before.** Lengths from pulses go back to [Gordon 1991](https://doi.org/10.1111/j.1469-7998.1991.tb04807.x). With a hydrophone on a cable [Caruso and others 2015](https://doi.org/10.1371/journal.pone.0144503) found whales of 7.5 to 14 m in the Ionian Sea. Off Morro Bay, south of Monterey, [drifting recorders](https://espis.boem.gov/Final%20Reports/BOEM_2025-020.pdf#page=77) met what was probably one group on 9 November 2023: 34 whales, 10.3 m in the middle and none over 12.3. We found no published lengths from the hydrophone off Monterey.

## Run it

```sh
# from the tables here, no download
python3 lengths.py recount                              # the count, and the years before it
python3 lengths.py hours && python3 lengths.py again && python3 original.py && python3 figures.py draw

# from the sound
git clone https://github.com/woestreich/cachalot_seasonal && git -C cachalot_seasonal checkout 3b83f194c4
T=cachalot_seasonal/data/BLED
python3 lengths.py pull $T open 2015-08-01 2018-12-09   # 4 GB
python3 lengths.py tell $T open 2015-08-01 2018-12-09
python3 lengths.py pull $T new 2019-01-01 2022-12-30    # 5 GB
python3 lengths.py tell $T new 2019-01-01 2022-12-30
python3 lengths.py write $T open 2015-08-01 2018-12-09 new 2019-01-01 2022-12-30
python3 lengths.py pulses $T open 2015-08-01 2018-12-09
python3 lengths.py trace $T new 2019-01-01 2022-12-30 8.6
python3 lengths.py quiet $T cachalot_seasonal/outputs/files/acoustic_outputs 2015-08-01 2018-12-09
python3 original.py $T open                             # 1.5 GB
python3 figures.py pulses $T
python3 blake.py                                        # 1.3 GB
python3 ../monterey-sizes/between.py $T slow-trains.csv 2019-01-01 2022-12-30
```

numpy, scipy, pandas, numba, matplotlib. `blake.py` needs [this detector](https://github.com/lemonleks/whales2human/blob/59229ba324/tools/raven-detector/raven_detector.py) in `../../tools/raven-detector`, and the SHA-256 of its recordings are in [`../dive-starts/recordings.csv`](../dive-starts/recordings.csv). [What each step printed](told.txt).
