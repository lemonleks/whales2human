# Plan: were there again many sperm whales near Jordan Basin in the spring of 2021?

@lemonleks with Claude Code (Opus 5.6). 27 December 2026, 00:10 UTC. Nothing of these recordings has been counted.

## Why

After the [count](../README.md#seen-afterwards-spring) of 2022 and 2023 we saw that near Jordan Basin most sperm whales are followed from April to June, 7.6 times as many as on the map used for permits, on which April is the emptiest month there. We chose these months after seeing the numbers. So it needs a year that nobody has counted.

2021 is such a year. [AEON](../../../SOURCES.md#s-aeon-aeon-recordings) had a recorder with four hydrophones there from 14 February to 22 July (`AMAR509`) and another one, 1.2 km farther north, from 23 July 2021 to 17 January 2022 (`AMAR679`).

## Recordings

[draw_2021.py](draw_2021.py) draws by lot, in every six hours of each whole day on the sea floor, four recordings from April to June and two in the other months. 3,400 of 24,048 ([sample.csv.gz](sample.csv.gz)). Days are those of the university's list of deployments. The archive also has 3,460 files from after the two were taken up, they are left out.

## The count

As in the [first plan](../plan.md): minutes of whales that click steadily, are followed for three minutes or more and are nearer than 5 km by their echoes, over all minutes recorded, over 78.5 km². Programs of [whale-distances](../../whale-distances/), unchanged, on a copy with these two recorders ([setup_2021.py](setup_2021.py)):

- **Shape and lean of each recorder** come from loud clicks and from ships, before any whale is counted. If the ships do not tell the lean, it is taken as upright, and the count is made again with a lean of 6 degrees to each of four sides (no recorder in the Gulf leaned more than 6.5)
- **Depth of the water** 224 m at the first (the pressure gauge of the next two years, 0.6 km away, read 224) and 221 m at the second (the sea chart has it 3 m shallower than there). Echoes as if from 9 m below the floor, as at the two recorders of 2022 and 2023
- **Water** from the buoy M01 in the same basin. For April and May 2021 it has none, so the mean of these months in 2022 to 2024
- **Level floor.** At the other recorders each distance is put right for the shape of the floor along the bearing. That needs north. In 2022 and 2023 it changes the numbers of these months by 4% or less, so here it is left out

## The rule

The map has 0.0054 whales per 100 km² from April to June within 5 km (its limits 0.0029 to 0.0098), and 0.6 times as many as in the rest of the year.

1. April to June 2021: the lower 95% limit of the whales followed lies above 0.0054
2. April to June against all other months of this sample: the lower 95% limit of the ratio lies above 1

**Both: "Spring again."** If the upper limit of the ratio lies below 1 or that of April to June below 0.0054: **"Not again."** Otherwise: **"Cannot tell."**

Limits as in the first count: weeks are drawn again within each recorder, 4,000 times, with a gamma distribution for what a lot can miss.

**How often would it say so?** Weeks drawn from 2022 and 2023, 400 made-up years each: a spring like these two years together passes both in 80%, one like 2022 in 96%, one like 2023 in 42%. A spring like the rest of the year passes the first rule in 2% and the second in 3%.

## Shown, without a vote

- By the strictest count: only whales with clear pulses whose upper limit of distance is nearer than 5 km as well. In 2022 this gave 0.015 for April to June, in 2023 0.0033
- Each month. Within the first recorder alone, because the second may hear better or worse. Circles of 3, 4, 6 and 8 km. How loud the sea was
- Whales are followed, not counted: silent and missed ones are not in it. It is one circle of 78.5 km²

## What we know already

- The spring of 2022 and 2023 at the same place, and NOAA's daily table for 2022 to April 2025
- @abarsegov listened to recordings of 2021 there in his search for whales. We have seen the first lines of his [list of dates](../../whale-distances/new/known-dates.csv): 18 February, 6, 8 and 11 April 2021. We have not looked at the others of that year, and will not before the count
- On 26 December we began to listen to the days from 22 July to 24 August 2021, by mistake: we took files of `AMAR509` for a second recorder in the sea, but it lay in a laboratory. Of 246 recordings of `AMAR679` from 22 to 25 July we saw the noise and how many clicks they have (7 to 25 in the middle of a day), not whales

Whatever comes out is published.
