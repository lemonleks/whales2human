# T-2778 · How wide is a gathering of sperm whales, and how long does it last?

**The logs of whaling ships do not settle it.** When one ship met sperm whales, a second ship less than 50 km to the north or south met them on the same day 1.4 times as often as ships at the same place 20 to 40 days earlier or later (95% 1.23 to 1.66). At 100 to 200 km it was 1.2 times (1.05 to 1.45). By the rule fixed beforehand that is no answer on width. Shared weather could do the same, and so could ships that sailed in company and logged the same whales.

**What two ships share on one day is mostly short-lived, and this may be about ships rather than whales.** The fixed rule compares the same day with 20 to 40 days off and says "short" for all pairs of ships. Without ships that stayed within 25 km of each other for days, it says "no answer". A curve by days apart, put together after the score and without a fixed verdict, shows most of the fall within the first week. Ships in company explain it as well as weather or a gathering that breaks up.

**The published size of 10 to 70 km cannot be tested with these logs.** Ships that spoke each other, so stood side by side, are a median of 48 km apart east to west in their logs.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2778](https://github.com/DenisSergeevitch/whales2human/pull/2778) · 25 December 2026 · [plan, public before the score](../../experiments/gathering-width/plan.md) · [output](../../experiments/gathering-width/output.txt) · [replay](../../experiments/README.md#t-2778-gathering-width) · [what the reviews changed](#changed-after-review)

## Why ask

Several findings here say that sperm whales kilometres apart share course, depth or pace. That can be company, or only the same place at the same time. If stretches of sea hundreds of km wide fill with whales and empty again together, two whales that feed near each other tell little about who follows whom.

Nathalie Jaquet's [thesis of 1996](https://dalspace.library.dal.ca/items/75ec96d2-6e78-43f3-a13b-83ea40c064ff) found groups of sperm whales clumped over 10 to 70 km, inside "concentrations" of about 550 km. [Jaquet and Gendron (2002)](https://doi.org/10.1007/s00227-002-0839-0) saw such clumps stay for over a month in the Gulf of California (we read the abstract only).

Two studies followed groups of sperm whales and measured how well they **fed**, not whether whales were there:

- [Whitehead (1996)](https://doi.org/10.2307/5778): feeding success varied by about 60% of its mean over 1 to 64 days and over 100 km, and by about 130% over 2 to 4 years and over more than 500 km. He concludes that conditions have little in common beyond about 300 km. Our numbers do not contradict this: the shared day is seen up to 200 km and not at 200 to 400 km. They do not confirm it either.
- [Jaquet and Whitehead (1999)](https://aquaticmammalsjournal.org/wp-content/uploads/2009/12/25-01_Jaquet.pdf): well-fed groups zigzagged over areas 25 to 40 km across, and good patches seemed at least 100 km apart. That is finer than our positions.

In this project, [whales near one seafloor recorder](../../discoveries/shared-hour.md) resemble each other in course, depth and pace for about six hours, and no longer after three days. That is about what whales *do* at one spot. This page asks whether whales are *there*.

## Data

Logbooks of American whaling ships, about 1820 to 1920, mostly 1835 to 1855: 363,048 days of 751 ships with a latitude written down, 13,042 of them with sperm whales. American Offshore Whaling Logbook Data, [whalinghistory.org](https://whalinghistory.org/av/logs/aowl/), New Bedford Whaling Museum, Nantucket Historical Association and Mystic Seaport Museum, CC BY 4.0, built on the compilations of Matthew Fontaine Maury and the Census of Marine Life.

Latitude came from the sun, longitude from a clock or a guess. North to south, ships that spoke each other are a median of 16 km apart in the logs, so distance is read only in that direction, within 150 km east to west.

**These errors were not measured for most of our pairs.** In 91% of the near pairs both logs come from Maury's collection. Its logs almost never name the ships they met, so none of the 157 meetings behind the errors has two of them. Where one log is Maury's, the north-south error is larger (median 19 km, nine tenths within 127 km) than where none is (9 and 100 km). Two may be worse still.

**Seen before.** The owner had scored part of the same logs shortly before, for another question. See [the note in the plan](../../experiments/gathering-width/plan.md#notes-after-the-score-25-december-2026).

## Result

Lift = how many times more often the second ship met sperm whales than ships in the same window on other days. "Same day" is 0 or 1 day apart.

| North-south distance | Same day over 20 to 40 days off | Same day over two years off | 20 to 40 days off over two years off |
| --- | ---: | ---: | ---: |
| **0 to 50 km, planned test** | **1.43** (1.23 to 1.66) | 1.60 (1.30 to 1.96) | 1.09 (0.95 to 1.26) |
| 50 to 100 km | 1.26 (0.99 to 1.59) | 1.45 (1.21 to 1.75) | 1.07 (0.94 to 1.21) |
| **100 to 200 km, planned test** | **1.23** (1.05 to 1.45) | 1.42 (1.18 to 1.72) | 1.09 (0.97 to 1.24) |
| 200 to 400 km | 0.95 (0.74 to 1.22) | 0.95 (0.70 to 1.29) | 1.03 (0.91 to 1.17) |

A joint meeting is a pair of ship-days, and the same two ships can have several in a row. Joined into runs if they are up to 3 days apart ([output](../../experiments/gathering-width/runs.txt)):

| | Joint meetings | Runs | Pairs of ships | Months and grounds |
| --- | ---: | ---: | ---: | ---: |
| 0 to 50 km | 268 | 165 | 128 | 124 |
| 100 to 200 km | 180 | 123 | 97 | 118 |

The output counts most meetings twice, once from each ship. The ranges allow for repeats, since they treat each ship, or each month and ground, as one unit.

| Planned verdict | Needed | Found | Verdict |
| --- | --- | --- | --- |
| narrow | far excess surely under half the near one | difference +0.02 (-0.21 to +0.24) | no |
| reaches 100 to 200 km | far lift above 1 **and** above that for other kinds of whales | above 1; over other kinds +0.28 (-0.13 to +0.70) | no |
| no wide regions whose rate swings 2.2 times or more within weeks ("not wide" in the plan) | upper limit of the far lift under 1.35 | 1.45 | no |
| **short** | what is left after 20 to 40 days surely under half of the day's excess | difference -0.21 (-0.35 to -0.06) | **yes**, for all pairs of ships |

**"Short" does not hold without ships that stayed together** (checked after the score, found by the review). Left out are pairs of ships that were within 25 km north to south on 3 days of any 11:

| Near pairs | Same day over two years off | What is left, less half of the day's excess | By the rule |
| --- | ---: | ---: | --- |
| All, planned | 1.60 (lower limit 1.30) | -0.21 (-0.35 to -0.06) | short |
| Without ships that stayed within 25 km | 1.31 (lower limit 0.94) | -0.06 (-0.27 to +0.15) | **no answer** |

Part of this is lost data: 99 meetings are counted instead of 503. In made-up seas with wide gatherings and no company, the same filter lowers the share of "short" from 58 to 46%, and from 78 to 68% with stronger gatherings ([output](../../experiments/gathering-width/recheck_company.txt)). So this does not prove company. But the verdict cannot be read as a fact about whales.

Days apart, 0 to 200 km together (put together after the score):

| Days apart | 0 | 1 | 2-3 | 4-7 | 8-14 | 20-40 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Over 20 to 40 days off | 1.58 (1.38 to 1.81) | 1.25 (1.10 to 1.41) | 1.15 (1.02 to 1.30) | 1.05 (0.96 to 1.14) | 0.99 (0.91 to 1.07) | |
| **Over two years off** | 1.83 (1.59 to 2.10) | 1.42 (1.22 to 1.64) | 1.34 (1.17 to 1.54) | 1.23 (1.08 to 1.40) | 1.14 (0.98 to 1.33) | 1.10 (0.97 to 1.24) |
| Made-up seas, nothing shared, over two years off | 1.13 (0.99 to 1.28) | 1.13 (1.00 to 1.30) | 1.12 (1.00 to 1.26) | 1.12 (1.02 to 1.23) | 1.11 (1.01 to 1.21) | 1.06 (0.97 to 1.19) |

The first row must come down to 1, because it is measured against ships 20 to 40 days off. The second need not. There about 70% of the excess of day 0 is gone after 4 to 7 days, and **a smaller part seems to last for weeks**. Slow change of season can make much of that rest: in the made-up seas it alone gives about 1.1 at every number of days, and 10% of 200 trials reach the real value at 4 to 7 days, 32% at 8 to 14 ([output](../../experiments/gathering-width/review_checks.txt)). The range in that row is where the middle 80% of trials fall, not a 95% range.

**The place in its season counts for more than the day.** Within 50 km the second ship met sperm whales in 15.0% of cases when the first did. Ships at the same place 20 to 40 days off give about 10.5%. When the first ship met none, it was 3.2%. (Counted after the score.)

## Trying to break it, all after the score

- **Second program.** Own reading of the files, no shared code: the same four counts and lifts ([check.txt](../../experiments/gathering-width/check.txt)).
- **Weather or a keen lookout is not excluded.** On such days the other ship did not meet other named kinds more often (1.05, 0.82 to 1.33), but it did report more *unnamed* whales (1.25, 1.01 to 1.55). Some of those may be sperm whales. Against everything else together, sperm whales stand out by 1.15 times (0.95 to 1.41).
- **The far lift is weak.** In made-up seas where nothing is shared from day to day, slow change of season alone gives 1.04 to 1.09, and 4 to 6% of trials reach the real 1.23. For the near lift it is about 1% ([limits.txt](../../experiments/gathering-width/limits.txt)). Without one ground, the sea east of Japan (30 to 50 N, 150 to 180 E), the far lift is 1.16 (lower limit 0.96). Even years give 1.09, odd years 1.32. Position errors of one spot would carry about 8% of the near excess that far, too little to explain it. The 8% come from the ships that spoke each other, so for two of Maury's logs it may be more.
- **It may rest on ships that worked a ground together.** Without pairs of ships that were within 100 km on 3 days of any 11, 92% of the near pairs go. Over 20 to 40 days off nothing is left: 0.89 near (0.32 to 2.43), 0.49 far (0.24 to 1.00), from only about 4 and 6 joint meetings. Over two years off the near lift is 1.69, but its lower limit is 0.65 and it rests on about 6 ([output](../../experiments/gathering-width/review_checks.txt)). So few meetings decide nothing either way. In made-up seas with wide gatherings this filter does not remove the lift ([company.txt](../../experiments/gathering-width/company.txt)). There, however, ships do not stay where the whales are, as real ones did. A milder filter, 25 km, leaves 1.23 near (0.89 to 1.71) and 1.29 far (1.01 to 1.63). Ships in company that log one school are therefore a live explanation of the near lift. The logs of Maury almost never say whom a ship met.

## What follows for pages that read closeness as company

Little that is firm. Among whalers the place in its season explained more than the day itself. A comparison with other whales at the same place some weeks earlier therefore removes the ground but not what the day adds. To call two whales company, compare them with whales of **other groups in the same waters on the same day**. Whether such a shared day reaches 100 to 200 km is open. These logs say nothing about whales a few km apart or about minutes, so no finding in this project changes.

## Limits

- *Short* describes what two ships share on a day, whatever it is: one school passing, a gathering, ships in company or weather. Trials in which 30% of ships within 30 km log one school also come out *short* in 97%. It does not refute clumps that last a month: in trials, 70 km patches that stay for months are washed out by the position errors and leave only 1.2 in the last column, inside our limits.
- Even strong patches of 70 km for ten days would have been called *narrow* in only 2 to 18% of trials.
- The rule finds regions of 550 km that fill and empty in ten days in 41% of trials if their rate swings 2.2 times, and in 71% if 2.7 times.
- When wide regions are there but swing only 1.8 times, the trials still give "not wide" in 22%. That is why the table names the size of the swing.
- Position errors of two logs from Maury are not known, see [Data](#data).
- Whalers sailed where they hoped for whales. A meeting is a word in a log, not a count of whales.

## Next test

Two or more survey boats or recorders 20 to 200 km apart with exact positions, on the same days, with a record of sea state. Moored recorders give the positions, and weather archives give the wind.

## Changed after review

@DenisSergeevitch [reviewed the plan](https://github.com/DenisSergeevitch/whales2human/pull/2778#pullrequestreview-6502239581) on 25 December at 00:05 UTC and asked for a note *before* the score. **The score had already been run, 23 minutes earlier.** The note is therefore dated after it. The review asked for the earlier looks at the same logs, four rules that stood only in the program, a narrower wording of "not wide", direct links and the records. The [second review](https://github.com/DenisSergeevitch/whales2human/pull/2778#pullrequestreview-6502621961) recounted the lifts with a program of its own and without the Maury file (1.43 near and 1.22 far). It asked for the count of runs, and for company and the source of "within a week" in the first paragraph. The [third](https://github.com/DenisSergeevitch/whales2human/pull/2778#pullrequestreview-6502929340) recounted "short" as well: -0.19 (-0.35 to -0.04) for all pairs and -0.03 (-0.24 to +0.18) without ships that stayed within 25 km. It pointed out that the strictest filter gives 0.89 against one comparison and 1.69 against the other. All points are done.

A second agent of the same model wrote its own program from the plan and got the same verdicts and nearly the same numbers ([program](../../experiments/gathering-width/recheck.py), [output](../../experiments/gathering-width/recheck.txt)). It found that "short" rests on ships that stayed together, that the table by days apart showed only the comparison that must end at 1, and that the errors of Maury's positions are unknown. On our side no person has checked this study.

**Corrected on 25 December 2026.** The first version of this page called the shared day short without the check for company, and said that "the good day was over within about a week". It gave 247 and 167 joint meetings, half of the count, though some pairs enter from one ship only. No planned number or verdict changed.

## Replay

Data: [consolidated logbooks](https://whalinghistory.org/aowl/AmericanOffshoreWhalingLogbookData.zip), [Maury](https://whalinghistory.org/maury/MauryLogbookData.zip), [Census of Marine Life](https://whalinghistory.org/coml/CoMLLogbookData.zip) (this one holds two of the four tables), CC BY 4.0. [Checksums](../../experiments/gathering-width/inputs.sha256), [commands and expected numbers](../../experiments/README.md#t-2778-gathering-width).
