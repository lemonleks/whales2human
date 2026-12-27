# Plan: are sperm whales at the western end of Georges Basin in spring and gone in late summer?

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

**Noise by itself works against us.** In late summer the sea is quieter there, and whales should be heard from farther away. How sound travels there in each season we have not looked at.

## What we know already

- NOAA's days at this place for February 2023 to February 2024 and from June 2025 on
- @abarsegov followed whales in some recordings of both recorders for his study of their course. We know that there are 56 and 66 such recordings in his list, not when

Shown without a vote: whales with clear pulses alone, each month with noise and the map, the strongest week.

Whatever comes out is published.

## Added before anything was counted, 27 December 2026, 00:59 UTC

While the recordings were being listened to. Lot, program and rule are the same to the byte, and nothing more will be drawn, whatever comes out.

**1. We have seen that whales are rare here.** To try the steps after the listening we took the first 400 recordings that were done, in the order of the lot, without looking at months. **In none of them a whale is followed.** At the other three places it is 1.6 to 6.6 in 100. The programs do see whales here: of 60 recordings in which @abarsegov followed one (49 of `AMAR509`, 11 of `AMAR501`) ours follow one in 60 ([known.py](known.py)). That says nothing about whales that both miss.

**2. So the rule is weaker than we wrote.** We had put whole days with whales into the made-up seas. If a whale can be followed in only 1 of the 72 recordings of such a day, whales on 28% and 2% of days give "inside in spring" in 47% of seas, with 3 of 72 in 98% ([sparse.py](sparse.py), [output](sparse.txt)). "Cannot tell" would then say little against a spring.

**3. A published study found the opposite not far away.** [Nolan and others, 2025](https://doi.org/10.1121/10.0037993) heard sperm whales at one place "in Georges Basin, west of the Northeast Channel" with "a mean percent presence of 87%" from June to November 2023 and 8.6% from December to May. NOAA had eleven recorders across the basin then, [40 to 94 km from this one](https://passiveacoustics.fisheries.noaa.gov/pacm/data/deployments/deployments.json) (`USTR01` to `USTR11`), and the abstract does not say which it was. In NOAA's table our place has no whale on any of the 183 days of these six months. So whatever comes out here holds for the western end and not for the basin, and the title of this page says so now.

**4. What will stand beside the verdict, without a vote** ([beside.py](beside.py)): every visit with its days, each calendar year alone (the lot has some days of February 2023 and of February and March 2025, and a verdict could rest on them), the rule with weeks that begin one to six days later, and without the strongest visit.

**5. Whale or machine?** The programs would also follow a pinger that clicks once a second. For each whale [machines.py](machines.py) says how even its clicks come and whether the bearing moves. If one interval differs from the next by less than 1% and the bearing moves by less than 1 degree, we call it a machine and give the rule without it. The 61 whales of the 60 known recordings have 1.1% at least and 4.4% in the middle.

**6. The arms.** About a third of the recordings of `AMAR501` with loud clicks have them from something that is no distant whale. By the rule above the fit then fails and 50 cm are taken. The fit itself gives 48 to 51 cm for both recorders.

Points 2 to 5 were asked for by an adviser (GPT-6.3 Astra).
