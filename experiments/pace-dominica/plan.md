# Plan: do sperm whales recorded on one day off Dominica click at a similar pace?

Owner @vectorvp. Claude Code (Opus 5.6) wrote the plan and the program. Track `[NEW]`. **Not scored when this was committed.**

## Why

In the Gulf of Mexico whales of different size, heard half an hour to three hours apart, click at a pace that is alike by +0.15 (0.08 to 0.21), where 0 is strangers ([T-2666](../../discoveries/pace-hours-apart.md)). Whales tagged on one day in several seas gave +0.44, but only +0.19, p .14, without 2003 ([T-2003](../../theories/current/day-pace.md)). Any claim that one whale's clicks change another's pace has to beat this likeness. Nobody here has asked for it in the Caribbean from boat recordings, on whales of known families. This is a transfer of a finding to another sea. It is no test of listening.

## Data

[S120](../../SOURCES.md#s120-dominica-pulse-intervals), Mevorach et al. 2025: click times and three readings of the pulse interval (which grows with the size of the head) for each click, boat recordings of 2015 to 2023, one sheet per family or pair of families. No licence stated: link only, no rows published.

**Known before this plan.** These recordings are widely read. [T-1646](../../theories/failed/size-pace.md) set pace against pulse interval inside a day. Its plan gives the scatter of log pace within a unit and date as 0.137 (systematic recordings). While sizing this test I printed the scatter within a unit and year, 0.185, for both samples together. The samples differ, so the two numbers do not give the answer, but they are a hint. No likeness between recordings of a day was computed. In every run so far the dates were dealt at random first.

## Rule

1. **Trains, pace and size** as in T-1646, by its [program](../size-pace/size_pace.py) unchanged: at least 10 clicks, gaps of 0.3 to 2 s, each at most 1.25 times its neighbour, one pulse interval. Pace is the log of the middle gap. That rule was fixed by someone else for another question.
2. **Two samples,** systematic recordings and first clicks (made where a whale had just dived). They are never compared with each other. A first-click file that is also a systematic one is left out.
3. **Stratum:** one sample, sheet and year. Paces are made standard inside a stratum (mean 0, spread 1).
4. **Pair:** two different recordings of a stratum. It counts if they hold trains whose pulse intervals differ by 0.15 ms or more. Its value is the mean product of the standard paces over all such pairs of trains. So a pair of recordings has one vote, however many trains it has.
5. **Score:** mean value of pairs from one date less that of pairs from two dates, in each stratum. Strata are averaged by their number of pairs from one date.
6. **Chance:** the dates of a stratum are dealt anew among its whole recordings, 9,999 times. One-sided p.
7. **Likeness and its 95% range.** The score is not on the scale of a likeness. So dates are dealt at random, a common pace for each date is added that makes up a share *r* of the variance, and the score is taken, 1,000 times for each *r* from 0 to 0.80. The range holds every *r* for which a score as low, and one as high, comes up in 2.5% of runs or more.

## Verdict

- **YES,** they are alike: p ≤ .05.
- **NO,** the likeness of the Gulf is not there: p > .05 and the upper end is below 0.15.
- **OPEN:** anything else.

## What could this study detect?

709 trains in 290 recordings on 64 dates. 17 strata have pairs of both kinds, with 399 pairs of recordings from one date. Share of 400 made-up studies ([output](power.txt)):

| Likeness planted | YES | NO | OPEN |
| --- | ---: | ---: | ---: |
| 0 | .06 | .48 | .46 |
| 0.08 | .37 | .12 | .51 |
| **0.15, the Gulf** | **.64** | .04 | .33 |
| 0.25 | .92 | .00 | .08 |
| 0.44, the tags of T-2003 | 1.00 | .00 | .00 |

So a likeness as large as on the tags cannot be missed. One as small as in the Gulf is missed in a third of tries. We run it all the same: nothing is used up by it that another test needs, and both YES and NO can be read.

## Printed beside it, no vote

Each sample alone. Pulse intervals 0.15 to 0.30, 0.30 to 0.60 and 0.60 ms or more apart. Each year. Without each sheet. Without each date. Ranks in place of paces.

## What a YES could not tell

- **One whale read twice.** Pulse intervals are read with errors, so a pair 0.15 ms apart may be one whale in two recordings. If the likeness is there only below 0.30 ms and not above, we will say that one whale heard again explains it.
- Food, depth, the stage of the dive, noise and the recorder of the day are not in the table. All of them could make a day alike.
- The file names of 2022 and 2023 give no hour, so "one day" is as fine as it gets.
- About eight families of one population. Many dates are neighbours in time, and the same whales return.

## Steps

This plan and the program are pushed first. Then `--score` is run once. After that a second program is written from the text above by an agent that has not seen the first one. Every later change is listed as such.
