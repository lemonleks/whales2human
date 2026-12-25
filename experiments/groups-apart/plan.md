# Do sperm whale groups that are out of touch rest and socialise at the same time? Plan

Owner @NikitaZhidkov, with Claude (Opus 5.6) through Claude Code. Written on 25 December 2026, before any agreement between two crews was looked at.

## Question

Whale-watch boats of different firms meet sperm whales off the Azores on the same day and note what the whales do: foraging, travelling, resting or socialising. **When two crews are 100 to 340 km apart, do they write down the same state more often than the same two firms do on other days of the same season at the same hour?**

**Why it matters.** The main worry of this project is that two whales do the same because both live through the same hour, sea and food, and not because one listens to the other. Codas carry about 4 km, in the best case near 50 ([Jacobs and others 2024](https://doi.org/10.1242/jeb.246442)). Groups 100 km apart cannot hear each other's codas or see each other. What they still have in common on a given day is the shared situation, measured by itself.

There is no call in this test and no listener. It sizes a rival explanation.

## Closest results

- [T-2543](../../theories/current/afternoon-gathering.md): do families gather by the clock, one place, Dominica. Not settled.
- [T-1090](../../theories/failed/distant-groups.md): joining in calls between groups off Hawaii, one encounter.
- [T-1621](../../theories/current/asleep.md): two tagged whales *of one group* begin to rest together, two pairs.
- [Shared hour](../../discoveries/shared-hour.md) and [shared pace](../../discoveries/shared-pace-north.md): course, depth and click pace of *hunting* whales are alike within hours at one site; no common pace between stations 85 km apart. States of whole groups were not asked.
- In print: Whitehead (1999, [doi](https://doi.org/10.1111/j.1748-7692.1999.tb00884.x)) found that the month explains over half of the variation in eight of 18 measures of group behaviour off the Galápagos, and that one day tells nothing about the next. He followed one group at a time. A search on 25 December 2026 with two engines found no test between separate groups on the same day.

No encounter is shared with any earlier study of the project. A study of the same owner that runs now, on visits of pilot whales, uses the same archive for another question (meetings per day, not states).

## Data

MONICET, monitoring network of whale-watch firms in the Azores, archive of 31 March 2023, https://doi.org/10.14284/599 (GBIF a61223ac-8660-40ec-9e66-977400a68725), CC BY-NC 4.0. Counts and a link only, no rows.

| File | SHA-256 |
| --- | --- |
| dwca.zip | `ae190530ea318179ebfd2bcb031acc9d3c6ea971265685b5b1a11a683b355d13` |
| event.txt | `fe385b6ba20f4f44ace32c13a40d8c62daf648b2a5cea19506a96113c3e54562` |
| occurrence.txt | `23a226ad59cf436b942ce4b471555a8a12aa7109b1c8b03d70cfe3ea6f466c1e` |
| extendedmeasurementorfact.txt | `3bcd784bb0cbe990418d5021e8dbebe369ce4a1cb72fd81bc4615d4e0b7e4064` |

For one side check: Futurismo Azores Adventures 2008 to 2018, https://doi.org/10.15468/6stn22, CC BY-NC 4.0, dwca.zip `b991c2c537a550d6c4000753f0b9d177cbb3867138d896006fe1e5b593aa9cb8`.

**Already seen.** Trips, firms, hours, places, distances, and how often each state is written in the whole table (foraging 3,362, travelling 2,317, resting 1,099, socialising 634). The words used in the Futurismo table and their counts. The made-up tables below use each firm's own shares by month; they were not printed. **Not seen:** whether two crews agree, at any distance, on any day.

## Rules

1. **Encounter.** A *Physeter macrocephalus* event with exactly one of the four states, a time and a place, start between 6 and 21 h. 7,411 of 7,949 remain (537 have no state, 1 has a night clock).
2. **Pair.** Two encounters of different firms on one date that start within 2 hours. Two entries within 3 minutes and 100 m count as one encounter entered twice (6, left out).
3. **Distance classes.** Same place: under 1 km. Near: 3 to 30 km **and** more than 3 km + 6 km/h x the time between them, so that one group cannot have been met twice (whales travel at about 4 km/h and a group spreads over a few km). Far: 100 to 400 km (real maximum 340), always two different island groups. The classes 1 to 3 km, "may be the same" (3 to 30 km but too close in time) and 30 to 100 km are shown and decide nothing.
4. **Comparison.** For a pair (a, b) from firms A and B: the share of other encounters of B with the state of a, and of A with the state of b, averaged. These come from pairs of the same two firms in the same year, 8 to 60 days off, start within 2 hours of the clock time of the encounter they replace. Every comparison date weighs the same. At least 3 dates on each side, else the pair is left out. For far pairs the comparison comes from far pairs, below 30 km from all pairs below 30 km.
5. **Excess** = agreed (1 or 0) minus rule 4. Mean over the pairs of a date, then over dates. 100 x excess = points: out of 100 meetings, how many more agree than on other days.
6. **Range.** 95%, 2,000 draws of whole weeks (Monday to Sunday), the same weeks for all classes. Seed 20261225.

The habits of a firm, the season within about two months, the hour and the pair of firms are in rule 4 and cannot make an excess.

| Class | Pairs | Dates | Without comparison | Scored pairs | Scored dates | Weeks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Same place | 264 | 153 | 36 | 228 | 130 | 98 |
| Near | 826 | 198 | 110 | 716 | 174 | 111 |
| **Far** | 4,577 | 392 | 458 | 4,119 | 352 | 134 |

The far dates run from 2011 to 2020, 251 of 352 in July to September. The largest pairs of firms are Horta Cetáceos with Terra Azul (178 dates) and with Seacolors (122).

No year is held out: nothing was used to choose the rule, so every year is new. Odd and even years are shown apart.

## What each explanation predicts

| Explanation | Same place | Near | Far |
| --- | --- | --- | --- |
| **Shared situation** (light, weather, moon, sea-wide food) | above 0 | above 0 | **above 0** |
| **Something local** (food patch, boats around, radio between crews, the place) | above 0 | above 0, more than far | 0 |
| **Neither**: each group has its own rhythm | above 0 (crews see the same whales) | 0 | 0 |
| Crews do not name states alike | **0** | no answer | no answer |

## Decision, fixed now

- **No answer** if the same-place range reaches 0 or below. That excess is the ceiling: what these notes show when the whales are the same.
- **Shared situation: yes** if the low end for far pairs is above **1 point**. The one point is there because a clock or July pattern common to all crews leaves up to 0.7 points (below).
- **Shared situation: no** if the high end for far pairs is below **5 points** and below a third of the ceiling. This excludes 5 points, not any likeness.
- Else **undecided**.
- **Something local: yes** if the low end for near pairs is above 0 and the low end of near minus far is above 0. Otherwise "not shown". It is a second question. A yes cannot tell food from radio or from place.
- Reported in any case: far excess as a share of the ceiling.

## Planned side rows (no part in the verdict)

- **Sea.** Comparison days only in the same class of sea at each boat (Beaufort 0 to 2, 3 and more, not noted). If the far excess falls by half or more, weather may do it, through the whales or through what a crew can see.
- **Time turned round.** First firm on day d with the second firm 7 to 4 and 3 to 1 days earlier, and 1 to 3 and 4 to 7 days later. A cause of the day itself is highest on day 0 and equal on both sides.
- Comparison days 8 to 30 days off. Pairs within one hour. Resting or socialising against the other two. Each state alone. Odd and even years. Without the month, the pair of firms and the year that carry most.
- **Another firm, other words.** Futurismo with the other firms (without the MONICET firm Futurismo São Miguel), two states: hunting (fluke, mid-water dive or foraging named) or not, against foraging or not.

## What could this study detect?

Made-up states on the real table of trips, 500 tables a row: [output](madeup.txt), program `World` in [apart.py](apart.py). A firm keeps its own shares by month, a crew repeats its last word on the same trip in 4 of 10 cases and writes the true state in 7 of 10. Whales under 3 km and 2 hours apart are one group.

| Made-up world | Same place, points | Near | Far | Far "yes", % | Far "no", % | "Local", % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| no link, real lists moved | -0.2 | -0.1 | -0.2 | 0.0 | 1.4 | 0.0 |
| no link at all | 32.9 | 0.0 | 0.3 | 0.4 | 86.4 | 0.4 |
| no link, state lasts at an island | 33.6 | 3.5 | 0.3 | 0.6 | 81.0 | 14.0 |
| no link, strong clock and July | 34.3 | 4.1 | 0.7 | 1.6 | 74.0 | 15.4 |
| no link, long lasting states | 33.2 | 16.5 | 0.2 | 0.4 | 73.2 | 99.6 |
| shared sea-wide .30 | 33.6 | 5.1 | 3.2 | 24.0 | 18.8 | 7.0 |
| shared sea-wide .40 | 33.7 | 7.2 | 5.4 | 70.4 | 1.6 | 6.8 |
| shared sea-wide .50 | 33.5 | 9.7 | 8.3 | 97.4 | 0.0 | 7.4 |
| local .5 | 33.5 | 9.6 | 0.1 | 0.2 | 81.4 | 77.8 |
| local .7 | 33.0 | 16.7 | 0.1 | 0.8 | 78.8 | 99.4 |
| both .4 and .6 | 33.0 | 10.7 | 5.5 | 69.2 | 1.2 | 32.0 |
| crews agree badly, sea-wide .40 | 11.4 | 2.3 | 1.9 | 6.0 | 27.2 | 3.2 |
| crews agree badly, no link | 11.8 | 1.0 | 0.3 | 0.4 | 61.8 | 2.4 |
| rough days written travelling .3 | 28.6 | 3.5 | 0.3 | 0.8 | 81.4 | 12.6 |
| rough days all written travelling | 26.4 | 7.2 | 0.8 | 1.2 | 63.0 | 42.4 |

- **No link:** "shared" is said falsely in at most 2 of 100 tables, also when states last for days at one island group, or when the real lists of the firms are moved against each other.
- **Planted likeness far off:** about 5 points is found in 70%, 8 points in 97%. About 3 points mostly ends undecided.
- **Planted artefact:** crews that write "travelling" on every rough day (Beaufort 3 and more) make 0.8 points and a yes in 1%. In the "sea" row it is gone.
- **If crews agree badly** at one place, the far test loses most of its power. The ceiling shows this.
- **Near pairs are weaker.** A state that lasts for days at an island, a local cause, is found in only 14% unless it is strong.

A first version counted 30 to 400 km as far. On made-up tables a local cause leaked into it by up to 2.9 points, because 30 to 100 km is often the same island. The class was cut at 100 km before the plan. A yes with the low end above 0 gave 6% false alarms under a common clock, therefore the bar of 1 point.

## What it cannot show

- State is the crew's word, not a measurement. Two firms may differ in words; rule 4 takes that out only on average.
- Likeness of the same day, against 8 to 60 days off. What a whole season has in common is taken out and stays unmeasured.
- Not why: light, wind, moon and food are one bundle.
- Whale-watch season, daylight and calm days only. Azores groups are mostly females and young, with single males.
- It does not measure pace, course or dive times. A number for states cannot be taken off a result on click timing point for point.

## Replay

```sh
python3 -I experiments/groups-apart/apart.py supply  MONICET_FOLDER
python3 -I experiments/groups-apart/apart.py madeup  MONICET_FOLDER 500 11
python3 -I experiments/groups-apart/apart.py score   MONICET_FOLDER FUTURISMO_FOLDER
```

The folders hold the unpacked archives. Needs numpy. The score was tried on made-up states only.

## Added on 25 December 2026, after the score

The plan above is unchanged. What it did not say:

- **The paper that describes the data was missed:** González García, Fernández and Azevedo 2023, [MONICET: The Azores whale watching contribution to cetacean monitoring](https://doi.org/10.3897/BDJ.11.e106991). It says that meetings are often too short to judge the main state, that boats can change it, and that whales of one group are often entered as separate meetings.
- **"The ceiling shows this" is too strong.** No pair of firms has scored pairs both at one place and far apart. The ceiling belongs to other crews.
- **Picos de Aventura** on São Miguel and on Terceira is one company and counts as two firms under rule 2: 15 far pairs. Without them the far excess is −0.85 in place of −0.87.
- **Rule 5** weighs all dates alike. Dates with few and with many pairs differ, see the [result](../../theories/failed/groups-apart.md).
