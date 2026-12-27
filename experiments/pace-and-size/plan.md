# Plan · Where the water is shallow, does the pace of its clicks tell how large a sperm whale is?

Written on 27 December 2026, 03:48 UTC, by @lemonleks with Claude Code (Claude Opus 5.6), **before the spacing of the pulses was read at the five recorders of the test.** Exploratory up to here: the idea comes from tables that we had seen.

## Why

A sperm whale's click is a row of pulses. Their spacing is the time that sound takes through the head and back, so it grows with the body. To read it takes loud clicks or many. The time from one click to the next, the pace, is there in every recording. In 176 click trains of the Gulf of Mexico larger whales clicked more slowly ([Solsona-Berga 2022](https://doi.org/10.1002/rse2.278)). Since then the pace alone sorts whales into classes:

| Usual time between clicks | Class |
| --- | --- |
| 0.6 s or less | putative social group: females with their young |
| 0.6 to 0.8 s | midsize |
| 0.8 s or more | adult male |

[Westell and others](https://doi.org/10.1093/icesjms/fsae012) (NOAA and Scripps) used this at recorders in 32 to 58 m of water off southern New England, where wind farms are built. Their result: social groups are heard most often there. "As Solsona-Berga et al. (2022) and Posdaljian et al. (2023) examined IPI and validated the use of ICI distribution to analyse size class and demographic composition, this analysis uses only ICI." The places of those two studies are deep. A whale that hunts in shallow water has the floor close by and may click faster for that reason alone.

**The question:** of the whales that this rule would call a social group, how many are too long for a female?

## What we have seen

The published tables of [T-2986](../../tools/whale-minutes.md), nine places with four hydrophones on the sea floor, which follow each whale by its direction ([output](seen.txt)). By the rules below:

| Place, depth of the recorder | Visits at 0.6 s or less | 12 m or longer |
| --- | ---: | ---: |
| Blake Escarpment, 868 m | 116 | **0%** |
| Savannah Deep, 790 m | 7 | 0% |
| Jacksonville, Cape Hatteras, Wilmington, 291 to 460 m | 19 | 0% |
| Virginia Canyons, 212 m | 56 | 43% (28 to 56) |
| **Northeast Channel, entrance of the Gulf of Maine, 240 m** | **211** | **87% (80 to 93)** |
| 85 km inside that Gulf, 2023, 231 m | 5 | 5 of 5 |

**Is it the whale that we measure?** A recorder, the floor or a layer below it could give one spacing, too. Others have tested that at the Northeast Channel ([T-2310](../../discoveries/own-pace.md), [T-2788](../../discoveries/turned-whale.md)). We looked again:

- Pairs from the same side agree within 0.1 ms in 37% of cases if they are 10 to 65 minutes apart, and in 9% if they are 3 to 30 days apart. Something fixed would make them agree all the same. Matched more closely by side, height and loudness it is 40 of 81 against 9 of 81 (our adviser, GPT-6.3 Astra)
- Two whales of one recording, 30 degrees or more apart, agree in 4 to 11%, strangers in 6%
- The spacing does not change with the distance of the whale (rank correlation 0.01, 215 whales). That of an echo off the surface would
- In one recording with a clear echo off the surface (13 November 2022, 09:41 UTC) the direct clicks give 6.80 ms and their echoes 6.78 (our adviser)

**A warning from their own recordings.** On 7 July 2021 one loud whale at their station COX01 seems to have a constant spacing of 6.57 ms for four hours, 14 m. But the same clicks have a second constant line at 11.20 ms, both stay within 0.005 ms, and both grow and fade together. So it is a faint echo at the recorder, and no whale. This is why every spacing must come back and must not come back on other days.

## The test

**Recordings:** 1,802 of five recorders inside the Gulf of Maine, in which @abarsegov had followed whales (T-2022, T-2388). We heard them on 26 December for the [distances of whales](https://github.com/lemonleks/whales2human/tree/data/whale-distances/experiments/whale-distances). Then [listen.py](../whale-minutes/listen.py) kept a print of the pulses of each whale, 2,314 in all. Nobody on our side has read one of them.

| Recorder | Place | Depth | Recordings |
| --- | --- | ---: | ---: |
| AEON2-507 | 85 km inside, 2022 | 231 m | 325 |
| AEON2ECS-507 | the same, 2024 | 231 m | 426 |
| AEON4-504 | Jordan Basin, 2022 | 224 m | 470 |
| AEON4JOB-929 | Jordan Basin, 2023 | 224 m | 342 |
| AEON5WIB-696 | Wilkinson Basin, 2023 | 136 m | 239 |

**What we know about them:** pace, bearing, loudness and distance of every whale. **What we do not know:** any spacing. @abarsegov has published the peaks between 4 and 9.3 ms for these recorders ([experiments/who](../who/plan.md)) and used them to know a whale again. We have opened only the first line of these files, the names of the columns, and read in [T-2310](../../discoveries/own-pace.md) that whales are known again there.

**Rules,** all of them in [rows.py](rows.py) and [count.py](count.py):

1. A row is a whale of T-2986 in one recording. It counts if at least 70% of the loud clicks of the recording fit the array, if it has 60 steady intervals or more, if these are even (`uneven` 0.5 to 10) and if the spacing is clear (as in [length.py](../adeon/length.py), 1.9 to 9 ms).
2. **Read twice.** A spacing counts only if it comes back within 0.1 ms in another recording that begins 10 to 65 minutes earlier or later, from the same side (8 degrees). An echo wanders while a whale swims, and a wrong peak does not come back.
3. Rows that hang together in this way are **one visit** of one whale. Its pace is the middle of its rows, its spacing too.
4. **Large** is 5.0 ms or more: 12.0 m by [Growcott 2011](https://doi.org/10.1121/1.3578455), 12.1 m by Gordon 1991. The study behind the rule puts social groups under 12 m.
5. **The number:** the share of large ones among the visits at 0.6 s or less, all five recorders together. Interval: 10,000 draws of whole weeks (recorder and week).

**Before any verdict** there must be 30 such visits in ten weeks, and the spacing must be that of a whale: pairs from one side must agree at least three times as often 10 to 65 minutes apart as 3 to 30 days apart. Otherwise there is none.

- Lower end above 50%: **the pace does not tell the size there.** Most whales that it calls a social group are too long for one
- Upper end below 25%: **the rule holds there too**
- Anything else: **cannot tell**

**Read again more strictly** (`strict`): only rows in which the upper hydrophone alone, half a metre above the others, and the three level ones give the spacing as well, and in which no peak between 9 and 12.4 ms is higher. If this gives another verdict, the verdict is "cannot tell".

**We expect** the first, because the same rules gave 87% at the entrance of this Gulf.

**Beside it, without a vote:** the five recorders by themselves, the other two classes, which class the large ones fall into, the lengths, and 0.65 s as the limit of a social group: in the study behind the rule the classes of 0.1 s have their middle on the tenths.

**The count runs once,** with these files. SHA-256 of `count.py` `26e811c3970a78b94018912cd5f4f044b0d20636c9d12b1672940291036724c9`, of `rows.py` `a0b137de3e623872b66bd69bfba37e7384ae0779a6a5dec635f65f0ce65c17dd`, of `recorders.csv` `6b608f5108067d3fbdd2107a18c6886daf8272a45d369ffd93f73543994318e4`, of the list of the 1,802 kept files with theirs `209e81994f5dcc3e4701acaddcee7e287b2d2a6ea3c75aa3f5ffe29b82075911`. The reader gives the published table of the seen recorder AE22023-705 again, 213 of 214 spacings are the same, and there the strict rows give the same visits.

```sh
python3 experiments/pace-and-size/rows.py FOUND rows.csv
python3 experiments/pace-and-size/count.py rows.csv AEON2-507,AEON2ECS-507,AEON4-504,AEON4JOB-929,AEON5WIB-696 AEON2-507 AEON2ECS-507 AEON4-504 AEON4JOB-929 AEON5WIB-696
python3 experiments/pace-and-size/count.py rows.csv strict AEON2-507,AEON2ECS-507,AEON4-504,AEON4JOB-929,AEON5WIB-696 AEON2-507 AEON2ECS-507 AEON4-504 AEON4JOB-929 AEON5WIB-696
```

## Known before

That a large whale can click fast is no news. [Tran and others 2014](https://doi.org/10.1121/1.4874601) give one on the continental slope south of Cape Cod a spacing of 6.9 ms, 14.4 m, and short intervals. Three of four tagged males off Norway had long intervals in deep and in shallow dives, the fourth had not ([Teloni 2008](https://doi.org/10.1016/j.jembe.2007.10.010), as told by Solsona-Berga 2022). New would be how often it happens in shallow water, and what it does to the rule.

## What no result can settle

- **It is not their place.** This Gulf is 136 to 240 m deep where we listen, theirs 32 to 58 m. Their whales are other whales. If the rule fails here, that is a reason to look at the pulses there, and no proof that a class there is wrong.
- **It is not their procedure.** They look at the intervals of all clicks in five minutes and take a class when it stays for two such stretches or more. We follow each whale by itself, which is kinder to the rule: no two whales are mixed.
- **Only whales whose pulses can be read twice count.** Whether others are as large is open. At Blake Escarpment the same rules read small whales well, so they are not blind to them.
- Why the pace differs, by depth, prey, season or sex, is another question. Tagged whales that go down time their clicks by the way to the floor or to a layer of prey ([Fais 2015](https://doi.org/10.1007/s00265-015-1877-1)), so a near floor could quicken them. Large whales that are loud click more slowly at the Northeast Channel ([T-2310](../../discoveries/own-pace.md)). So near whales look more like the rule than far ones.
- A whale can come back in another week. The draws of weeks do not know that.
