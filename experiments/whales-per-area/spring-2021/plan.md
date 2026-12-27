# Plan: were there again many sperm whales near Jordan Basin in the spring of 2021?

@lemonleks with Claude Code (Opus 5.6). First version 27 December 2026, 00:02 UTC, changed at 00:20 UTC, see [the end](#changed-before-anything-was-counted). Nothing of these recordings has been counted.

**Stopped at 00:20 UTC, before any whale was counted: this plan cannot be carried out.** On 30 April 2021 the upper one of the four hydrophones of `AMAR509` failed. From 9 May on it has the same -40 dB on nearly every day, before that on most, while the other three go up and down with the sea ([level of each hydrophone at noon](hydrophones.txt)). Our programs look for a click on all four. May, June and July would have come out as a sea without whales, and the program would have said "not again". So of the three months in question only April could be counted.

It was found by looking at the level of the sound, not at whales. 1,400 of the 3,400 recordings had been listened to by then, and what is in them has not been looked at. Whether 2021 can be counted with three hydrophones, or in another way, is open.

## Why

After the [count](../README.md#seen-afterwards-spring) of 2022 and 2023 we saw that near Jordan Basin most sperm whales are followed from April to June, 7.6 times as many as on the map used for permits, on which April is the emptiest month there. We chose these months after seeing the numbers. So it needs a year that nobody has counted.

2021 is such a year. [AEON](../../../SOURCES.md#s-aeon-aeon-recordings) had a recorder with four hydrophones there from 14 February to 22 July (`AMAR509`) and another one, 1.2 km farther north, from 23 July 2021 to 17 January 2022 (`AMAR679`).

## Recordings

[draw_2021.py](draw_2021.py) draws by lot, in every six hours of each whole day on the sea floor, four recordings from April to June and two in the other months. 3,400 of 24,048 ([sample.csv.gz](sample.csv.gz)). Days are those of the university's list of deployments. The archive also has 3,460 files from after the two were taken up, they are left out.

## The count

As in the [first plan](../plan.md): minutes of whales that click steadily, are followed for three minutes or more and are nearer than 5 km by their echoes, over all minutes recorded, over 78.5 km². Programs of [whale-distances](../../whale-distances/), unchanged, on a copy with these two recorders ([setup_2021.py](setup_2021.py)):

- **Shape and lean of each recorder** come from loud clicks and from ships, before any whale is counted. The lean of the ships is used by the rule of [ships_lean.py](../../whale-minutes/ships_lean.py): five ships, an error of 4 degrees or less, and at least twice its error. Otherwise the recorder counts as upright, and the count is made again with a lean of 6 degrees to each of four sides (no recorder in the Gulf leaned more than 6.5)
- **A shape is good enough** if eight recordings have loud clicks, if two halves of them agree within 3.5 cm on each arm, and if the loud clicks of one half miss the speed of sound by 3% or less with the shape of the other. The other eight recorders of the Gulf had 1.8 to 2.3% where we wrote it down. **If the first recorder fails this, the answer is "5 km could not be measured" and nothing else.** If only the second one fails, its months are left out, and the second rule is asked of the first recorder alone ([shape_2021.py](shape_2021.py))
- **Depth of the water** 224 m at the first (the pressure gauge of the next two years, 0.6 km away, read 224) and 221 m at the second (the sea chart has it 3 m shallower than there). Echoes as if from 9 m below the floor, as at the two recorders of 2022 and 2023
- **Water** from the buoy M01 in the same basin. For April and May 2021 it has none, so the mean of these months in 2022 to 2024
- **Level floor.** At the other recorders each distance is put right for the shape of the floor along the bearing. That needs north. In 2022 and 2023 it changes the numbers of these months by 4% or less, so here it is left out

## The rule

The map has 0.0054 whales per 100 km² from April to June within 5 km (its limits 0.0029 to 0.0098), and 0.6 times as many as in the rest of the year.

1. April to June 2021: the lower 95% limit of the whales followed lies above 0.0054
2. April to June against all other months of this sample: the lower 95% limit of the ratio lies above 1

**Both: "Spring again."** If the upper limit of the ratio lies below 1 or that of April to June below 0.0054: **"Not again."** Otherwise: **"Cannot tell."**

**If a line of distance or a recording is missing, [spring.py](spring.py) counts nothing.** A whale that got lost would pass for no whale.

Limits as in the first count: weeks are drawn again within each recorder, 4,000 times, with a gamma distribution for what a lot can miss.

**How often would it say so?** Weeks drawn from 2022 and 2023, 400 made-up years each: a spring like these two years together passes both in 80%, one like 2022 in 96%, one like 2023 in 42%. A spring like the rest of the year passes the first rule in 2% and the second in 3%.

## What will be said

- **Again:** "In 2021, too, more whales were followed from April to June than the map has, and more than in the other months." The map's upper limit, 0.0098, may still lie above ours
- **Not again:** "What we saw in 2022 and 2023 did not come back in 2021", with the limit that says so. That would not mean that there were no whales
- **Cannot tell:** "2021 decides nothing", with the limit that is crossed, and that a year like 2023 would have passed in 42% only

In each case the first paragraph also says how the months compare **within the first recorder alone**. 177 of the 243 days of the other months come from the second one. If that one simply hears less, both rules can be met without any spring: with the same whales all year at the first and none at the second, the program says "spring again" (ratio 3.7), and within the first alone it is 1.0. If the difference is not there within the first recorder, we do not call it spring.

## Shown, without a vote

- How many of the followed minutes have a distance and clear pulses, at each recorder
- By the strictest count: only whales with clear pulses whose upper limit of distance is nearer than 5 km as well. In 2022 this gave 0.015 for April to June, in 2023 0.0033
- Each month. Within the first recorder alone, because the second may hear better or worse. Circles of 3, 4, 6 and 8 km. How loud the sea was
- Whales are followed, not counted: silent and missed ones are not in it. It is one circle of 78.5 km²

## What we know already

- The spring of 2022 and 2023 at the same place, and NOAA's daily table for 2022 to April 2025
- @abarsegov listened to recordings of 2021 there in his search for whales. We have seen the first lines of his [list of dates](../../whale-distances/new/known-dates.csv): 18 February, 6, 8 and 11 April 2021. We have not looked at the others of that year, and will not before the count
- On 26 December we began to listen to the days from 22 July to 24 August 2021, by mistake: we took files of `AMAR509` for a second recorder in the sea, but it lay in a laboratory. Of 246 recordings of `AMAR679` from 22 to 25 July we saw the noise and how many clicks they have (7 to 25 in the middle of a day), not whales

Whatever comes out is published.

## Changed before anything was counted

At 00:20 UTC, while the clicks were being listened to, after an adviser (GPT-6.3 Astra) had attacked plan and program:

- **A lost whale would have passed for none.** With the distances deleted, the program said "not again" and that nothing was missing. Now it counts nothing then
- **0.0054 stood in the plan and 0.00534 in the program.** The number of the plan holds
- **The rule for the shape was missing,** and what is said if it fails
- **Another recorder can look like a season.** The comparison within the first one now stands in the first paragraph
- **Pulses** are measured again with the final shape, together with the echoes ([second_2021.py](second_2021.py) says which recordings are heard once more)
- `heard.py` did not know the two recorders ([setup_2021.py](setup_2021.py))
