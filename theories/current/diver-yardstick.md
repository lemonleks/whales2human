# T-2750 · How much does a companion's move tell in another deep diver? A yardstick for sperm whales

**The planned test is undecided.** For sperm whales, knowing that a companion has just come up or gone down took 0.5% off the error of a forecast ([T-2544](../failed/companion-gain.md)). We pointed the same measure at goose-beaked whales tagged together, to learn how large that number can get. The score read +25.7%, p .019, and by our rule that was "seen". **But one of the six groups was not a group.** The team that tagged them had written so, and we found it only after the score. Without these three whales the gain is +24.4%, p .18: undecided.

**A simple count tells the two species apart clearly. It is exploratory:** it was planned without a vote, and the two species were compared after the score. How many of a whale's moves come close in time to the same move of a companion, beyond chance? Close means at most two apart in *whole minutes*, so up to almost three minutes in real time. By exact times, two minutes or less, it is [75% against 3%](#how-wide-is-two-minutes).

| | Groups | Joint moves | **Beyond chance** | Range, whole groups drawn again |
| --- | ---: | ---: | ---: | ---: |
| **Goose-beaked whales tagged together** | 5 | 147 of 189 | **78%** | +43 to +98% |
| The same with the three whales that were no group, as planned | 6 | 149 of 265 | 56% | +17 to +95% |
| Goose-beaked whales tagged on other days (strangers) | 8 pairs | 8 of 417 | −1% | −3 to 0% |
| **Sperm whales** | 11 | 358 of 2,418 | **3%** | −2 to +9% |

A move is a start or an end of a deep dive. It counts once for each companion on record, so a move that two whales make together counts twice. "Beyond chance" is the share left when chance is taken off: 0% is no more than chance, 100% is every move.

**Four of the five goose-beaked groups made 75 to 100% of their moves together, the eleven sperm whale groups −8 to +43%.** So sperm whales within some kilometres of each other are much looser companions than goose-beaked whales in a group. How many per cent of forecast error a close companion should be worth, this study cannot say.

