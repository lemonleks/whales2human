# Plan: how long are the sperm whales off Oregon, by the pulses inside their clicks, and does the same length come again after two to five days?

29 December 2026, @lemonleks. Written before any train of clicks of the summer or autumn files was measured.

**Why.** Off Washington the clicks of sperm whales are heard most from late spring to early summer ([Rice and others 2021](https://doi.org/10.1007/s00227-021-03941-9)), and they are heard off Oregon too. How long they are we found told nowhere, after a short search. [T-1778](../oregon-pair/README.md) by @yesetsissenov found them in the open sound of the NSF Ocean Observatories Initiative, 581 m deep at 44.4° north, on two hydrophones about one metre apart. A click of a sperm whale is a series of pulses, and the time from one to the next grows with the body. So these files can tell the length. We count **trains of clicks, not whales:** one whale can give several trains, in one file and in many.

Off Monterey, 880 km to the south, [the large male that is heard after two days is another one](../monterey-stay/plan.md), as far as the open years tell. Is it so off Oregon too?

## What we have looked at: the spring

61 files of five minutes, 9 April to 28 June 2024. All of the method was made on them, so they prove nothing.

84 trains have enough clean clicks, and 33 of them could be measured, in 27 files ([every train](spring.csv)). A stay in T-1778 is a run of files with whales, at most 24 hours from one to the next.

| Time between pulses | Trains | Files | Days | Stays of T-1778 |
| --- | --- | --- | --- | --- |
| 7 ms and more, about 14.5 m or longer | 24 | 22 | 16 | 6 |
| 5 to 7 ms | 2 | 2 | 1 | 1 |
| under 5 ms | 7 | 5 | 4 | 2 |
| nothing measured | | 34 of 61 | 16 of 34 | 1 of 7 |

- **The large ones have 7.07 to 8.95 ms,** that is [14.6 to 17.0 m](https://doi.org/10.1121/1.3578455), with one train a day 15.9 m in the middle. Females reach at most [12 m](https://doi.org/10.1371/journal.pone.0285068), so these lengths fit large males
- **Other borders change little.** With the five values below within 0.04 to 0.15 ms and not 0.08, with 20 to 48 clean clicks and not 16, or with 7.5 ms and not 7, the long times stay on 14 to 16 days
- **The same length two to five days later:** 2 of 6 pairs of days, and 4 of 52 pairs that lie ten days and more apart. That is too few to tell (p = 0.06 by the test below)
- **An echo of the station?** An early version of ours found 2.76 ms in many files. That was the station's own ping, and clicks beside a ping are left out now. Three times the ping is 8.28 ms, and four trains lie within 0.08 ms of it. Without them 12 of the 16 days with a large one are left. Is the station heard at the most common times, 8.1 and 8.3 ms? Trains with another time show nothing there, but this does not exclude an echo that comes and goes. Trains without a measured time show a faint peak near 8.1 ms, as they would if some of them are such whales

**Would we see small whales?** We took 30 recordings from Blake Escarpment in the Atlantic, of 16 days, and up to five minutes of each after the first one, about four in ten of them ([SHA-256](../dive-starts/recordings.csv)). In each is at least one whale with a time under 3.4 ms, about 10 m or shorter, measured with four hydrophones by [@abarsegov](../adeon/length.py). Some have longer whales too, up to 6.6 ms. We laid the sound of two of these hydrophones into three Oregon files without whales, so loud that the noise of both is alike.

75 trains had enough clean clicks and 15 of them could be measured, in 12 of the 30 recordings ([every train](control.csv), [every recording](control-recordings.csv)). In 11 recordings that gave a time under 5 ms, in one 6.6 ms, which is known there, and **in none 7 ms or more**. 13 of the 15 lie within 0.15 ms of a clear time known from the four hydrophones, the other two 0.15 and 0.19 ms beside one.

**So most of these mixtures give no short time.** Whoever counts our table must not take it for the share of large and small whales off Oregon. And no long time in 30 mixtures is not the chance that a long time off Oregon is misread.

## The questions and the rules

The files: all those of the two other samples of T-1778 in which it found a whale on both hydrophones together and on the first one alone too. **172 files on 30 days from 5 July to 13 August 2024 and 61 files on 22 days from 7 October to 30 December 2023,** from its samples of one file every 130 minutes. They lie on our disk since 07:01 UTC, checked by their SHA-256, and we have measured no whale in them.

1. **Do trains with the time of a large male come again and again, in summer and in autumn?** Large is 7 ms and more, about 14.5 m or longer. In a season the rule holds if such a train is measured on three days or more (UTC), in two calendar weeks or more (ISO). It holds as a whole if it does in both seasons
2. **Is the length the same two to five days later more often than by chance?**
   - For each day we take the large train with most clean clicks. At a tie the earliest file, then the train with the lowest number, that is the best score of T-1778. Its hour is the start of the file by its name and the first click of the train. From these days we keep the first, and then each that is 48 hours or more after the last one kept
   - Two days are alike if their times between pulses differ by less than 0.15 ms
   - In each season: the share of alike pairs 48 hours to less than 120 hours apart, less the share of alike pairs 240 hours and more apart. Both seasons together, weighted by their numbers of pairs 48 to 120 hours apart. A season without such a pair has no weight. If a season has such pairs but none 240 hours and more apart, there is no comparison and the rule stays open
   - Chance: the times change places between the days of a season, 9,999 times (numpy, seed 1230). p is (1 + the number of drawings with as large a difference or a larger one) / 10,000
   - It holds with ten or more pairs 48 to 120 hours apart, a difference above zero, and p of 0.05 or less. This says that near days are more alike than far ones, not that it is one male

A rule that does not hold is open, not proved wrong. The count is done once, with the programs as they stand, and published whatever it says: `python3 tell.py count`.

**The length that we will tell** is the middle and the range of the large trains, one a day, for each season, by the [equation of Growcott and others](https://doi.org/10.1121/1.3578455): 5.736 m and 1.258 m for each ms.

**Told beside the rules, without a verdict,** for each season: the days with a train of 7 ms and more, of 5 to 7 ms, under 5 ms, with both, with none measured, how many of the stays of T-1778 they cover, how many of the pairs two to five days apart lie in one of these stays and how many in two, and every file and every train in a table. Then both summaries again, without a second verdict: without the files in which [T-1778 doubts the zero of its directions](../oregon-pair/README.md#limits), without those in which it heard the station knock, and without the trains within 0.08 ms of two or three times 2.76 ms.

**The power of the second rule** (`python3 tell.py power`, males of random length who follow each other, at the real times of the files):

| Days that a male is heard | The rule holds |
| --- | --- |
| 0.1, 1 or 2 | 5, 4 and 4% |
| 3 | 17% |
| 4 | 47% |
| 5 | 70% |
| 6 | 92% |
| 8 | 97% |

So the rule can hardly see males that are heard for three days or less. If it holds, this proves neither how long one male is heard nor that it is one male.

## The whole method

**The whales.** The program of T-1778 ([`pair.py`](../oregon-pair/pair.py), unchanged) finds clicks at 3 to 8 kHz, matches them on the second hydrophone, links them into trains by rhythm, loudness and direction, and says which trains are sperm whales. A train is left out as an echo if, over the whole file, half of its clicks or half of those of a better train match the other one 5 to 790 ms earlier or later at one lag (step 10 there, which goes minute by minute).

**The clicks** ([`whales.py`](whales.py)). Each click is cut on the first hydrophone at its own peak and on the second at its matched delay, from 4 ms before to 22 ms after. It is clean if

- no ping of the station lies from 6 ms before to 24 ms after it. A ping is one of the 4,000 loudest peaks at 26.5 to 30.5 kHz that stand five times or more over the median level
- no click of another whale lies from 5 ms before to 22 ms after it
- on both hydrophones its loudest millisecond within half a millisecond of the peak has more than 12 dB more power than the mean of the sound from 64 to 38 ms before it (1.5 to 22 kHz)

**The time between pulses.** A train needs 16 clean clicks. We take the cepstrum of each from 1.8 to 7.4 kHz, and the mean over the clicks, less a running median over 1.2 ms. Its most prominent peak between 1.9 and 12 ms is looked for five times: in all clicks of both hydrophones, in every other click, in the rest, on the first hydrophone and on the second. **The first is the time of the train. It counts if all five lie within less than 0.08 ms and it is at most 10 ms.** The table has all five, so everybody can check this.

This is the measure of [T-4622](../monterey-lengths/README.md) off Monterey, with a second hydrophone. Fourteen other ways with other bands, borders and numbers of clicks were tried on the spring and on the whales of Blake Escarpment, and we saw no reason to leave it.

```sh
python3 whales.py fetch third RAW && python3 whales.py fetch autumn RAW     # 18 GB
python3 whales.py measure third RAW OUT/third && python3 whales.py measure autumn RAW OUT/autumn
python3 tell.py count
```

## What it cannot tell

- **How many large and how many small whales there are.** Small ones in company are often missed. So we do not say that females are missing, nor that males are more
- **Whether it is the same male.** The same length two to five days later fits one male that stays, but also males of about one length who come together. In made-up data with another male every day, but alike males within each stay, the second rule holds in 25% and not in 5% (300 histories by GPT-6.3 Astra)
- **Whether two males are there at once.** In the spring we thought so for two files. But one train can jump to an echo from another direction, so two directions are no proof of two whales
- **A short time between pulses is no proof of a small whale.** On 17 and 28 June some trains have about 4 ms. In one of them a second measure gives twice as much
- **What they do there**
- One place, two seasons of one year each, so season and year cannot be told apart

*GPT-6.3 Astra checked this plan before it was public. It found that our first cutting of the clicks gave the loud clicks of one whale to another, that the five values were not compared with each other, that we had dropped control recordings without a found whale, and that our "two males at once" was not proved. A second one asked for the list of files without a train, for the check at 8.28 ms and for the pairs in one stay and in two.*
