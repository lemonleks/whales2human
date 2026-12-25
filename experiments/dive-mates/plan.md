# Plan · Two sperm whales dive side by side. Are they side by side again an hour later?

@NikitaZhidkov with Claude Code (Opus 5.6) · 25 December 2026 · written before the score

## Question

Off Dominica two named grown whales lie in one **cluster** (whales less than about 40 m from each other that move together). They lift their tails within five minutes of each other and go down. A dive takes about three quarters of an hour and leads up to a kilometre down, in the dark.

**When they are photographed again 25 to 90 minutes later, are they in one cluster again, and more often than two whales that went down just as close in time from two different clusters?**

This is the project's question without any sound: does one whale's next move go with that of its companion? A no would mean that company lasts for one breathing spell and is dealt anew after each dive. A yes would mean that they **stay or find each other**. It would not show that they talk. They may never have parted.

**What the photographs show.** A sperm whale is mostly photographed as it lifts its tail. In 2,094 of 2,557 cases (82%) the first photograph after a pause is already that of the next departure. So "again" means: **before they leave again**, not at the moment they break the surface. They had some ten minutes to swim together.

## What is known

- [Gero and others 2014](https://doi.org/10.1111/mms.12086), from these photographs: 57 minutes from one dive to the next, 1.75 whales in a mean cluster. No count of who comes back beside whom.
- [Watkins and others 1999](https://doi.org/10.1111/j.1748-7692.1999.tb00883.x), tags off Dominica, single cases of both kinds: two whales "resurfaced together after 42 min", three "were separated by 300 m or more when they resurfaced".
- [Gero, Gordon and Whitehead 2015](https://doi.org/10.1016/j.anbehav.2015.01.008), partly the same whales: "Individuals show preferences for each other across hours, days and years". So a yes over hours is to be expected. **Not found by us:** a number for the next dive, against whales that left at the same time from another cluster.
- Other divers: beaked whales [hunt apart and rejoin before they rise](https://doi.org/10.1038/s41598-019-55911-3). One pair of tagged pilot whales [rejoined after separate dives](https://doi.org/10.1002/ecs2.2044).

We read these as abstracts or in parts.

**Closest results here.** [T-2405](../../theories/current/up-together.md): four tagged whales of one group often come up within two minutes of each other, unclear why, times without places. [T-2531](../../theories/current/dive-lead.md), the same photographs: who goes down *first* the next time. It took only pairs that were together both times. [T-2830](https://github.com/DenisSergeevitch/whales2human/pull/2830), running, the same photographs: who is beside whom on *later days*. **What separates us:** the share of pairs that are together again after one dive, which nobody here has read. All photographs were used before for other questions, so this is no independent sample.

## Data

- **Photographs:** Konrad, Frasier, Whitehead and Gero 2018, [open copy at Zenodo](https://zenodo.org/records/4937636), CC0, [S1645B](../../SOURCES.md#s1645b-dominica-sighting-records), SHA-256 `10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f`. 25,001 rows, 2005 to 2016.
- **Families:** column `Social Unit` of `GeneticData_byInd.xlsx`, [Zenodo copy](https://zenodo.org/records/4932377), CC0, [S2632G](../../SOURCES.md#s2632g-dominica-family-list), SHA-256 `8311bd2328b095054605a8bc30f3512b4fb5318d2ebbfd34bb4b7859f1908fd1`.

**Seen before this plan:** rows, dates, visits, gaps, and how many pairs are photographed again within 20 minutes of each other. That last count is close to the outcome, so here it is: 152 of 403 mates (38%) and 59 of 147 non-mates (40%). **Not looked at:** whether they were in one cluster then. The program was tried on made-up seas only.

## Rules

1. **Cluster.** Rows with one date and one cluster number. If nothing is photographed under that number for more than 15 minutes, a new cluster begins (72 splits; it also mends 5 March 2010, where [numbers are used twice](../../theories/current/afternoon-gathering.md#a-fault-in-the-table-of-photographs)). Rows without a cluster number are not used.
2. **Grown whale.** In that calendar year no more than half of its named rows have a class beginning with C (calf), and no more than half one beginning with M (mature male).
3. **Visit.** Rows of one whale on one date without a pause of more than 15 minutes. **Tail:** the last row of a visit whose part is on the list of [T-2531](../dive-lead/plan.md), rule 1. Its minute is the time of the dive.
4. **Mates:** two whales whose tails are 0 to 5 minutes apart and in the same cluster. **Non-mates:** the same, in different clusters, and the two visits share no cluster at all.
5. **Seen again.** The first of the two to be photographed again must be so 25 to 90 minutes after her own tail. **Both seen again:** the other's next visit begins within 20 minutes of hers and also 25 to 90 minutes after its own tail.
6. **Together again:** the two next visits share a cluster.
7. **Shares.** Every date has one vote among mates and one among non-mates, split equally between its pairs.
8. **Range:** 95%, the wider of two: dates drawn again, or families drawn again (pairs of one family; all others count as one more "family").

**Four comparisons.**

| | What it asks | Why |
| --- | --- | --- |
| **A. Both seen again** (main) | Of the pairs both photographed again, how many are together? | Mates and non-mates pass the same filter. The boat sees whales that are near each other |
| **B. First seen again** | She is photographed. Is the other beside her, elsewhere, or not photographed? | No filter. A share here cannot come from picking pairs that came up near each other |
| **C. Less their usual share** | A, minus the share of this pair on all *other* dates, whenever both visits began within 20 minutes | Pairs that are always together |
| **D. Dealt again** | Whales of one family change places between visits that began, and dived, within 20 minutes of each other. Clusters, sizes and minutes stay. 2,000 times | Days with large clusters |

## Decision

A **link** needs all of: the range of A above zero, the range of B above zero, and at most 5% of the dealt tables (D) with a difference as large as the real one.

| Verdict | When |
| --- | --- |
| **YES, BEYOND HABIT** (this day or this dive) | A link, and the range of C above zero |
| **YES, MAYBE ONLY HABIT** | A link, but not C |
| **NO** | No link, and the range of A ends below 25 points |
| **UNDECIDED** | Anything else |

**25 points** is the smallest difference that matters here: one pair in four that would be together because it was together before. A NO rules out only such a strong tie. A YES says that company at the surface outlasts a dive, whatever the reason. The rule cannot tell this dive from this day. Pairs seen again after one missed dive speak to that: if only the last dive counts, the tie should fade fast.

## Counts

| | Mates | Non-mates |
| --- | ---: | ---: |
| **A. Both seen again** | **152** on 96 dates, 70 pairs | **59** on 37 dates, 43 pairs |
| By family (F, J, A, T, R, U, S, N, V, mixed) | 36, 24, 25, 12, 7, 6, 5, 2, 1, 34 | 16, 12, 5, 5, 7, 2, 0, 1, 0, 11 |
| By team (DAL to 2012, AU from 2014) | 102, 50 | 42, 17 |
| B. The first seen again | 403 on 179 dates | 147 on 74 dates |
| C. With an own share from other dates | 140 on 88 dates | 57 on 36 dates |
| Non-mates up to 15 minutes apart, both seen again | | 177 on 86 dates |
| One dive missed (90 to 240 minutes), both seen again | 45 on 37 dates | 7 on 6 dates |

63 whales on 111 dates of 371. [Full output](supply.txt). The first count of our question list was larger (850 dives) because it held calves and counted each pair from both sides. **The non-mates are the thin group.** One team is too small to hold out for the verdict. It is held out for the forecast only.

## Would the rule notice? Would it be fooled?

Nothing real is in these seas. Families of three to eight whales dive about every 57 minutes. At every surfacing clusters form whale by whale. A boat goes at 4 m/s to a cluster that is about to leave and names 57 to 62% of the whales. The whole rule was run on each ([output](worlds.txt)).

| Made-up sea | Runs | Pairs seen again: mates, non-mates | Together again: mates, non-mates | YES, BEYOND HABIT | YES, MAYBE HABIT | NO | Undecided |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **No link:** dealt anew at every surfacing | 200 | 126, 47 | 24%, 25% | 0% | 0% | 88% | 12% |
| **Fake:** large clusters on some days | 200 | 188, 49 | 37%, 31% | 3% | 0% | 56% | 41% |
| **Fake:** the family splits for the day in halves 2 km apart | 100 | 130, 41 | 28%, 26% | 0% | 0% | 75% | 25% |
| **Fake:** the boat stays with a cluster half of the time | 100 | 126, 21 | 37%, 43% | 0% | 0% | 60% | 40% |
| **Fake:** each comes up some 300 m from where she went down and joins who is near | 100 | 24, 34 | 11%, 7% | 1% | 0% | 55% | 44% |
| the same, but joins from 1 km away | 100 | 91, 56 | 16%, 16% | 1% | 0% | 91% | 8% |
| **Fake for "beyond habit":** lasting friends, no memory | 200 | 287, 55 | 62%, 31% | 3% | 78% | 0% | 19% |
| **All fakes at once,** no memory of the last dive | 100 | 225, 29 | 70%, 34% | 43% | 38% | 0% | 19% |
| One family alone stays together (9 in 10) | 100 | 251, 46 | 54%, 23% | 4% | 2% | 0% | 94% |
| Friends of one day | 100 | 237, 40 | 66%, 32% | 76% | 4% | 1% | 19% |
| Clusters stay whole over a dive, 1 in 5 | 100 | 124, 34 | 47%, 26% | 23% | 0% | 3% | 74% |
| the same, 2 in 5 | 100 | 175, 34 | 63%, 26% | 81% | 2% | 0% | 17% |
| the same, 3 in 5 | 100 | 243, 33 | 78%, 23% | 95% | 1% | 0% | 4% |
| 2 in 5, and all fakes | 100 | 251, 20 | 84%, 28% | 84% | 13% | 0% | 3% |

- **False alarms.** With no tie, large clusters, halves, a boat that stays, or place alone, a YES comes in 0 to 3% of seas. Lasting friends pass as YES, MAYBE ONLY HABIT, as they should, and wrongly as "beyond habit" in 3%.
- **All fakes at once are different.** Then a pair of mates really is together again far more often (70% against 34%), and the rule says YES in 81%, "beyond habit" in 43%, though no cluster remembers the last dive. What is left beyond habit there is the *day*: who is in which half, and how large clusters are that day. **So "beyond habit" means "this day or this dive", never the dive alone.** We changed the name of the verdict for this reason, before the score. The rule itself did not change.
- **What is found.** A difference of 37 points is found in 83%, one of 55 points in 96%, one of 21 points in only 23%. So a small tie would end as undecided. It ends as a false NO in 3%.
- **One family alone** makes a YES in 6%, since families are drawn too.
- These seas hold up to 60% more mates than the real table in some rows and fewer non-mates in most. The non-mates decide the width. The sea with 300 m has only 24 mates, so it is a weak check.

## Planned rows, all reported, no verdict

Non-mates up to 15 minutes apart. Tails within 2 minutes. Only dates with mates and non-mates. Only pairs that were mates once and non-mates once. Both of one family. Without the family, and without the pair, that carries most. Each team. Without the days of two clocks ([T-2531](../../theories/current/dive-lead.md#the-two-clocks), and February and March 2015) and 5 March 2010. With and without a calf in the cluster. Mates by seconds between their tails. Only where one was seen 3 minutes or more before she left again. One dive missed, filtered and not, and with non-mates up to 15 minutes apart. The film run backwards. Only tails coded F. One grown whale with one calf. The project's score for forecasts: the part of the squared error that goes when mates are known, over the pair's share on other dates and the number of whales seen that day, each year forecast from the others, and team AU from team DAL.

**Mirror in time.** Being together is the same from both sides, so the film run backwards should give nearly the same number. It cannot tell "stay" from "find".

## Rivals and what separates them

| Rival | What it predicts, or what we cannot tell |
| --- | --- |
| Company dealt anew | A, B and C at zero |
| The boat sees near whales | The same filter for both. B has none |
| Pairs that are always together | A and B above zero, C at zero |
| Days or families with large clusters | A above zero, D as large as A |
| Company of the whole day, or halves of a family that keep apart for the day | A, B and C above zero. **Not told from the dive by the rule** |
| One family carries all | The range with families drawn again, and the row without it |
| **They come up where they went down,** and non-mates started 100 m or more apart | Hardly fools the rule if they come up 300 m off. **Not excluded** if they come up within some tens of metres. That is one way to "stay" |
| **The team writes known friends down as one cluster** | **Not excluded.** The two teams apart are a weak check |
| They stayed side by side all along | Not excluded. That is "stay" |

## What it cannot show

No sound, no cause, no depth, nothing about what keeps them together. Whales of one island. The photographs do not tell who was near but not photographed.

## Replay

```sh
python3 -I experiments/dive-mates/mates.py supply PHOTOS FAMILIES
python3 -I experiments/dive-mates/mates.py worlds 100 7 "dealt anew,memory .4"
python3 -I experiments/dive-mates/mates.py score  PHOTOS FAMILIES
```

Python 3 with numpy.

## Notes added after the score

- The rules, the program's rules and the score are unchanged. Result: [theories/current/dive-mates.md](../../theories/current/dive-mates.md).
- On the real pairs the rule says NO more easily than on the made-up seas: with a true difference of 10 points in 41% of trials, with 15 points in 21% ([part 4](after.txt)). We should have run this before the score. So the NO is read as "undecided, no very strong tie seen".

## Notes added after the second agent's review, 25 December 2026

The text above is unchanged. No rule, count or verdict changed.

**"Just as close in time" is wrong.** The question says this of whales from two clusters. They only pass the same limit of 5 minutes. Mates left 6 s apart (median), non-mates 148 s; within one minute 138 of 152 and 14 of 59 ([check, part 1](check.txt)). The plan should have asked for a match in time, or have named this among the rivals. It would favour the mates.

### Two rules that the plan left out

Both stood in the program at the plan commit.

1. **Families.** A whale that is not on the published list joins a family if it was photographed within 2 hours of its members in at least two calendar years, and in more years than with any other family. Of the 63 whales of the main set 39 are on the list, 12 were added this way and 12 have no family. The family of 13 of the 211 pairs rests on this rule.
2. **Dealing (comparison D).** All whales without a family count as one family there and may change places with each other.

Effect ([families.txt](families.txt)):

| | As in the program | Published list only |
| --- | ---: | ---: |
| A, each date one vote, families drawn again | −11.7 to +21.9 | −6.5 to +25.0 |
| A, each date one vote, dates drawn again (does not use families) | −11.1 to +23.8 | the same |
| D, difference expected, p | +3.1, .27 | +0.7, .09 |

D is with 1,000 dealt tables here, 2,000 in the score. If the added whales keep their family and only those without one stay in place, it is +1.3, p = .16. No row reaches 5%. The rule takes the *wider* range, which is that with dates drawn, so the verdict stays NO. But with the published list the range with families drawn ends right at the limit of 25. One more reason to read the NO as open.

### Would the rule notice? Two corrections

- "Up to 60% more mates than the real table" is too low. The seas have up to 287 mates against 152, 89% more.
- "The whole rule was run on each": yes, but with fewer draws. The seas had 39 dealt tables and 600 draws for each range, the score 2,000 and 10,000. The seas also skip the dealing where A or B already fails.

### What the plan does not say

Two pairs of comparison B were together at the next photograph, but one whale came back outside her 25 to 90 minutes. The program counts them as together. If not, B is +0.7 instead of +0.6 ([check](check.txt)).

Which time column to use for rule 1. The program reads `TrueTime` and finds 72 splits, the second agent read `DateTime` and found 71. One gap lies at the limit of 15 minutes and falls on either side by rounding. The counts of pairs are the same ([families.txt, part 4](families.txt)).

The name of the top verdict was changed in `worlds.txt` by replacing the label, before the score. The seas were not run again for it.