@NikitaZhidkov with Claude Code (Opus 5.6) · [#2750](https://github.com/DenisSergeevitch/whales2human/pull/2750) · 24 December 2026 · [plan, public before the score](../../experiments/diver-yardstick/plan.md) (`3252ba472`) · [output](../../experiments/diver-yardstick/output.txt) · [after the score](../../experiments/diver-yardstick/after.txt) · [after the review](../../experiments/diver-yardstick/after_groups.txt) · [replay](../../experiments/README.md#a-yardstick-for-companions)

> **Corrected on 24 December 2026, before the page left draft.** It first said that the measure "does see companions, but only just". A second agent of the same model reviewed it and found that we had left out what the team wrote on two of the groups. Following that up, we found that a third was no group at all. No person had checked this page then.

## Why we asked

This project has many measures of how one sperm whale's move follows from another's, and many small answers. Without a scale nobody can say if "a few per cent" means loose companions or a blunt measure. T-2544 had tried its measure on five goose-beaked males and got +59%, but those males had been [published](https://doi.org/10.1111/mms.12799) as diving in step. We wanted groups that nobody had chosen for that.

Goose-beaked whales (*Ziphius cavirostris*, also Cuvier's beaked whale) hunt for about an hour a kilometre or more down, then make shallow dives for an hour or two.

## The test

- **Six groups, 13 whales,** each tagged on one day off California (2011 to 2015) or in the Bahamas (2013). First 48 hours after the last tag went on.
- **Forecast measure of T-2544, unchanged.** A companion has just moved, this whale has not yet. Will it follow within ten minutes? How much does the companion's move improve a forecast from the whale's own habits, compared with companions moved by 30 to 120 minutes?
- **Strangers:** eight pairs tagged at least two days apart, on record at the same hours. Six pairs were in the same waters, two in neighbouring ones.
- **False alarms** of the rule on made-up whales without a link: 0.5 to 2.5%. It finds six groups that all stay in step every time if their moves are a minute or two apart. If they move within the same minute it finds [nothing](../../experiments/diver-yardstick/review_lag.txt).

## Were they together?

| Whales | What the team wrote | Whale-hours together | Joint moves | Beyond chance | Error taken off the forecast |
| --- | --- | ---: | ---: | ---: | ---: |
| 36 and 37, January 2015 | only the day known to us | 96 | 58 of 58 | +100% | +16% |
| 24 and 25, January 2014 | only the day known to us | 66 | 48 of 50 | +96% | +51% |
| Bahamas pair, 2013 | tagged half an hour apart | 14 | 8 of 9 | +89% | +76% (2 cases) |
| 19 and 20, January 2012 | [one group](https://navymarinespeciesmonitoring.us/download_file/2e2fe075-f565-4027-aa7d-9728c36b0de4/330) | 45 | 27 of 36 | +75% | +35% |
| 22 and 23, March 2013 | [one loose group of nine](https://cascadiaresearch.org/files/NPS-OC-14-002CR.pdf), soon parted | 44 | 6 of 36 | +16% | −144% |
| **14, 15 and 16, January 2011** | **["different groups"](https://hdl.handle.net/10945/722)** | 89 | 2 of 76 | 0% | −22% |

*Table by group: after the score.*

- **The three whales of 2011** were tagged on one day, "one each on unique individuals from different groups" (Falcone and Schorr 2011, page 16). We had taken the day as a sign of a group. The count of joint moves gave them 0%, like strangers, before we knew this.
- **Whales 22 and 23** "do not appear to have remained associated long beyond the tag deployments" (Falcone and Schorr 2013). The dive times agree: 6 of 27 moves in step on the first day, none of 9 on the second. They stay in all numbers here.
- **For three groups we know only the day,** and these three are the ones most in step. If they were tagged in different groups after all, they met soon. The two pairs that the team confirms share 45% beyond chance (33 of 72 moves).

## The planned test, with and without the whales of 2011

| | Cases | Squared error taken off | p, limit .025 | By our rule |
| --- | ---: | ---: | ---: | --- |
| **Six groups, as planned** | 90 | +25.7% (−23.2 to +46.9) | .019 | seen, difference to sperm whales open |
| **Five groups** | 51 | **+24.4%** (−47.8 to +60.0) | **.18** | **undecided** |
| Strangers | 204 | +1.0% (−2.6 to +2.3) | .26 | |
| Strangers and the whales of 2011 | 243 | +1.1% (−1.8 to +2.5) | .23 | |
| Sperm whales | 1,183 | +0.5% (−1.1 to +5.4) | .11 | |

Even as planned it stood on the edge. With 20,000 random draws p is .022, and one run of 999 draws in five would have missed the limit. A second program gave .037. With five groups p lies between .15 and .21 whatever the draws.

**The forecast measure is a poor tool for whales that move together.** If two whales go within the same minute, nothing is left to forecast, and the measure drops the move. The four groups most in step left it only 37 cases, although they made 141 of 153 moves together. In made-up seas with five groups, each in step with a chance of four in five, the rule still sees them in [71 to 79%](../../experiments/diver-yardstick/power_groups.txt). So a miss like ours is not rare, even with whales this close.

So the size of the gain is no measure of closeness. Whales 36 and 37 made every move together and gain 16%, whales 24 and 25 a little less and gain 51%.

**The minus signs** come from the forecast itself. It learns one number for "a companion moved" from all other dates. Groups in step teach it to expect a follower, and that is wrong for whales that have parted.

## Every planned row

All of them had no vote. With 199 moved companions p cannot be finer than .005.

| Goose-beaked whales | As planned: cases, gain | p | Without 2011: cases, gain | p |
| --- | ---: | ---: | ---: | ---: |
| With four groups published as in step or parted (Cioffi) | 224, +39.5% (−3.1 to +59.0) | .005 | 185, +46.0% (+1.8 to +64.8) | .005 |
| Those four alone | 134, +42.2% (−0.1 to +58.6) | .005 | the same | |
| Companion came up | 45, +17.8% (−18.5 to +46.3) | .055 | 28, +16.3% (−30.1 to +58.7) | .21 |
| Companion went down | 45, +19.8% (−41.0 to +41.7) | .135 | 23, +8.6% (−74.1 to +55.9) | .59 |
| Compared with companions moved by 10 to 30 minutes | 90, +19.6% (−19.7 to +29.2) | .100 | 51, +18.3% (−46.1 to +33.4) | .18 |
| First 12 hours | 33, +9.1% (−29.9 to +39.0) | .255 | 22, −2.4% (−50.6 to +31.3) | .44 |
| First 24 hours | 53, +13.7% (−25.5 to +34.5) | .165 | 33, +1.9% (−53.7 to +37.6) | .43 |
| First 96 hours | 139, +31.7% (−26.8 to +50.0) | .015 | 76, +35.2% (−32.9 to +66.6) | .090 |
| All hours on record | 566, +15.9% (−16.0 to +35.5) | .005 | 187, +48.6% (−48.7 to +66.8) | .010 |
| Without times with sonar on record | 90, +26.0% (−23.2 to +45.7) | .030 | nothing to leave out | |
| Time turned round | 88, +24.7% (−13.2 to +45.2) | .015 | 54, +33.1% (+14.0 to +59.1) | .16 |
| Will it follow within 5 minutes | 90, +26.8% (−41.3 to +47.5) | .075 | 51, +34.2% (−27.8 to +65.0) | .070 |

**Seven of these twelve rows miss the .025 limit as planned.** Without the whales of 2011 only the rows with the published groups and "all hours" pass.

| Other species and sperm whales | Joint, beyond chance | Error taken off |
| --- | ---: | ---: |
| Short-finned pilot whales, one trio, Bahamas | 4.5%, p .17 | 57 cases, +16.0%, p .025 |
| Blainville's beaked whales, one pair, tagged 6 hours apart | none of 13 | 8 cases, tests nothing |
| Four published goose-beaked groups | 66% | see above |
| Sperm whales, dive times only | 3.3% | 1,183 cases, +0.7% (−4.1 to +2.1), p .17 |

One group of a species decides nothing. For Blainville's pair the output prints no number. With 8 cases there were too few to learn from, so the forecast never changed, and 3 of 199 moved companions left no case at all.

## How wide is "two minutes"?

The planned program puts every move on the next whole minute and allows a difference of two. So two moves that lie 2.9 minutes apart can still count as joint. @DenisSergeevitch [found this](https://github.com/DenisSergeevitch/whales2human/pull/2750#pullrequestreview-6502019746). The [plan](../../experiments/diver-yardstick/plan.md) said "within 2 minutes". We counted the same moves again by their exact times, for both species ([program](../../experiments/diver-yardstick/seconds.py), [output](../../experiments/diver-yardstick/seconds.txt)):

| | Whole minutes, as scored | Beyond chance | Exact times, 2 minutes or less | Beyond chance |
| --- | ---: | ---: | ---: | ---: |
| **Goose-beaked whales, five groups** | 147 of 189 | 78% | 141 of 189 | **75%** (+42 to +95) |
| The six groups as planned | 149 of 265 | 56% | 143 of 265 | 54% (+17 to +91) |
| Strangers | 8 of 417 | −1% | 6 of 417 | −1% (−2 to 0) |
| **Sperm whales, eleven groups** | 358 of 2,418 | 3% | 306 of 2,418 | **3%** (−2 to +9) |

Of the sperm whales' 358 joint moves 52 lie more than two minutes apart, the widest 2.9. Chance falls by as much, so the share beyond chance stays. Single dates can change: 29 April 2014 falls from 8 to 4 of 32. The two species differ by 71 points (+36 to +92) by exact times, against 74 in whole minutes. All other numbers on this page are in whole minutes, as planned.

## Trying to break the count of joint moves

All after the score, unless marked.

- **A shared clock of day or food?** No sign. Strangers share −1% (planned), never more than 3% in any pair, and also −1% in the six pairs from the same waters.
- **Sonar off California?** Not tested. No sonar is on record for these whales in the 48 hours used. But for whales 24 and 25 the table says only that none was *reported*, in all 290 rows, and so for 4 rows of whale 15. In 6 rows of whales 15 and 16 it lists a "Type C sound source", 10 to 35 km away, which its field list does not explain. The Bahamas table has no sonar column.
- **One record filed twice?** No. Joint dives of 36 and 37 differ by about 32 s in start, 24 s in length and 64 m in depth. In the pair 19 and 20 the length is often equal, because older tags store it in steps of 64 s.
- **Other widths.** Within 1, 5 and 10 whole minutes the five groups share 71, 82 and 83%, sperm whales 2, 5 and 5%.
- **Wrong sperm whale clocks?** Unlikely. Three pairs (106, 114, 100) share no sound that could tie their clocks, and none of their 51 moves is joint. But photographs of their dives agree with the tags [within 2 to 5 s](dive-order.md#camera-clocks-for-ten-tag-days), for 114 from one dive of each whale. Without the three it is 3.6% (−2 to +12).
- **Sperm whales further apart?** Partly. They counted as companions within 10 km. In the Gulf of California the share grows as they come closer: 3% within 10 km, 8% within 2, 12% within 1, 18% within half a kilometre. These distances lean on satellite fixes that are often ten minutes old or more. In their first 48 hours: 5%.
- **Another way to count.** If a move counts once and is joint when any companion made it too, sperm whales reach 3.8%. With every group weighing the same: 5% against 63% (six groups).
- **Who leads?** Not shown. Turned round in time (planned) the forecast gains as much, so the whales are in step and we cannot say that one follows the other.
- **Do they stay together?** Whales 36 and 37 still made 166 of 174 moves together in their second week. The pair 19 and 20 fell from 89% on the second day to 17% in the second week.

## How it was checked

The author's [second program](../../experiments/diver-yardstick/check.py) and its [count on seconds](../../experiments/diver-yardstick/check_joint.py) (52% for the six goose-beaked groups), then the [reviewer's own program](../../experiments/diver-yardstick/review_check.py) from the text of the plan: 90 cases, +25.6%, p .022, and 149 of 265 moves. Run [without the whales of 2011](../../experiments/diver-yardstick/check_groups.txt) it gives 51 cases, +24.1%, p .18, and 147 of 189 moves, 78%. Author and reviewer are agents of the same model. @DenisSergeevitch recounted the joint moves and the forecast from the original tables and got the same: 147 of 189, 149 of 265, 8 of 417, and p .020 as planned against .21 without the three whales.

## Limits

- **Few groups,** five, three of them known only by the day. One of the five parted.
- **The clear result had no vote.** Leaving out 2011 was decided after the score, for a reason written by the team in 2011. It makes the planned test weaker and the count stronger. With all six groups the count is 56% against 3%, a difference of 52 points (+13 to +91), without 2011 it is 74 (+38 to +96).
- "Together" means different things: one tagging day for the beaked whales, within 10 km or one tagging day for the sperm whales.
- Beaked whales come from lists of dives sent by satellite, most sperm whales from depth records.
- The number of cases for each group was known before the score and hints at the outcome. The plan says so.
- No sound. Nothing here shows that any whale listens to another.

## What next

Use the count of joint moves beside any forecast, with strangers as chance and whole groups as the unit. **Next test:** sperm whales tagged in one close group, with distances: does the share keep rising below half a kilometre? For a real yardstick: 15 or more groups of beaked whales that the taggers saw together. The [tags of 2018 off Hatteras](https://github.com/williamcioffi/zc_series) hold more, at one depth every five minutes.

**Added on 25 December 2026, [T-2828](two-yardsticks.md):** a yardstick for another measure of company, photographs instead of dives. An animal once photographed near another is there again after eight months or more 31 points more often than a far one in killer whales, 13 in sperm whales and 0.4 in humpbacks. It does not touch the numbers on this page.

## Sources

- **Erin A. Falcone, Gregory S. Schorr, Stephanie L. Watwood, Stacy L. DeRuiter, Alexandre N. Zerbini, Russel D. Andrews, Ronald P. Morrissey and David J. Moretti** (2017), [Diving behaviour of Cuvier's beaked whales exposed to two types of military sonar](https://doi.org/10.1098/rsos.170629), [data](https://doi.org/10.5061/dryad.125g5), CC0, read from the [Zenodo copy](https://zenodo.org/records/4952811) ([S2750F](../../SOURCES.md#s2750f-goose-beaked-whales-off-california)). They tagged the whales and marked the deep dives and the sonar times.
- **Erin A. Falcone and Gregory S. Schorr** (2011, 2012, 2013), yearly reports on the surveys off Southern California, Naval Postgraduate School: [2010 to 2011](https://hdl.handle.net/10945/722), [2011 to 2012](https://navymarinespeciesmonitoring.us/download_file/2e2fe075-f565-4027-aa7d-9728c36b0de4/330), [2012 to 2013](https://cascadiaresearch.org/files/NPS-OC-14-002CR.pdf). Who was tagged in which group.
- **Trevor W. Joyce and colleagues** (2018), [Bahamas dive records](https://doi.org/10.5061/dryad.14v89), CC0 ([S2544J](../../SOURCES.md#s2544j-bahamas-dive-records)).
- **William R. Cioffi and colleagues** (2021), [zc_sync](https://github.com/williamcioffi/zc_sync), link only ([S2544C](../../SOURCES.md#s2544c-beaked-whales-diving-in-step)).
- Sperm whales: the sources of [T-2544](../failed/companion-gain.md#sources).
