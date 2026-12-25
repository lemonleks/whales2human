# Plan: does one humpback group's leap or slap set off another group's?

Written on 2026-12-24, before any act of one group was compared with the acts of another. Claude (Opus 5.6) through Claude Code, for @NikitaZhidkov.

## Question

Whales leap out of the water (a breach) and slap it with tail or fins. Both are loud and can be seen from far. A common view is that they are signals, and that one leap brings on another. Whitehead's chapter in the *Encyclopedia of Marine Mammals* (2018) says that "breaches by one animal may trigger breaches by neighbors". [Whitehead (1985)](http://whitelab.biology.dal.ca/hw/scientificamerican0385-84.pdf) reports two grounds: Roger Payne found that among southern right whales "breaching begets breaching", and leaping humpbacks lay in clusters about 10 km wide. That text gives no table and no comparison with shared wind or place.

**When a group of humpbacks starts to leap or slap, does a quiet group 1 to 10 km away start within 10 minutes more often than it does at other quiet minutes of the same hour and a half?**

**Closest results.** [Kavanagh and others (2017)](https://doi.org/10.1111/mms.12374), same place, earlier years: leaping is *rarer* when the nearest group is 1 to 4 km away than beyond 4 km, and slaps go with groups that join or split. They asked where the neighbour is, not what it has just done. We found no paper that tests the second. In this project nobody has worked on leaps or slaps (searched LOG, SOURCES, theories and pull requests). T-2408, T-2573 and T-2689 are about humpback *calls*.

**Why here.** The project asks whether a sound of one whale tells what another does next. A leap is a clear event for the sender and for the listener, and no caller has to be guessed. It is not a sperm whale and not a call.

## Rivals

| Rival | What it would do | How it is met |
| --- | --- | --- |
| Wind, hour, sort of group | Both leap more on some days | Each neighbour is compared with itself, 20 to 45 min before and after |
| Leaps come in runs | One whale's run looks like an exchange | Only another group's first act after 10 quiet minutes counts |
| A cause that comes and goes within the hour (a boat, a gust) | Both start together | Not removed. The far control and the ship rows show whether it is likely |
| Two teams watched the same whales | A leap is noted twice | Second records dropped, pairs that ever come within 1 km left out |
| A watcher looks harder after a splash | More acts noted | Every group had its own team. Rows for land and boat |

The mirror in time does **not** separate an answer from a shared cause here: groups may answer in both directions, so the minutes before a start would be raised as well. It is reported, with no weight.

## Data

Rebecca Dunlop, Michael Noad, Robert McCauley, Eric Kniest, Robert Slade, David Paton and Douglas Cato, [Data from: The behavioural response of migrating humpback whales to a full seismic air gun array](https://doi.org/10.5061/dryad.gd0qc), 2017, CC0. File `BRAHSS1415_Dataset_ALL.csv`, 31,931,969 bytes, SHA-256 `c819a765d5697bdf232ff1c37b0dd7c00a7ac7a3e584ff0593bacca8ab03792b`, from the [Zenodo copy](https://zenodo.org/records/4983428). Paper: [Dunlop and others (2017)](https://doi.org/10.1098/rspb.2017.1901). Peregian Beach, Queensland, September and October 2014 and 2015. In these trials a ship towed air guns, firing or silent, past some of the groups.

54,569 acts of 166 followed groups on 31 days, each with time to the second, position, kind of act and wind. Land teams and boat teams each followed one group.

**Already seen:** names and coverage of the columns, number of leaps and slaps in each group, times at which each follow begins and ends, distances between groups, number of bout starts, the share of neighbours that could be used in worlds where every series is turned round. **Not seen:** any real start of one group beside the acts of another. The paper reports leap rates by wind, distance to the nearest group and ship.

## Exact rules

1. **Time** is column `Time`, **place** the first `Latitude` and `Longitude`. A second block of time and place columns differs from the first in 11,093 rows, most of them in 2015, and is not used.
2. **Loud act:** a leap is `Breach` or `Half.Breach`. A slap is any name that contains `slap` or `throw`, and the three names cut short in the file (`Inverted.Fluke.S`, `Inverted.Pec.Sla`, `Inverted.Bilater`). Capitals are ignored. Head lunges, waves and rolls do not count.
3. **Watched** is from a group's first to its last record, without holes of more than 20 min.
4. **Same whales twice:** of two groups with a median distance under 0.5 km, the one with fewer records is dropped (7 groups). Pairs that ever come nearer than 1 km are left out (9 pairs). Pairs need 10 min of shared watching with positions. 159 groups and 214 pairs remain.
5. **Start of A:** a loud act with no loud act of A in the 10 min before, all of them watched.
6. **Neighbour B** counts if it is 1 to 10 km away at that moment (straight line between fixes, a fix within 10 min), has been watched and quiet for 10 min, and is watched for the next 10.
7. **Started:** B's first loud act comes within 10 min. Whales here dive for about 6 min, so 10 min leaves one surfacing.
8. **Expected:** the share of B's own minutes from 20 to 45 min before and after, in steps of 1 min, at which B starts within 10 min. The same demands hold at these minutes. At least 10 are needed.
9. **Extra** = started minus expected, added over all pairs. **Unit: the day.** p, one-sided: the sign of whole days is turned 9,999 times. Range: 2.06 standard errors from leaving out one day at a time.

## Decision

- **YES,** starts follow each other: p ≤ .05.
- **NO:** not yes, and the top of the range is below +0.07.
- **UNDECIDED** otherwise.

A YES would not say why. If neighbours 10 to 30 km away show at least half of the extra, a shared cause is the first reading. One planned test. All other rows of the output are described and decide nothing: 5 and 15 min, leap or slap first, answer by leap or slap, 1 to 5 and 5 to 10 km, 10 to 30 km, with and without ship trials, land and boat, mirror.

## What could this study detect?

[Made-up worlds](trial.txt), 400 a row. Each group's own series is turned round inside its own watch, so its rhythm, amount and holes stay and any link goes. "Set off" plants a new bout in a quiet neighbour, 4 min later on average.

| World | YES | NO | Undecided | Extra |
| --- | ---: | ---: | ---: | ---: |
| No link | 1% | 88% | 11% | −0.011 |
| No link, shared wave of 4 h or mild wave of 2 h | 3 to 4% | 63 to 74% | 23 to 34% | about 0 |
| Planted artefact: strong shared wave of 2 h (7-fold) | **12%** | 44% | 43% | +0.019 |
| Planted artefact: strong shared wave of 40 min | 7% | 60% | 33% | +0.008 |
| 5% of quiet neighbours set off | 18% | **40%** | 42% | +0.022 |
| 10% | 47% | 15% | 38% | +0.049 |
| 15% | 68% | 5% | 28% | +0.071 |
| **20%** | **87%** | 0% | 12% | +0.096 |
| 30% | 98% | 0% | 1% | +0.137 |

About 200 chances on 19 days, with 12% expected. So a NO excludes that one quiet neighbour in five is set off, and mostly one in seven. **It does not exclude one in twenty.** The test leans slightly to the low side (−0.011 with no link).

**Weak for close groups.** By the same team's [estimate](https://pubmed.ncbi.nlm.nih.gov/30180684) humpback social sounds reach about 4 km here in usual wind, and slaps and leaps go further than calls. If only neighbours within 5 km answer, one in five of them, the planned test finds it in 14% of worlds. The row for 1 to 5 km, with about 58 chances, finds it in 63% ([output](near_trial.txt)). A NO is then a NO for groups out to 10 km taken together.

## What it cannot show

Whales within one group are not compared: who acted is noted for only half of the records. Nothing here is a sperm whale. A leap is heard and seen, so a YES would not be about sound alone. A NO would not mean that leaps carry no message, only that this answer is not common. Only the groups that were followed are known. Others leapt unseen by us, which blurs the comparison and weakens a real effect.
