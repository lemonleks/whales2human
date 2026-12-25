# T-2820 · How near is the next meeting with sperm whales?

**Near. When a survey ship had met sperm whales, it met more of them 5 to 20 km away far more often than chance, in two separate sets of surveys.** Compared with waters 100 to 200 km away on the same day, meetings per km were 7.9 times as frequent in the Pacific (95% 4.3 to 16.3) and 2.3 times in the Atlantic and the Gulf of Mexico (1.7 to 3.8). Both are a "yes" by the rule fixed beforehand.

**These are meetings, not proven other groups.** One loose group, 10 km across or wider and written down as several sightings, would give the same numbers. A review showed this. Our first version said "other groups", and that was wrong.

**For a newcomer, in one sentence: two sightings of sperm whales less than 20 km apart on one day are not independent. They may be one spread-out group, neighbours, or whales at the same food.**

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2820](https://github.com/DenisSergeevitch/whales2human/pull/2820) · 25 December 2026 · [plan, public before the score](../../experiments/next-group/plan.md) · [output](../../experiments/next-group/output.txt) · [replay](../../experiments/README.md#t-2820-the-next-meeting-with-sperm-whales). One agent did the study and another of the same model reviewed it with its own program. **No person has checked it.**

## Why ask

Many pages here call whales "together", "alone" or "a separate encounter" by a distance somebody chose. If meetings gather over tens of km, two sightings 15 km apart may share food, weather and company.

Gatherings of this size are not new. What others found:

| Study | Result |
| --- | --- |
| [Jaquet 1996](https://dalspace.library.dal.ca/items/75ec96d2-6e78-43f3-a13b-83ea40c064ff), South Pacific, 62 meetings | Highest rate 9 to 72 km after the last group |
| [Jaquet and Gendron 2002](https://doi.org/10.1007/s00227-002-0839-0), Gulf of California | Three gatherings of about 55 by 75 km in 1999, stable for over a month. Roughly even spread in 1998 |
| [Lettevall and others 2002](https://doi.org/10.1139/z02-102), males in four seas | 10 to 30 males at a time, usually a few tens of km across |
| [Whitehead and others 2012](https://doi.org/10.1007/s10764-012-9598-z), the closest to ours | Rate of meeting whales by distance from the last meeting. Whales gather over about 50 km in the Pacific and about 200 km in the Atlantic |
| [T-2778](https://github.com/DenisSergeevitch/whales2human/pull/2778), old whaling ships | Undecided. Positions blur everything below 50 km |

New here is the comparison: per km searched, against the same waters in other years, against other whales and dolphins, on 96 sets of ship surveys.

## Data

| | Pacific | Atlantic and Gulf of Mexico |
| --- | --- | --- |
| Surveys | 55 of NOAA, 1986 to 2020 | 41 sets of NOAA, 1991 to 2024 (40 cruises, one is there twice) |
| Searched | 558,459 km, from the ship's log | 124,081 km, rebuilt between sightings of any animal |
| Place of the whales | from angle and distance | as written in the row, mostly the ship's place |
| Meetings with sperm whales | 691 on 483 days | 1,081 on 432 days |
| Rows with a single whale | 31% | 53% |

Pacific: the survey log shipped with [LTabundR](https://github.com/PIFSC-Protected-Species-Division/LTabundR) by Eric Keen, Amanda Bradford and colleagues, CC0. Atlantic: Northeast and Southeast Fisheries Science Centers through OBIS-SEAMAP and GBIF, [list with DOI](../../experiments/next-group/atlantic-surveys.txt). The datasets are marked CC0, single rows CC BY-NC 4.0. No rows and no places are copied here. Full credit: [S2820N](../../SOURCES.md#s2820n-ship-surveys-of-noaa).

## Result

"Expected" is what the sea state (Pacific only) and the same waters in **other years** let expect on the track searched later that day. "Rate" is found over expected, divided by the same at 100 to 200 km. The range is 95%, from drawing whole surveys again.

| Distance from the first meeting | Pacific: found, expected | rate | Atlantic: found, expected | rate |
| --- | ---: | ---: | ---: | ---: |
| 0 to 5 km, not read | 43, 1.3 | | 225, 50.7 | |
| 5 to 10 km | 63, 3.5 | 11.3 (5.3 to 24.5) | 302, 52.8 | 3.0 (2.2 to 5.1) |
| 10 to 20 km | 83, 8.1 | 6.4 (3.5 to 13.7) | 348, 95.9 | 1.9 (1.4 to 3.3) |
| **5 to 20 km, planned** | 146, 11.6 | **7.9 (4.3 to 16.3)** | 650, 148.7 | **2.3 (1.7 to 3.8)** |
| **20 to 50 km, planned** | 95, 19.9 | **3.0 (1.7 to 6.5)** | 425, 223.1 | **1.0 (0.8 to 1.7)** |
| 50 to 100 km | 62, 23.1 | 1.7 (0.96 to 3.2) | 302, 164.6 | 1.0 (0.7 to 1.7) |
| 100 to 200 km | 21, 13.1 | 1 | 77, 40.6 | 1 |

"Found" counts pairs of meetings. A day with many meetings gives many pairs, so pairs are not independent. The 146 Pacific pairs come from 58 days, and five of those days give 41% of them. The 650 Atlantic pairs come from 170 days.

| Planned question | Pacific | Atlantic |
| --- | --- | --- |
| More meetings nearby than by chance? | **yes** | **yes** |
| Seen by the dolphins too? Rate at 5 to 20 km of other whales and dolphins | 1.15 (0.86 to 1.50), no | 0.73 (0.56 to 1.01), no |
| Fixed good spot? The same rate among meetings of other years | 0.93 (0.62 to 1.27), no | 1.36 (1.20 to 1.56), **partly**; 1.7 times (1.2 to 3.0) is left |
| The same whales met again after they swam on? Without pairs that one group could have swum | 8.8 (4.8 to 17.7), no | 2.3 (1.7 to 3.7), no |
| One group spread over 10 km or more, written as several rows? | **not excluded**, see below | **not excluded**, see below |
| Steep, so that 20 to 50 km has under half the excess | yes, but not without either of two surveys | yes |
| Gathering tens of km wide | **yes**, still 3 times at 20 to 50 km | not shown |

**What it means on board.** Of the meetings with that much searched track left that day, this share was followed by another within the next km of track:

| Next km of track | Pacific | by chance | Atlantic | by chance |
| --- | ---: | ---: | ---: | ---: |
| 5 | 12% | 1% | 23% | 5% |
| 10 | 15% | 2% | 37% | 10% |
| 20 | 21% | 3% | 49% | 19% |
| 50 | 29% | 7% | 62% | 41% |
| 100 | 34% | 14% | 77% | 62% |

## One spread-out group can do this

The plan named this risk but did not test it. The reviewing agent built made-up seas in which groups have no link at all, but each is scattered over some km and written down whale by whale ([program](../../experiments/next-group/review_spread.py), [output](../../experiments/next-group/review_spread.txt)). They passed our rule, also the part called "two groups". We built the same seas another way, with whales spread evenly in a circle, and got the same answer. Middle value of 60 made-up seas, one more whale written down per group on average ([program](../../experiments/next-group/spread.py), [output](../../experiments/next-group/spread.txt)):

| Radius of one group | Pacific 5 to 20 km | says "yes" | Pacific 20 to 50 km | Atlantic 5 to 20 km | says "yes" |
| --- | ---: | ---: | ---: | ---: | ---: |
| **real data** | **7.9** | | **3.0** | **2.3** | |
| 2 km | 1.1 | 5% | 1.2 | 1.0 | 2% |
| 5 km | 8.4 | 100% | 1.1 | 2.4 | 87% |
| 10 km | 14.6 | 100% | 1.2 | 2.6 | 97% |
| 20 km | 7.7 | 100% | 2.3 | 1.8 | 80% |

How wide is one group? Feeding females usually spread over [1 to 2 km](https://doi.org/10.1046/j.1439-0310.2001.00666.x), and that is too narrow to make our result. But off Greece one family was found [up to 20 km around while feeding](https://doi.org/10.1002/aqc.2435), and loose company of males usually up to 10 km around. Our logs do not say which kind a ship met.

- **Within 20 km** either sea could be explained by loose groups alone.
- **At 20 to 50 km** the Pacific excess is not explained by groups up to 10 km in radius. As high a value came in 3 to 8% of such seas. Groups 20 km in radius reach it in 10 to 52%, depending on how many of their whales are written down.
- Our own check, one meeting kept per 10 km, does not settle it. At 10 to 20 km it gives 4.3 in the Pacific and 2.0 in the Atlantic. Loose groups 10 km in radius give 9.6 and 2.3.

## Beside the whaling ships

All three rows of ships are set against the same waters in other years. The measures still differ: the whalers' distance is north to south only, between two ships, 0 or 1 day apart.

| Distance | Whalers, T-2778 | Pacific surveys | Atlantic surveys |
| --- | ---: | ---: | ---: |
| 0 to 50 km | 1.6 (1.3 to 2.0) | 8.7 (5.6 to 12.3) | 3.1 (2.6 to 3.7) |
| 50 to 100 km | 1.5 (1.2 to 1.8) | 2.7 (1.8 to 3.7) | 1.8 (1.4 to 2.3) |
| 100 to 200 km | 1.4 (1.2 to 1.7) | 1.6 (0.9 to 2.4) | 1.9 (1.1 to 2.6) |

For the whalers and the Atlantic surveys, waters 100 to 200 km away are also somewhat richer on a day with sperm whales. In the Pacific surveys this is not clear. It can be a rich season, a wide gathering or good weather. The blurred positions of the whalers may have hidden part of the excess nearby.

If Atlantic whales do gather over about 200 km, as Whitehead and others saw, our far ring lies inside the gathering. Then the Atlantic rates are too low.

## Trying to break it, all after the score

- **Reviewer's recount**, written from the plan without our code. The same pair counts in both seas, 7.8 (4.1 to 16.2) and 2.3 (1.8 to 3.8) at 5 to 20 km ([program](../../experiments/next-group/review_check.py), [output](../../experiments/next-group/review_check.txt)). Our own cruder second program gives 5.3 and 1.9 ([output](../../experiments/next-group/check.txt)).
- **Sight that comes and goes.** The plan named this as a hole in the rule: sight that changes sperm whale meetings three times as strongly as others gave a false yes in 50 to 72% of made-up seas. So we held the time still. Of meetings 1 to 2 hours after the first, the rate at 5 to 20 km is still higher than at 20 to 50 km: 2.5 times in the Pacific (1.4 to 4.5), 1.5 times in the Atlantic (1.2 to 2.0). Such sight fakes this in 3% and 12% ([samehour.txt](../../experiments/next-group/samehour.txt)). In the Atlantic, good spots that never move give the same picture in 50% of made-up seas, so there the check speaks only against passing sight. It is also weak: it finds real gatherings 40 km wide in 5% (Pacific) and 40% (Atlantic).
- **Odd surveys, found in review** ([recheck.txt](../../experiments/next-group/recheck.txt)). Four sets (GoMMAPPS 2017, 2018 summer, 2018 winter, AMAPPS Southeast 2016) have rows that jump faster than a ship can sail, 72 of 377 longer steps against 12 of 7,327 elsewhere. Those rows cannot all be the ship's place. One cruise of 2011 is there twice, and the cruise of 2000 was devoted to sperm whales. The Atlantic rate without the four is 2.2 (1.6 to 3.9), without the other two 2.2 (1.6 to 3.6), without all six 2.0 (1.5 to 3.6). Over fixed good spots the last one is 1.5 (1.04 to 2.8). The verdict stays yes.
- **Big baleen whales**, seen by their blow like sperm whales, are not clearly more frequent near a sperm whale meeting (Pacific, 1.2, 0.7 to 1.9; [lag.txt](../../experiments/next-group/lag.txt)).
- **A few crowded days.** If every day counts once: 5.4 (3.0 to 11.1) and 2.8 (1.9 to 5.0). Any one survey left out: 6.6 to 9.3 and 2.2 to 2.6, always yes ([after.txt](../../experiments/next-group/after.txt)).
- **A hole in the Pacific.** Two hours or more after a meeting only 6 further ones were found within 5 to 20 km, 1.7 times the far rate (0.6 to 4.6), so nothing is shown there. Part of the reason: ships left their line to look at a group, and 20 meetings at 5 to 20 km were logged then and do not count here. In the Atlantic the rate two hours on is still 2.2 (1.3 to 3.9).
- **Is the difference between the two seas real?** Not settled. The Atlantic holds about seven times as many meetings per km, its track is rebuilt and its places are cruder. Read in that crude way the Pacific still gives 6.3 (2.1 to 20.6).

## From how far on may sightings count as separate?

We cannot say. The plan had a rule for naming such a distance, and it named none in either sea. That is weak evidence: in made-up seas without any link the rule names a distance in only 24% of Pacific and 68% of Atlantic trials. In the Atlantic the rates beyond 20 km show no excess at all (1.0), and the rule names 50 km if one survey is left out (AMAPPS Northeast 2016), or the two odd cruises of 2000 and 2011.

## What follows for other pages

- Do not assume that two sightings within 20 km on one day are independent. Draw whole days again, not sightings.
- To call two whales company, compare them with whales **the same distance apart on the same day** that are known to belong elsewhere.
- No published number changes by this page. It is about whales that ships saw, not about calls.

## Limits

- Nothing says who belongs to whom, and nothing below 5 km can be read.
- Why the meetings lie near each other is open: one loose group, neighbours, or shared food.
- Fixed good spots explain part of the Atlantic excess. A spot that is good for one season only would look like a gathering.
- Daytime, NOAA ships, Pacific mostly August to November, Atlantic mostly April to August. One Atlantic survey is on universal time ([T-2808](https://github.com/DenisSergeevitch/whales2human/pull/2808)), the others on local time; without it the Atlantic rate is 2.25 instead of 2.31.

## Next test

Two boats or recorders 10 to 50 km apart that name the whales by photograph or by clan. That tells one loose group from neighbours, and neighbours of one community from strangers at the same food.
