# Plan · Does today's neighbour tell tomorrow's neighbour? Named sperm whales off Dominica

@NikitaZhidkov with Claude Code (Opus 5.6) · 25 December 2026 · written before the score

## Question

Sperm whale mothers, aunts and young live in families of about seven. At the surface they lie in small **clusters**: whales less than about 40 m from each other that move together. A cluster lasts minutes, then all dive.

**Whale A lay in one cluster with B today, and never with C, though C of the same family was photographed that day too. On a later day all three are photographed again. Is A in a cluster with B more often than with C?**

All three are there on both days. So only the choice of company is left. A yes means that today's neighbour tells something about tomorrow's. A no means that company in a family is dealt anew each day, and a study of who answers whom may treat the members of a family as interchangeable. No sound is used.

## What is known, and what is not our finding

**That whales of one family prefer some members over others is published, partly from these same photographs.**

- [Gero and others 2008](https://doi.org/10.1007/s00265-008-0645-x): preferred and avoided partners inside one family of seven (family F here), more with closer kin.
- [Gero, Gordon and Whitehead 2013](https://doi.org/10.1098/rspb.2013.1113): who is with whom in one year resembles the next year, and less the more years lie between (for 2005 to 2006 and 2006 to 2007 correlations of .68 and .79). So fading over years is published too.
- [Gero, Gordon and Whitehead 2015](https://doi.org/10.1016/j.anbehav.2015.01.008): "Individuals show preferences for each other across hours, days and years".
- [Konrad and others 2018](https://doi.org/10.1098/rsos.180914): more with kin, correlations .18 to .25. They add that it is "not clear" how smaller circles in a family show "in the day-to-day life" at sea.

So a yes here is likely, and it would be no discovery. **Open, and asked here:** how much one day's company tells about one later day, against a whale that was there both times, how fast this fades inside a season, and whether it adds anything to what the pair did before. We read these papers in parts, not in full.

**Closest results here.** [T-2799](https://github.com/DenisSergeevitch/whales2human/pull/2799), our open study off the Azores: a whale once photographed beside another is photographed on the same later days (33% against 13%), but years later, once both are there, near and far whales are side by side about equally often (34% and 31%). That last comparison was made after the score, on 130 cases. This is its planned test, on other whales. [T-2427](../annual-photo-dyads/README.md): pairs off Dominica that share *encounters* in one year do so the next. [T-2531](../../theories/current/dive-lead.md) (who dives first) and [T-2632](../../theories/failed/newborn-company.md) (company of new mothers) use the same photographs for other questions.

**Encounters shared.** All photographs were used before for other questions. What would distinguish the explanations is who shares a cluster on the later day, which nobody here has compared with the first day.

## Data

- **Photographs:** Konrad, Frasier, Whitehead and Gero 2018, [Dryad set, open copy at Zenodo](https://zenodo.org/records/4937636), CC0, [S1645B](../../SOURCES.md#s1645b-dominica-sighting-records). `Konrad_Sperm_Whale_PhotoID_Dominica_2005_2016.xlsx`, SHA-256 `10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f`. One row per photograph: second, cluster number, class (adult, calf, male), number of calves, whale. 25,001 rows, 21,695 with a named whale.
- **Families:** column `Social Unit` of `GeneticData_byInd.xlsx`, Konrad, Gero, Frasier and Whitehead 2018, [Zenodo copy](https://zenodo.org/records/4932377), CC0, SHA-256 `8311bd2328b095054605a8bc30f3512b4fb5318d2ebbfd34bb4b7859f1908fd1`. No genetic data used.

**Seen before this plan.** Rows, dates, whales, sizes of clusters, how many adults are named, who is beside whom on a *first* day (as counts), and how often A, B and C are all photographed later. **Not looked at:** who was beside whom on the later day. One slip: a first version of our made-up seas mixed the real clusters too little. In 30 made-up seas the near whale came out 2 points ahead of the far one for days and 0 points for years. We thought that real company had leaked in, and mended it. The mended version gives 1.4 points for days as well, simply because some whales are in more clusters than others, and rule 10 takes that off. So little or nothing leaked, but we name it.

## Rules

1. **Cluster.** All rows with one cluster number on one date. If two rows with the same number lie more than 2 hours apart, a new cluster begins. This splits 10 numbers, nine of them on 5 March 2010, where [numbers are known to be used twice](../../theories/current/afternoon-gathering.md#a-fault-in-the-table-of-photographs). Rows without a cluster number are not used for clusters.
2. **Grown whale.** In that calendar year, no more than half of its named rows have a class that begins with C, and no more than half one that begins with M (mature male). Calves are left out as A, B and C.
3. **Family.** The published list. A whale not on it joins the family with whose listed members it was photographed within 2 hours in the most calendar years, at least two, if no other family has as many. This uses presence only, not clusters. 70 grown whales in 12 families, 47 of them on the list. Whales without a family are left out.
4. **Near and far.** On one date, B is near if it shared at least one cluster with A, and far if both are named in clusters that day but never in the same one. Same family only.
5. **Case.** A whale A on a first day, with at least one near and one far whale. A later day counts if A, a near whale and a far whale are all in clusters that day.
6. **Share.** On each such later day: the share of the near whales present that share a cluster with A, and the same for the far whales. Averaged over A's later days in the window.
7. **Windows.** **Days** 1 to 14 and **years** 251 or more are tested, as in T-2799. 15 to 120 days is described. Nothing lies between 121 and 250.
8. **Weight.** Every first day has one vote, shared equally by its cases.
9. **Range.** 97.5%, as two windows are tested. The wider of two: weeks (Monday to Sunday) of the first day drawn again, or families drawn again.
10. **Chance: dealt again.** On every day the whales of a family change places between that day's clusters. Each whale keeps its number of clusters, each cluster its size, hour and calves. Whales from other families stay. 1,000 times, for first and later days alike. This gives what comes from some whales being photographed in more clusters. We take the mean of the dealt differences off, and p is the share of dealings with a difference at least as large.
11. **B's own share.** Some whales may always lie in large clusters. So from "B is with A" we take off B's share with the other whales of the family that day. The sum over the others is divided by their number less one, which makes the difference between B and C exact: A with B, less A with C, less the same for each fourth whale. Needs four whales of the family on the later day.
12. **Without calves.** The same with clusters that hold no calf (no calf counted in any row, no row of class C). A pair that shared only clusters with a calf is then neither near nor far, on both days.

## Decision, for days and for years apart

A **link** needs all of these: the range over chance is above zero, p ≤ .025, the same two for the comparison beyond B's own share, and at least half of the difference is left there.

| Verdict | When |
| --- | --- |
| **YES** | A link, the near share is at least 1.5 times the far share, and the range without calves is above zero |
| **YES, SHARED CALF NOT EXCLUDED** | The same, but the last fails |
| **YES, BUT SMALL** | A link, but less than 1.5 times |
| **NO** | No link, and the range of near minus 1.3 times far lies below zero |
| **UNDECIDED** | Anything else |

**A NO says "not as much as 1.3 times", not "no friends at all".**

**What changed against the rule of T-2799, all fixed before the score.** There are no positions, so clusters stand for "within 3 km", and "never in one cluster" for "8 km away". B and C must be there on the later day. Only one family at a time. Chance is dealt anew inside clusters instead of exchanging names (that p is reported beside it), because made-up seas showed that some whales are simply in more clusters. Twice became 1.5 and 1.3 times, because here near and far shares are both high (38 to 40% when dealt again), so twice is hardly possible. "At least half is left" is new. It came from the made-up sea in which some whales love crowds.

## Rivals and what separates them

| Rival | It predicts |
| --- | --- |
| Company is dealt anew each day | near = far, in both windows |
| Lasting friends | near above far, about alike in days and in years |
| Friends of a week or a month | near above far for days, not for years |
| Some whales always lie in large clusters | gone or less than half beyond B's own share |
| Two females look after the same calf | gone without calves |
| Mother and her own calf | calves are left out. One grown whale carries a number that begins with its mother's. A row without it is planned |
| The family splits in two parts far apart, and the boat stays with one | B is there and C is not. Excluded, as all three must be there |
| The parts are lasting and meet the boat at different hours | gone when all three are photographed within an hour of each other. **It is a kind of lasting company, so it changes the reading and not the verdict** |
| Tails are missed | near and far are missed alike |
| Two teams with other habits | They worked in different years: DAL 2005 to 2012, AU 2014 to 2016. Both apart |

**Looking back in time.** The same with earlier days. If A was with B on both days, the pair counts both ways, so the two directions are nearly the same sum. **This cannot tell lasting company from the later day following the first.** What can: whether the first day still adds to the forecast once we know how often the pair was together on all days *before* it.

## Counts

| Window | Cases | First dates | Whales A | A with a later day | Cases by family |
| --- | ---: | ---: | ---: | ---: | --- |
| days, 1 to 14 | 375 | 126 | 53 | 1,197 | F 141, A 62, T 47, J 44, R 29, N 17, U 17, S 14, V 4 |
| years, 251 or more | 371 | 137 | 48 | 4,294 | F 129, A 63, T 51, J 46, R 35, U 16, N 12, S 12, V 7 |
| days, own share | 324 | 108 | 46 | 1,043 | |
| years, own share | 321 | 114 | 42 | 3,114 | |
| days, without calves | 202 | 80 | 42 | 610 | |
| years, without calves | 208 | 90 | 38 | 1,782 | |

[Full list](supply.txt). **What share can answer:** 70 of 300 named whales are grown and have a family, and 126 or 137 of the 327 days on which they were in clusters can serve as a first day. More than a third of the cases are of family F, the one in which preferences were first published. So it is shown apart.

## Would the test notice? Would it be fooled?

The real days, whales, hours, cluster sizes and calves were kept. Only who lies with whom was made up. The whole rule was then run ([output](worlds.txt)).

| Made-up company | Runs | Days: near, far | Days: any YES | Days: NO | Years: near, far | Years: any YES | Years: NO |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **No link:** dealt anew at each cluster | 200 | 40%, 38% | 1% | 61% | 41%, 41% | 0% | 98% |
| **No link:** friends of one day only | 200 | 39%, 37% | 0% | 56% | 40%, 39% | 0.5% | 96% |
| **Planted fake:** some whales love crowds | 200 | 43%, 36% | 1.5% | 9% | 44%, 38% | 2% | 30% |
| **Planted fake:** the same, twice as strong | 200 | 49%, 32% | **4%** | 0% | 49%, 33% | 0% | 0% |
| **Planted fake:** the same few whales stay by calves | 200 | 40%, 38% | 0.5% | 54% | 41%, 41% | 0% | 96% |
| Lasting friends, weak | 60 | 41%, 37% | 5% | 37% | 42%, 39% | 15% | 62% |
| Lasting friends, middling | 60 | 46%, 34% | 57% | 0% | 47%, 36% | 77% | 3% |
| Lasting friends, strong | 60 | 53%, 29% | 97% | 0% | 53%, 31% | 97% | 0% |
| Strong friends, new ones each week | 60 | 43%, 34% | 23% | 2% | 39%, 38% | 0% | 88% |
| Strong friends, new ones each month | 60 | 49%, 30% | 88% | 0% | 38%, 38% | 0% | 93% |
| Strong lasting friends in family F alone | 60 | 45%, 35% | 2% | 2% | 45%, 38% | 2% | 17% |

- **False alarms.** One yes in 25 at worst (8 of 200), in the sea where some whales love crowds very much. In the others 0 to 4 of 200. The two fakes with crowds pass the range over chance in 37 to 99% of runs, so the test beyond B's own share does the work there.
- **What is found.** Friendship that makes near 1.7 to 1.8 times far is found nearly always. At 1.3 to 1.4 times it is found in 57 to 77%, mostly as "but small". At 1.1 times hardly ever, and then a wrong NO can come (37 and 62%). That is why a NO only says "not as much as 1.3 times".
- **Days or years.** Friends of a month give YES for days and NO for years. Friends of a single week are mostly missed (23%), since half of the later days lie in another week.
- **One family alone cannot make a YES** (1 of 60), since families are drawn too.

## Also reported, without a verdict

- The curve: 1 to 3, 4 to 14, 15 to 120, 251 to 800, over 800 days.
- For both windows: all three within an hour of each other on both days, all families mixed, without F, F alone, only whales on the published list, without the grown young of a known mother, each team, backwards in time, names of the first day exchanged as in T-2799.
- **The project's score for forecasts** ([T-2544](https://github.com/DenisSergeevitch/whales2human/pull/2544)): the part of the squared error that goes. For every pair of a family in clusters on both days, are they together on the later one? *Base:* days gone by, number of family members there, how often each of the two was with others on days before the first day. *Near:* also whether they were together on the first day. *Past:* base and how often this pair was together before the first day. *Both:* all. Logistic regression, each year of the later day forecast from the other years, each first day one vote.
- Every planned row is printed. Later rows will be marked so.

## What it cannot show

Not who follows whom, no sound, no cause. A cluster is what the people on the boat wrote down. The same later days serve many first days, and nine families are few. The whales are those of one island.

## Replay

```sh
python3 -I experiments/neighbour-again/neighbour.py supply PHOTOS FAMILIES
python3 -I experiments/neighbour-again/neighbour.py worlds PHOTOS FAMILIES deal,sociable:1.5 200 7
python3 -I experiments/neighbour-again/neighbour.py score  PHOTOS FAMILIES
```

Python 3 with numpy. PHOTOS and FAMILIES are the two tables named above.
