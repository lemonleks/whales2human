# When a ship comes near, when do porpoises fall silent, when are they back, and do our own rules see it?

Plan of 25 December 2026, @NikitaZhidkov with Claude Code. Committed before the score.

## Question

Two of our pages looked for whales that click less after a ship and found no loss of a fifth: [T-2706](https://github.com/DenisSergeevitch/whales2human/pull/2706) (sperm whales) and [T-2757](https://github.com/DenisSergeevitch/whales2human/pull/2757) (goose-beaked whales). A reader cannot tell whether the whales do not react or whether a table of counts cannot show it. T-2757 was meant to be the yardstick and could not serve as one.

So we run **the same two rules** on an animal whose reaction to ships is already published. Harbour porpoises (*Phocoena phocoena*) are small, shy toothed whales that click almost all the time.

1. **Do the two rules see the reaction?** If they miss it, their "no" for the whales means little.
2. **How small a reaction would they still see,** and with how few ships?
3. **How large is the loss after one arrival, and how many hours until the porpoises are back?**

## Closest results

- **[Benhemma-Le Gall and others 2021](https://doi.org/10.3389/fmars.2021.664724), the same recordings.** Comparing all hours, they found porpoises in fewer hours the more ship time there was near the recorder: up to 35% less with ships at 2 km, 24% at 3 km, nothing clear at 4 km. **So "porpoises react to ships" is their finding, and a "yes" to question 1 is likely in advance.** They did not follow single arrivals before and after.
- [Benhemma-Le Gall and others 2023](https://tethys.pnnl.gov/sites/default/files/publications/Gall_et_al_2023.pdf): up to 33% fewer detections over the two days before pile driving, while the building ships gather.
- [Frankish and others 2023](https://doi.org/10.1016/j.marpolbul.2023.115755): ten tagged porpoises moved away or dived deeper, also from ships more than 2 km off (5 to 9% of the time).
- Others saw porpoises come back 8 to 20 minutes after a ship had passed (three studies cited by [Pigeault and others 2024](https://vliz.be/imisdocs/publications/411325.pdf)). After a [seismic ship](https://pmc.ncbi.nlm.nih.gov/articles/PMC3790491) the first porpoise came after 183 minutes instead of 57. After an [echosounder](https://edepot.wur.nl/706918) they were back in about 30 minutes.
- No page of this project is about porpoises. A sister study runs our rules on six narwhals near a ship (branch `research/narwhal-control`). Both use the same measure, the missing share, and these two rules, so that they can stand in one table.

We found no published count of hours until return after single ship arrivals at fixed recorders. The search was short, and most papers were read as abstracts or extracts.

## Rivals, and what separates them

| Explanation | What it predicts |
| --- | --- |
| Porpoises fall silent or leave | fewer minutes, also in hours when no ship is there any more, and also when the ship stays 3 to 5 km away |
| The recorder is deafened | fewer only while the ship is there, mostly under 1 km. These recorders stop for the rest of a minute after 4,096 clicks |
| Ships come at hours when porpoises are few | as much missing before the ship as after it (the mirror) |
| The rule prints a loss by itself | the same loss at arrivals of nobody: real arrivals moved to times without ships |
| Pile driving, not the ship | gone when hours near pile driving are left out, as we do |

**A first look at deafness.** The authors kept only hours with 60 full minutes. A recorder that fills up beside a ship should leave holes. Inside the records there is no hole of up to six hours, neither beside ships nor away from them ([count](results/count_2017.txt)). So either the recorders did not fill up or this table does not tell. It does not settle the matter.

## Data

[Zenodo 5107505](https://zenodo.org/records/5107505), CC0, new here. Click recorders on the sea floor of the Moray Firth, Scotland, while two wind farms were built.

- **Porpoises:** for each recorder and hour, the number of minutes with porpoise clicks (0 to 60).
- **Ships:** for each recorder and hour, how many ships were within 5 km and how near the nearest came, from the ships' own radio reports (AIS).
- **Pile driving:** start and end of every bout.

| Set | Files | State |
| --- | --- | --- |
| 2017 | [checksums](inputs.sha256) | open. Ships and coverage counted. Porpoises looked at only in hours far from ships and in the two hours before an arrival |
| 2018 and 2019 | MD5 given by Zenodo: porpoises `c67c61b8f2f0f1e998b609d0848066b5` and `f7058fb5bec719462c02cbf7536198e6`, ships `81572d2db6350091cd240c53f7626701` and `4e0d9bd135d958f8da818c3f50d6e289` | **not downloaded** until this plan is public. Only the pile driving times of 2019 are on our disk |

**Two traps in the tables.** (1) 2,722 ship rows of 2017 have no time stamp, 2,350 of them in hours with porpoise data. They still carry day and hour. A program that skips them takes hours with ships for hours without. We read day and hour. (2) Many recorders have no ship table at all. No ship row there does not mean no ship. We use only recorders with a ship table in that year, 42 in 2017, and only from the first to the last ship hour of the year.

**Clocks.** Beside recorder 164 stood a sound recorder. In 2017 it was loudest in the very hours in which the list has pile driving. For ships within 1 km the loudest hours lie within an hour of the ship table. No porpoise data were used for this check.

**We do not know whether every ship is in the ship table.** Small boats need not carry a radio reporter. Such boats fall into our "no ship" hours and make a loss look smaller.

## Rules

Both programs are fetched as committed and run with the replacements listed in `PATCH` in [porpoises.py](porpoises.py). Nothing else in them is changed.

**T-2757, a ship that arrives** (program `boats.py`, no constant changed, it works in hours).

- *Start:* first hour with a ship within 5 km after 4 hours without one. Complete record from 4 hours before to 4 after. Pile driving within 4 hours: left out (it takes the place of the hull ultrasound of that study).
- *Before:* only starts with porpoises in the hour before. Classes: porpoise minutes in the last hour (thirds of all hours with porpoises) times the hour before that (none, below or above the median).
- *After:* porpoise minutes in hours +1 to +4. *Quiet hours:* those of the four with no ship within 5 km.
- *Comparison:* same recorder, 2 to 30 days away, within 1 hour of the time of day, same class, no ship and no pile driving within 4 hours on either side, on at least 5 days. If there are too few days, the class of the last hour alone. If still too few, left out and counted.
- *Answers:* **yes** if the 95% range is above 0, the missing share is at least .08, larger than the mirror (5% point of the difference above 0), at least .04 without any one calendar month, and the range of the quiet hours is above 0 too. **Perhaps only hidden** if only the quiet hours fail. **No** if the range ends below .20. Else **undecided**.

**T-2706, a ship that passes** (program `ships.py`, made for pieces of 5 minutes). **Scaling rule, fixed here:** a piece is now an hour, so every time constant is divided by 12 and rounded to a whole hour, at least 1.

| Constant | T-2706 | Here |
| --- | --- | --- |
| Time scored | 45 to 105 min after | the hour after the ship hour |
| Times before that make the class | 45 to 105 and 105 to 165 min before | the last hour and the one before it |
| No other ship | 2 h | 2 h |
| Comparison within | 1 h, every 10 min | 1 h, every hour |

- *Passage:* a single hour with exactly one ship within 5 km, no other ship hour and no pile driving within 2 hours. This stands for "5 knots or more", as the table has no speed. The limit is 5 km and not 6 because the table ends there.
- *Porpoise minutes* are cut at the 95% point of the hours with porpoises at each recorder, as there.
- *Answers:* as above without the quiet hours, and with "without any one recorder" in place of the month.

**Missing share** = 1 − (porpoise minutes heard) / (minutes expected). 0 means no change, 1 silence. **Ranges:** whole calendar weeks drawn again 4,000 times, all recorders of a week together. One ship is often heard by several recorders and so stays one event.

**Our own curve, for size and return.** A visit is a run of ship hours with at most 3 empty hours in between, at most 12 hours long, after 4 hours without a ship. We score the time from its first to its last ship hour and five blocks after it: +1, +2, +3, +4 to +6, +7 to +12 hours. A visit counts in a block only if no ship and no pile driving comes before the block ends. Comparison as in T-2757, free of ships from 4 hours before to the end of the same block.

- **Half back:** the first block from which on the loss is below half of the loss beside the ship, in this and every later block, in 97.5% of the draws.
- **Back:** the first block from which on the upper end of the range stays below .08.
- If no block fits: **not shown**.

## Counts before the score, 2017

[results/count_2017.txt](results/count_2017.txt)

| Step | T-2757, arrivals | T-2706, passages |
| --- | ---: | ---: |
| All | 8,855 | 1,322 |
| After 4 h without a ship, and recorded | 4,000 | 1,242 |
| Not near pile driving | 3,483 | (left out before) |
| Porpoises in the hour before | 1,365 | 521 |
| Enough comparison days | **636** | not counted; about 350 in the trials |

The 1,365 arrivals fall on 272 dates in 46 weeks and in 927 different hours. The T-2757 score covers 7% of all arrivals and 16% of those after a quiet spell. So the claim is about ships that come after a pause to a place where porpoises were just heard. 66% of these ships are still there one hour later and 35% four hours later: many build the wind farm.

Own curve: 2,602 visits, 614 scored beside the ship, 588, 554, 532, 415 and 274 in the five blocks after it.

## Decision

The rules answer for 2017 and for 2018 with 2019 **apart**, with the same program. The second set is the test on data nobody here has opened.

| Answer to question 1, for each rule | Condition |
| --- | --- |
| **The rule sees it** | "yes" in both sets |
| **The rule misses it** | "yes" in neither set |
| **Unsteady** | otherwise |

First condition: the reaction must be there. If our own curve does not show a loss beside the ship (range above 0) in both sets, the yardstick fails again and question 1 has no answer.

**Where most of the porpoises are.** The recorders are cut into four areas at 58.25° N and 2.86° W. If the missing share without any one area falls below .04, the page says that one area carries it.

**Question 2.** Real arrivals are mixed with arrivals of nobody, so that the mean loss falls to a half, a quarter and nothing. The same with only about as many scored as T-2757 (106) and T-2706 (757) had, or all if there are fewer. 200 draws each. We report how often each rule says yes. "It would be seen" means in at least 80% of draws.

**Question 3** uses all three years together. Before it is scored, the trials below are run on them. If a loss planted to last 2 hours after the ship is not dated "half back" from +3 or from +4 to +6 in at least half of the sets, we give only the ranges and no hour of return.

**Both numbers.** Every missing share of the two rules stands beside the mean share that the same rule prints for arrivals of nobody.

Reported only: each hour from −4 to +4, hours with and without the ship still there, distance in the first hour (under 1, 1 to 3, 3 to 5 km), ship never nearer than 3 km, no porpoises before, 12 hours without a ship before, share of hours with any porpoise, one recorder an hour.

## Can the rules see it? Can they be fooled?

[results/trials_2017.txt](results/trials_2017.txt), 200 made-up sets a row. The real arrivals of 2017 are moved by whole days to hours without ships at the same recorder. They keep their hour of day, their length and roughly their season. The porpoises stay as recorded, with their bouts and busy weeks.

| Planted | T-2706 yes / no / undecided | T-2757 yes / perhaps hidden / no / undecided |
| --- | --- | --- |
| **Nothing** | .02 / .76 / .22 | .03 / .01 / .93 / .04 |
| Ships come where porpoises are few | .01 / .07 / .91 | .03 / .00 / .00 / .97 |
| Half of the minutes hidden while the ship is there | .09 / .00 / .91 | .12 / .86 / .01 / .01 |
| 8% gone | .14 / .39 / .47 | .32 / .06 / .44 / .19 |
| 12% gone | .33 / .20 / .47 | .62 / .04 / .14 / .19 |
| 23% gone | .89 / .01 / .10 | 1.00 / 0 / 0 / 0 |
| 35% gone | 1.00 / 0 / 0 | 1.00 / 0 / 0 / 0 |

- **False alarms** are at most 3%. But T-2757 prints a mean loss of 2.8% when nobody came, and its range lies above 0 in 15% of such sets, where 2.5% would be right. The mirror and the limit of .08 keep it from saying yes. This is the trap of comparing hours after an event with like hours on other days, and the reason for "both numbers".
- **A deaf recorder** would pass T-2757 as a "yes" in 12% of sets and T-2706 in 9% (there the noise is planted before and after alike). Our answer needs two sets, and the losses with ships at 3 to 5 km stand beside it.
- **The curve on 2017 alone** dates the return poorly: a loss planted to last 2 hours is dated "half back" from +3 or from +4 to +6 in only 30% of sets. This is why it uses all years.

## What it cannot show

- **Anything about sperm whales or goose-beaked whales themselves.** Porpoises are shy, click almost all the time and are heard only within a few hundred metres. Sperm whales are heard over many kilometres, so most of those heard are far from the ship. If our rules see porpoises react, the arithmetic works on such tables. It does not follow that they would see a whale react.
- **Silent or gone.** Both leave fewer minutes.
- **Returns quicker than an hour.**
- **Other waters.** Many of these ships build a wind farm, stay for hours and come again, and the porpoises may be used to them.
- **Why:** engine, echosounder or work on the sea floor.

## Commands

Python 3 with numpy, one processor. RULES is a folder with the two programs, DATA one with the files.

```sh
git show 5309d7d5894acbacc5831a1434f6f8f71d90cc5d:experiments/ship-passes/ships.py > RULES/ships.py
git show 66bf779287a993bc0af3b5271dbfd390ffe37454:experiments/boat-starts/boats.py > RULES/boats.py
python3 -I porpoises.py DATA RULES 2017 count
python3 -I porpoises.py DATA RULES 2017 trials 200 7
python3 -I porpoises.py DATA RULES 2017 score
python3 -I porpoises.py DATA RULES 2018,2019 score
python3 -I porpoises.py DATA RULES 2017,2018,2019 trials 200 7 curve
python3 -I porpoises.py DATA RULES 2017,2018,2019 score
python3 -I porpoises.py DATA RULES 2017 thin 200 3
python3 -I porpoises.py DATA RULES 2018,2019 thin 200 3
```

## Notes of 25 December 2026, after the plan was public and before any score

The files of 2018 and 2019 were fetched after the first commit (58f5d0ab7). Their checksums match those above. Only dates, coverage and counts were read, and porpoises in the hours before an arrival. They showed holes that the plan did not foresee. The reader of the tables was changed, no rule and no limit of the decision:

1. **Missing ship reports.** For 31 hours in April 2018, 443 in October 2018, 360 in January 2019 and 240 in October 2019 no ship is listed at any of 48 to 58 recorders. In other weeks this never lasts longer than 23 hours. The reports are missing, not the ships. Spells of 24 hours or more without a ship at any recorder count as not recorded.
2. **Missing ship tables.** A deployment (one stay of a recorder at sea) without a single ship hour has no ship table and is not used. In 2017 this is recorder 108 from July to December, 3,672 hours. The plan's counts and trials had taken them for hours without ships. The T-2757 score of 2017 loses 2 of 636 arrivals. The trials were not run again.
3. **Two recorders at one place** (5,743 hours of 2018): the one with the lower deployment number.
4. **Hours under 60 minutes** (107 in 2019) are left out, as the authors did.
5. **Places.** Recorders new in 2019 have no position in the list of places. It is read from the authors' list of deployments. In 2018 and 2019 a third of the recorders stand along the coast, far from the wind farms. Those south of 57.9° N are a fifth area, "coast".

| Counts, [2018 and 2019](results/count_2018_2019.txt) | T-2757, arrivals | T-2706, passages |
| --- | ---: | ---: |
| All | 23,908 | 4,240 |
| After 4 h without a ship, and recorded | 9,060 | 2,669 |
| Not near pile driving | 7,689 | (left out before) |
| Porpoises in the hour before | 2,446 | 913 |
| Enough comparison days | **1,278** | not counted |

73 recorders, 572 dates, 102 weeks. Own curve, all three years: 1,923 visits beside the ship, 1,839, 1,764, 1,684, 1,313 and 815 in the five blocks after.

## Notes of 25 December 2026, after the score

Nothing above was changed. These lines make the method complete for a reader without the programs.

**T-2706, classes and comparison hours in words.** This text sent the reader to the program `ships.py` for them.

- *Before:* only passages with porpoises in the hour before the ship's hour. The class is made of that hour, in thirds, times the hour before it: none, up to the median, above the median. Thirds and median come from all hours with porpoises **of that recorder** (in T-2757 from all recorders together). An hour exactly on a cut falls into the lower class, in both rules.
- *Comparison hours:* same recorder, 2 to 30 days away, at the same time of day or one hour to either side, same class. No ship and no pile driving in the hour itself or within 2 hours on either side. The two hours before and the hour after must be recorded. At least 5 different days. If there are too few, the class of the last hour alone. If still too few, the passage is left out.
- *Expected:* the plain mean over all comparison hours, so a day with three such hours counts three times. The same holds for T-2757.
- *Weeks* are blocks of seven days that begin on a Thursday, as the program counts from 1 January 1970.

**The published fall was misread above.** "Up to 35% less with ships at 2 km" is a fall from 37 to 2% of the hours, 35 points. It belongs to 9.8 ship minutes per square kilometre in the hour, about 13 ships at once within 5 km, and not to one ship.

**When a rule "misses" a reaction.** @DenisSergeevitch [pointed out](https://github.com/DenisSergeevitch/whales2human/pull/2794#pullrequestreview-6502930770) that the decision above asks only for a loss while the ship is there, while both rules score the hours after. The scores had already been run when he wrote, so this is no change made before the score. The [result page](../../theories/failed/porpoise-ships.md#changed-after-review) gives the meaning to use in a later test.

**The trials of 2017 were run again** on the tables without recorder 108 ([new](results/trials_2017.txt), [as quoted above](results/trials_2017_first.txt)). The rule trials for 2018 and 2019 ran after the score, first with 60 sets ([kept](results/trials_2018_2019_first.txt)), then with 200 ([new](results/trials_2018_2019.txt)).
