# Plan: are sperm whales in Georges Basin in spring and gone in late summer?

@lemonleks with Claude Code (Opus 5.6). 27 December 2026, 00:29 UTC. Nothing of these recordings has been listened to by us.

## Why

After [the spring of 2025 in Jordan Basin](../spring-2025/README.md) we saw in NOAA's table that Georges Basin, too, has sperm whales from February to May and hardly any after that: 45 of 159 days, and 4 of 246 days from July to October. On the density map used for permits it is the other way round, there September has most whales and spring few. But this was seen afterwards, and it rests on little more than one year, 2023. NOAA's table has neither 2022 nor the time from March 2024 to March 2025, and for both the recordings are open.

## Recordings

AEON recorders in Georges Basin, four hydrophones each: `AMAR509` from 13 January 2022 to 13 February 2023, `AMAR501` from 6 March 2024 to 12 March 2025. [draw_georges.py](draw_georges.py) draws by lot, in every six hours of each whole day, two recordings from February to May and from July to October and one in the other months: 5,100 of 55,368 ([sample.csv.gz](sample.csv.gz)).

Before anything else the level of each hydrophone was looked at, every fifth day: all eight lived to the end ([hydrophones.csv](hydrophones.csv)).

## The count

The programs of [whale-distances](../../whale-distances/), unchanged: a whale is a row of steady clicks from one direction for three minutes or more. We add up the minutes in which whales are followed, **at any distance**, over all minutes recorded. That is the number of whales followed at any moment, in the mean. No distances, because nobody has tested them at this place.

The lengths of the arms come from loud clicks (`place.py`), if eight recordings have such clicks, two halves agree within 3.5 cm on each arm and the clicks of one half miss the speed of sound by 3% or less with the arms of the other. Otherwise 50 cm. Depth 187 and 190 m by the archive.

## The rule

1. February to May over July to October, both recorders together: the lower 95% limit of the ratio lies above 1
2. At each of the two recorders alone, February to May has more

**Both: "Inside in spring."** If the upper limit lies below 1: **"Not so."** Otherwise: **"Cannot tell."** On the map this ratio is 0.18.

Limits: weeks are drawn again within each recorder, 4,000 times, with a gamma distribution for what a lot can miss, as in the [first count](../plan.md). If a recording is missing, nothing is counted.

In 200 made-up seas each, with weeks that differ: whales on 28% and 2% of days, as in NOAA's table for 2023, give "inside in spring" every time, 15% and 5% in 69%. Without a season it comes out in 2%. The season of the map, 3% and 15%, gives "not so" in 92%.

**Noise works against us.** In late summer the sea is quieter there, and whales are heard from farther away. So if more are followed in spring, it is not because of the noise.

## What we know already

- NOAA's days at this place for February 2023 to February 2024 and from June 2025 on
- @abarsegov followed whales in some recordings of both recorders for his study of their course. We know that there are 56 and 66 such recordings in his list, not when

Shown without a vote: whales with clear pulses alone, each month with noise and the map, the strongest week.

Whatever comes out is published.
