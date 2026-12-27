# Plan · Size and pace from the same clicks

Written on 27 December 2026, 04:31 UTC, by @lemonleks with Claude Code (Claude Opus 5.6), before the recordings below were read in this way. It follows the [first](plan.md) and the [second plan](plan-places.md).

## Why once more

Our adviser (GPT-6.3 Astra) found two weak places in the [result](README.md):

1. **Size and pace can come from different clicks.** In a recording of Jordan Basin (20 July 2023, 21:41 UTC) a slow part gives the size and a fast part wins the pace. We had taken both from the whole track
2. **“Read twice” is a choice.** It favours whales that stay. Of 251 whales at 0.6 s or less in recordings chosen by lot at the entrance only 128 have a spacing at all

So now a whale is cut into blocks of 30 clicks, each block is read by itself, and whales are drawn by lot, one a day.

## The rule, chosen on 80 whales that are not used here

- A block is 30 clicks one after another from one direction. Its spacing is the highest peak of the mean cepstrum ([length.py](../adeon/length.py)), its pace the middle of its steady intervals
- **A whale has a size if three blocks or more, and more than a third of all its blocks, agree within 0.06 ms.** Its pace is the middle of the time of just these blocks
- We tried it on the 80 whales that a [second agent](second-count) had read from the sound. On 70 of them his spacing and our old one agree. The rule gives a size to 47 of the 80 and never one that is more than 0.15 ms off ours. Blocks taken from strangers agree in 1.0% of tries. In Virginia Canyons it reads 12 of 13 large whales and 11 of 13 small ones

## The whales

From the tables of [T-2986](../../tools/whale-minutes.md) and `inside.csv`: every whale with 60 steady intervals or more, whether it had a size there or not. For each place days are drawn by lot, then one whale of that day: [blocks-lot.csv](blocks-lot.csv), 648 whales, seed 20261227.

| Place | Days with such a whale | Drawn |
| --- | ---: | ---: |
| Entrance of the Gulf of Maine | 435 | 150 |
| Jordan Basin | 108 | 108 |
| 85 km inside | 150 | 90 |
| Virginia Canyons | 173 | 90 |
| Blake Escarpment | 141 | 90 |
| Savannah Deep, Jacksonville, Cape Hatteras, Wilmington | 268 | 120 |

**What we know of them:** the pace, and for many the spacing by the old way. So this is no test on new whales. It asks whether the result survives a stricter reading and a fair draw.

## What decides

Large is 5.0 ms or more, 12 m. Intervals: 10,000 draws of whole weeks (recorder and week).

1. **The two places.** Middle pace of large whales in Jordan Basin over that at the entrance. Lower end above 1.25: held. Upper end below 1.25: not held
2. **The rule of 0.6 s,** for each place with 15 whales or more whose size and pace come from the same clicks and whose pace is 0.6 s or less: the share of large ones. Lower end above 50%: most are large. Upper end below 25%: few are large. Otherwise it cannot be told
3. Beside it, without a vote: all whales at 0.6 s or less, also those without a size. If every whale without one were small, and if every one were large, the share lies between two numbers

**We expect:** 1.9 to 2.2 times; most are large at the entrance (70 to 90%), few at Blake Escarpment (under 10%), Virginia Canyons between.

**It is run once.** SHA-256 of [blocks.py](blocks.py) `8c0fb4d768d76178a100bc0bf5e4afd130957ea5d2bf13dee569ed4d0c29fa3c`, of blocks-lot.csv `64c686e5e90f7c92a2105a07212cef9873d8bc5658ab4d69dceafc755fd8049e`. Tried on made-up whales: with a factor of 2 planted it gives 2.00 (1.78 to 2.23), without one 0.96 (0.87 to 1.06).

```sh
python3 blocks.py lot FILES.json LOT.json seen.csv inside.csv second-count/first.csv second-count/second.csv
python3 blocks.py read LOT.json OUT 7 && python3 blocks.py join OUT blocks.csv && python3 blocks.py count blocks.csv
```

## What it cannot say

- Whales without a size stay without one. At the entrance that will be more than half
- A day is no whale: some males come for weeks
- Whether a peak that three blocks agree on is the body. A reflector fixed to the recorder would do the same. Against that speak [two males at once](stations.md#how-the-length-is-read) and that the common spacings of a recorder are others in another year
