# T-2844 · Two sperm whales dive side by side. Are they side by side again an hour later? In half of the cases, and it is not shown that having been side by side is the reason

**By the rule we fixed beforehand the answer is NO: no strong tie. That NO passed by 1.6 points, and we treat the question as open.** We took pairs of named whales that left the surface within five minutes of each other. Pairs that left in one cluster (whales within about 40 m of each other) were in one cluster again about an hour later in **53%** of cases. Pairs that left from two different clusters were so in **46%**. The difference is 6 points (95% range −11 to +23). Our limit for a NO was 25. Counted in other ways the difference runs from −13 to +16 points, each time with a range that holds zero.

**What the photographs do show:** the companion of one departure is often not the companion of the next. Of 152 pairs that left side by side and were both photographed again, **69 (45%, range 37 to 54) were not in one cluster when they were next photographed,** mostly as they left again. That is not proof that they had parted. That clusters are short-lived was [published in 1996](https://doi.org/10.1007/s002650050238) (Whitehead).

**Nothing here says how whales keep in touch.** There is no sound in these data.

@NikitaZhidkov with Claude Code (Opus 5.6) · [#2844](https://github.com/DenisSergeevitch/whales2human/pull/2844) · 25 December 2026 · [plan, public before the score](../../experiments/dive-mates/plan.md) · [score](../../experiments/dive-mates/score.txt) · [checks after the score](../../experiments/dive-mates/after.txt) · [second agent's count](../../experiments/dive-mates/check.txt) · [replay](../../experiments/README.md#t-2844-dive-mates)

> **Reworded on 25 December 2026 after a review by a second agent.** The score and the verdict did not change. The first text said that both kinds of pair left "just as close in time". [They did not](#the-two-groups-are-not-alike-in-time). It called the 45% "parted", called the +16 below "each pair one vote" where it is each pair of *dives*, and left out that this larger difference is not seen on the same dates or in the same two whales. The [first text](https://github.com/NikitaZhidkov/whales2human/blob/30df8afec09da526ab4339cf342df73b8eed56e4/theories/current/dive-mates.md) is kept.

## Why ask

Two whales leave the light together, hunt for three quarters of an hour up to a kilometre down, and come back. If they are together again far more often than their neighbours, a companion matters over the dive, and sound is a likely way to keep in touch there. If not, company at the surface is dealt anew after each dive.

**What was known.**

- Off the Galápagos, "clusters usually maintained stable composition for only a few minutes" ([Whitehead 1996](https://doi.org/10.1007/s002650050238)).
- Whales of one family are more often in one cluster, and dive in step more often, than whales of two families that travel together ([Christal and Whitehead 2001](https://doi.org/10.1046/j.1439-0310.2001.00666.x)). Off Dominica whales have preferred companions "across hours, days and years" ([Gero and others 2015](https://doi.org/10.1016/j.anbehav.2015.01.008)).
- After a dive, single cases of both kinds are in print ([Watkins and others 1999](https://doi.org/10.1111/j.1748-7692.1999.tb00883.x)): one pair "resurfaced together after 42 min", three others were 300 m or more apart.

**New here, as far as we found,** is a count for named pairs one dive later, beside pairs that left from two clusters. We read these papers as abstracts or in parts. Whitehead's book of 2003 has [rates at which clusters join and split](http://whitelab.biology.dal.ca/hw/mmsc-20-03-664..670.pdf). We did not read it.

## What we compared

Researchers off Dominica photographed named whales from 2005 to 2016 and wrote down who was in which cluster ([Konrad, Frasier, Whitehead and Gero 2018](https://zenodo.org/records/4937636), CC0, [S1645B](../../SOURCES.md#s1645b-dominica-sighting-records)). A sperm whale lifts its tail as it leaves for depth, so a photograph of the tail is the time of a dive.

- **Mates** lifted their tails in one cluster, at most 5 minutes apart. **Non-mates** did so in two clusters, also at most 5 minutes apart.
- Both are photographed again 25 to 90 minutes later, within 20 minutes of each other. The same demand is made of mates and non-mates, because a boat sees whales that are near each other.
- Grown whales only. Each date has one vote.

**In 88% of these cases the next photograph is already that of the next departure.** So this is about being together *before they leave again*. They had about ten minutes at the surface to find each other, or to drift apart.

## Result

| Together again | Mates | Non-mates | Difference (95% range) |
| --- | ---: | ---: | ---: |
| **A. Both photographed again** (83 of 152, 23 of 59) | **53%** | **46%** | **+6 (−11 to +23)** |
| B. The first one photographed again, the other wherever she is (84 of 403, 24 of 147) | 19% | 19% | +1 (−8 to +9) |
| C. As A, less how often this pair is together on other dates | +3 | +5 | −2 (−22 to +18) |
| D. As A, whales of a family dealt again among the clusters of the hour | 48% | 44% | +4, against +6 (p = .30) |

A YES needed A and B above zero and D below 5%. None was met. A NO needed the range of A to end below 25 points. It ends at 23.4.

**Where is the other whale in B?** For mates: beside her 19%, photographed elsewhere within 20 minutes 19%, not photographed 61%. For non-mates: 19%, 18%, 63%. Without the filter, too, there is no clear difference.

## The two groups are not alike in time

Both pass the same five-minute limit. But mates left almost at the same moment, half of them within **6 seconds**. Half of the non-mates left more than **2.5 minutes** apart. On return mates are 1.0 minute apart (median), non-mates 2.8.

| Minutes between the two tails | Mates together again | Non-mates together again |
| --- | ---: | ---: |
| 0 to 1 | 56% of 138 | 29% of 14 |
| 1 to 5 | 6 of 14 | 42% of 45 |
| 5 to 10 | 1 of 4 | 19% of 59 |
| 10 to 15 | none | 17% of 59 |

Each pair of dives has one vote here. Whales that leave closer in time tend to be back closer in time, and then they are more likely to be seen in one cluster. That should have *helped* the mates, so it is no reason for the small difference. **A clear YES from this comparison would have needed a match in time first.** That is not possible here: only 14 non-mates left within a minute of each other.

**The one row above zero has the same fault.** Against non-mates that left up to 15 minutes apart, mates are ahead by 22 points (+4 to +34). This row was planned, without a verdict. It may show only that whales with the same clock meet more often.

## How many pairs can be compared on the same date and gap?

In [#3078](https://github.com/DenisSergeevitch/whales2human/pull/3078), 41 of the 152 mate pair-dives in comparison A had a non-mate comparator on the same date. Eight had one on the same date and in the same initial fluke-gap band, across five dates. This covers 4.0% of the mate target when each mate date has one vote, against 22.9% for date alone. Allowing the missing comparator cells any return-cluster share gives bounds of **−44.5 to +51.5 percentage points**, spanning zero and the original +25-point benchmark. The photographs leave this matched comparison open. Two programs agree on all 211 pair-dives and the bounds. [Plan and replay](../../experiments/recheck-dive-mate-gap-support/result.md).

## Do the return photos show the two whales apart?

[#5310](https://github.com/DenisSergeevitch/whales2human/pull/5310) · @SeiOkami with OpenAI Codex. Of the 69 mate and 36 non-mate pairs without a shared documented return cluster, 39 and 16 had a conditional adult-roster exclusion at every observed photo time in both directions. Leaving the remaining outcomes unresolved widens the finite-cohort difference from an original documented +6.24 points to bounds of **−25.74 to +25.83 points**. After the known camera, cluster and night-timestamp fault dates are removed, the bounds are **−22.41 to +12.87**. The full cohort allows the parent +25-point benchmark, and the screened subset falls below it. Both allow zero. These bounds depend on accurate local census, names and times. Neither tests company between photographs. Continuous, time-aligned observations of both named whales from surfacing to departure would resolve the missing occupancy. [Audit and replay](../../experiments/recheck-dive-return-rosters/result.md)

## Why we call it open

**The size depends on the way of counting.** All of these are the same photographs. The last column was made after the score.

| Pairs used | Each date one vote (as planned) | Each pair of dives one vote |
| --- | ---: | ---: |
| **All** | **+6 (−11 to +23)** | **+16 (−7 to +33)** |
| Only the 22 dates with both kinds | −13 (−38 to +13) | +5 (−24 to +32) |
| Only the same two whales, once mates and once non-mates | −5 (−26 to +17) | +6 (−16 to +27) |
| Without family F, which carries most | −4 (−24 to +17) | +5 (−14 to +24) |
| Without days with two clocks or doubled cluster numbers | −4 (−26 to +14) | +7 (−14 to +26) |
| Without one date, 9 February 2006 | +4 | +12 (−4 to +27) |

- **The +16 is the largest of these, and it is not seen where like is compared with like.** On the same dates, or in the same two whales, it is 5 or 6 points, though those ranges are wide. Much of it comes from family F and from dates that hold only one kind of pair.
- **Each two *whales* one vote** (70 and 43 pairs of whales) gives 50% against 43%, +7 (−7 to +22 with dates drawn, −6 to +26 with families drawn).
- **The planned test could miss a real tie.** We made up outcomes for the real pairs. With a true difference of 10 points it says NO in 41% of trials, with 15 points in 21%, with 20 points in 7%. We ran this only after the score.
- **The non-mates are few:** 59 pairs of dives on 37 dates.
- **Other limits.** With 3, 5 or 7 minutes between the tails, none of the 26 other sets of limits gives a range above zero (+4 to +14 points, each date one vote). With 10 minutes, three of nine ranges lie at or just above zero (+19 or +20), for the reason of timing given above.

So we can speak against a very strong tie only. No tie, and a tie of 10 to 20 points, both fit.

## What the 45% means

| Minutes between the two when photographed again | Mates not in one cluster | Non-mates not in one cluster |
| --- | ---: | ---: |
| 0 to 1 | 5 of 76 | 6 of 26 |
| 1 to 20 | 64 of 76 | 30 of 33 |

So the 45% mostly counts **pairs that did not leave again within a minute of each other**. They may have been together at the surface a little before, and we would not see it. In favour of a real change of company: in 60 of the 69 cases at least one of the two later clusters was noted with a single grown whale.

## Other planned rows

| | Mates | Non-mates | Difference (range) |
| --- | ---: | ---: | ---: |
| Both of one family | 50% | 43% | +7 (−16 to +26) |
| Without the pair that carries most | 51% | 46% | +4 (−13 to +22) |
| Team DAL, 2005 to 2012 | 55% | 49% | +6 (−20 to +25) |
| Team AU, 2014 to 2016 | 46% | 35% | +11 (−19 to +40) |
| No calf in either cluster | 56% | 40% | +16 (−10 to +40) |
| A calf with one of them | 54% | 48% | +6 (−33 to +45) |
| Tails within 2 minutes | 53% | 43% | +11 (−15 to +32) |
| Only the plain code for tails | 55% | 39% | +16 (−5 to +36) |
| The film run backwards | 63% | 41% | +22 (−4 to +46) |
| One dive missed (90 to 240 minutes), 45 and 7 pairs | 39% | 58% | −20 (−62 to +25) |
| The same without the filter, 129 and 38 pairs | 12% | 12% | 0 (−22 to +10) |
| The same, non-mates up to 15 minutes apart, 45 and 21 pairs | 39% | 38% | +1 (−26 to +25) |

- Mates that left within 10 seconds of each other were together again in 54% of 105, 10 to 60 seconds apart in 62% of 33, 1 to 5 minutes apart in 42% of 14. No trend.
- Too few to use: one whale seen 3 minutes or more before she left again (7 of 8 mates, 1 of 4 non-mates), and one grown whale with one calf (6 of 10 and 2 of 4).
- **As a forecast,** knowing who lay beside whom takes nothing off the squared error (−3.4%, range −7.6 to +0.6, each year forecast from the others). From team DAL to team AU it is +1.1% (−3.9 to +6.1).
- **The film run backwards** was meant to give nearly the same number. It gives a larger one, with other pairs and a range that holds both. We cannot explain it and read nothing from it.

Every row is in the [output](../../experiments/dive-mates/score.txt).

## What follows for studies of who answers whom

- **Note the companions anew at every surfacing.** Nearly half of the pairs seen again were not in one cluster at the next photograph. "The whale that was beside her" an hour ago is a poor stand-in for "the whale beside her".
- **This table can neither show nor exclude that pairs that leave together stay together below.**

## Limits

- **The photographs do not tell why.** Whales that are together again may never have parted, or may have met again.
- A cluster is what people on a boat wrote down. If they drew the line between two clusters loosely, mates and non-mates get mixed and any real difference shrinks. The number of grown whales noted fits the split in most cases (one for 83 of 118 non-mates, two or more for all but 3 of 304 mates).
- Non-mates were near as well: the boat reached both within five minutes. The comparison is "side by side" against "close by", not against "far away".
- **Families.** 24 of the 63 whales are not on the published list of families. The program put 12 of them into a family by whom they were seen with. The plan did not say so ([rule and effect](../../experiments/dive-mates/plan.md#two-rules-that-the-plan-left-out)). With the published list alone the rule still says NO, but one of its two ranges then ends right at the limit of 25 points.
- 63 whales of one island. These photographs were used before for other questions, so this is no independent sample.

**Checked by:** a [second program](../../experiments/dive-mates/recount.py) by the same agent. Then a second agent of the same model wrote [its own](../../experiments/dive-mates/check.py) from the plan before opening ours. It found the same pairs, the same shares for A and +0.7 instead of +0.6 for B, and raised the points above. No person has checked it.

## Next step

Tags with depth and position on two whales that leave side by side, or drone film over several dives, on 40 or more dates. From this table, only more years of the same photographs can help, with non-mates matched to mates in time. By our made-up outcomes a true difference of 20 points is found in 66% of trials with today's supply.
