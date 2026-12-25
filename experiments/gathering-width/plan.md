# Plan: how wide is a gathering of sperm whales, and how long does it last?

2026-12-24 · @NikitaZhidkov with Claude (Opus 5.6) through Claude Code · written before any joint sighting was counted

## Question

On a day when one whaling ship met sperm whales, how much more often did **another ship** 0 to 50 km or 100 to 200 km to the north or south meet them too, compared with ships at the same place 20 to 40 days earlier or later? And how much of a rich place is left after those 20 to 40 days?

**Why here.** The project finds that whales kilometres apart share course, depth and pace. If whole stretches of sea hundreds of km wide fill and empty together within weeks, "both were there and both were feeding" is the ordinary state of a gathering and says little about who follows whom. No sound, caller or listener is tested. This is a test of the shared situation.

**Closest results.** [T-2425](../whaler-nearby-sightings/README.md) used the North Pacific part of these logs to ask about sightings after a harpooning. [T-1834](../../theories/current/whalers.md) and T-2609 ask about success at harpooning. Nobody in the log or in print, as far as we found, has compared two ships on one day. In print: Jaquet 1996, [thesis](https://dalspace.library.dal.ca/items/75ec96d2-6e78-43f3-a13b-83ea40c064ff), chapter 5, from the distances between groups met on a survey: "super-aggregations" 10 to 70 km across, 150 to 300 km apart, inside "concentrations" of about 550 km. Jaquet and Gendron 2002, [abstract](https://doi.org/10.1007/s00227-002-0839-0): three super-aggregations of about 55 x 75 km in the Gulf of California in 1999, "stable for over a month".

## Explanations and what they predict

| Explanation | 0-50 km, same day | 100-200 km, same day | 20-40 days later |
| --- | --- | --- | --- |
| One school seen by both, or ships in company | raised | not raised | gone |
| Patches of 10 to 70 km | raised, blurred | not raised | gone, or there if they last over a month |
| Whole regions of hundreds of km filling together for days | raised | raised nearly as much | gone |
| Known ground, season, good year | not raised (in both terms) | not raised | there |
| Shared weather and lookout | raised | raised | gone, **and other kinds of whales are raised as well** |

## Data

American Offshore Whaling Logbook Data (New Bedford Whaling Museum, Nantucket Historical Association, Mystic Seaport Museum), file of 16 September 2025, [download](https://whalinghistory.org/av/logs/aowl/), CC BY 4.0, SHA-256 `11a186ef…9676e` (checked by the program). From the two older files of the same archive, Maury and Census of Marine Life (4 January 2018, CC BY 4.0), only the type of position and the list of ships that "spoke" each other. SHA-256 of all four in [inputs.sha256](inputs.sha256).

**Used rows.** Compilations Maury and Census of Marine Life, which list days without whales. One line per ship and day, the first position if there are several. The latitude must be marked as written down that day (`L`), not worked out later. 50 S to 50 N. A ship "met sperm whales" if any row of the day says `Sight` or `Strike` and `Sperm`. "Another kind" is finback, humpback, pilot, blackfish, grampus, killer, blue, gray, right, bowhead, dolphin or porpoise. `Whale` without a kind counts as neither.

**Pairs.** Two different ships, less than 150 km apart east to west. Distance north to south: 0-50 (near), 50-100, 100-200 (far), 200-400 km. "Same day" is 0 or 1 day apart, because ships that met often dated the meeting a day apart. Dropped: pairs of ships with 5 or more days within 2 km of each other in both directions (two copies of a log, or side by side), and pairs that a log says met, within 3 days of the meeting. The Maury logs almost never name the ships they met, so company is only partly removed.

## How wrong are the positions?

Measured first ([blur.py](blur.py), [output](blur.txt)). When two ships spoke, they were within hailing distance. Yet for 105 such days, with both ships sailing slowly, the logs put them apart by

| | quarter | half | three quarters | nine tenths |
| --- | ---: | ---: | ---: | ---: |
| north-south, km | 6 | 16 | 38 | 75 |
| east-west, km | 19 | 48 | 93 | 130 |

This holds clock errors and sailing between noon and the meeting. **So nothing can be read below about 50 km, and only north to south.** The first idea, rings of 20 and 50 km, was dropped for this reason. Of ships that met, 79% fall in the near class and 6% in the far class. The two classes hold about equally many pairs, so a single spot leaks about 8% of its near excess into the far class.

## Score

For a set of pairs, *met* = pairs in which both ships met sperm whales. *Expected*: for each ship-day of the first ship, its number of same-day partners times the share of sperm whale days among ships in the same window 20 to 40 days off. Ship-days without partners of both sorts are left out. The **lift** is met / expected for first ships that met sperm whales, divided by the same ratio for all first ships. A second set of lifts uses ships two years off (710 to 750 days) in place of 20 to 40 days. Every pair counts from both ships.

95% limits: normal, from the pull of each pair on the estimate, summed by ship (a pair counts for both its ships) or by month and ground (20 x 30 degrees), whichever is wider.

**Width**, with e = lift - 1:
- *no answer* unless one of these holds.
- *narrow*: the near lift is above 1 (lower limit), and e(far) - 0.5 e(near) is below 0 (upper limit).
- *reaches*: the far lift is above 1 (lower limit), and it exceeds the far lift for "first ship met sperm whales, second met another kind" (lower limit of the difference above 0).
- *not wide*: the upper limit of the far lift is below 1.35, the median far lift in trials where whole regions of 550 km fill and empty within ten days and their rate swings 2.2 times. **It speaks only of what comes and goes within weeks.** A region that stays rich for two months is taken out by the comparison 20 to 40 days off.
- More than one can hold, for example a steep fall with a weak wide tail.

**Lasting**, near class, over two years off, no answer unless the same-day lift is above 1: *short* if e(20-40 days) - 0.5 e(same day) is below 0 (upper limit), *lasting* if above 0 (lower limit).

Planned without a verdict: all four distance classes, days 0, 1, 2-3, 4-7 and 8-14, other kinds with other kinds, even and odd years.

## What was seen before this plan

Counts of rows, positions, dates, meetings and pairs, and the number of sperm whale days of single ships. **No joint sighting and no lift.** Each half of the years holds only some 1,800 near pairs whose first ship met sperm whales, which means about 33 joint meetings if there is no link. Half the years held out would leave too little on both sides. So **nothing real was used to build or tune the test, all years are scored once**, and even and odd years are only shown.

## Trials on made-up whales

[synthetic.py](synthetic.py): the real ships, days and positions, with invented sightings, 200 trials for each world. Every world has rich and poor grounds, seasons, good and bad years, keen and lazy crews, streaks of each ship's own, and position errors as measured. Seeds are in the program.

| Invented world | near lift | far lift | narrow | reaches | not wide | short | lasting |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| nothing shared but ground, season and year | 1.04 (0.9-1.23) | 1.04 (0.91-1.19) | 0% | 2% | 69% | 2% | 0% |
| shared weather, mild | 1.11 (0.97-1.26) | 1.1 (0.97-1.24) | 1% | 2% | 50% | 2% | 0% |
| shared weather, strong | 1.23 (1.06-1.43) | 1.21 (1.06-1.38) | 0% | 3% | 18% | 12% | 0% |
| **artefact:** weather, three times stronger on sperm whales | 1.31 (1.17-1.49) | 1.28 (1.13-1.49) | 0% | 19% | 7% | 26% | 0% |
| **artefact:** 30% of ships within 30 km log one school | 2.18 (1.83-2.73) | 1.05 (0.92-1.22) | 90% | 4% | 70% | 97% | 0% |
| 70 km patches for ten days, rate swings 3 times | 1.13 (0.95-1.29) | 1.05 (0.91-1.19) | 2% | 2% | 66% | 2% | 0% |
| the same, 6 times | 1.22 (1.06-1.44) | 1.01 (0.88-1.2) | 9% | 2% | 68% | 15% | 0% |
| the same, 11 times | 1.36 (1.19-1.58) | 1.01 (0.87-1.17) | 18% | 2% | 64% | 30% | 0% |
| 70 km patches for months, 6 times | 1.11 (0.96-1.26) | 1.02 (0.88-1.16) | 2% | 0% | 69% | 2% | 2% |
| 550 km regions for ten days, 1.8 times | 1.32 (1.15-1.54) | 1.18 (1.04-1.37) | 1% | 14% | 22% | 24% | 0% |
| the same, 2.2 times | 1.57 (1.33-1.77) | 1.35 (1.17-1.51) | 1% | 41% | 3% | 64% | 0% |
| the same, 2.7 times | 1.88 (1.58-2.24) | 1.48 (1.3-1.71) | 1% | 71% | 0% | 85% | 0% |
| 550 km regions for months, 2.2 times | 1.14 (0.99-1.3) | 1.1 (0.99-1.24) | 0% | 8% | 52% | 0% | 10% |
| the same, 3.3 times | 1.24 (1.11-1.39) | 1.17 (1.02-1.32) | 1% | 12% | 32% | 0% | 13% |
| 70 km patches (6 times) inside 550 km regions (1.8 times), ten days | 1.4 (1.24-1.7) | 1.12 (0.96-1.31) | 12% | 6% | 33% | 42% | 0% |

Lifts are the median of 200 trials, with the 10 to 90% range. "Swings 3 times" means that one standard deviation makes meetings 3 times as likely, or a third as likely.

**What this says before the score.**
- False alarms: with nothing shared, *reaches* 2%, *narrow* 0%, *short* 2%. Shared weather 2 to 3%. Weather that touches sperm whales three times as strongly as other kinds passes for *reaches* in 19%, so *reaches* alone would not prove a gathering.
- **Patches of 70 km can hardly be seen** (2 to 18%): the position errors wash them out. The published 10 to 70 km can therefore not be tested here. We say so now and make no claim about it.
- Wide regions that fill and empty within some ten days: found in 41% if the rate swings 2.2 times and in 71% if 2.7 times. When there are none, *not wide* comes out in 64 to 70%. So the question these logs can answer is whether **whole regions of hundreds of km** fill and empty together within weeks.
- *Lasting* is hardly ever reached, even when true (2 to 13%). The lift itself with its limits is then the only answer to the second question.

## What this cannot show

- **A no answer on width is no evidence against patches of 10 to 70 km.** The trials with such patches show how rarely these logs can see them.
- *Narrow* cannot tell one school seen by both ships, ships in company and a patch of 70 km apart.
- *Reaches* can come from weather that touches sperm whale sightings far more than those of other kinds (see the world "uneven").
- Ships chose where to sail. The answer holds for whaling grounds of about 1820 to 1920, most of it 1835 to 1855.
- A meeting in a log is not a count of whales, and nothing here is about sound or about one whale reacting to another.

## Replay

    python3 -I experiments/gathering-width/blur.py DATA_FOLDER
    python3 -I experiments/gathering-width/synthetic.py DATA_FOLDER 200
    python3 -I experiments/gathering-width/score.py DATA_FOLDER

DATA_FOLDER holds the unpacked folders `AmericanOffshoreWhalingLogbookData`, `MauryLogbookData` and `CoMLLogbookData`. Needs numpy.

## Notes after the score, 25 December 2026

Everything above is as published before the score, commit `6f440298c`. The score was run at 23:42 UTC on 24 December. @DenisSergeevitch [asked for these notes](https://github.com/DenisSergeevitch/whales2human/pull/2778#pullrequestreview-6502239581) at 00:05 UTC on 25 December, to be added before the score. It had already been run. **No rule was changed.**

**Earlier looks at these logs, missing above.**

| Study | What it shares with this one | What was known from it |
| --- | --- | --- |
| [#2772](https://github.com/DenisSergeevitch/whales2human/pull/2772), same owner, scored at 23:04 UTC on 24 December, 35 minutes before this plan | The Census of Marine Life logs (nearly the same voyages and whale entries: here 195 voyages and 2,707 of the 13,042 sperm whale days) and the same table of ships that spoke. The Maury rows of the same main file, only to say how good a place was | Ships met whales on 7% more of the three days after a talk than of the three days before. For sperm whales alone 374 days before and 429 after. One ship's own days, never two ships |
| [T-2425](../whaler-nearby-sightings/README.md) of @SeiOkami, published | North Pacific part of the Maury and Census logs | Another voyage within 250 km, 1 to 7 days off, reported sperm whales in 28 of 118 windows after a strike, and in 28 of 118 before it |

Neither gives a lift for two ships on one day, and neither was used to set a threshold. But "no joint sighting" above was true only of this study: T-2425 had shown that ships within 250 km often report sperm whales in the same week.

**Rules that stood only in the program** ([pairs.py](pairs.py), [score.py](score.py)).

- *Written down that day* means position code `LL` or `LI` (latitude logged, longitude logged or worked out). If both older archives give a code for a ship and day, the one of Maury counts.
- Distance: 111.2 km for a degree of latitude. East to west the same, times the cosine of the mean latitude of the two ships.
- 95% limits of a single lift are taken on its logarithm, limits of a difference of lifts on the plain scale.
- Pairs that a log says met are dropped within 3 days of the meeting **only if the two ship-days are at most 3 days apart**. The text above does not say so. Dropped at every number of days apart ([review_checks.py](review_checks.py), part 1):

| | As scored | Other reading |
| --- | ---: | ---: |
| Near, same day over 20 to 40 days off | 494 met, 1.43 | 492 met, 1.42 |
| Far, the same | 334 met, 1.23 | 333 met, 1.23 |
| Near, 20 to 40 days off over two years off | 3,621 met, 1.09 | 3,506 met, 1.10 |
| Verdicts | no answer, short | the same |

**"Not wide"** is to be read as "no regions whose rate swings 2.2 times or more within weeks". Regions that swing 1.8 times still give it in 22% of trials.

**Prior work not cited above.** [Whitehead 1996](https://doi.org/10.2307/5778) and [Jaquet and Whitehead 1999](https://aquaticmammalsjournal.org/wp-content/uploads/2009/12/25-01_Jaquet.pdf) on how feeding success varies with time and distance. Compared on the [result page](../../theories/current/gathering-width.md#why-ask).
