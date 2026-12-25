# Plan: when one killer whale family has found a fishing ship, do its usual companions turn up next?

Written on 25 December 2026, before the score. Owner @NikitaZhidkov, with Claude (Opus 5.6) through Claude Code.

## The question

Killer whales off the Crozet islands, in the south of the Indian Ocean, take toothfish from fishing lines while a ship pulls them in (one such pull is a **haul**). They live in lasting families, and observers on the ships photograph them. Family A is photographed at a haul and family B is not. Is B more often at the ship's next haul when A is one of B's **usual companions**, and is that more than we would see if the two had simply come together and the camera had missed B at first?

This is the project's question without sound: one group's move, known by name, and the next move of another, also by name. For sperm whales the names, the hour or the second group is always missing.

**A sentence on where it stands.** The closest result here is [T-2467](../../theories/failed/who-comes-next.md) (sperm whale families from one day to the next, no sign of following, and its own test of following failed its check). We share no encounter with it. What would separate the two remaining explanations, "came later" and "was there and was missed", is the size of the rise after hauls with many photographs, held against made-up tables in which everybody comes together.

## Nearest work

- Auguin and others (2025), [doi:10.1016/j.anbehav.2025.123228](https://doi.org/10.1016/j.anbehav.2025.123228), from whom the table comes: in which *year* each family first took fish, and from whom it learned. They count families as company when photographed in one sighting. They did not look at the order from haul to haul.
- Auguin and others (2024), [doi:10.1002/ece3.11448](https://doi.org/10.1002/ece3.11448): families differ in how much they use ships. Tixier and others (2014), [doi:10.1093/icesjms/fsu137](https://doi.org/10.1093/icesjms/fsu137): whales seem to lose a ship for a while once it has moved some 100 km between hauls.
- Robert and others (2026), satellite tags ([doi:10.1016/j.marenvres.2026.107938](https://doi.org/10.1016/j.marenvres.2026.107938)): single killer whales turn towards ships from more than 100 km. So a family can find a ship alone.
- Delaire and others (2026), [doi:10.1007/s00265-025-03688-z](https://doi.org/10.1007/s00265-025-03688-z): lasting company within and between the families, 2005 to 2024.
- The model for the question is Aplin and others (2012), [doi:10.1098/rspb.2012.1591](https://doi.org/10.1098/rspb.2012.1591): wild tits find new feeders in an order that their company foretells.
- Here: T-2624 opened this table and counted first years only. T-2740 (killer whales after a loss) is another sea. No open or closed PR uses the hauls.

## Data

`global.csv` of [doi:10.6084/m9.figshare.28595852](https://doi.org/10.6084/m9.figshare.28595852), Auguin, Guinet, Mourier, Clua, Gasco and Tixier, 2025. CC BY 4.0 by its DataCite record. SHA-256 `74203a10124837ff6d5444d030f569a228d4a3a1409b08d13213f0ebfa916545`. One row per photograph and whale. Nothing of it is copied here.

| | Count |
| --- | ---: |
| Hauls with killer whales, 16 February 2005 to 25 December 2022 | 1,463 on 874 dates |
| Ships, families | 11, 17 |
| Steps: two hauls of one ship, at most 24 h from start to start | 725 |
| Families not seen at that ship in the 24 h before a step ("absent") | 10,095 family-steps |
| ... with a usual companion seen at the last haul | 1,678 on 391 dates |
| Absent families that turned up, whoever was there | 579 on 271 dates |
| The same with sure absences only (below) | 1,059 on 231 dates, 520 turned up |

**Hauls without killer whales are not in the table.** Everything here is "given that killer whales are photographed again at this ship within 24 hours".

**The condition of the claim** (a usual companion at the last haul) holds for 17% of the absent family-steps.

### Already seen

- All counts in this plan and in [count.txt](count.txt), including who keeps company with whom inside one haul.
- How often a family seen at the hauls before and after was missed between, by number of photographs, all families together: 58% under 10 photographs, 32% at 10 to 24, 20% at 25 to 49, 11% at 50 to 99, 11% at 100 to 199, 13% from 200.
- While building an earlier model (dropped) we printed one number that touches the question from the side: a family comes far more often in the **same** haul in which a usual companion also comes. So companions do arrive together. Whether they also come **after** each other was held at zero in that model and not printed.
- Counts, without who else was there, of families seen at another ship before: 43 arrivals within 48 h, 74 within 72 h. Only 9 arrivals where distance and time prove that the family was not at the first haul. That clean test is too small.

## Method

**Haul.** One `Sighting.code`. Its time is the first photograph, its photographs are the distinct values of `photo`. All rows of a family count as "family seen". A missing position (7 hauls) is taken from that ship's nearest haul in time.

**Usual rate.** For family B at a haul: the share of other hauls that show B, weighted by closeness in season (normal curve, sd 1 month), place (sd 60 km) and years (sd 1.5 years), leaving out all hauls within 10 days, with B's overall share added as 5 hauls. Kept between .005 and .95. This is the comparison with families equally often seen at that place and season.

**Usual companions.** Unit: a ship on a date. For the scored year only **other years** are used. Seen together (days, plus 2) divided by days expected from the usual rates of both (plus 2; a family's expected days are scaled to its true total). From 1.5 up they are usual companions: 13 to 21 of the 136 pairs, depending on the year, 16 on average.

**Rows.** Each step and each family not seen at that ship in the 24 hours before. The mark is whether a usual companion was seen at the last haul.

**Sure absences.** The same rows, but a family with a companion there counts only if the hauls of the last 24 h that showed a companion would *all* have missed it with a chance of .15 or less by the table above (interpolated on the log of the photographs at 5, 16, 35, 70 and 150: .58, .32, .20, .11, .12).

**Ratio.** For each haul: which of the absent families turned up (conditional logistic regression, one stratum per haul, penalty .05 b²). Terms: companion at the last haul; companion only at an earlier haul of the 24 h; log odds of the usual rate; log number of known whales of the family. The haul itself (photographs, weather, ship, how many came) cancels out. exp of the first term is the ratio.

**Why the ratio alone proves nothing.** We made tables in which nobody follows anybody. When families merely come together and are missed now and then, the ratio is about 2, and even with sure absences about 1.9. A plain interval calls that "following" in nearly every table. So the ratio must be held against such tables.

### Made-up tables

Real hauls, ships, minutes, places and photographs. Only the families are made up. A family comes and leaves at its usual rate and the real pace. One that comes brings each absent friend **in the same haul** with a chance that rises with their real company. Every table draws its own settings at random:

| Setting | Range | What it plays |
| --- | --- | --- |
| `f` | 1 in 40%, else 1 to 5 | **following**: a usual companion seen at the last haul makes a family come `f` times as often |
| `bring`, `shape` | .5 to 7, .6 to 1.6 | how firmly friends travel together |
| `sd` | .3 to 2 | a family poorly photographed for the whole visit |
| `out`, `back` | .02 to .25, .25 to .8 | there, but out of reach for one haul or several |
| `newm` | 0, or up to 1.5 | mostly missed in the very haul it comes |
| `loose` | 0, or up to 1.5 | friends are around in the same weeks, each finds the ship alone |
| `own` | 0, or up to 1 | each family has its own weeks |
| `solo` | 30% | the party leaves one by one, not as one |
| `join` | 50% | a follower leaves with the friend, not on its own |
| `add`, `dep`, `det` | small shifts | how many come, stay and are photographed |

Exact formulas are in `world()` of [companions.py](companions.py).

**Main measure: the strength of following.** A linear rule, trained on 3,000 made-up tables (the 60% most like the real one on the twelve features in [count.txt](count.txt)), reads log `f` from those features and three numbers: the ratio over all rows, the ratio with sure absences, and appearing against vanishing (below). None of the twelve features says who comes after whom. The rule pulls towards the middle, so its value is a score with known error rates and **not** an unbiased estimate of `f`.

### Decision

Lines come from fresh tables that are like the real one: 1,500 with `f` = 1, 500 with `f` = 2, 500 with `f` = 3.

| Verdict | Strength of following | Where the line comes from |
| --- | --- | --- |
| **YES** | 2.04 or more | 98.5% point of tables in which nobody follows (half of them; the other half checks it) |
| **UNDECIDED** | 1.21 to 2.04 | below 1.80 we add "a threefold chance is excluded" (5% point of tables with `f` = 3) |
| **NO** | below 1.21 | 5% point of tables with `f` = 2: a twofold chance is excluded |

The exact lines are printed by `test` and used by `score`. We first set the YES line at the 97.5% point. In made-up tables whose friends travel together most firmly that gave 6% false yeses, so we raised it.

A YES is called **fragile** unless the value stays above the 90% point of tables without following after leaving out (a) the family with most arrivals beside a companion and (b) the ship with most steps (`MAS`, 180 of 725), each with the rule trained anew on tables cut in the same way.

If the real table is not "like" the made-up ones by the same distance limit, there is no verdict.

### Error rates and power

From [test.txt](test.txt), made-up tables only:

| Tables like the real one | YES | NO | Threefold chance excluded |
| --- | ---: | ---: | ---: |
| Nobody follows, 433 tables not used for the line | **0.5%** | 55% | 97% |
| ... friends always come together and are often missed (`sd` > 1, `out` > .12), 325 | **1.2%** | | |
| ... each family finds the ship alone, friends around in the same weeks (`loose` > .7), 244 | **1.6%** | | |
| ... the fifth in which friends travel together most firmly | **4.0%** | | |
| Followers come twice as often, 316 | 31% | 5% | 51% |
| Followers come three times as often, 315 | **80%** | 0% | 5% |

The three middle rows include the tables from which the line was drawn. The highest false-yes rate in any fifth of any setting is 4.0%.

### What could this study detect?

A family with a usual companion at the ship would have to come about **three times** as often as usual for a YES to be likely (80%). At twice as often a YES comes in only 31% of tables. We go on, because a NO is also possible: if nobody follows, a twofold chance is excluded in 55% of tables and a threefold one in 97%. **UNDECIDED will not mean "no following".** The independent groups are 194 blocks of dates and 17 families, and neither can be enlarged from this table.

### Planned rows beside the verdict

1. Raw counts and both ratios, with what tables without following give.
2. Appearing against vanishing: A seen at both hauls, B at one. A missed family is as likely to vanish as to appear. **We learned from the made-up tables that this is weak**: families that follow each other and also leave one by one give a balance too. It can speak for following and not against it.
3. Time turned round: the same ratios with every run read backwards, so that a companion seen only *afterwards* "foretells". Reported beside the made-up tables, no verdict.
4. The unit: errors by blocks of dates (194; a block ends when no run starts for 5 days, or after 15 days) and by families (17). Each family and each ship left out, on the plain ratio.
5. Families seen at another ship in the 72 h before: how many turned up beside a companion and how many not. Description only.

**No years are held out.** There are too few arrivals for that. Usual companions come from other years, and all lines come from made-up tables. After the score we show two halves of the years.

## What it cannot show

- Whether B heard A, or was called. A YES would say that companions come one after the other, no more.
- A family near the ship but never near the camera for a whole haul is "not there" here. The made-up tables contain such families, up to a quarter of the time.
- Anything about hauls without killer whales, or about how the first family found the ship.
- Anything about sound, or about sperm whales directly.

## Run

```sh
python3 -I companions.py global.csv count
python3 -I companions.py global.csv worlds 3000 101 DIR/train.npz
python3 -I companions.py global.csv worlds 1500 201 DIR/one.npz 1
python3 -I companions.py global.csv worlds 500 202 DIR/two.npz 2
python3 -I companions.py global.csv worlds 500 203 DIR/three.npz 3
python3 -I companions.py global.csv test DIR
python3 -I companions.py global.csv score DIR
python3 -I companions.py global.csv cut DIR ship MAS
python3 -I companions.py global.csv cut DIR family NAME
```
