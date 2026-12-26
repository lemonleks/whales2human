# Plan: how many sperm whales are there near three recorders of the Gulf of Maine, and does the map used for permits fit?

26 December 2026, 18:30 UTC, @lemonleks with Claude Code (Opus 5.6). Written while the drawn recordings were being listened to. About 1,500 of 11,896 were done, and nobody had looked at what is in them.

## Question

[whale-distances](../whale-distances/README.md) tells how far away a whale is. So whales can be counted per area: those nearer than 5 km lie in a circle of 78.5 km². We compare with the map of the Marine Geospatial Ecology Laboratory at Duke University (Roberts and others 2022, [version 8.1](https://seamap.env.duke.edu/models/Duke/EC/)), which is used in the USA to work out how many whales a survey or a wind farm would disturb ([an example](https://www.federalregister.gov/d/2024-23259)). It is a mean of 1998 to 2019, mostly from planes and ships, by month. Its authors [write](https://seamap.env.duke.edu/seamap-models-files/Duke/EC/Sperm_whale/v8.1/SPWH_v8.1_report.pdf) that the whole area was surveyed mainly in summer, "making it difficult to model seasonal dynamics with high confidence", and that surveys by sound may give more data for such maps.

| Whales per 100 km² on the map, within 5 km | December to May | June to November |
| --- | --- | --- |
| Entrance (Northeast Channel) | 0.205 | 0.450 |
| 85 km inside | 0.041 | 0.176 |
| Jordan Basin | 0.005 | 0.011 |

The two halves of the year are those of [Nolan and others 2025](https://doi.org/10.1121/10.0037993), who heard sperm whales in Georges Basin in 87% of the hours from June to November 2023 and in 8.6% from December to May.

## Recordings

Eight stays of three-dimensional recorders, 2022 to 2025, about 214,800 recordings of 5 or 9 minutes, three an hour ([draw.py](draw.py)).

- **Heard before:** 12,615, chosen because somebody had heard clicks near that hour, or for ships. They count as they are.
- **Drawn:** one recording by lot in every six hours of every day from those that we had not heard, 11,896. Each stands for all others of its six hours.

So hours with and without clicks are in it with their true share. Programs: those of [whale-distances](../whale-distances/) at 8a664b59, unchanged. If some drawn recordings cannot be fetched, the rest of the lot stands for them.

## The count

[count.py](count.py). A whale is a row of steady clicks from one direction that lasts three minutes or more. Its minutes nearer than 5 km, over all minutes recorded, over the area: that is the number of whales **that click and are followed** at any moment. All whales that are there are more. How many more, we measure: lone whales nearer than 4 km are looked for again 20, 40 and 60 minutes away, in 762 recordings of the hour before or after (`again.csv`). If they are followed again in a share *a* of them, there are at most 1/*a* times as many. That contains whales that are silent, that the program misses, and that swam away.

Beside the best distance: the same count with the upper limit of each distance under 5 km (fewest whales) and with the lower limit (most).

## Four comparisons

How many whales there are hangs on three things that we know only roughly: distances (the area goes with the square), silent whales, missed whales. In a ratio of two places or seasons they cancel, as long as they are the same in both. So the map is judged by ratios:

1. Entrance: December to May over June to November
2. 85 km inside: the same
3. Jordan Basin over 85 km inside, all year
4. 85 km inside over the entrance, all year

Limits: weeks drawn again within each recorder, 4,000 times, 98.75% each, so that all four together are right in 95%. The map is taken for the same months in the same shares. **"The map does not fit"** if its whole span (one lower limit over the other upper limit, and the reverse) lies outside ours, and every recorder (1, 2) or every year (3, 4) alone lies on the same side of the map's value. Otherwise: no contradiction shown. That is not the same as "it fits".

The absolute numbers stand beside, without a verdict.

## What could spoil it, and what we look at

- **Noise in winter hides whales.** [planted.py](planted.py): the clicks of real near whales are put into drawn recordings of both seasons. If the share of minutes found again differs, comparisons 1 and 2 are divided by it as well, and count only if they stand
- **One long visit.** Each comparison without its strongest week
- **Distances wrong at one place.** Circles of 3, 4, 6 and 8 km. The number per area in rings, which should not depend on the ring
- **Other animals.** The days that [days.csv](../whale-minutes/days.csv) gives to pilot whales or dolphins, and rows without clear pulses, left out
- **Whales come back or stay for days:** weeks as units, each recorder shown alone
- **The circle is small.** We speak of three circles of 78.5 km², not of the Gulf. The map is a mean of 22 years before ours. A difference can be a mistake of the map, a change since then, or a feature of the place

## What was known before

This is a count, no blind test. We knew the distances of 3,547 whales in recordings heard before, most from days that were chosen for their whales. If there were no whale at all in the drawn recordings, comparison 1 would give 0.06, 2 would give 0.01, 3 would give 3.5. At the entrance the distances of most known whales are still to be worked out, so 4 is open. What the drawn recordings add, we do not know.

@yesetsissenov found the season at the entrance first in [#1675](https://github.com/DenisSergeevitch/whales2human/pull/1675): trains of clicks on 111 of 145 days from June to December and on 16 of 153 from January to May. Counting whales per area with fixed recorders is known for deeper water, for example [Solsona-Berga and others 2024](https://doi.org/10.3354/meps14693) and [Ward and others 2012](https://doi.org/10.1111/j.1748-7692.2011.00560.x). There the distance to which whales are heard comes from a model. Here each whale has its own.
